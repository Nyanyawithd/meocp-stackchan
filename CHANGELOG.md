# Changelog

**English** | [中文](CHANGELOG.zh-CN.md)

The delta below is measured between two built trees: the published **v1.7.0**
patch applied to the pinned StackChan commit, and the **v1.9.0** patch in this
package applied to the same commit. Both patches apply to
`1b5765599fba8aaad1811d9a79358ccc7051f5f3`.

No v1.8.0 artifact was present in the v1.9.0 working tree, so nothing is claimed
about an intermediate revision.

## v1.9.0

### Added — aquarium mode (13 files, ~891 lines of C++)

New directory `firmware/main/apps/app_body/aquarium/`:

| File | Role |
| --- | --- |
| `aquarium_scene.h` | Scene state (fish count, size, colours, background, bubbles), `begin()`, `frame(dt)`, `feed(now)` |
| `renderer.cpp/.h` | 240×240 RGB565 software framebuffer, lines, spans, ellipses |
| `fish.cpp/.h` | Fish geometry, wander/rest/seek state machine, food seeking, gentle separation |
| `plants.cpp/.h`, `bubbles.cpp/.h`, `food.cpp/.h` | Scenery, bubble column, sinking pellets |
| `fast_trig.cpp/.h`, `rng.h` | Cheap trig and a deterministic PRNG |
| `config.h` | Display-only tuning for this board |
| `LICENSE`, `NOTICE.md` | GPL-3.0 text and provenance for the derived model |

The scene is drawn by the Body UI task under the LVGL lock into an `lv_image`
descriptor of the framebuffer; the renderer owns no network or peripheral
resources.

### Added — mode switching and reporting

- `AppBody::switch_mode()`: freezes robot motion and avatar modifiers, shows the
  tank, and restores them on the way back. Entry is guarded so it cannot run
  while a job, audio stream or photo capture is active.
- Screen button labelled **Fish** / **Robot** (74×32, top-right) toggles the mode.
- `report_mode()` sends `mode_state` with the current mode and aquarium settings
  (`count`, `size`, `background`, `bubbles`, `colors`); `get_mode` and `hello`
  request it.
- The aquarium keeps rendering and the WebSocket stays connected, so the backend
  is not disconnected by a local mode switch.

### Added — feeding

- `HeadPetModifier` gained an optional intercept callback. In aquarium mode a
  `Press` gesture is consumed, sets a pending flag and is **not** forwarded as a
  pet expression; `SwipeForward`/`SwipeBackward` and `Release` are swallowed too,
  so holding or swiping cannot chain feeds.
- Local touch feeding and the backend `aquarium_feed` job share one 1.5 s
  cooldown inside `AquariumScene::feed()`; a rejected feed answers `failed` with
  `feed_cooldown`, and feeding while not in aquarium mode answers `mode_conflict`.

### Added — settings

- `aquarium_settings` job, validated on device: `count` 1–3, `size` 0.6–1.4
  (finite), `background` ≤ 0xFFFFFF, `bubbles` boolean, and `colors` — exactly
  three values ≤ 0xFFFFFF. Invalid input answers `failed` / `invalid_settings`.
- Valid settings are applied live (background and colours repaint immediately),
  written to NVS through `Settings("aquarium", ...)` and reloaded in `onOpen()`,
  so the tank survives a reboot.

### Added — audio-only alternate origin

- `CONFIG_STACKCHAN_BODY_AUDIO_URL` (Kconfig + `sdkconfig.defaults.local.example`)
  adds a second HTTPS origin that is **only** tried for audio downloads, after a
  timeout or an incomplete response on the main origin. The control socket and
  photo uploads stay on the main origin.

### Fixed — networking and onboarding

- `app_setup.cpp`: new `BodyWifiSetupWorker` starts the config AP and shows the AP
  SSID and setup URL on screen instead of leaving the display blank.
- `app_body.cpp` `onOpen()`: a status panel is shown while `startNetwork()`
  blocks waiting for a saved network ("setup mode starts in about 60 seconds"),
  and is deleted once the network is up. Previously closing the launcher left a
  black screen.
- `wifi_station.cc`: the station hand-off stops and destroys the existing
  `WIFI_STA_DEF` netif, keeps the shared driver initialised and re-uses
  `WifiManager` instead of calling `esp_wifi_init()` a second time. Calling
  `esp_wifi_deinit()` from a second owner is gone, and `is_started_` is reset.

### Fixed — servos

- Torque is re-enabled when an animation writes a position (`Servo::update()`
  releases torque while resting, so animated jobs used to run logically while the
  head stood still).
- `ReadMove()` is now compared with `> 0`: the driver returns `-1` when the servo
  does not answer, and `moving != 0` treated that as "still moving", leaving every
  Body job stuck until its timeout.
- Torque state is cached from the last successful write and refreshed from
  `ReadToqueEnable()` only when the read succeeds.

### Fixed — BLE

- New `stackchan_ble_notify_payload_size()` returns `ble_att_mtu(conn) - 3`
  (floor 20). `_sendFragmentedNotify()` uses
  `min(that, STACKCHAN_MAX_JSON_LEN)` instead of the length of the last write, so
  a short handshake write no longer forces small JSON replies into binary
  fragments.
- `wifi_station.h` include guard renamed to `STACKCHAN_CONFIG_WIFI_STATION_H_`;
  `head_pet.h` gains `<functional>`.

### Changed — privacy and credentials

These were **fixed** in v1.9.0 relative to v1.7.0:

- `hal_ble.cpp`: the `setWifi` handler logged SSID **and password** in clear text;
  it now logs only "received wifi configuration".
- `gatt_svr.c`: the config write path dumped the whole JSON body to the log; it
  now logs only the byte count.

### Regressions in the v1.9.0 draft — repaired in this release

The draft patch as handed over had lost items that v1.7.0 deliberately fixed. They
are restored here; see [RELEASE_CHECK.md](RELEASE_CHECK.md) for the exact edits.

1. An `onOpen()` block that resolved the backend host and logged **every** IPv4
   address was back. Removed; replaced with a comment.
2. TLS logs printed host and resolved endpoint
   (`Trying <host> (<addr>):<port>`, `Connected to <host> via <addr>`,
   `Failed <host> via <addr>`, `Failed all addresses for <host>:<port>`), and two
   audio logs printed the origin host. All redacted.
3. The Apache-2.0 SPDX, attribution and modification header on
   `firmware/patches/esp_ssl.cc` had been deleted. Restored, with the change list
   updated for this revision.
4. `78/esp-ml307` had drifted back to `~3.6.4` while the vendored transport still
   targets exactly 3.6.4. Re-pinned to `==3.6.4`.
5. `aquarium/NOTICE.md` cited a private version string that does not match
   upstream, and documented the display timing, pin mapping and burn-in history
   of a different, unrelated board. Rewritten: upstream reference pinned to
   `clocteck/holocubic-apps` `CyberAquarium/package` @ `cc12f5a1` (package
   1.1.3), and only this port's own verification boundary is stated.
6. Porting comments in `aquarium/config.h` and `aquarium/renderer.cpp` no longer
   name that board.
7. Kconfig help for `CONFIG_STACKCHAN_BODY_DEVICE_TOKEN` no longer names a
   third-party phone app.

### Changed — license

- The package license changes from MIT (v1.7.0) to **GPL-3.0**, because the added
  aquarium mode is a derivative work of GPL-3.0 code. The MIT grant on the
  original Body work stays in force as an additional permission, upstream
  StackChan stays MIT, and already-published v1.7.0 copies are unaffected.

### Patch size

- v1.9.0 patch: **49 files changed, 3214 insertions, 75 deletions, 80 hunks**.
- v1.7.0 patch, same baseline: 25 files changed, 1305 insertions, 57 deletions.
- Round trip: `git apply --check` and `git apply -R --check` both pass against a
  fresh clone of the pinned commit; the applied tree is byte-identical to the
  prepared release tree.

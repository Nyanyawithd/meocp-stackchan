# Body backend configuration

**English** | [中文](CONFIGURATION.zh-CN.md)

Three Body Kconfig options: two required values that default to empty, one optional
audio origin. Set them in the git-ignored `firmware/sdkconfig.defaults.local`, or
through `idf.py menuconfig`:

```text
CONFIG_STACKCHAN_BODY_SERVER_URL="https://body.example.com"
CONFIG_STACKCHAN_BODY_AUDIO_URL=""
CONFIG_STACKCHAN_BODY_DEVICE_TOKEN="replace-with-long-random-device-token"
CONFIG_MBEDTLS_CERTIFICATE_BUNDLE=y
```

The main origin must be `https://<hostname>` on port 443, without a path, query,
userinfo or explicit port; use a certificate valid for that hostname. The audio
origin follows the same rules, must also start with `https://`, and is ignored if
it equals the main origin. Replace the example values locally, and use a distinct
random token per device, separate from credentials used by other services.

## Authentication boundary

The control WebSocket at `wss://<host>/device/ws` sends
`Authorization: Bearer <token>`.

| Path | Credential sent | Notes |
| --- | --- | --- |
| `/device/ws` | Device Bearer token | Control channel, one connection per device |
| `/audio/...` | **No** token | Sends `Host`, and `Range` when resuming. The backend must secure these URLs itself, e.g. unpredictable short-lived signed URLs, kept out of public logs |
| `/device/photo/<photo_id>` | Device Bearer token | The image is bound to one photo job; the backend decides which photo a job may return |

Audio may be fetched from the main origin or, when configured, from the audio
origin — the token decision is the same either way, because the token is not sent.

## Aquarium settings

`aquarium_settings` accepts only display preferences, all validated on device:
`count` 1–3, `size` 0.6–1.4, `background` ≤ `0xFFFFFF`, `bubbles` boolean, and
`colors` — exactly three values ≤ `0xFFFFFF`. Valid settings are stored in the
NVS namespace `aquarium` (single string key `config`) and reloaded at start-up.
Nothing else is persisted, and no aquarium job can reach the network, the camera
or the servos.

While the aquarium is active, `perform`, `take_photo`, `idle_mode` and `stop`
answer `failed` with `aquarium_mode_active`. Rate-limit or gate `aquarium_feed`
in the backend if petting and AI feeding on one device should not both be live.

## Credential handling

The token is compiled into the firmware image. Keep local configuration, generated
`sdkconfig`/`sdkconfig.h`, build directories, firmware images and diagnostic logs
private. `.gitignore` is an aid, not a release-packaging boundary. A public binary
should be built with empty credentials plus a runtime provisioning mechanism; that
mechanism is not implemented by this patch.

If a live credential has been disclosed, revoke or rotate it on the server.
Removing it from a later package does not invalidate copies already distributed.

## Logging and checks

Log lines added by this patch do not print hostnames or resolved addresses, and
the two credential/config dumps present in earlier code were removed. That is not
a claim about the rest of the firmware: upstream paths still log the Wi-Fi SSID
when connecting (`wifi Connecting to <ssid>`, `Setting WiFi configuration SSID`,
`Got IP: <address>`) and the factory MAC address. Review logs from the whole image
before sharing them.

```bash
python3 pre_release_scan.py /path/to/release.zip
python3 pre_release_scan.py /path/to/source --bin /path/to/firmware.bin
python3 pre_release_scan.py /path/to/release.zip --denylist /private/path/denylist.txt
```

A denylist holds one exact private value per line; blank lines and lines beginning
with `#` are ignored. Keep it outside the release. Alternatively set the local
`STACKCHAN_LEAK_STRINGS` environment variable with comma-separated values. With
neither supplied, only generic checks run. Never paste secret values into public
commands, issues or CI logs. Findings print locations and types, not values.

`docs/images/*.png` in this package are intentional documentation assets: the
scanner reports them as warnings rather than as "binary content in source
release". They carry no EXIF or text chunks.

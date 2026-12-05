# StackChan Body v1.9.0 — aquarium mode

**English** | [中文](README.zh-CN.md)

**Unofficial community patch by Nyanyawithd.** Not produced, endorsed, reviewed or
supported by M5Stack, by the xiaozhi-esp32 project, or by any derived aquarium
project. See [NOTICE.md](NOTICE.md).

Adds an outbound WebSocket connection to an operator-managed AI backend. The
backend can drive expressions, bounded motion, PCM playback and on-demand photo
capture — and, new in v1.9.0, an **electronic aquarium** with a feeding
interaction that the backend can trigger as a tool call.

This is a **source-only** package: one patch file, documentation and two feature
screenshots. No firmware image, no credentials, no operator domain, no backend
service, no official artwork, fonts or speech models.

## What v1.9.0 adds over v1.7.0

| Area | Change |
| --- | --- |
| Aquarium | 240×240 RGB565 scene drawn procedurally into an LVGL image: three fish, plants, bubbles, sinking food, fish chasing food |
| Mode switch | On-screen **Fish / Robot** button (top-right) flips between the tank and the robot face without dropping the cloud link |
| Mode isolation | In aquarium mode the robot's idle motion, blinking, breathing and head-pet expressions are paused; `perform`, `take_photo`, `idle_mode` and `stop` jobs answer `failed` with `aquarium_mode_active` instead of half-running |
| Head-pet feeding | A head press in aquarium mode feeds once; holding or swiping does not repeat. Local petting and backend feeding share one 1.5 s cooldown |
| AI feeding | `aquarium_feed` job; the device answers `completed` only after the scene actually accepted the food, otherwise `failed` with `feed_cooldown` or `mode_conflict` |
| Aquarium settings | `aquarium_settings` job: 1–3 fish, size 0.6–1.4, background colour, bubbles on/off and three fish colours. Validated on-device, persisted to NVS and restored at boot; invalid input answers `failed` / `invalid_settings` |
| Mode reporting | `mode_state` event (mode + current aquarium settings); `get_mode` / `hello` requests it on demand |
| Audio origin | Optional second HTTPS origin for audio only (`CONFIG_STACKCHAN_BODY_AUDIO_URL`), tried after a timeout or an incomplete response |
| Wi-Fi onboarding | The setup app starts a config AP with an on-screen SSID/URL page; Body shows a status screen while blocked on the network instead of a black display; the station no longer re-initialises the Wi-Fi driver it does not own |
| Servo reliability | Torque is re-enabled when a new animation starts, and a missing servo answer (`-1`) no longer counts as "moving", so jobs stop hanging until timeout |
| BLE reliability | Notify payload size now comes from the negotiated ATT MTU; small JSON replies are no longer fragmented |
| Privacy | The Wi-Fi credential log and the BLE config JSON dump were removed; connection logs added by this patch print neither hostname nor resolved address |

Full file-by-file delta, including the fixes applied while preparing this release:
[CHANGELOG.md](CHANGELOG.md).

Feature descriptions supplied with this revision (tables in Chinese, as delivered):
[docs/images/mcp-tools-and-limits.png](docs/images/mcp-tools-and-limits.png),
[docs/images/aquarium-mode-changes.png](docs/images/aquarium-mode-changes.png).

## What carried over from v1.7.0

The Body link itself is unchanged: the robot dials out to
`wss://<host>/device/ws` with `Authorization: Bearer <token>` and accepts these
job types.

- `perform` — preset (`neutral`, `agree`, `disagree`, `curious`, `cheerful`,
  `comfort`), optional expression override, `intensity` 0–1, `expires_at`, and
  optional audio (`path` under `/audio/`, `encoding: pcm_s16le`,
  `sample_rate: 24000`, `channels: 1`, bounded byte length).
- `take_photo` — MCP `stackchan_take_photo()`: one frame in the current facing
  direction, JPEG quality 75, hard 512 KiB ceiling, uploaded to
  `POST <origin>/device/photo/<photo_id>` with the device credential.
- `idle_mode` — three idle levels; `stop` — abort the current job.
- Events back to the backend: `started`, `ack`, `completed`, `failed`,
  `photo_failed`, and now `mode_state`.

**One origin covers control, audio and photos.** Photo uploads carry the device
Bearer token; audio downloads do not, so the backend must secure audio URLs
itself (short-lived signed URLs, no public listing). See
[CONFIGURATION.md](CONFIGURATION.md).

The MCP tool surface (`stackchan_guide`, `stackchan_take_photo`,
`stackchan_aquarium_feed`, `current_mode`) lives in the operator's backend and is
**not** part of this package. This patch implements the device side of it.

## Apply and build

The patch is checked against this exact official source revision:

- Repository: <https://github.com/m5stack/StackChan>
- Commit: `1b5765599fba8aaad1811d9a79358ccc7051f5f3`
- Firmware line: v1.6.0 (`v1.9.0` is this **patch** revision, not an upstream version)
- Build environment: ESP-IDF v5.5.4
- Hardware: StackChan / M5Stack CoreS3 (ESP32-S3)

```bash
git clone https://github.com/m5stack/StackChan
cd StackChan
git checkout 1b5765599fba8aaad1811d9a79358ccc7051f5f3
git apply --check /path/to/stackchan-body-v1.9.0.patch
git apply /path/to/stackchan-body-v1.9.0.patch
cd firmware
python3 fetch_repos.py
cp sdkconfig.defaults.local.example sdkconfig.defaults.local
# Edit sdkconfig.defaults.local with your own backend origin and device token.
idf.py build
```

Use a clean checkout of the stated commit. The patch also pins
`78/esp-ml307` to exactly `==3.6.4`, because the vendored TLS transport is copied
over that exact version's interface (upstream ships `~3.6.4`). The fetch step
obtains xiaozhi-esp32 v2.2.4; other dependencies keep their upstream constraints,
so no fully locked build is promised.

## Configuration

Two Body values are empty by default, plus one optional audio origin:

```text
CONFIG_STACKCHAN_BODY_SERVER_URL="https://body.example.com"
CONFIG_STACKCHAN_BODY_AUDIO_URL=""            # optional, audio only
CONFIG_STACKCHAN_BODY_DEVICE_TOKEN="replace-with-long-random-device-token"
CONFIG_MBEDTLS_CERTIFICATE_BUNDLE=y
```

With a Body origin configured, the launcher installs Body mode instead of the
usual assistant/avatar app set. Body requires an HTTPS origin and a non-empty
token before it connects; the default empty configuration does not enable it.

The token is compiled into the application image. Do not publish images built
with live credentials, and do not package local configuration or build
directories. Details and the authentication boundary:
[CONFIGURATION.md](CONFIGURATION.md).

## What was desensitised in this release

This upload is the sanitised build of the v1.9.0 working tree. Removed or
restored, relative to the pre-release draft:

- **No binaries.** The private `stackchan-body-firmware-private-v1.9.0.zip`
  (bootloader, partition table, `stack-chan.bin`, `generated_assets.bin`) is not
  part of the upload. A built image would also embed the device token.
- **No addresses in logs.** The draft re-added a DNS block that printed every
  resolved IPv4 address, TLS logs that printed host plus endpoint, and audio
  attempt logs that printed the host. They are gone; the DNS block is replaced by
  a comment, and connection logs report only "endpoint failed" style events.
- **Apache-2.0 attribution restored** on `firmware/patches/esp_ssl.cc`, whose
  SPDX/copyright/modification header the draft had dropped.
- **Exact dependency pin restored** (`==3.6.4`) so the vendored file matches the
  managed component it overwrites.
- **Credential and config logging removed** at the two places where the draft
  printed Wi-Fi credentials and the raw BLE config JSON.
- **Personal residue removed.** A sweep of all 3 214 added lines found no server
  domain, token, IP, SSID, MAC, UUID or absolute path. Four places still carried
  material belonging to the author's other projects, and were cleaned:
  `aquarium/NOTICE.md` (an unverifiable private version string, another board's
  display timing and pin details, and a private burn-in record), the porting
  comments in `aquarium/config.h` and `aquarium/renderer.cpp`, and a Kconfig help
  line naming a third-party phone app. The aquarium reference is now pinned to
  `clocteck/holocubic-apps` `CyberAquarium/package` at `cc12f5a1`.
- **Nothing personal in the screenshots.** The two feature tables carry no EXIF
  or text metadata (checked chunk by chunk).

Verify before publishing:

```bash
python3 pre_release_scan.py .                           # this tree
python3 pre_release_scan.py /path/to/release.zip        # the archive you upload
python3 -B test_pre_release_scan.py                     # scanner regression suite
```

A clean scan is one check, not a guarantee or an automatic publication approval.

## Verification

Patch application and reverse application were re-checked against a fresh clone of
the pinned commit, the resulting tree was compared file-by-file with the prepared
working tree, and the release archive was scanned. Compilation and hardware
behaviour were **not** tested in this revision. See
[RELEASE_CHECK.md](RELEASE_CHECK.md) and [PROVENANCE.json](PROVENANCE.json).

## License and publishing

### License change from v1.7.0

v1.7.0 shipped as MIT. **v1.9.0 is GPL-3.0**, because this revision adds the
aquarium mode, which is a derivative work of GPL-3.0 HoloCubic aquarium code —
the combined package can no longer be offered under a permissive license alone.

- The MIT grant on the original Body work is **not withdrawn**. It stands as an
  additional permission for those parts, and upstream StackChan remains MIT.
- v1.7.0 releases already distributed stay MIT; nothing is retroactively
  relicensed.
- If the aquarium were ever removed from a future revision, that revision could
  return to MIT — but copies already published under GPL-3.0 keep their GPL-3.0
  rights.

### What is under which license

Full text of the package license: [LICENSE](LICENSE).

- **This package as a whole: GPL-3.0**, because of the aquarium dependency above.
- Original Body changes, documentation and release tools by Nyanyawithd: MIT, and
  that grant is not withdrawn — it stands as an additional permission alongside
  the GPL-3.0 package license.
- Upstream StackChan firmware portions: MIT, Copyright (c) 2026 M5Stack Technology
  CO LTD ([LICENSES/M5Stack-StackChan-MIT.txt](LICENSES/M5Stack-StackChan-MIT.txt)).
- Vendored `firmware/patches/esp_ssl.cc`: Apache-2.0, with its attribution and
  modification notice in the file
  ([LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt)).
- xiaozhi-esp32 (MIT) and other dependencies are fetched at build time and stay
  under their own terms.
- Aquarium provenance, including the one item still worth confirming before any
  commercial distribution: [LICENSES/cyber-aquarium-provenance.md](LICENSES/cyber-aquarium-provenance.md).

**If you distribute a firmware image built from this patch, it contains GPL-3.0
code and you must provide the complete corresponding source under GPL-3.0.** A
source-only patch does not discharge that obligation for a binary you ship.

Keep `LICENSE`, `NOTICE.md` and `LICENSES/` with this package, label it an
unofficial patch, and do not imply official endorsement.

## 中文说明

本补丁为官方 StackChan 固件增加一条**主动外连**的链路（Body）：机器人连向使用者自己运维的
AI 后端，接收表情 / 动作 / PCM 朗读 / 按需拍照作业。

**v1.9.0 的核心新增是电子鱼缸**：程序化绘制的 240×240 鱼缸画面（三条鱼、水草、气泡、下沉食物
与追食动画），右上角 **Fish / Robot** 按钮切换鱼缸与机器人脸；鱼缸模式下机器人待机动作与摸头
表情暂停、云端连接保留，动作/拍照/待机类作业返回 `aquarium_mode_active`；摸头或后端
`aquarium_feed` 均可投喂一次，共用 1.5 秒冷却；`aquarium_settings` 支持 1–3 条鱼、大小、
背景色、气泡开关与三条鱼各自的颜色，校验后写入 NVS 并在重启后恢复。此外修复了舵机力矩与
`-1` 应答、BLE 通知分片、Body 配网黑屏等问题，并移除了两处敏感日志。

**脱敏说明**：本次上传不含任何固件二进制；去掉了打印解析后 IPv4 地址、主机名与音频尝试
主机的日志；恢复了 `esp_ssl.cc` 的 Apache-2.0 归属声明头；把 `esp-ml307` 重新精确钉定为
`==3.6.4`；两张说明图不含 EXIF 或文本元数据。

完整中文说明见 [README.zh-CN.md](README.zh-CN.md)，版本差异见
[CHANGELOG.zh-CN.md](CHANGELOG.zh-CN.md)。

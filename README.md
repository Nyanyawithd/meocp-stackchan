# StackChan Body v1.7.0 — on-demand photo capture

**English** | [中文](README.zh-CN.md)

**Unofficial community patch by Nyanyawithd.** Not produced, endorsed or supported
by M5Stack or the xiaozhi-esp32 project. See [NOTICE.md](NOTICE.md).

Adds an outbound WebSocket connection to an operator-managed AI backend. The backend
can send expression, bounded-motion and PCM playback jobs and — new in v1.7.0 — ask the
device to take a photo through the MCP tool `stackchan_take_photo()`. The patch uses
the firmware's own avatar, motion and camera APIs. Backend implementation is not
included.

This is a source-only package. No firmware image, local credentials, official
artwork, fonts, models or backend service are distributed.

## What v1.7.0 adds: on-demand photo

- MCP `stackchan_take_photo()` requests one photo of the current facing direction.
- The device freezes idle motion, captures a fresh frame in its own task, encodes
  JPEG (quality 75, hard 512 KiB ceiling) and uploads it over HTTPS with the device
  credential.
- The upload goes to `POST <origin>/device/photo/<photo_id>` on the **main** origin.
  Only the image belonging to the current photo job is accepted; the server checks
  that the JPEG decodes and that dimensions and the 512 KiB limit hold.
- On success the tool returns MCP `ImageContent` plus the photo index, byte size and
  the server receive time (not the exact exposure time).
- The server relays the image in memory only; there is no public image URL and no
  album.
- Photo capture is mutually exclusive with audio playback. Offline, failed or timed
  out jobs return an error and never reuse an older photo.
- The device does animal recognition or autonomous monitoring: **no**. Visual
  understanding is left to the client model. Operators can add their own approval or
  routing step before a photo is taken.

## Apply and build

The patch is checked against this exact official source revision:

- Repository: https://github.com/m5stack/StackChan
- Commit: `1b5765599fba8aaad1811d9a79358ccc7051f5f3`
- Firmware line: v1.6.0 (v1.7.0 is this **patch** revision, not an upstream version)
- Build environment expected by the original patch: ESP-IDF v5.5.4
- Hardware: StackChan / M5Stack CoreS3 (ESP32-S3)

```bash
git clone https://github.com/m5stack/StackChan
cd StackChan
git checkout 1b5765599fba8aaad1811d9a79358ccc7051f5f3
git apply --check /path/to/stackchan-body-v1.7.0.patch
git apply /path/to/stackchan-body-v1.7.0.patch
cd firmware
python3 fetch_repos.py
cp sdkconfig.defaults.local.example sdkconfig.defaults.local
# Edit the local file with your own backend configuration.
idf.py build
```

Use a clean checkout of the stated commit. `fetch_repos.py` obtains the pinned
dependency set; this patch also modifies `firmware/main/idf_component.yml` so that
`78/esp-ml307` is pinned exactly (`==3.6.4`, where upstream ships `~3.6.4`), because
the vendored TLS transport is copied over that exact version's interface. The fetch
step requests xiaozhi-esp32 v2.2.4. Other dependencies retain their upstream
constraints; this package does not promise a fully locked build.

Verification for v1.7.0 covers patch application and reverse-application against a
fresh clone of the stated commit, the scanner regression suite, licenses and archive
contents. **ESP-IDF compilation and hardware behavior were not tested in this
revision.** See [RELEASE_CHECK.md](RELEASE_CHECK.md).

## Configuration and behavior

Two Kconfig values are empty by default:

```text
CONFIG_STACKCHAN_BODY_SERVER_URL="https://body.example.com"
CONFIG_STACKCHAN_BODY_DEVICE_TOKEN="replace-with-long-random-device-token"
CONFIG_MBEDTLS_CERTIFICATE_BUNDLE=y
```

Replace these placeholders locally. With a Body origin configured, the launcher
selects Body mode instead of installing the usual assistant/avatar app set. Body
requires an HTTPS origin and a nonempty token before connecting. The default empty
configuration does not enable Body mode.

**One origin covers everything.** The control WebSocket is `wss://<host>/device/ws`
and carries `Authorization: Bearer <token>`; audio downloads and photo uploads use the
same origin over HTTPS.

- Audio downloads (`/audio/...`) send Host and, when resuming, Range headers, but
  **do not** send the device Bearer token. The backend must secure audio URLs on its
  own, for example with unpredictable, short-lived signed URLs.
- Photo uploads (`/device/photo/<photo_id>`) **do** carry the device Bearer token,
  because the image is bound to the current photo job.

There is no alternate audio origin in this revision: the earlier
`CONFIG_STACKCHAN_BODY_AUDIO_URL` fallback host is not present. See
[CONFIGURATION.md](CONFIGURATION.md).

The token is compiled into the application image. Do not publish images built with
live credentials or package local configuration/build directories.

The connection logs added by this patch omit hostnames and IP addresses. This
includes the vendored TLS transport, which reports endpoint attempts without printing
the host or the resolved address. This is not a claim that every upstream component's
diagnostic logs are anonymous.

## License and publishing

- Original modifications and release tools: MIT, Copyright (c) 2026 Nyanyawithd.
- Upstream StackChan portions: MIT; full notice is included.
- Vendored `firmware/patches/esp_ssl.cc`: Apache-2.0, carrying its attribution and
  modification notice in the file itself; source revision and changes are recorded in
  [NOTICE.md](NOTICE.md) and [PROVENANCE.json](PROVENANCE.json).
- Keep `LICENSE`, `NOTICE.md` and `LICENSES/` with this package.
- Identify this as an unofficial patch; do not imply official endorsement.

Run the scanner on the final archive, not just a working tree:

```bash
python3 pre_release_scan.py /path/to/release.zip
python3 -B test_pre_release_scan.py
```

A clean scan is one check, not a guarantee or automatic publication approval.

## 中文说明

本补丁为官方 StackChan 固件增加一条上行链路（Body）：机器人主动连出去，接收
「表情 / 动作 / 流式语音」作业，交给固件自己的头像引擎渲染。

**v1.7.0 新增按需拍照**：MCP 工具 `stackchan_take_photo()` 请求当前朝向的一张照片。
设备冻结待机动作、在独立任务取新帧并编码 JPEG（quality 75、上限 512 KiB），
使用设备凭据通过 HTTPS 上传到**主 origin** 的 `/device/photo/<photo_id>`；服务器
只接收当前拍照任务对应的图片，并在内存中转交，不提供公开图片地址或相册。与朗读
互斥；离线 / 失败 / 超时返回错误，且不回用旧照片。设备**不做**动物识别或自主监控，
视觉理解交由客户端模型完成；部署时可自行加入审批或路由以保证隐私。

完整中文说明见 [README.zh-CN.md](README.zh-CN.md)。

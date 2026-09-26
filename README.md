# StackChan Body v1.6.0 — release revision r1

**English** | [中文](README.zh-CN.md)

**Unofficial community patch by Nyanyawithd.** Not produced, endorsed or supported
by M5Stack or the xiaozhi-esp32 project. See [NOTICE.md](NOTICE.md).

Adds an outbound WebSocket connection to an operator-managed AI backend. The
backend can send expression, bounded-motion and PCM playback jobs. The patch uses
the firmware's avatar and motion APIs. Backend implementation is not included.

This is a source-only package. No firmware image, local credentials, official
artwork, fonts, models or backend service are distributed.

## Apply and build

The patch is checked against this exact official source revision:

- Repository: https://github.com/m5stack/StackChan
- Commit: `1b5765599fba8aaad1811d9a79358ccc7051f5f3`
- Firmware line: v1.6.0 (r1 is this package revision, not an upstream version)
- Build environment expected by the original patch: ESP-IDF v5.5.4
- Hardware: StackChan / M5Stack CoreS3 (ESP32-S3)

```bash
git clone https://github.com/m5stack/StackChan
cd StackChan
git checkout 1b5765599fba8aaad1811d9a79358ccc7051f5f3
git apply --check /path/to/stackchan-body-v1.6.0.patch
git apply /path/to/stackchan-body-v1.6.0.patch
cd firmware
python3 fetch_repos.py
cp sdkconfig.defaults.local.example sdkconfig.defaults.local
# Edit the local file with your own backend configuration.
idf.py build
```

Use a clean checkout of the stated commit. The patch pins `78/esp-ml307` to
`==3.6.4` because its vendored TLS transport uses that version's interface.
The upstream fetcher requests xiaozhi-esp32 v2.2.4. Other dependencies retain their
upstream constraints; this package does not promise a fully locked build.

Verification for r1 covers patch application, scanner regression tests, licenses
and archive contents. **ESP-IDF compilation and hardware behavior were not tested
in this revision.** See [RELEASE_CHECK.md](RELEASE_CHECK.md).

## Configuration and behavior

Two Kconfig values are empty by default:

```text
CONFIG_STACKCHAN_BODY_SERVER_URL="https://body.example.com"
CONFIG_STACKCHAN_BODY_DEVICE_TOKEN="replace-with-long-random-device-token"
CONFIG_MBEDTLS_CERTIFICATE_BUNDLE=y
```

Replace these placeholders locally. With a Body origin configured, the launcher
selects Body mode instead of installing the usual assistant/avatar app set. Body
requires an HTTPS origin and a nonempty token before connecting. The default
empty configuration does not enable Body mode.

The device uses `wss://<host>/device/ws` with a Bearer credential. Audio downloads
use HTTPS on the same origin and **do not send that Bearer header**. The backend
must secure the audio URLs separately. See [CONFIGURATION.md](CONFIGURATION.md).

The token is compiled into the application image. Do not publish images built
with live credentials or package local configuration/build directories.

The connection logs added by this patch omit hostnames and IP addresses. This
is not a claim that every upstream component's diagnostic logs are anonymous.

## License and publishing

- Original modifications and release tools: MIT, Copyright (c) 2026 Nyanyawithd.
- Upstream StackChan portions: MIT; full notice is included.
- Vendored `firmware/patches/esp_ssl.cc`: Apache-2.0; source revision and changes
  are recorded in [NOTICE.md](NOTICE.md) and [PROVENANCE.json](PROVENANCE.json).
- Keep `LICENSE`, `NOTICE.md` and `LICENSES/` with this package.
- Identify this as an unofficial patch; do not imply official endorsement.

Run the scanner on the final archive, not just a working tree:

```bash
python3 pre_release_scan.py /path/to/release.zip
python3 -B test_pre_release_scan.py
```

A clean scan is one check, not a guarantee or automatic publication approval.

## 中文说明

这是 Nyanyawithd 发布的非官方源码补丁，让外部 AI 后端通过 WebSocket 驱动
StackChan 的表情、动作和音频播放。后端需自行部署；本包不含官方资源或固件。

r1 修复发布扫描器漏报、移除新增连接日志中的域名/IP、整理公开文档，并补齐
上游许可和精确来源记录。自己的 token 只填本地配置，不要发布带真实凭据编译的
固件。音频 HTTP 请求没有 Bearer 头，服务端需要独立控制音频访问权限。

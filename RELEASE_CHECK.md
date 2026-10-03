# v1.7.0 verification record

**English** | [中文](RELEASE_CHECK.zh-CN.md)

Date: 2026-10-03. Source package author: Nyanyawithd.

- Patch checked with `git apply --check`, applied and reverse-checked with
  `git apply -R --check` against a fresh clone of the official source at StackChan
  commit `1b5765599fba8aaad1811d9a79358ccc7051f5f3` (already the clone's default HEAD).
- Final patch: **25 files changed, 1305 insertions, 57 deletions**; 47 hunks, every
  hunk header verified against its body. The patch's old side (context and removal
  lines) is byte-identical to the submitted v1.7.0 draft across all files, so it still
  targets exactly the same upstream content.
- Changes applied during packaging, relative to the submitted v1.7.0 draft:
  1. removed the alternate audio origin (`CONFIG_STACKCHAN_BODY_AUDIO_URL`, its helper
     block, and the example line) — back to a single origin for control, audio and
     photo;
  2. removed the DNS diagnostic block in `app_body.cpp` that printed the resolved IPv4
     addresses, and the audio attempt logs that printed host and endpoint;
  3. redacted hostname/IP arguments from the four connection logs in the vendored
     `firmware/patches/esp_ssl.cc`, and restored the Apache-2.0 attribution and
     modification notice header that file carries;
  4. restored the exact `78/esp-ml307: ==3.6.4` pin in
     `firmware/main/idf_component.yml` (upstream ships `~3.6.4`), which the vendored
     TLS transport depends on.
- Scanner regression suite: **19 synthetic tests passed**.
- Final package scan: **0 blockers, 6 warnings**, all expected and reviewed — five
  SHA-256 provenance checksums in `PROVENANCE.json` and the scanner's own
  user-directory regular expression. None are live credentials or paths.
- Upstream and license SHA-256 values were **recomputed from fresh clones** of the
  pinned revisions (m5stack/StackChan `1b576559`, 78/esp-ml307 `7bc2fd6d`,
  78/xiaozhi-esp32 v2.2.4) rather than carried over; they match the v1.6.0 records.
- Vendored `firmware/patches/esp_ssl.cc`: 206 lines, sha256 `28ff229c…865d`.
- Upstream MIT notices included verbatim; Apache-2.0 license text included; the
  vendored file carries its own attribution and modification notice.
- Package allowlist excludes private audits, local configuration, build products, the
  local denylist and Git metadata. ZIP and TAR.GZ payloads were compared
  byte-for-byte after packaging.

Not performed: ESP-IDF compilation, hardware testing, camera/photo end-to-end testing,
backend access-control verification, or review of any previously built firmware.
Source/metadata scanning and patch application do not establish those results. Future
binary distributions require their own credential and dependency-license review.

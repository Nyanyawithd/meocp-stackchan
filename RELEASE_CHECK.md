# v1.9.0 verification record

**English** | [中文](RELEASE_CHECK.zh-CN.md)

Date: 2026-12-05. Source package author: Nyanyawithd.

## Patch

- Checked with `git apply --check`, applied, and reverse-checked with
  `git apply -R --check` against a fresh clone of the official source at StackChan
  commit `1b5765599fba8aaad1811d9a79358ccc7051f5f3` (that commit is already the
  clone's default HEAD). Both checks pass.
- The applied tree was compared recursively with the prepared release tree:
  **no differences**. The patch therefore reproduces exactly what was reviewed.
- Final patch: **49 files changed, 3214 insertions, 75 deletions, 80 hunks**,
  `sha256 2bf17986…75cd513`, 161 695 bytes.
- The previous public revision (v1.7.0) is 25 files, 1305 insertions,
  57 deletions on the same baseline. The full delta is in
  [CHANGELOG.md](CHANGELOG.md).

## Code changes made while packaging v1.9.0

Relative to the handed-over v1.9.0 draft:

1. Removed the `onOpen()` block that resolved the backend host and logged every
   resolved IPv4 address. Replaced by a one-line comment; hostname resolution is
   left to the network's DNS.
2. Redacted four TLS log statements in `firmware/patches/esp_ssl.cc` that printed
   host plus endpoint, and two audio attempt logs in `app_body.cpp` that printed
   the origin host.
3. Restored the Apache-2.0 SPDX, attribution and modification header on
   `firmware/patches/esp_ssl.cc` (missing in the draft), with the change list
   updated for this revision.
4. Restored the exact `78/esp-ml307: ==3.6.4` pin in
   `firmware/main/idf_component.yml` (the draft had drifted back to `~3.6.4`,
   which the vendored TLS transport depends on).

## Personal residue removed from the patch

A line-by-line sweep of all 3 214 added lines found **no** IP address, server
domain, token, SSID, password, MAC address, UUID or absolute path — the only URLs
added are the GPL text links, the esp-ml307 project link and the `example.com`
placeholders. Four places did carry material specific to the author's own
projects and were removed or neutralised:

5. `aquarium/NOTICE.md` was rewritten. Dropped: the internal “handover material”
   wording, a private version string that does not match upstream, the panel
   init order, pin mapping and clock of a different, unrelated board together
   with its upstream link, and that board's compile/flash/hash/burn-in
   acceptance record. The reference is now pinned to
   `clocteck/holocubic-apps` `CyberAquarium/package` at
   `cc12f5a1ac65d57f37928f24513390ef678dffbd` (package 1.1.3), and the notice
   states only this port's own verification boundary.
6. Porting comments in `aquarium/config.h` and `aquarium/renderer.cpp` no longer
   name that other board, without asserting anything false about the CoreS3.
7. The Kconfig help for `CONFIG_STACKCHAN_BODY_DEVICE_TOKEN` no longer names a
   third-party phone app; it now just requires a distinct random value.
8. The aquarium provenance note no longer repeats a third party's numeric social
   account id; the credit is by name and platform.

## Package changes

- Excluded the private firmware archive
  (`stackchan-body-firmware-private-v1.9.0.zip`: bootloader, partition table,
  `stack-chan.bin`, `generated_assets.bin`) and all local build output. This
  package is source-only.
- Licence of the package changed from MIT to **GPL-3.0**, because the aquarium
  subsystem is a derivative work of GPL-3.0 code. The MIT grant on the original
  Body work stays in force as an additional permission and is recorded in
  `LICENSE` and `NOTICE.md`.
- The two supplied feature screenshots were added under `docs/images/` with
  descriptive English filenames. They carry no EXIF or text chunks (verified
  chunk by chunk: `IHDR`, `sRGB`, `gAMA`, `pHYs`, `IDAT`, `IEND` only).
- `pre_release_scan.py` now treats `*.png/jpg/jpeg/webp/gif` as an intentional
  documentation asset: it warns instead of reporting "binary content in source
  release", still scans the bytes for credentials, and keeps blocking binary
  content in any other file type. Three regression tests were added.

## Checks run

- Scanner regression suite: **22 tests passed** (`python3 -B test_pre_release_scan.py`).
- Release tree scan: **0 blockers, 13 warnings**, all expected and reviewed —
  ten SHA-256 provenance checksums in `PROVENANCE.json`, the scanner's own
  user-directory regular expression at `pre_release_scan.py:29`, and the two
  intentional image assets. None are credentials, hosts or paths.
- Release archive scan (`meocp-stackchan-v1.9.0-source.zip`): **0 blockers,
  13 warnings**, identical to the tree scan. The archive is built so that it
  carries no ZIP extra fields or owner metadata.
- Aquarium notice re-checked after the rewrite: `sha256 e99e5698…24d515`.
- Licence texts verified by checksum:
  - StackChan `firmware/LICENSE`, `sha256 69de21aa…e4a3e`, byte-identical to
    upstream at the pinned commit.
  - xiaozhi-esp32 v2.2.4 `LICENSE`, `sha256 0a5a8390…335d05`, byte-identical to
    upstream.
  - Apache-2.0 text, `sha256 c71d239d…0ab4`, matches the esp-ml307 license file.
  - GPL-3.0 text, `sha256 3972dc97…f36986`, identical to the copies shipped in
    the patch (`aquarium/LICENSE`) and in `LICENSES/GPL-3.0.txt`.
- `esp-ml307` baseline re-verified by fetching
  `src/esp/esp_ssl.cc` at commit `7bc2fd6d…` from upstream:
  `sha256 d37ffe4b…b2e700`, 149 lines — unchanged from the v1.7.0 record.
- Aquarium provenance researched; upstream `clocteck/holocubic-apps` does carry
  a GPL-3.0 `LICENSE` inside `CyberAquarium/package/`, but no repository-level
  license file. Its package version is 1.1.3, which is what the patch now cites.
  The remaining open item is recorded, not silently resolved:
  [LICENSES/cyber-aquarium-provenance.md](LICENSES/cyber-aquarium-provenance.md).

## Not performed

- ESP-IDF compilation of the patched tree.
- Hardware testing on a CoreS3: aquarium rendering, mode switching, head-pet
  feeding, torque/`ReadMove()` behaviour, BLE notify sizing, Wi-Fi hand-off.
- Photo capture end-to-end against a real backend, or any backend access-control
  review.
- Review of any previously built firmware image.

Source/metadata scanning and patch application do not establish any of the above.
A binary distribution of this patch additionally needs its own credential review
and, because it contains GPL-3.0 code, the complete corresponding source.

# r1 verification record

**English** | [中文](RELEASE_CHECK.zh-CN.md)

Date: 2026-09-27. Source package author: Nyanyawithd.

- Original package contents were retained separately; this is release revision r1.
- Patch checked, applied and reverse-checked using official source files downloaded
  at StackChan commit 1b5765599fba8aaad1811d9a79358ccc7051f5f3.
- Final patch: 23 files changed, 1190 insertions, 56 deletions.
- Scanner regression suite: 19 synthetic tests passed, including secret detection,
  value redaction, archives, unsafe paths, duplicate paths, size limits, artifacts,
  missing inputs, own-source scanning and build-directory scanning.
- Final source package and both archive formats: zero blockers. Five warnings are
  expected and were reviewed: four SHA-256 provenance checksums and the scanner's
  own user-directory regular expression. These are not live credentials or paths.
- Exact private denylist was not supplied; generic scanning and manual review ran.
- Upstream MIT notices included verbatim. Apache license is byte-identical to the
  verified esp-ml307 baseline. Provenance records upstream and vendored checksums.
- Package allowlist excludes private audits, local configs, build products and Git
  metadata. ZIP and TAR.GZ payloads were compared byte-for-byte after packaging.

Not performed: ESP-IDF compilation, hardware testing, backend access-control
verification or review of any previously built firmware. Source/metadata scanning
and patch application do not establish those results. Future binary distributions
require their own credential and dependency-license review.

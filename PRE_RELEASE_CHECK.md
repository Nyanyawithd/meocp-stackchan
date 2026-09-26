# Source-package release checklist

**English** | [中文](PRE_RELEASE_CHECK.zh-CN.md)

- Review the exact files to be published using a packaging allowlist.
- Keep local configurations, denylist values, build products, private audit notes,
  Git history and diagnostic logs out of the package.
- Keep the author identity, upstream notices, LICENSES and provenance accurate.
- Run `python3 -B test_pre_release_scan.py`.
- Run `python3 pre_release_scan.py` on the actual ZIP and TAR.GZ artifacts.
- Review every warning. A checksum may resemble a credential; confirm its source.
- Review ZIP/TAR metadata and compare the payloads across both archive formats.
- Check patch application against the exact README commit. Record whether a full
  firmware build and hardware test were performed; do not infer them from a scan.
- Before publishing binaries or assets, perform a separate credential and license
  review covering those actual files and their resolved dependencies.

The scanner reads archive members without extracting paths, rejects unsafe paths,
links, duplicate paths, nested archives and oversized inputs, and reports missing
or unreadable targets as incomplete. It scans its own source and does not silently
skip build directories. It is a heuristic tool: it can miss unfamiliar encodings
or secret formats and can report non-secret source strings. Text must be reviewed.

Do not publish scan logs containing secrets from other tools. This scanner prints
only findings' categories and locations, never matched values or source lines.

# Third-party notices

**English** | [中文](NOTICE.zh-CN.md)

This is an **unofficial** source patch for the M5Stack StackChan firmware. It is
not produced, endorsed, reviewed or supported by M5Stack, by the xiaozhi-esp32
project, or by the authors of any derived aquarium project.

The package contains a source diff only: no firmware image, no credentials, no
operator domain, no backend service, no official artwork, fonts or speech models.
Users obtain the official sources and apply the patch themselves.

The package as a whole is distributed under **GPL-3.0** (see [LICENSE](LICENSE)).
The parts keep the following notices.

## 1. StackChan firmware — MIT

Source: <https://github.com/m5stack/StackChan>, commit
`1b5765599fba8aaad1811d9a79358ccc7051f5f3`, path `firmware/`.

Copyright (c) 2026 M5Stack Technology CO LTD.

The upstream repository has no top-level LICENSE file; the firmware license is
`firmware/LICENSE`, which is MIT. Full text:
[LICENSES/M5Stack-StackChan-MIT.txt](LICENSES/M5Stack-StackChan-MIT.txt),
byte-identical to the upstream file at the pinned commit (`sha256 69de21aa…e4a3e`).
The patch carries upstream code in diff context, deletions and modifications.
Pointing users at upstream does not replace attribution for copied portions.

The `app/`, `remote/` and `server/` directories of that repository are outside
this patch. Checked at the pinned commit: `server/LICENSE` is MIT and
`server/README.MD` says so; `app/README.md` claims MIT but **no `app/LICENSE`
file exists**; `remote/` has neither. None of them are used here, so the
ambiguity does not affect this package — but do not copy `app/` or `remote/` code
without resolving it upstream.

## 2. Body patch — MIT (original work), GPL-3.0 package

The Body-mode changes, documentation and release tools were previously released
under MIT, Copyright (c) 2026 Nyanyawithd. That MIT grant is not withdrawn: it
remains available for those parts as an additional permission, while this
package as a whole is distributed under GPL-3.0 because of section 3 below.

## 3. Aquarium mode — GPL-3.0

Paths: `firmware/main/apps/app_body/aquarium/` in the patch, including its own
`LICENSE` (GNU GPL v3, `sha256 3972dc97…f36986`) and `NOTICE.md`.

The aquarium code in this patch is a C++ port written for the StackChan display.
It draws fish, plants, bubbles and food procedurally; it ships **no** upstream
bitmaps, fonts or sprite sheets. The behavioural and visual model was taken from
the HoloCubic aquarium lineage, which is GPL-3.0, so this port is distributed
under GPL-3.0 and this package follows it.

The patch's own `aquarium/NOTICE.md` cites the reference as
`clocteck/holocubic-apps`, path `CyberAquarium/package`, commit
`cc12f5a1ac65d57f37928f24513390ef678dffbd` (package version 1.1.3).

What was verified for this release (2026-12-05):

- <https://github.com/clocteck/holocubic-apps> exists and contains a
  `CyberAquarium/` app. Its repository root has **no** LICENSE file (GitHub
  reports no license for the repository).
- `CyberAquarium/package/LICENSE` in that repository **is** the GNU GPL v3 text,
  and `CyberAquarium/package/FISH-CREDITS.txt` credits further GPL upstreams:
  POWER-PILL/ASCII-Aquarium v2.39, asciiquarium (GPL-2.0-or-later, © 2003 Kirk
  Baucom, ASCII art mostly by Joan Stark), and orange-sy/holocubic-s3-flash
  (GPL-3.0), plus Aquarium_Espresso (MIT, © 2026 mochimochi-man) for one
  realistic mode.
- The `app.info` version of that upstream package is **1.1.3** — matching the
  version now cited in the patch — and the upstream implementation is Lua/JS,
  not C++. The GPL-3.0 `LICENSE` blob is
  `f288702d2fa16d3cdf0035b15a9fcbc552cd88e7`.
- An earlier draft of the patch's aquarium notice cited a private version string
  that does not match upstream, and described the hardware and burn-in history of
  a different, unrelated board. Both were removed in this release: the citation
  is now the pinned upstream commit above, and the port documents only its own
  verification boundary.

Remaining item, recorded honestly rather than papered over:

- The GPL-3.0 marking is carried by the `CyberAquarium/package` directory, not by
  a repository-level license file. That is enough to treat the material as
  GPL-3.0 — and this package does treat it that way — but a written confirmation
  from the upstream author is worth having on record before any commercial or
  store distribution.

Separate statement by the patch author, not independently verifiable, recorded
as the author's declaration: the ESP32-C6 aquarium firmware of 大濳
(Xiaohongshu) was reworked ("二改") for this port with that author's permission
and open-source grant.

Consequence for binaries: a firmware image built from this patch contains GPL-3.0
code and is a GPL-3.0 combined work. If you distribute such an image you must
supply the complete corresponding source under GPL-3.0. This source-only package
does not discharge that obligation for a binary you ship.

## 4. Vendored TLS transport — Apache-2.0

Project: <https://github.com/78/esp-ml307>. File `src/esp/esp_ssl.cc`,
component version 3.6.4, commit `7bc2fd6d7a892f5536697677894e050ff0349a74`.

The file is installed as `firmware/patches/esp_ssl.cc` and copied over the
managed component at build time (see `firmware/CMakeLists.txt`). It stays under
Apache-2.0; full text in [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt).
Apache-2.0 is compatible with GPL-3.0.

Changes relative to that baseline: resolve the host once and retry every IPv4
address (upstream reaches only the first `addrinfo` result), keep the hostname in
`esp_tls_cfg_t::common_name` so SNI and certificate verification still use the
name, keep a per-attempt timeout, and omit hostnames and resolved addresses from
connection logs. The 3.6.4 `bool` interface is unchanged; there are also include,
formatting and comment changes. The file carries a prominent SPDX, attribution
and modification notice.

At the pinned baseline the upstream repository has `LICENSE` and no `NOTICE`
file, and the original source file has no copyright header to carry over. Any
future upstream NOTICE must be reviewed for that version. The patch author's
grants do not relicense this file.

Note for the maintainer: the pre-release draft of this revision had dropped that
attribution header and had re-added log lines printing the host and the resolved
address. This release restores the header and removes the address/host output.
Do not re-introduce those log lines in public builds of an operator deployment.

`78/esp-ml307` is pinned to exactly `==3.6.4` in
`firmware/main/idf_component.yml`, because the vendored file is copied over that
exact version's interface. Upstream ships `~3.6.4`.

## 5. Build dependencies

The official fetcher obtains `78/xiaozhi-esp32` tag `v2.2.4` (MIT;
[LICENSES/xiaozhi-esp32-MIT.txt](LICENSES/xiaozhi-esp32-MIT.txt), verified
byte-identical to upstream, `sha256 0a5a8390…335d05`). ESP-IDF, esp-ml307 and the
other managed components keep their own licenses. None of them are bundled here,
and this package is not an exhaustive license inventory of a compiled image.

Before shipping a built image or extracted assets, inspect the actually resolved
dependencies, keep their notices, and comply with their terms. Source licenses do
not by themselves establish rights in every font, model, image or hosted service.

## 6. Names and services

M5Stack, StackChan and CoreS3 identify the compatible upstream products.
MCP tool names (`stackchan_take_photo`, `stackchan_guide`,
`stackchan_aquarium_feed`, `current_mode`) describe the intended backend surface
and do not imply that any such hosted service is provided here. Operators run
their own backend and are responsible for its access controls, logging and
retention. No trademark rights are granted by this package.

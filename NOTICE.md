# Third-party notices

**English** | [中文](NOTICE.zh-CN.md)

This is an unofficial source patch. It contains upstream code in diff context,
deletions and modifications, plus one vendored Apache-2.0 source file. It does
not include official artwork, fonts, speech models, binary firmware or services.
The patch may be distributed separately; users obtain the official sources to
apply it. The following notices remain applicable to their respective portions.

## StackChan firmware — MIT

Source: https://github.com/m5stack/StackChan/tree/1b5765599fba8aaad1811d9a79358ccc7051f5f3/firmware

Copyright (c) 2026 M5Stack Technology CO LTD.
Full copyright and permission notice: [LICENSES/M5Stack-StackChan-MIT.txt](LICENSES/M5Stack-StackChan-MIT.txt).
This notice accompanies the source diff; referring users to upstream does not
replace attribution obligations for copied portions.

## Vendored TLS transport — Apache-2.0

Project: https://github.com/78/esp-ml307

File: `src/esp/esp_ssl.cc`, component version 3.6.4 at commit
`7bc2fd6d7a892f5536697677894e050ff0349a74`. The vendored baseline was compared with that exact source during r1
packaging. SHA-256 values are recorded in [PROVENANCE.json](PROVENANCE.json).
This is a verified comparison baseline, not a claim about an unavailable original
private checkout. The build constraint is now `==3.6.4`.

The file is installed as `firmware/patches/esp_ssl.cc` and copied over the managed
component by the patched build. It remains under Apache-2.0; the full upstream
license is in [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt).

Changes relative to the baseline: resolve and retry IPv4 endpoints, preserve the
original TLS hostname, set a per-attempt timeout, and omit hostnames/IPs from
connection logs. The 3.6.4 `bool` interface is retained. There are also include,
formatting and comment changes. The source carries a prominent modification notice.

At the stated baseline, the repository tree contains `LICENSE` and no `NOTICE`
file; the original source file has no copyright/attribution header to carry over.
For redistribution, retain the Apache license, modification notice and relevant
upstream notices. Any future upstream NOTICE must be reviewed for that future
version. The patch author's MIT grant does not relicense this file.

## Build dependencies and assets

The official fetcher obtains xiaozhi-esp32 v2.2.4. Its MIT notice is included for
reference in [LICENSES/xiaozhi-esp32-MIT.txt](LICENSES/xiaozhi-esp32-MIT.txt).
The dependency itself is not bundled here. ESP-IDF and other components retain
their own licenses. This package is not an exhaustive license inventory of a
compiled firmware image.

Before distributing a built image or extracted assets, inspect the actual resolved
dependencies and included resources, retain their required notices, and comply
with their individual terms. Source-code licenses do not automatically establish
rights in every font, model, image or third-party service.

## Names and services

M5Stack, StackChan and CoreS3 identify the compatible upstream products. This
patch is not produced, endorsed, reviewed or supported by their owners or the
xiaozhi-esp32 project. No trademark rights are granted by this package. Avoid
branding or claims that imply an official release or endorsement.

Users operate their own Body backend and are responsible for its access controls.
This package grants no rights to third-party hosted services.

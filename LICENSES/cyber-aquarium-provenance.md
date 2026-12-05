# Aquarium provenance — GPL-3.0 chain

**English** | 中文见下方 [中文](#中文说明)

This file records what was checked on 2026-12-05 for the aquarium subsystem that
the patch adds under `firmware/main/apps/app_body/aquarium/`. It exists so a
downstream user can re-check the chain instead of trusting a summary.

## Baseline claimed by the patch

`firmware/main/apps/app_body/aquarium/NOTICE.md` (inside the patch) states:

- Reference: `clocteck/holocubic-apps`, path `CyberAquarium/package`, commit
  `cc12f5a1ac65d57f37928f24513390ef678dffbd` (package version 1.1.3), whose
  `LICENSE` is GNU GPL v3.
- The fish shapes in the port are **not** upstream glyph art; they are an
  independent vector point set drawn from a visual reference. Motion, travelling
  wave and roaming semantics were ported from the web version to C++.
- The port ships no upstream bitmaps, fonts or sprite sheets, and adds no panel
  or bus setup of its own.

An earlier draft of that notice cited a private version string that does not
match upstream, and documented the hardware parameters and burn-in history of a
different, unrelated board. Both were removed in this release — see
“Desensitisation” below.

## Verified upstream facts

| Item | Result |
| --- | --- |
| `https://github.com/clocteck/holocubic-apps` | Exists; contains `CyberAquarium/` |
| Repository-level license | **None** (no root LICENSE file; GitHub API reports `license: null`) |
| `CyberAquarium/package/LICENSE` | **GNU GPL v3** (blob `f288702d2fa16d3cdf0035b15a9fcbc552cd88e7`, 35 149 bytes) |
| Latest commit touching `CyberAquarium/` | `cc12f5a1ac65d57f37928f24513390ef678dffbd`, 2026-12-03, “Fix cached pose corruption in both aquarium styles for 1.1.3” |
| `CyberAquarium/package/app.info` | `version = 1.1.3`, `author = Codex` |
| Upstream implementation language | Lua + JS (`aquarium.lua`, `espresso.lua`, `web.lua`) |
| Further credits in `FISH-CREDITS.txt` | POWER-PILL/ASCII-Aquarium v2.39; asciiquarium (GPL-2.0-or-later, © 2003 Kirk Baucom, ASCII art mostly by Joan Stark); orange-sy/holocubic-s3-flash (GPL-3.0); Aquarium_Espresso (MIT, © 2026 mochimochi-man) |

## Open item

The GPL-3.0 marking is carried by the `CyberAquarium/package` directory, not by a
repository-level license file. Treating the material as GPL-3.0 is the
conservative reading, and it is what this package does. A written confirmation
from the upstream author is still worth obtaining before commercial or store
distribution.

The patch author additionally declares — a statement this package cannot verify —
that the ESP32-C6 aquarium firmware by 大濳 (Xiaohongshu) was reworked (“二改”)
with that author's permission and open-source grant.

## Desensitisation of this subsystem

Removed from the patch in this release, because it described a different,
unrelated project rather than the ported code:

- the internal “handover material” wording and the unverifiable private version
  string;
- the panel init order, pin mapping and clock of a different, unrelated board,
  plus its upstream repository link;
- the burn-in / acceptance record for that board (compile, flash, hash check,
  screen orientation, tearing, colour cast, interaction checks);
- board names in the porting comments of `config.h` and `renderer.cpp`.

What remains is the provenance that the GPL-3.0 obligation actually requires,
plus an honest statement that this port has not been compiled or hardware-tested
in this repository.

## Why this forces GPL-3.0 for the package

The port is a derivative work of GPL-3.0 material and is conveyed inside the same
patch as the MIT StackChan firmware and the MIT Body changes. MIT and Apache-2.0
are compatible with GPL-3.0, so the combined package is distributed under
GPL-3.0 while the individual notices stay in place. A firmware image built from
the patch contains the GPL-3.0 code and must be accompanied by the complete
corresponding source.

---

## 中文说明

本文件记录 2026-12-05 对补丁中鱼缸子系统（`firmware/main/apps/app_body/aquarium/`）
来源链的核查结果，便于下游自行复核，而不必只信一段结论。

### 补丁自述的基线

补丁内的 `aquarium/NOTICE.md` 声明：

- 参考对象：`clocteck/holocubic-apps` 的 `CyberAquarium/package`，提交
  `cc12f5a1ac65d57f37928f24513390ef678dffbd`（包版本 1.1.3），其 `LICENSE` 为 GNU GPL v3。
- 移植中的鱼形**不是**上游字模美术，而是按视觉参考绘制的独立矢量点集；运动、行波与漫游语义
  由网页版移植为 C++。
- 移植不含任何上游位图、字体或精灵表，也不自行添加任何屏幕或总线初始化。

该说明的早期草稿曾引用一个与上游对不上的私有版本号，并写有另一块无关开发板的硬件参数与
烧录验收记录；本次发布已全部删除，见下文「脱敏」。

### 已核实的上游事实

| 项目 | 结果 |
| --- | --- |
| `https://github.com/clocteck/holocubic-apps` | 存在，确有 `CyberAquarium/` |
| 仓库级许可证 | **无**（根目录无 LICENSE；GitHub API 返回 `license: null`） |
| `CyberAquarium/package/LICENSE` | **GNU GPL v3**（blob `f288702d2fa16d3cdf0035b15a9fcbc552cd88e7`，35 149 字节） |
| `CyberAquarium/` 最近一次提交 | `cc12f5a1ac65d57f37928f24513390ef678dffbd`，2026-12-03 |
| `CyberAquarium/package/app.info` | `version = 1.1.3`，`author = Codex` |
| 上游实现语言 | Lua + JS |
| `FISH-CREDITS.txt` 中进一步声明 | POWER-PILL/ASCII-Aquarium v2.39；asciiquarium（GPL-2.0-or-later，© 2003 Kirk Baucom）；orange-sy/holocubic-s3-flash（GPL-3.0）；Aquarium_Espresso（MIT，© 2026 mochimochi-man） |

### 待确认项

GPL-3.0 的标注来自 `CyberAquarium/package` 包内目录，而非仓库级许可证文件。按 GPL-3.0 处理是
保守且正确的做法，本包即如此。商业或应用商店分发前，仍建议取得上游作者书面确认。

补丁作者另有一项本包无法核实的声明：小红书用户 大濳 的 ESP32-C6 电子鱼缸专用固件，是在其
许可与开源授权下被二次修改并移植的。

### 本子系统的脱敏内容

本次发布从补丁中删除了以下**描述另一个无关项目、而非被移植代码**的内容：

- 内部交付流程用语与无法核实的私有版本号；
- 另一块无关开发板的屏幕初始化顺序、引脚映射、时钟及其上游仓库链接；
- 该板的编译/烧录/哈希校验/画面方向/花屏/偏色/交互验收记录；
- `config.h`、`renderer.cpp` 移植注释中的板卡名称。

保留下来的是 GPL-3.0 义务真正要求的来源信息，以及一句如实的「本移植未在本仓库编译或真机
验证」。

### 为什么整包必须 GPL-3.0

该移植是 GPL-3.0 材料的衍生作品，且与 MIT 的 StackChan 固件、MIT 的 Body 改动放在同一个
补丁里分发。MIT 与 Apache-2.0 都与 GPL-3.0 兼容，因此整包按 GPL-3.0 分发，同时保留各部分
原有声明。用本补丁构建的固件镜像包含该 GPL-3.0 代码，必须随附完整对应源码。

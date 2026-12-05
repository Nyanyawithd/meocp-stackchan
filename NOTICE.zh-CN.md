# 第三方声明

[English](NOTICE.md) | **中文**

本项目是 M5Stack StackChan 固件的**非官方**源码补丁。未经 M5Stack、xiaozhi-esp32 项目，
或任何被参考的鱼缸项目作者制作、认可、审核或支持。

本包**只包含源码差异（patch）**：不含固件镜像、不含凭据、不含使用者域名、不含后端服务，
也不含官方美术资源、字体或语音模型。使用者自行获取官方源码并打补丁。

本包**整体按 GPL-3.0 分发**（见 [LICENSE](LICENSE)）。各部分仍保留下列声明。

## 1. StackChan 固件 — MIT

来源：<https://github.com/m5stack/StackChan>，commit
`1b5765599fba8aaad1811d9a79358ccc7051f5f3`，目录 `firmware/`。

Copyright (c) 2026 M5Stack Technology CO LTD.

上游仓库**没有**顶层 LICENSE 文件；固件许可证是 `firmware/LICENSE`，内容为 MIT。全文见
[LICENSES/M5Stack-StackChan-MIT.txt](LICENSES/M5Stack-StackChan-MIT.txt)，与钉定 commit 的上游
文件逐字节一致（`sha256 69de21aa…e4a3e`）。补丁包含上游代码的上下文行、删除行与修改行；
仅在文档里指向上游，**不能**替代对被复制部分的署名义务。

该仓库的 `app/`、`remote/`、`server/` 目录不在本补丁范围内。在钉定 commit 上核查到：
`server/LICENSE` 是 MIT，`server/README.MD` 也如此声明；`app/README.md` **声称** MIT，但
**`app/LICENSE` 文件并不存在**；`remote/` 则两者都没有。这些目录本补丁都未使用，因此该含糊
之处不影响本包——但**不要**在未向上游澄清之前复制 `app/` 或 `remote/` 的代码。

## 2. Body 补丁 — 原作为 MIT，本包为 GPL-3.0

Body 模式的改动、文档与发布工具此前以 MIT 发布，Copyright (c) 2026 Nyanyawithd。该 MIT 授权
并未撤回：对上述部分它仍作为**附加许可**有效；但由于下面第 3 节，本包**整体**按 GPL-3.0 分发。

## 3. 鱼缸模式 — GPL-3.0

路径：补丁中的 `firmware/main/apps/app_body/aquarium/`，其中带有该目录自己的 `LICENSE`
（GNU GPL v3，`sha256 3972dc97…f36986`）与 `NOTICE.md`。

本补丁中的鱼缸代码是为 StackChan 屏幕编写的 C++ 移植，鱼、水草、气泡与食物全部**程序化绘制**，
**不含**上游位图、字体或精灵表。其行为与视觉模型取自 HoloCubic 鱼缸一脉，而该脉络为 GPL-3.0，
因此本移植按 GPL-3.0 分发，本包随之采用 GPL-3.0。

补丁自带的 `aquarium/NOTICE.md` 引用的参考对象为 `clocteck/holocubic-apps` 的
`CyberAquarium/package`，提交 `cc12f5a1ac65d57f37928f24513390ef678dffbd`（包版本 1.1.3）。

本次发布（2026-12-05）核实到的事实：

- <https://github.com/clocteck/holocubic-apps> 存在，且确有 `CyberAquarium/` 应用。该仓库
  **根目录没有** LICENSE 文件（GitHub 也未识别出仓库级许可证）。
- 该仓库 `CyberAquarium/package/LICENSE` **确实是** GNU GPL v3 全文；
  `CyberAquarium/package/FISH-CREDITS.txt` 进一步注明上游为 POWER-PILL/ASCII-Aquarium v2.39、
  asciiquarium（GPL-2.0-or-later，© 2003 Kirk Baucom，ASCII 美术多数出自 Joan Stark）、
  orange-sy/holocubic-s3-flash（GPL-3.0），以及某一写实模式所用的 Aquarium_Espresso
  （MIT，© 2026 mochimochi-man）。
- 该上游包的 `app.info` 版本号为 **1.1.3**，与补丁现在引用的版本一致；上游实现是 Lua/JS，
  不是 C++。其 GPL-3.0 `LICENSE` 的 blob 为 `f288702d2fa16d3cdf0035b15a9fcbc552cd88e7`。
- 补丁的鱼缸说明早期草稿引用了一个**与上游对不上的私有版本号**，并写有**另一块无关开发板**的
  硬件参数与烧录验收记录。本次发布已把两者删除：出处改为上面这个钉定提交，移植只声明它自身的
  验证边界。

仍待确认的一项（如实记录，不做粉饰）：

- GPL-3.0 的标注来自 `CyberAquarium/package` 包内目录，而不是仓库级许可证文件。这足以按 GPL-3.0
  处理该材料——本包也正是这样处理的——但在任何商业或应用商店分发前，最好取得上游作者的书面确认。

另一条为**补丁作者本人声明**、本包无法独立核实：小红书用户 大濳 的 ESP32-C6 电子鱼缸专用固件，
在其本人许可与开源授权下被二次修改（"二改"）并移植到本项目。

对二进制分发的后果：用本补丁构建出的固件镜像**包含** GPL-3.0 代码，属于 GPL-3.0 的合成作品。
若你分发该镜像，必须按 GPL-3.0 提供完整的对应源码。**本源码包本身不能豁免**你所分发镜像的这项义务。

## 4. 内置 TLS 传输 — Apache-2.0

项目：<https://github.com/78/esp-ml307>。文件 `src/esp/esp_ssl.cc`，组件版本 3.6.4，
commit `7bc2fd6d7a892f5536697677894e050ff0349a74`。

该文件以 `firmware/patches/esp_ssl.cc` 形式放置在补丁中，构建时复制覆盖托管组件
（见 `firmware/CMakeLists.txt`）。它仍属 Apache-2.0；全文见
[LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt)。Apache-2.0 与 GPL-3.0 兼容。

相对该基线的改动：解析一次主机名并**依次尝试每个 IPv4 地址**（上游只会命中第一个
`addrinfo` 结果）、把主机名留在 `esp_tls_cfg_t::common_name` 中以保证 SNI 与证书校验仍用
主机名、每次尝试都有超时，并且连接日志**不打印**主机名与解析出的地址。3.6.4 的 `bool`
接口保持不变；另有 include、格式与注释调整。文件带有醒目的 SPDX、归属与修改声明。

在该钉定基线上，上游仓库有 `LICENSE` 而没有 `NOTICE` 文件，原源文件也没有可沿用的版权头。
上游若在未来版本新增 NOTICE，需针对该版本重新审核。补丁作者的授权**不能**给这个文件重新许可。

给维护者的提醒：本修订的预发布草稿**删掉了**该归属声明头，并且**重新加入了**打印主机名与
解析地址的日志行。本次发布恢复了声明头，并移除了地址/主机名的输出。运营部署的公开构建中
**不要**再把那些日志行加回来。

`78/esp-ml307` 在 `firmware/main/idf_component.yml` 中被精确钉定为 `==3.6.4`，因为内置文件是
覆盖**该确切版本**接口的。上游原本是 `~3.6.4`。

## 5. 构建依赖

官方拉取脚本会获取 `78/xiaozhi-esp32` 标签 `v2.2.4`（MIT；
[LICENSES/xiaozhi-esp32-MIT.txt](LICENSES/xiaozhi-esp32-MIT.txt)，已核实与上游逐字节一致，
`sha256 0a5a8390…335d05`）。ESP-IDF、esp-ml307 与其它托管组件各自保留自身许可证。它们都**不**
随本包分发，本包也**不是**编译镜像的完整许可证清单。

在分发构建出的镜像或提取出的资源之前，请核查**实际解析出的**依赖版本，保留其所需声明，并
遵守其条款。源码许可证本身并不自动赋予你对每个字体、模型、图片或托管服务的权利。

## 6. 名称与服务

M5Stack、StackChan、CoreS3 指代兼容的上游产品。MCP 工具名（`stackchan_take_photo`、
`stackchan_guide`、`stackchan_aquarium_feed`、`current_mode`）描述的是预期的后端接口面，
**不**表示本包提供任何此类托管服务。使用者自行运维后端，并对其访问控制、日志与数据留存负责。
本包不授予任何商标权利。

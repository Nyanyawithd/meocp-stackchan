# StackChan Body v1.9.0 — 电子鱼缸模式

[English](README.md) | **中文**

**Nyanyawithd 出品的非官方社区补丁。** 未经 M5Stack、xiaozhi-esp32 项目或任何被参考的鱼缸
项目制作、认可、审核或支持。详见 [NOTICE.zh-CN.md](NOTICE.zh-CN.md)。

本补丁为固件增加一条**主动外连**的 WebSocket 连接，指向由使用者自行运维的 AI 后端。后端可以
驱动**表情**、**受限幅度的动作**、**PCM 播放**与**按需拍照**——**v1.9.0 起**还多了一个
**电子鱼缸**，以及后端可以当作工具调用来触发的**投喂**交互。

本包**仅提供源码**：一个补丁文件、若干文档与两张功能说明图。**不含**固件镜像、**不含**凭据、
**不含**使用者域名、**不含**后端服务，也不分发官方美术、字体或语音模型。

## v1.9.0 相比 v1.7.0 的新增与改动

| 范围 | 变化 |
| --- | --- |
| 电子鱼缸 | 程序化绘制的 240×240 RGB565 场景，直接作为 LVGL 图像显示：三条鱼、水草、气泡、下沉食物与鱼追食动作 |
| 模式切换 | 屏幕右上角 **Fish / Robot** 按钮在鱼缸与机器人脸之间切换，**不中断**云端连接 |
| 模式隔离 | 鱼缸模式下暂停机器人随机待机动作、眨眼、呼吸与摸头表情；`perform`、`take_photo`、`idle_mode`、`stop` 作业返回 `failed` + `aquarium_mode_active`，不再"半执行" |
| 摸头喂鱼 | 鱼缸模式下摸一次头投喂一次；**持续按住或滑动不会连续投喂**。本地摸头与后端投喂**共用同一个 1.5 秒冷却** |
| AI 投喂 | `aquarium_feed` 作业；只有在场景**真正接受**食物后才回 `completed`，否则回 `failed`（`feed_cooldown` 或 `mode_conflict`） |
| 鱼缸设置 | `aquarium_settings` 作业：鱼数 1–3、大小 0.6–1.4、背景色、气泡开关、三条鱼各自的颜色。设备端校验后写入 NVS，重启后恢复；非法值回 `failed` / `invalid_settings` |
| 模式上报 | 新增 `mode_state` 事件（模式 + 当前鱼缸设置）；`get_mode` / `hello` 可按需请求 |
| 音频备源 | 可选的**音频专用**第二 HTTPS origin（`CONFIG_STACKCHAN_BODY_AUDIO_URL`），在主 origin 超时或响应不完整后尝试 |
| 配网体验 | 配网应用启动 AP 并在屏幕上显示 SSID 与配置网址；Body 在等网阻塞期间显示状态页而不是黑屏；站点模式不再重复初始化不属于它的 Wi-Fi 驱动 |
| 舵机可靠性 | 新动画开始时重新使能力矩；舵机无应答（`-1`）不再被当作"正在运动"，作业不再卡到超时 |
| BLE 可靠性 | 通知负载长度改为按**协商后的 ATT MTU** 计算，小的 JSON 回包不再被分片 |
| 隐私 | 移除了 Wi-Fi 凭据日志与 BLE 配置 JSON 原文打印；本补丁新增的连接日志不打印主机名与解析地址 |

逐文件完整差异（含本次发布整理时做的修复）见 [CHANGELOG.zh-CN.md](CHANGELOG.zh-CN.md)。

本修订随附的功能说明表格（中文原样）：
[docs/images/mcp-tools-and-limits.png](docs/images/mcp-tools-and-limits.png)、
[docs/images/aquarium-mode-changes.png](docs/images/aquarium-mode-changes.png)。

## 从 v1.7.0 继承下来的部分

Body 链路本身未变：机器人连向 `wss://<host>/device/ws`，携带
`Authorization: Bearer <token>`，接受以下作业类型。

- `perform` — 预设（`neutral`、`agree`、`disagree`、`curious`、`cheerful`、`comfort`）、
  可选表情覆盖、`intensity` 0–1、`expires_at`，以及可选音频（`path` 位于 `/audio/` 下、
  `encoding: pcm_s16le`、`sample_rate: 24000`、`channels: 1`、字节数受限）。
- `take_photo` — MCP `stackchan_take_photo()`：按当前朝向取一帧，JPEG quality 75，硬上限
  512 KiB，带设备凭据上传到 `POST <origin>/device/photo/<photo_id>`。
- `idle_mode` — 三档待机；`stop` — 中止当前作业。
- 回传事件：`started`、`ack`、`completed`、`failed`、`photo_failed`，以及新增的 `mode_state`。

**一个 origin 覆盖控制、音频与照片。** 照片上传**携带**设备 Bearer token；音频下载**不携带**，
所以后端必须自行对音频做访问控制（短时效签名 URL、不要公开列目录）。详见
[CONFIGURATION.zh-CN.md](CONFIGURATION.zh-CN.md)。

MCP 工具面（`stackchan_guide`、`stackchan_take_photo`、`stackchan_aquarium_feed`、
`current_mode`）位于使用者自己的后端，**不在本包内**；本补丁实现的是它的设备侧。

## 应用与编译

补丁针对以下这个**确切的官方源码版本**校验：

- 仓库：<https://github.com/m5stack/StackChan>
- Commit：`1b5765599fba8aaad1811d9a79358ccc7051f5f3`
- 固件线：v1.6.0（`v1.9.0` 是本**补丁**的修订号，不是上游版本号）
- 构建环境：ESP-IDF v5.5.4
- 硬件：StackChan / M5Stack CoreS3（ESP32-S3）

```bash
git clone https://github.com/m5stack/StackChan
cd StackChan
git checkout 1b5765599fba8aaad1811d9a79358ccc7051f5f3
git apply --check /path/to/stackchan-body-v1.9.0.patch
git apply /path/to/stackchan-body-v1.9.0.patch
cd firmware
python3 fetch_repos.py
cp sdkconfig.defaults.local.example sdkconfig.defaults.local
# 用你自己的后端 origin 与设备 token 编辑 sdkconfig.defaults.local
idf.py build
```

请使用上述 commit 的**干净检出**。补丁同时把 `78/esp-ml307` 精确钉定为 `==3.6.4`，因为内置的
TLS 传输文件是覆盖**该确切版本**接口的（上游原本是 `~3.6.4`）。fetch 步骤会拉取
xiaozhi-esp32 v2.2.4；其余依赖沿用上游约束，因此**不承诺**完全锁定的构建。

## 配置

两个 Body 值默认为空，另有一个可选音频 origin：

```text
CONFIG_STACKCHAN_BODY_SERVER_URL="https://body.example.com"
CONFIG_STACKCHAN_BODY_AUDIO_URL=""            # 可选，仅用于音频
CONFIG_STACKCHAN_BODY_DEVICE_TOKEN="replace-with-long-random-device-token"
CONFIG_MBEDTLS_CERTIFICATE_BUNDLE=y
```

配置好 Body origin 后，启动器会安装 Body 模式，而不再安装常规的助手/avatar 应用集。Body 在连接
前要求 HTTPS origin 与非空 token；默认的空配置**不会**启用它。

token 会被**编译进应用镜像**。不要发布用真实凭据构建的镜像，也不要把本地配置/构建目录打进包里。
细节与鉴权边界见 [CONFIGURATION.zh-CN.md](CONFIGURATION.zh-CN.md)。

## 本次发布的脱敏内容

本次上传是 v1.9.0 工作树的**脱敏版**。相对预发布草稿，删除了或恢复了：

- **不含任何二进制**。私有的 `stackchan-body-firmware-private-v1.9.0.zip`
  （bootloader、分区表、`stack-chan.bin`、`generated_assets.bin`）不在上传范围内；构建出的
  镜像本身也会**编译进设备 token**。
- **日志中不含地址**。草稿重新加入了会打印**每一个**解析后 IPv4 地址的 DNS 段、会打印主机名
  加端点的 TLS 日志、以及会打印主机的音频尝试日志。这些全部移除：DNS 段换成一行注释，连接
  日志只报告"端点失败"这类事件。
- **恢复 Apache-2.0 归属声明**：`firmware/patches/esp_ssl.cc` 的 SPDX / 版权 / 修改声明头，
  草稿中已被删掉。
- **恢复精确依赖钉定**（`==3.6.4`），让内置文件与它覆盖的托管组件版本一致。
- **移除凭据与配置日志**：草稿中打印 Wi-Fi 凭据与 BLE 配置 JSON 原文的两处。
- **清除个人痕迹**：逐行排查 3214 行新增代码，未发现服务器域名、token、IP、SSID、MAC、UUID
  或绝对路径。仍有 4 处携带只与作者其它项目相关的信息，已清理：`aquarium/NOTICE.md`
  （一个无法核实的私有版本号、另一块开发板的屏幕时序与引脚参数、以及一份私有烧机验收记录）、
  `aquarium/config.h` 与 `aquarium/renderer.cpp` 的移植注释、以及 Kconfig help 里点名某个第三方
  手机 App 的一句。鱼缸出处改为钉定 `clocteck/holocubic-apps` 的 `CyberAquarium/package` @
  `cc12f5a1`。
- **说明图无个人信息**：两张功能表格图**不含** EXIF 或文本元数据（已逐 chunk 检查）。

发布前自检：

```bash
python3 pre_release_scan.py .                           # 当前目录树
python3 pre_release_scan.py /path/to/release.zip        # 你真正要上传的压缩包
python3 -B test_pre_release_scan.py                     # 扫描器回归测试
```

**扫描通过只是一项检查，不是保证，也不等于自动获得发布批准。**

## 验证范围

本次针对钉定 commit 的全新克隆重新做了补丁应用与反向应用检查，把结果树与整理好的工作树逐文件
比对，并对发布压缩包做了扫描。**本次修订未做编译，也未做硬件行为测试。**
详见 [RELEASE_CHECK.zh-CN.md](RELEASE_CHECK.zh-CN.md) 与
[PROVENANCE.json](PROVENANCE.json)。

## 许可与发布

### 相对 v1.7.0 的许可证变更

v1.7.0 以 MIT 发布。**v1.9.0 改为 GPL-3.0**：本修订新增的鱼缸模式是 GPL-3.0 的 HoloCubic
鱼缸代码的衍生作品，合成整体**不能**再只用宽松许可证分发。

- 原始 Body 工作的 MIT 授权**未撤回**，它对这些部分作为附加许可继续有效；上游 StackChan
  仍是 MIT。
- 已经分发出去的 v1.7.0 仍然是 MIT，**不会**被追溯改许可。
- 若将来的修订把鱼缸移除，该修订可以回到 MIT——但已按 GPL-3.0 发布的副本继续享有 GPL-3.0
  权利。

### 各部分许可

整包许可证全文见 [LICENSE](LICENSE)。

- **本包整体：GPL-3.0**，原因即上面的鱼缸依赖。
- Nyanyawithd 的 Body 原始改动、文档与发布工具：MIT，且该授权**未撤回**——它在 GPL-3.0 的整包
  许可之外仍作为附加许可有效。
- 上游 StackChan 固件部分：MIT，Copyright (c) 2026 M5Stack Technology CO LTD
  （[LICENSES/M5Stack-StackChan-MIT.txt](LICENSES/M5Stack-StackChan-MIT.txt)）。
- 内置的 `firmware/patches/esp_ssl.cc`：Apache-2.0，归属与修改声明在文件自身
  （[LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt)）。
- xiaozhi-esp32（MIT）等依赖在构建时获取，各自保留自身条款。
- 鱼缸来源链，以及**商业分发前仍值得确认**的一项：
  [LICENSES/cyber-aquarium-provenance.md](LICENSES/cyber-aquarium-provenance.md)。

**若你分发用本补丁构建出的固件镜像，该镜像包含 GPL-3.0 代码，你必须按 GPL-3.0 提供完整的
对应源码。** 仅发布源码补丁**不能**豁免你所分发镜像的这项义务。

请让 `LICENSE`、`NOTICE.zh-CN.md` 与 `LICENSES/` 随本包一起分发，明确标注这是**非官方补丁**，
不要暗示获得了官方认可。

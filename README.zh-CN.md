# StackChan Body v1.7.0 — 按需拍照

[English](README.md) | **中文**

**Nyanyawithd 出品的非官方社区补丁。** 未经 M5Stack 或 xiaozhi-esp32 项目制作、认可或支持。
详见 [NOTICE.md](NOTICE.md)（[中文](NOTICE.zh-CN.md)）。

本补丁为固件增加一条**主动外连**的 WebSocket 连接，指向由使用者自行运维的 AI 后端。
后端可以下发**表情**、**受限幅度的动作**与 **PCM 播放**作业；**v1.7.0 起**，还可以通过
MCP 工具 `stackchan_take_photo()` 让设备**按需拍一张照片**。补丁调用的是固件自带的
avatar、motion 与 camera API。**后端实现不在本包内。**

本包**仅提供源码**。不分发固件镜像、本地凭据、官方美术、字体、模型或后端服务。

## v1.7.0 新增：按需拍照

- MCP 工具 `stackchan_take_photo()` 请求**当前朝向**的一张照片。
- 设备**冻结待机动作**，在**独立任务**中取一帧新画面、编码为 **JPEG（quality 75，硬上限 512 KiB）**，
  并使用**设备凭据**通过 HTTPS 上传。
- 上传到**主 origin** 的 `POST <origin>/device/photo/<photo_id>`。服务器**只接收当前拍照任务
  对应的那张图片**，并检查 JPEG 能否解码、尺寸以及 512 KiB 上限是否满足。
- 成功后工具返回 MCP `ImageContent`，以及照片编号、字节数和**服务器接收时间**（不是精确曝光时间）。
- 服务器**仅在内存中转交**图片：**没有**公开图片地址，也**没有**相册。
- 拍照与**朗读互斥**。设备离线、失败或超时都会返回错误，且**不会回用旧照片**。
- 设备**不做**动物识别，也**不做**自主监控；视觉理解交给客户端模型完成。部署时可以自行
  增加"是否允许拍摄"的审批或路由机制以保证隐私。

## 应用与编译

补丁是针对以下这个**确切的官方源码版本**校验的：

- 仓库：https://github.com/m5stack/StackChan
- Commit：`1b5765599fba8aaad1811d9a79358ccc7051f5f3`
- 固件线：v1.6.0（v1.7.0 是本**补丁**的修订号，不是上游版本号）
- 原始补丁预期的构建环境：ESP-IDF v5.5.4
- 硬件：StackChan / M5Stack CoreS3（ESP32-S3）

```bash
git clone https://github.com/m5stack/StackChan
cd StackChan
git checkout 1b5765599fba8aaad1811d9a79358ccc7051f5f3
git apply --check /path/to/stackchan-body-v1.7.0.patch
git apply /path/to/stackchan-body-v1.7.0.patch
cd firmware
python3 fetch_repos.py
cp sdkconfig.defaults.local.example sdkconfig.defaults.local
# 用你自己的后端配置编辑这个本地文件。
idf.py build
```

请使用上述 commit 的**干净检出**。`fetch_repos.py` 会拉取钉定的依赖集合；本补丁**同时修改了
`firmware/main/idf_component.yml`**，把 `78/esp-ml307` **精确钉定**为 `==3.6.4`（上游原本是
`~3.6.4`），因为内置的 TLS 传输文件是覆盖到**该确切版本**的接口之上的。fetch 步骤会拉取
xiaozhi-esp32 v2.2.4。其余依赖沿用上游自身的约束；本包**不承诺**一个完全锁定的构建。

v1.7.0 的验证范围覆盖：在**全新克隆的对应 commit 上**应用补丁与反向应用、扫描器回归测试、
许可证与压缩包内容。**本次修订未做 ESP-IDF 编译，也未做硬件行为测试。**
详见 [RELEASE_CHECK.md](RELEASE_CHECK.md)（[中文](RELEASE_CHECK.zh-CN.md)）。

## 配置与行为

两个 Kconfig 值默认均为空：

```text
CONFIG_STACKCHAN_BODY_SERVER_URL="https://body.example.com"
CONFIG_STACKCHAN_BODY_DEVICE_TOKEN="replace-with-long-random-device-token"
CONFIG_MBEDTLS_CERTIFICATE_BUNDLE=y
```

请在本地替换这些占位值。**配置好 Body 的后端地址（origin）后，启动器会改选 Body 模式**，
而不再安装常规的助手/avatar 应用集。Body 在连接前要求一个 HTTPS origin 和一个非空 token；
默认的空配置**不会**启用 Body 模式。

**一个 origin 覆盖全部**：控制用 WebSocket 是 `wss://<host>/device/ws`，携带
`Authorization: Bearer <token>`；音频下载与照片上传都走**同一个 origin 的 HTTPS**。

- **音频下载**（`/audio/...`）会发送 Host，续传时发送 Range，但**不发送**设备 Bearer token。
  后端必须**自行**为音频做访问控制，例如使用不可预测的、短时效的签名 URL。
- **照片上传**（`/device/photo/<photo_id>`）**会携带**设备 Bearer token，因为图片是与当前
  拍照任务绑定的。

本次修订**没有**音频备源机制：早期那个 `CONFIG_STACKCHAN_BODY_AUDIO_URL` 备用主机**不存在**。
详见 [CONFIGURATION.md](CONFIGURATION.md)（[中文](CONFIGURATION.zh-CN.md)）。

token 会被**编译进应用镜像**。不要发布用真实凭据编译出的镜像，也不要把本地配置/构建目录打进包里。

本补丁新增的连接日志**不含主机名与 IP 地址**——**内置的 TLS 传输文件同样如此**：它只报告
端点尝试，不打印主机名或解析出的地址。但这**不代表**上游其它组件的诊断日志也都是匿名的。

## 许可与发布

- 本补丁的原始修改与发布工具：MIT，Copyright (c) 2026 Nyanyawithd。
- 上游 StackChan 部分：MIT；完整声明已随包附上。
- 内置的 `firmware/patches/esp_ssl.cc`：Apache-2.0，**文件本身带有归属与修改声明**；
  来源版本与改动记录见 [NOTICE.md](NOTICE.md)（[中文](NOTICE.zh-CN.md)）与
  [PROVENANCE.json](PROVENANCE.json)。
- 请让 `LICENSE`、`NOTICE.md` 与 `LICENSES/` 随本包一起分发。
- 请明确标注这是**非官方补丁**；不要暗示获得了官方认可。

请对**最终压缩包**（而不是仅对工作目录）运行扫描器：

```bash
python3 pre_release_scan.py /path/to/release.zip
python3 -B test_pre_release_scan.py
```

**扫描通过只是一项检查，不是保证，也不等于自动获得发布批准。**

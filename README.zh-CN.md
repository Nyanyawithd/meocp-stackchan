# StackChan Body v1.6.0 — 发布修订版 r1

[English](README.md) | **中文**

**Nyanyawithd 出品的非官方社区补丁。** 未经 M5Stack 或 xiaozhi-esp32 项目制作、认可或支持。
详见 [NOTICE.md](NOTICE.md)（[中文](NOTICE.zh-CN.md)）。

本补丁为固件增加一条**主动外连**的 WebSocket 连接，指向由使用者自行运维的 AI 后端。
后端可以下发**表情**、**受限幅度的动作**与 **PCM 播放**任务。补丁调用的是固件自带的
avatar 与 motion API。**后端实现不在本包内。**

本包**仅提供源码**。不分发固件镜像、本地凭据、官方美术、字体、模型或后端服务。

## 应用与编译

补丁是针对以下这个**确切的官方源码版本**校验的：

- 仓库：https://github.com/m5stack/StackChan
- Commit：`1b5765599fba8aaad1811d9a79358ccc7051f5f3`
- 固件线：v1.6.0（r1 是本**包**的修订号，不是上游版本号）
- 原始补丁预期的构建环境：ESP-IDF v5.5.4
- 硬件：StackChan / M5Stack CoreS3（ESP32-S3）

```bash
git clone https://github.com/m5stack/StackChan
cd StackChan
git checkout 1b5765599fba8aaad1811d9a79358ccc7051f5f3
git apply --check /path/to/stackchan-body-v1.6.0.patch
git apply /path/to/stackchan-body-v1.6.0.patch
cd firmware
python3 fetch_repos.py
cp sdkconfig.defaults.local.example sdkconfig.defaults.local
# 用你自己的后端配置编辑这个本地文件。
idf.py build
```

请使用上述 commit 的**干净检出**。补丁把 `78/esp-ml307` 钉在 `==3.6.4`，因为它内置的
TLS 传输用的是该版本的接口。上游 fetcher 会拉取 xiaozhi-esp32 v2.2.4。其余依赖沿用
上游自身的约束；本包**不承诺**一个完全锁定（fully locked）的构建。

r1 的验证范围覆盖：补丁应用、扫描器回归测试、许可证与压缩包内容。
**本次修订未做 ESP-IDF 编译，也未做硬件行为测试。** 详见 [RELEASE_CHECK.md](RELEASE_CHECK.md)。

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

设备使用 `wss://<host>/device/ws`，并携带 Bearer 凭据。音频下载走**同一 origin 的 HTTPS**，
且**不发送该 Bearer 头**。后端必须**独立地为音频 URL 做访问控制**。详见
[CONFIGURATION.md](CONFIGURATION.md)（[中文](CONFIGURATION.zh-CN.md)）。

token 会被**编译进应用镜像**。不要发布用真实凭据编译出的镜像，也不要把本地配置/构建目录
打进包里。

本补丁新增的连接日志**不含主机名与 IP 地址**。但这**不代表**上游其它组件的诊断日志也都是匿名的。

## 许可与发布

- 本补丁的原始修改与发布工具：MIT，Copyright (c) 2026 Nyanyawithd。
- 上游 StackChan 部分：MIT；完整声明已随包附上。
- 内置的 `firmware/patches/esp_ssl.cc`：Apache-2.0；来源版本与改动记录见
  [NOTICE.md](NOTICE.md)（[中文](NOTICE.zh-CN.md)）与 [PROVENANCE.json](PROVENANCE.json)。
- 请让 `LICENSE`、`NOTICE.md` 与 `LICENSES/` 随本包一起分发。
- 请明确标注这是**非官方补丁**；不要暗示获得了官方认可。

请对**最终压缩包**（而不是仅对工作目录）运行扫描器：

```bash
python3 pre_release_scan.py /path/to/release.zip
python3 -B test_pre_release_scan.py
```

**扫描通过只是一项检查，不是保证，也不等于自动获得发布批准。**

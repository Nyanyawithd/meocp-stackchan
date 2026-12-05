# Body 后端配置

[English](CONFIGURATION.md) | **中文**

Body 共有三个 Kconfig 选项：两个默认为空的必填值，一个可选的音频 origin。请在**被 git 忽略**的
`firmware/sdkconfig.defaults.local` 中设置，或通过 `idf.py menuconfig` 设置：

```text
CONFIG_STACKCHAN_BODY_SERVER_URL="https://body.example.com"
CONFIG_STACKCHAN_BODY_AUDIO_URL=""
CONFIG_STACKCHAN_BODY_DEVICE_TOKEN="replace-with-long-random-device-token"
CONFIG_MBEDTLS_CERTIFICATE_BUNDLE=y
```

主 origin 必须是 `https://<主机名>`、443 端口，不带路径、查询串、userinfo 或显式端口；证书必须
对该主机名有效。音频 origin 规则相同，也必须以 `https://` 开头，若与主 origin 相同则被忽略。
请在本地替换示例值，并为每台设备使用**各不相同**的随机 token，且与其它服务所用凭据区分开。

## 鉴权边界

控制用 WebSocket `wss://<host>/device/ws` 发送 `Authorization: Bearer <token>`。

| 路径 | 是否携带凭据 | 说明 |
| --- | --- | --- |
| `/device/ws` | 设备 Bearer token | 控制通道，每台设备一条连接 |
| `/audio/...` | **不**携带 token | 发送 `Host`，续传时发送 `Range`。后端必须**自行**为这些 URL 做访问控制，例如不可预测的短时效签名 URL，并避免出现在公开日志里 |
| `/device/photo/<photo_id>` | 设备 Bearer token | 图片与单个拍照作业绑定；由后端决定某作业可以返回哪张照片 |

音频可以从主 origin 获取，也可以在配置了音频 origin 时从那里获取——两种情况下是否携带 token
的判断是一样的：都不携带。

## 鱼缸设置

`aquarium_settings` 只接受显示偏好，且**全部在设备端校验**：`count` 1–3、`size` 0.6–1.4、
`background` ≤ `0xFFFFFF`、`bubbles` 为布尔、`colors` 恰好三个且均 ≤ `0xFFFFFF`。合法设置存放
在 NVS 命名空间 `aquarium`（单个字符串键 `config`），启动时重新载入。除此之外**不持久化任何
东西**，任何鱼缸相关作业也都无法访问网络、摄像头或舵机。

鱼缸模式激活期间，`perform`、`take_photo`、`idle_mode` 与 `stop` 会返回 `failed` +
`aquarium_mode_active`。如果同一台设备上不希望"摸头投喂"和"AI 投喂"同时生效，请在后端对
`aquarium_feed` 做限流或开关。

## 凭据处理

token 会被**编译进固件镜像**。请让本地配置、生成的 `sdkconfig`/`sdkconfig.h`、构建目录、固件镜像
与诊断日志保持私有。`.gitignore` 只是辅助手段，**不是**发布打包的边界。面向公众的二进制应当用
**空凭据**构建，并配合运行期下发机制；本补丁**未实现**该机制。

若真实凭据已经泄露，请在服务端吊销或轮换。把它从后续包中删除，**不会**让已经分发出去的副本失效。

## 日志与检查

本补丁新增的日志**不打印**主机名与解析地址，并且移除了早期代码里的两处凭据/配置原文输出。但这
**不**代表固件其余部分也如此：上游路径在联网时仍会打印 Wi-Fi SSID（`wifi Connecting to <ssid>`、
`Setting WiFi configuration SSID`、`Got IP: <地址>`）以及出厂 MAC 地址。分享日志前请检查整份
镜像的输出。

```bash
python3 pre_release_scan.py /path/to/release.zip
python3 pre_release_scan.py /path/to/source --bin /path/to/firmware.bin
python3 pre_release_scan.py /path/to/release.zip --denylist /private/path/denylist.txt
```

denylist 每行一个精确的私有值；空行与以 `#` 开头的行会被忽略。请把它放在发布包**之外**。也可以
设置本地环境变量 `STACKCHAN_LEAK_STRINGS`，用逗号分隔多个值。两者都不提供时只跑通用检查。**不要**
把真实密钥粘贴进公开命令、issue 或 CI 日志。扫描结果只打印位置与类型，**不打印值**。

本包中的 `docs/images/*.png` 是**有意收录**的文档资源：扫描器会把它们报为 warning，而不是
"binary content in source release"。它们不含 EXIF 或文本元数据。

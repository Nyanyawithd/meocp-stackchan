# Body 后端配置

[English](CONFIGURATION.md) | **中文**

两个 Body 的 Kconfig 选项默认均为空。请在**已被 gitignore 的**
`firmware/sdkconfig.defaults.local` 中设置，或通过 `idf.py menuconfig` 设置：

```text
CONFIG_STACKCHAN_BODY_SERVER_URL="https://body.example.com"
CONFIG_STACKCHAN_BODY_DEVICE_TOKEN="replace-with-long-random-device-token"
CONFIG_MBEDTLS_CERTIFICATE_BUNDLE=y
```

后端 origin 必须是 `https://<hostname>`、端口 443，**不含路径、查询串、userinfo 或显式端口**。
请使用对该主机名有效的证书。请在本地替换示例值。**每台设备使用各自独立的随机 token**，
不要与其它服务所用的凭据混用。

## 认证边界

控制用的 WebSocket（`/device/ws`）会发送 `Authorization: Bearer <token>`。
音频下载走同一 origin 下的 `/audio/...`。它们会发送 Host，续传时还会发送 Range 头，
但**不会**发送设备 Bearer token。因此后端**必须自行**为音频实现恰当的访问控制，
例如**不可预测的、短时效的签名 URL**，并且**不要让这些 URL 进入公开日志**。
后端的具体实现与执行**不在本源码包范围内**。

照片上传走同一 origin 下的 `POST /device/photo/<photo_id>`，并且**会发送**设备 Bearer
token——因为图片与某一次拍照任务绑定。后端自行决定一次任务可以返回哪些照片；如果部署
需要，也可以对拍照做限流或审批。

## 凭据处理

token 会被**编译进固件镜像**。请让本地配置、生成的 `sdkconfig` / `sdkconfig.h`、构建目录、
固件与诊断日志**保持私密**。Gitignore 只是一种辅助手段，**不等于**发布打包的边界。
公开的二进制应使用**空凭据**并配合恰当的**运行时下发（provisioning）**机制；
该下发机制**不由本补丁实现**。

如果真实凭据已经泄露，请**在服务端吊销或轮换**它。
把它从后续的包里删掉，**并不能使已经分发出去的副本失效**。

## 日志与检查

Body/TLS 补丁新增的连接日志**不含主机名与 IP 地址**。在分享前，请自行检查固件其余部分的日志。

```bash
python3 pre_release_scan.py /path/to/release.zip
python3 pre_release_scan.py /path/to/source --bin /path/to/firmware.bin
python3 pre_release_scan.py /path/to/release.zip --denylist /private/path/denylist.txt
```

denylist 文件**每行一个精确的私有值**；空行与以 `#` 开头的行会被忽略。
请把它**放在发布包之外**。另一种方式是使用本地环境变量 `STACKCHAN_LEAK_STRINGS`，
多个值用逗号分隔。**两者都不提供时，只运行通用规则检查。**
切勿把真实密钥值粘进公开命令、issue 或 CI 日志。扫描结果只打印**位置与类型，不打印值**。

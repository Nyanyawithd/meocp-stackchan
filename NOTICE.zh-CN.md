# 第三方声明

[English](NOTICE.md) | **中文**

本文件是一份**非官方源码补丁**。它以 diff 上下文、删除行与修改行的形式**包含了上游代码**，
并另含**一个内置的 Apache-2.0 源码文件**。它**不包含**官方美术、字体、语音模型、二进制固件
或任何服务。本补丁可以**单独分发**；使用者需自行获取官方源码来应用它。
下列声明**对其各自对应的部分继续有效**。

## StackChan 固件 — MIT

来源：https://github.com/m5stack/StackChan/tree/1b5765599fba8aaad1811d9a79358ccc7051f5f3/firmware

Copyright (c) 2026 M5Stack Technology CO LTD.
完整的版权与许可声明：[LICENSES/M5Stack-StackChan-MIT.txt](LICENSES/M5Stack-StackChan-MIT.txt)。
本声明随源码差异（diff）一同提供；**仅仅把使用者指向上游，并不能免除对已复制部分的署名义务。**

## 内置的 TLS 传输 — Apache-2.0

项目：https://github.com/78/esp-ml307

文件：`src/esp/esp_ssl.cc`，组件版本 3.6.4，commit
`7bc2fd6d7a892f5536697677894e050ff0349a74`。在 r1 打包期间，内置基线已与该确切源码比对过。
SHA-256 值记录在 [PROVENANCE.json](PROVENANCE.json) 中。
这是一份**经过验证的比对基线**，**并不是**对该文件某个不可获取的原始私有检出版本的主张。
当前的构建约束是 `==3.6.4`。

该文件以 `firmware/patches/esp_ssl.cc` 的形式安装，并由打过补丁的构建流程覆盖到托管组件之上。
它**仍然适用 Apache-2.0**；上游完整许可证见 [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt)。

相对基线的改动：解析并重试 IPv4 端点、保留原始 TLS 主机名、为每次尝试设置超时，
以及在连接日志中省略主机名/IP。3.6.4 的 `bool` 接口予以保留。此外还有 include、
格式与注释上的改动。源码中带有**醒目的修改声明**。

在上述基线的仓库树中，只有 `LICENSE` 而**没有** `NOTICE` 文件；原始源文件本身也
**没有**可继承的版权/署名头。进行再分发时，请保留 Apache 许可证、修改声明以及相关的上游声明。
若上游将来出现新的 NOTICE，**必须针对那个未来版本重新审查**。
**补丁作者的 MIT 授权并不能把这个文件重新许可（relicense）为 MIT。**

## 构建依赖与资源

官方 fetcher 会获取 xiaozhi-esp32 v2.2.4。其 MIT 声明已作为参考附在
[LICENSES/xiaozhi-esp32-MIT.txt](LICENSES/xiaozhi-esp32-MIT.txt)。
该依赖本身**并未**打包在此。ESP-IDF 及其它组件保留各自的许可证。
本包**并不是**对某个已编译固件镜像的**详尽许可证清单**。

在分发已构建的镜像或从中提取的资源之前，请**实际检查最终解析出的依赖与所包含的资源**，
保留其要求的声明，并遵守各自的条款。**源码许可证并不会自动为每一个字体、模型、图像
或第三方服务确立权利。**

## 名称与服务

M5Stack、StackChan 与 CoreS3 用于指称**兼容的上游产品**。本补丁**并非**由其所有者
或 xiaozhi-esp32 项目制作、认可、审查或支持。本包**不授予**任何商标权利。
请避免使用任何暗示官方发布或官方认可的命名与表述。

使用者自行运维自己的 Body 后端，并对其访问控制**自行负责**。
本包**不授予**使用任何第三方托管服务的权利。

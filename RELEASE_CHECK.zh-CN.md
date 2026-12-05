# v1.9.0 验证记录

[English](RELEASE_CHECK.md) | **中文**

日期：2026-12-05。源码包作者：Nyanyawithd。

## 补丁

- 在官方源码 StackChan commit `1b5765599fba8aaad1811d9a79358ccc7051f5f3` 的**全新克隆**上
  （该 commit 已是克隆默认 HEAD）完成 `git apply --check`、实际应用与 `git apply -R --check`
  反向检查，**全部通过**。
- 应用后的树与整理好的发布工作树做了递归比对：**无任何差异**。也就是说补丁精确复现了被审核的内容。
- 最终补丁：**49 个文件，3214 行新增，75 行删除，80 个 hunk**，
  `sha256 2bf17986…75cd513`，161 695 字节。
- 上一个公开修订（v1.7.0）在同一基线上是 25 个文件、1305 行新增、57 行删除。完整差异见
  [CHANGELOG.zh-CN.md](CHANGELOG.zh-CN.md)。

## 打包期间对代码做的改动

相对交付的 v1.9.0 草稿：

1. 移除 `onOpen()` 中会解析后端主机并打印**每一个**解析后 IPv4 地址的代码块。改为一行注释；
   域名解析交给网络的 DNS。
2. 脱敏 `firmware/patches/esp_ssl.cc` 中四处打印主机名加端点的 TLS 日志，以及 `app_body.cpp`
   中两处打印 origin 主机的音频尝试日志。
3. 恢复 `firmware/patches/esp_ssl.cc` 上缺失的 Apache-2.0 SPDX、归属与修改声明头，并按本修订
   更新改动列表。
4. 恢复 `firmware/main/idf_component.yml` 中精确的 `78/esp-ml307: ==3.6.4` 钉定（草稿又漂回
   `~3.6.4`，而内置 TLS 传输依赖该确切版本）。

## 从补丁中清除的个人痕迹

对 3214 行新增代码逐行排查后确认：**没有** IP 地址、服务器域名、token、SSID、密码、MAC、
UUID 或绝对路径；新增的 URL 只有 GPL 文本链接、esp-ml307 项目链接与 `example.com` 占位符。
但有 4 处携带了仅与作者本人其它项目相关的信息，已删除或中性化：

5. 重写 `aquarium/NOTICE.md`：删掉内部交付流程用语、与上游对不上的私有版本号、
   另一块无关开发板的屏幕初始化顺序 / 引脚映射 / 时钟及其上游链接、以及该板的
   编译/烧录/哈希校验/烧机验收记录。出处改为钉定 `clocteck/holocubic-apps` 的
   `CyberAquarium/package` @ `cc12f5a1ac65d57f37928f24513390ef678dffbd`（包 1.1.3），说明里
   只保留本移植自身的验证边界。
6. `aquarium/config.h`、`aquarium/renderer.cpp` 的移植注释不再点名那块板，同时没有对 CoreS3
   做任何不实陈述。
7. `CONFIG_STACKCHAN_BODY_DEVICE_TOKEN` 的 Kconfig help 不再点名某个第三方手机 App，只要求使用
   互不复用的随机值。
8. 鱼缸来源说明不再重复第三方的社交账号数字 ID，致谢只保留名称与平台。

## 包层面的改动

- 剔除私有固件压缩包（`stackchan-body-firmware-private-v1.9.0.zip`：bootloader、分区表、
  `stack-chan.bin`、`generated_assets.bin`）以及全部本地构建产物。本包**仅提供源码**。
- 包许可证由 MIT 改为 **GPL-3.0**，因为鱼缸子系统是 GPL-3.0 代码的衍生作品。原始 Body 工作的
  MIT 授权仍作为**附加许可**有效，记录在 `LICENSE` 与 `NOTICE.md` 中。
- 两张随附的功能说明图放入 `docs/images/`，使用英文描述性文件名。它们不含 EXIF 或文本元数据
  （已逐 chunk 核实：仅 `IHDR`、`sRGB`、`gAMA`、`pHYs`、`IDAT`、`IEND`）。
- `pre_release_scan.py` 现在把 `*.png/jpg/jpeg/webp/gif` 视为**有意收录的文档资源**：只报
  warning，不再按 "binary content in source release" 报 blocker；仍会扫描其字节中的凭据；其它
  文件类型中的二进制内容照旧报 blocker。新增 3 个回归测试。

## 已执行的检查

- 扫描器回归测试：**22 个测试全部通过**（`python3 -B test_pre_release_scan.py`）。
- 发布目录树扫描：**0 blocker，13 warning**，全部为预期并有复核——`PROVENANCE.json` 中的十个
  SHA-256 校验和、`pre_release_scan.py:29` 里扫描器自身的用户目录正则、以及两张有意收录的图片。
  其中**没有**凭据、主机名或路径。
- 发布压缩包扫描（`meocp-stackchan-v1.9.0-source.zip`）：**0 blocker，13 warning**，与目录树
  扫描完全一致。压缩包构建时不带 ZIP extra 字段与属主元数据。
- 重写后的鱼缸说明已复核：`sha256 e99e5698…24d515`。
- 许可证文本按校验和核对：
  - StackChan `firmware/LICENSE`，`sha256 69de21aa…e4a3e`，与钉定 commit 的上游文件逐字节一致。
  - xiaozhi-esp32 v2.2.4 `LICENSE`，`sha256 0a5a8390…335d05`，与上游逐字节一致。
  - Apache-2.0 文本，`sha256 c71d239d…0ab4`，与 esp-ml307 的许可证文件一致。
  - GPL-3.0 文本，`sha256 3972dc97…f36986`，与补丁内 `aquarium/LICENSE`、`LICENSES/GPL-3.0.txt`
    完全相同。
- `esp-ml307` 基线重新核实：从上游按 commit `7bc2fd6d…` 取回 `src/esp/esp_ssl.cc`，
  `sha256 d37ffe4b…b2e700`，149 行——与 v1.7.0 记录一致。
- 鱼缸来源链已核查：上游 `clocteck/holocubic-apps` 确实在 `CyberAquarium/package/` 内有 GPL-3.0
  的 `LICENSE`，但仓库级**没有**许可证文件。其包版本为 1.1.3，与补丁现在的引用一致。
  仍有一项待确认，已如实记录而非隐去：[LICENSES/cyber-aquarium-provenance.md](LICENSES/cyber-aquarium-provenance.md)。

## 未执行的事项

- 对打了补丁的树做 ESP-IDF 编译。
- 在 CoreS3 上做硬件测试：鱼缸渲染、模式切换、摸头投喂、力矩与 `ReadMove()` 行为、BLE 通知
  长度、Wi-Fi 交接。
- 对真实后端做拍照端到端测试，或对后端访问控制做任何审查。
- 审查任何此前构建出的固件镜像。

源码/元数据扫描与补丁应用**不能**证明上述任何一项。用本补丁分发二进制时，还需单独做凭据核查，
并且由于其中包含 GPL-3.0 代码，必须提供完整的对应源码。

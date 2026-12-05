# StackChan Body v1.9.0 — release notes

Paste the matching section into the GitHub release. Both halves describe the same
release; the English half comes first.

---

## English

**StackChan Body v1.9.0 — aquarium mode.** Unofficial community patch by
Nyanyawithd; not produced, endorsed or supported by M5Stack, the xiaozhi-esp32
project, or any derived aquarium project.

Source-only: one patch against M5Stack StackChan commit
`1b5765599fba8aaad1811d9a79358ccc7051f5f3` (ESP-IDF v5.5.4, CoreS3). No firmware
image, credentials or backend service is included.

### Highlights

- **Electronic aquarium**: procedurally drawn 240×240 scene (three fish, plants,
  bubbles, sinking food, chasing), with a **Fish / Robot** button that switches
  modes without dropping the cloud link.
- **Feeding**: a head press feeds once (hold/swipe does not repeat); a backend
  `aquarium_feed` job feeds once; both share a 1.5 s cooldown.
- **Aquarium settings** from the backend: 1–3 fish, size, background, bubbles and
  three fish colours — validated on device, stored in NVS, restored at boot.
- **Mode safety**: while the aquarium is active, motion/photo/idle/stop jobs
  answer `failed` with `aquarium_mode_active` instead of half-running.
- Reliability fixes: servo torque re-arm and `-1` "moving" reply, BLE notify
  sizing from the negotiated ATT MTU, Wi-Fi hand-off during Body setup, and a
  status screen instead of a black display while waiting for a network.
- Privacy fixes: Wi-Fi credentials and the raw BLE config JSON are no longer
  logged; connection logs added by this patch print neither hostname nor resolved
  address.

### Licence change, please read

v1.7.0 was MIT. **v1.9.0 is GPL-3.0**, because the aquarium mode is a derivative
work of GPL-3.0 HoloCubic aquarium code, so the combined package cannot be
offered under a permissive licence alone.

- The MIT grant on the original Body work is not withdrawn; upstream StackChan
  stays MIT; Apache-2.0 still covers the vendored TLS transport.
- Copies of v1.7.0 already distributed remain MIT.
- If you ship a firmware **image** built from this patch, it contains GPL-3.0 code
  and you must provide the complete corresponding source. This source-only patch
  does not discharge that.

### Notes

- Desensitised build: no binaries, no operator domain, no token, no IP, and no
  material from the author's other projects. The aquarium reference is pinned to
  `clocteck/holocubic-apps` `CyberAquarium/package` @ `cc12f5a1` (package 1.1.3).
- One provenance item remains open and is documented, not hidden: the upstream
  GPL-3.0 marking sits in the app package directory rather than a repository-level
  licence file.
- Patch application, reverse application and scan checks pass. **ESP-IDF
  compilation and hardware behaviour were not tested in this revision.**
- See `CHANGELOG.md`, `NOTICE.md`, `CONFIGURATION.md`, `RELEASE_CHECK.md`.

---

## 中文

**StackChan Body v1.9.0 — 电子鱼缸模式。** Nyanyawithd 出品的非官方社区补丁；未经 M5Stack、
xiaozhi-esp32 项目或任何被参考的鱼缸项目制作、认可或支持。

**仅提供源码**：一个针对 M5Stack StackChan commit `1b5765599fba8aaad1811d9a79358ccc7051f5f3`
的补丁（ESP-IDF v5.5.4，CoreS3）。不含固件镜像、凭据或后端服务。

### 主要更新

- **电子鱼缸**：程序化绘制的 240×240 画面（三条鱼、水草、气泡、下沉食物与追食），右上角
  **Fish / Robot** 按钮切换模式，且**不中断**云端连接。
- **投喂**：摸一次头投喂一次（按住或滑动不连喂）；后端 `aquarium_feed` 作业投喂一次；两者共用
  1.5 秒冷却。
- **鱼缸设置**：后端可设 1–3 条鱼、大小、背景色、气泡开关与三条鱼各自颜色——设备端校验、
  写入 NVS、重启恢复。
- **模式安全**：鱼缸模式激活时，动作/拍照/待机/停止作业返回 `failed` + `aquarium_mode_active`，
  不再"半执行"。
- 可靠性修复：舵机力矩重新使能与 `-1` 应答判断、BLE 通知按协商 ATT MTU 计算、Body 配网时的
  Wi-Fi 交接、等网期间显示状态页而不是黑屏。
- 隐私修复：不再打印 Wi-Fi 凭据与 BLE 配置 JSON 原文；本补丁新增的连接日志不打印主机名与
  解析地址。

### 许可证变更（请务必注意）

v1.7.0 是 MIT。**v1.9.0 改为 GPL-3.0**，因为鱼缸模式是 GPL-3.0 的 HoloCubic 鱼缸代码的衍生
作品，合成整体不能再只用宽松许可证分发。

- 原始 Body 工作的 MIT 授权**未撤回**；上游 StackChan 仍是 MIT；内置 TLS 传输仍是 Apache-2.0。
- 已分发出去的 v1.7.0 副本继续是 MIT。
- 若你分发用本补丁构建的**固件镜像**，该镜像包含 GPL-3.0 代码，必须提供完整的对应源码。
  仅发布源码补丁**不能**豁免这项义务。

### 说明

- 本次为脱敏版：无二进制、无使用者域名、无 token、无 IP，也不含作者其它项目的任何材料。
  鱼缸出处钉定为 `clocteck/holocubic-apps` 的 `CyberAquarium/package` @ `cc12f5a1`（包 1.1.3）。
- 仍有一项来源问题**如实公开**而非隐去：上游的 GPL-3.0 标注在应用包目录内，而非仓库级许可证文件。
- 补丁应用、反向应用与扫描检查均通过。**本次修订未做 ESP-IDF 编译，也未做硬件行为测试。**
- 详见 `CHANGELOG.zh-CN.md`、`NOTICE.zh-CN.md`、`CONFIGURATION.zh-CN.md`、
  `RELEASE_CHECK.zh-CN.md`。

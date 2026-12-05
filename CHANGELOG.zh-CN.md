# 版本变更记录

[English](CHANGELOG.md) | **中文**

下面的差异是在两棵**已打补丁的树**之间测量的：已发布的 **v1.7.0** 补丁与新版 **v1.9.0** 补丁，
各自应用到同一个钉定 commit（`1b5765599fba8aaad1811d9a79358ccc7051f5f3`）后的结果。

v1.9.0 工作树中**没有** v1.8.0 的任何产物，因此本文件不对任何中间修订做任何声明。

## v1.9.0

### 新增 — 电子鱼缸模式（13 个文件，约 891 行 C++）

新目录 `firmware/main/apps/app_body/aquarium/`：

| 文件 | 作用 |
| --- | --- |
| `aquarium_scene.h` | 场景状态（鱼数、大小、颜色、背景、气泡）、`begin()`、`frame(dt)`、`feed(now)` |
| `renderer.cpp/.h` | 240×240 RGB565 软件帧缓冲，画线、扫描段、椭圆 |
| `fish.cpp/.h` | 鱼体几何、漫游/休息/追食状态机、追食、柔和避让 |
| `plants.cpp/.h`、`bubbles.cpp/.h`、`food.cpp/.h` | 水草、气泡柱、下沉食粒 |
| `fast_trig.cpp/.h`、`rng.h` | 廉价三角函数与确定性伪随机 |
| `config.h` | 本板专用的显示参数 |
| `LICENSE`、`NOTICE.md` | 衍生模型所用的 GPL-3.0 全文与来源说明 |

场景由 Body 的 UI 任务在 LVGL 锁内绘制进帧缓冲对应的 `lv_image` 描述符；渲染器不持有任何
网络或外设资源。

### 新增 — 模式切换与上报

- `AppBody::switch_mode()`：冻结机器人动作与头像修饰器、显示鱼缸，返回时恢复。入口有守卫，
  作业、音频流或拍照进行中不会切换。
- 屏幕按钮 **Fish** / **Robot**（74×32，右上角）用于切换。
- `report_mode()` 上报 `mode_state`，含当前模式与鱼缸设置（`count`、`size`、`background`、
  `bubbles`、`colors`）；`get_mode` 与 `hello` 可按需请求。
- 鱼缸模式下画面持续渲染、WebSocket 保持连接，本地切换模式**不会**断开后端。

### 新增 — 投喂

- `HeadPetModifier` 新增可选的拦截回调。鱼缸模式下 `Press` 手势被消费、置起待投喂标志，
  **不会**再作为摸头表情下发；`SwipeForward`/`SwipeBackward` 与 `Release` 同样被吞掉，
  因此按住或滑动都不会连续投喂。
- 本地摸头投喂与后端 `aquarium_feed` 作业共用 `AquariumScene::feed()` 里的 1.5 秒冷却；被冷却
  拒绝时回 `failed` + `feed_cooldown`，不在鱼缸模式投喂则回 `mode_conflict`。

### 新增 — 设置

- `aquarium_settings` 作业，设备端校验：`count` 1–3、`size` 0.6–1.4（需为有限值）、
  `background` ≤ 0xFFFFFF、`bubbles` 为布尔、`colors` 恰好三个且 ≤ 0xFFFFFF。非法输入回
  `failed` / `invalid_settings`。
- 合法设置**实时生效**（背景与配色立即重绘），通过 `Settings("aquarium", ...)` 写入 NVS，并在
  `onOpen()` 中重新载入，因此重启后鱼缸保留。

### 新增 — 音频专用备源

- `CONFIG_STACKCHAN_BODY_AUDIO_URL`（Kconfig 与 `sdkconfig.defaults.local.example`）新增第二个
  HTTPS origin，**仅**用于音频下载，且只在主 origin 超时或响应不完整之后尝试。控制连接与照片
  上传仍走主 origin。

### 修复 — 联网与配网

- `app_setup.cpp`：新增 `BodyWifiSetupWorker`，启动配网 AP 并在屏幕上显示 AP 的 SSID 与配置网址，
  而不是留下黑屏。
- `app_body.cpp` 的 `onOpen()`：`startNetwork()` 阻塞等待已保存网络期间显示状态面板
  （"约 60 秒后进入配网模式"），网络就绪后删除。此前关掉启动器会直接黑屏。
- `wifi_station.cc`：站点模式接管时先停止并销毁既有的 `WIFI_STA_DEF` netif，保持共享驱动已初始化
  并复用 `WifiManager`，不再第二次调用 `esp_wifi_init()`；也不再由第二个持有者调用
  `esp_wifi_deinit()`，并重置 `is_started_`。

### 修复 — 舵机

- 动画写入位置时重新使能力矩（`Servo::update()` 在静止时会释放力矩，此前会出现"动画逻辑在跑、
  头却不动"）。
- `ReadMove()` 改为与 `> 0` 比较：舵机无应答时驱动返回 `-1`，而 `moving != 0` 会把它当成
  "仍在运动"，导致每个 Body 作业都卡到超时。
- 力矩状态由最近一次成功写入缓存，仅在 `ReadToqueEnable()` 读取成功时才更新。

### 修复 — BLE

- 新增 `stackchan_ble_notify_payload_size()`，返回 `ble_att_mtu(conn) - 3`（下限 20）。
  `_sendFragmentedNotify()` 改用 `min(该值, STACKCHAN_MAX_JSON_LEN)`，不再用上一次写入长度，
  因此很短的手写包不会再逼着小 JSON 回包走二进制分片。
- `wifi_station.h` 的 include guard 改为 `STACKCHAN_CONFIG_WIFI_STATION_H_`；
  `head_pet.h` 增加 `<functional>`。

### 变更 — 隐私与凭据

以下两项是 v1.9.0 相对 v1.7.0 **修好**的：

- `hal_ble.cpp`：`setWifi` 处理器曾以明文打印 SSID **和密码**；现在只打印
  "received wifi configuration"。
- `gatt_svr.c`：配置写入路径曾把整个 JSON 原文打进日志；现在只打印字节数。

### v1.9.0 草稿中的回退 — 本次发布已修复

交付的草稿补丁丢失了 v1.7.0 刻意修好的若干项。本次全部恢复，具体编辑见
[RELEASE_CHECK.zh-CN.md](RELEASE_CHECK.zh-CN.md)。

1. `onOpen()` 里又出现了会解析后端主机并打印**每一个** IPv4 地址的代码块。已移除，改为一行注释。
2. TLS 日志会打印主机名与解析出的端点（`Trying <host> (<addr>):<port>`、
   `Connected to <host> via <addr>`、`Failed <host> via <addr>`、
   `Failed all addresses for <host>:<port>`），另有两处音频日志打印 origin 主机。已全部脱敏。
3. `firmware/patches/esp_ssl.cc` 的 Apache-2.0 SPDX / 归属 / 修改声明头被删除。已恢复，并按本修订
   更新改动列表。
4. `78/esp-ml307` 又漂回 `~3.6.4`，而内置传输文件仍针对确切的 3.6.4。已重新钉定为 `==3.6.4`。
5. `aquarium/NOTICE.md` 引用了一个与上游对不上的私有版本号，并写有另一块无关开发板的屏幕时序、
   引脚映射与烧机记录。已重写：上游出处钉定为 `clocteck/holocubic-apps` 的
   `CyberAquarium/package` @ `cc12f5a1`（包 1.1.3），且只声明本移植自身的验证边界。
6. `aquarium/config.h` 与 `aquarium/renderer.cpp` 的移植注释不再点名那块板。
7. `CONFIG_STACKCHAN_BODY_DEVICE_TOKEN` 的 Kconfig help 不再点名某个第三方手机 App。

### 变更 — 许可证

- 包许可证由 MIT（v1.7.0）改为 **GPL-3.0**，因为新增的鱼缸模式是 GPL-3.0 代码的衍生作品。
  原始 Body 工作的 MIT 授权作为附加许可继续有效，上游 StackChan 仍是 MIT，已发布的 v1.7.0
  副本不受影响。

### 补丁规模

- v1.9.0 补丁：**49 个文件，3214 行新增，75 行删除，80 个 hunk**。
- 同一基线上的 v1.7.0 补丁：25 个文件，1305 行新增，57 行删除。
- 往返验证：在钉定 commit 的全新克隆上，`git apply --check` 与 `git apply -R --check` 均通过；
  应用后的树与整理好的发布工作树逐字节一致。

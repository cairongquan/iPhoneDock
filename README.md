# iPhoneDock

[第 313 轮 · 阶段性封板并同步 GitHub](docs/results/J210-STAGE-FREEZE-313.md)。日常入口仍是 `./iphonedock.sh desktop`。版本保持 v0.3.8。整合后的 DFU 冷启动和扬声器仍未完成。复核 `node tools/check.mjs`、`git diff --check`。

[第 312 轮 · 外屏中文界面和输入法](docs/results/J210-DISPLAYLINK-312.md)。外屏已恢复中文界面和拼音输入法。OpenCode 汉字可显示。手指输入待确认。复核 `node tools/check.mjs`、`git diff --check`。

[第 311 轮 · 封板并整合正式启动命令](docs/results/J210-DISPLAYLINK-311.md)。下次 DFU 后只运行 `./iphonedock.sh desktop`。该命令覆盖 USB Host 和 DisplayLink 外屏。在线重连通过。整合后的冷启动未测。复核 `node tools/check.mjs`、`git diff --check`。

[第 310 轮 · 外屏图标缩放](docs/results/J210-DISPLAYLINK-310.md)。外屏图标已单独缩小。内屏未改。物理观感待机主确认。复核 `node tools/check.mjs`、`git diff --check`。

[第 309 轮 · HDMI 独立 XFCE 桌面](docs/results/J210-DISPLAYLINK-309.md)。外屏截图已是 1920x1080 XFCE。物理外屏桌面待机主确认。热插拔未测。复核 `node tools/check.mjs`、`git diff --check`。

[第 308 轮 · HDMI 提升到 1080p](docs/results/J210-DISPLAYLINK-308.md)。软件已切到 1920x1080 绿色测试画面。物理显示器待机主确认。独立 XFCE 未测。复核 `node tools/check.mjs`、`git diff --check`。

[第 307 轮 · DL-6950 HDMI 外屏](docs/results/J210-DISPLAYLINK-307.md)。机主确认外接显示器为绿色。HDMI 为 1280x720。独立 1080p XFCE 未测。复核 `node tools/check.mjs`、`git diff --check`。

[第 306 轮 · DFU 后进入 USB Host](docs/results/J210-USB-HOST-306.md)。USB Host 已发布，接收器已枚举。本会话同时在充电。复核 `node tools/check.mjs`、`git diff --check`。

[第 305 轮 · DFU 后日常 gpu-dma 充电对照](docs/results/J210-USB-HOST-305.md)。日常入口已充电。当前会话不是 USB Host。复核 `node tools/check.mjs`、`git diff --check`。

[第 304 轮 · 充电口重新插上后只读复核](docs/results/J210-USB-HOST-304.md)。重新插入后外电仍离线，电池仍放电。USB 仍枚举。复核 `node tools/check.mjs`、`git diff --check`。

[第 303 轮 · 供电口已插，只读核对充电通路](docs/results/J210-USB-HOST-303.md)。供电口已确认插入。外电仍离线，电池仍放电。USB 仍枚举。复核 `node tools/check.mjs`、`git diff --check`。

[第 302 轮 · USB 已通，只读核对供电](docs/results/J210-USB-HOST-302.md)。USB 下游已枚举。外电离线，电池放电。复核 `node tools/check.mjs`、`git diff --check`。

[第 301 轮 · 正式桌面入口整合 USB Host](docs/results/J210-USB-HOST-301.md)。日常命令是 `./iphonedock.sh desktop`。已启动时直接连接；未启动时引导 client 选择内核，起来后走 Wi-Fi SSH 并完成 USB Host。整合后的冷启动未测。复核 `node tools/check.mjs`、`git diff --check`。

[第 300 轮 · 机主确认滚轮和指针操作](docs/results/J210-USB-HOST-300.md)。滚轮等操作已确认正常。当前走 Wi-Fi SSH。复核 `node tools/check.mjs`、`git diff --check`。

[第 267 轮 · USB Host 分层检查](docs/results/J210-USB-HOST-267.md) · 桌面切换前验证 Wi-Fi SSH。先在已上线的 J210 上用 Mac 运行 `/usr/bin/python3 -B tools/full/desktop.py host-status`。附件供电待确认，根端口未见下游连接。复核 `node tools/check.mjs`、`git diff --check`、`/usr/bin/python3 -B tools/peripherals/test_host_observe.py`。

[第 266 轮 · 灯不亮，只读核对 Host](docs/results/J210-USB-HOST-266.md) · 当前仍是 host。Linux 启动标识未变。附件供电模块未加载，灯不亮。复核 `node tools/check.mjs`、`git diff --check`。

[第 258 轮 · 连续主机路径与 uart7](docs/results/J210-USB-HOST-258.md) · 连续主机、PHY、ID 握手和 uart7 ACK 都做过后，USB 仍只有根集线器。当时仍是 host、`0x1a`/`0x03`、`status=0xe3`。复核 `node tools/check.mjs`、`git diff --check`。

[第 257 轮 · CBTL1612 到 AUSB 通路](docs/results/J210-USB-HOST-257.md) · 只读复核仍是 host、外电 online、`status=0xe3`、路由 `0x1a`/`0x03`。主机 PHY 复位后 USB 仍为 SE0，线缆位仍为 0。复核 `node tools/check.mjs`、`git diff --check`。

[第 256 轮 · 供电恢复后再试](docs/results/J210-USB-HOST-256.md) · 外电已重新上线。供电条件下 mux 全扫和主机重进后，USB 仍为 SE0，PHY 线缆位仍为 0。复核 `node tools/check.mjs`、`git diff --check`。

[第 255 轮 · G903 插回排查](docs/results/J210-USB-HOST-255.md) · G903 插回后 mux 全扫仍未枚举。当前外电离线，PHY 线缆位仍为 0。复核 `node tools/check.mjs`、`git diff --check`。

[第 254 轮 · USB 口有电后排查](docs/results/J210-USB-HOST-254.md) · 机主确认 USB 口有电。PHY 仍看不到线缆，USB 仍为 SE0。复核 `node tools/check.mjs`、`git diff --check`。

[第 253 轮 · 供电后主机路径](docs/results/J210-USB-HOST-253.md) · 方向 2 路由、握手和供电重开后，USB 仍为 SE0，接收器未出现。复核 `node tools/check.mjs`、`git diff --check`。

[第 252 轮 · SE2 对照](docs/results/J210-USB-HOST-252.md) · 机主报告同一套转接头在 SE2 上可工作。J210 当前识别到相机转接头且外电上线，USB 仍只有根集线器。复核 `node tools/check.mjs`、`git diff --check`。

[第 251 轮 · 转接头身份](docs/results/J210-USB-HOST-251.md) · Lightning 身份已重新识别为 USB2 相机转接头，USB 仍只有根集线器。路由已回到 0x00。复核 `node tools/check.mjs`、`git diff --check`。

[第 250 轮 · 连续主机路径](docs/results/J210-USB-HOST-250.md) · 剩余软件步骤已做完，USB 仍为 SE0，接收器未出现。复核 `node tools/check.mjs`、`git diff --check`。

[第 249 轮 · 附件供电](docs/results/J210-USB-HOST-249.md) · rLD6 三步开启码已写入，接收器仍未枚举。供电保持打开。复核 `node tools/check.mjs`、`git diff --check`。

[第 248 轮 · 相机转接头 USB 路由](docs/results/J210-USB-HOST-248.md) · 方向 1 路由已写成 dx=0xa1、acc=0x30。接收器仍未枚举。未写 rLD6。复核 `node tools/check.mjs`、`git diff --check`。

[第 247 轮 · G903 与 Tristar 只读](docs/results/J210-USB-HOST-247.md) · 接收器仍未枚举。i2c3 已启用，Tristar 路由为 0x00。未写 mux，未写 rLD6。复核 `node tools/check.mjs`、`git diff --check`。

[第 246 轮 · 键盘接入后复核](docs/results/J210-USB-HOST-246.md) · 机主确认转接头已接键盘，主机端口仍无连接。rLD6 为功能键，普通读取失败。未写 rLD6。复核 `node tools/check.mjs`、`git diff --check`。

[第 245 轮 · USB Host 切换](docs/results/J210-USB-HOST-245.md) · EHCI/OHCI 已绑定，端口未见设备连接。请确认转接头 USB 口是否接着外设。未写 rLD6。复核 `node tools/check.mjs`、`git diff --check`。

[第 242 轮 · USB 与桌面](docs/results/J210-USB-DESKTOP-242.md) · 键盘未枚举，拔插后双路 SSH 恢复。先核实 T8020 仲裁和 SMC rLD6，再分离 XI2 更新节奏。XPresent 已恢复，测试窗口拖动改善，两模式短测均约 1.86 W。扬声器暂缓。复核 `node tools/check.mjs`、`git diff --check`、`/usr/bin/python3 -B tools/peripherals/test_host_observe.py`。

[第 241 轮 · P0 实测](docs/results/J210-P0-241.md) · 当前会话低延迟读回 16.65 ms，可能撕裂，重登沿用 XPresent。先追踪 SpCl 全零来源，再核对 D2652 与附件策略，主机流编号已确认。复核 `node tools/check.mjs`、`git diff --check`、`/usr/bin/python3 -B tools/full/desktop.py online`（需在线）。无需重启。

[第 240 轮 · 三项实测与复核](docs/results/J210-THREE-240.md) · 内屏区域 GLX 约 66.7 ms，已恢复约 33.3 ms 的 XPresent。先拆分首绘等待与读回，内放待 SpCl 实值和保护，Host 待 DART、附件供电与内核验证。无需重启。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/full/test-xfwm.sh`。

日常桌面使用 `./iphonedock.sh desktop`。该入口引导 `j210-usb-client`，起来后走 Wi-Fi SSH，完成 USB Host，并自动拉起 DisplayLink 外屏。USB SSH 在该入口不可用。[第 311 轮](docs/results/J210-DISPLAYLINK-311.md) · [第 236 轮 · 窗口动画与离线验证](docs/results/J210-MOTION-236.md)记录隔离实验依赖、复核命令和实屏验收边界。

[窗口移动实测](docs/results/J210-DRAG-234.md) · `./iphonedock.sh desktop` 默认 XPresent，保留应用 A12 与 Firefox 兼容设置。上一轮 GLX 整屏读取影响拖动，已改为实验项。

[内屏 GLX 与 Firefox 兼容说明](docs/results/J210-GLX-233.md) · 第 233 轮实验使用 XRender 合成与 A12 GLX 输出，项目浏览器使用 WebGL 1，内放仍未通。

日常桌面用 `./iphonedock.sh desktop`，运行中直接连接，不跑整机压力测试。该入口引导 `j210-usb-client`，USB SSH 不可用，改走本机忽略目录中的 Wi-Fi SSH。桌面检查通过后完成探测前 client 选择、USB Host 和 DisplayLink 外屏。应用 GL 已验证 A12，内放未通。整合后的冷启动未测。[第 311 轮](docs/results/J210-DISPLAYLINK-311.md)

[第 223 轮 OpenCode 命令入口](docs/results/J210-OPENCODE-PATH-223.md) · 桌面终端已能找到 `opencode`。登录未测。

[第 218 轮内置扬声器 P0](docs/results/J210-SPEAKER-P0.md) · 已确认 AppleMAX98728Amp 和左右槽候选。保护未就绪，内放未通过。复核 `sh tools/peripherals/test-max98728.sh`。

[2026-12-18 · J210 性能与硬解离线验证](docs/results/J210-PERFORMANCE.md) · CPU、双路 EGL 对照、视频解码及浏览器掉帧测试已准备。下次先核实固件交接和设备节点。AGX、AVD 和真机性能未验收。

[无线供电测试](docs/results/J210-WIFI-POWER.md) · 正式 `./iphonedock.sh`，调试 `./iphonedock_test.sh` 默认 j210-wifi-power，回退 `./iphonedock_test.sh touch-v2`。**内置 Wi-Fi 已通过 5 GHz 关联、独立 HTTPS、文件校验及 Firefox 实测**。下次复核冷启动自动连接、断线重连和休眠恢复。以下按版本保留历史结果。

[v0.3.8 · 扬声器核查与方向适配](docs/results/J210-AV.md) · 已安装方向判断与手动回退。扬声器、自动旋转、Wi-Fi 尚未在实机打通，GPU 暂缓。

[v0.3.7 · J210 无线总线诊断](docs/results/J210-RADIO.md) · 识别 BCM4377 与端口 2，禁用拓扑离线检查通过。真机未枚举无线网卡。

[v0.3.6 · 触摸启动项与 XFCE 平板界面](docs/results/J210-DESKTOP-INPUT.md) · 新增 ./iphonedock_test.sh touch-v2，镜像回读通过，冷启动待验。已调整软键盘和桌面。

[v0.3.5 离线验证](docs/results/J210-V035.md) · 两个驱动目标在历史 ARM64 基线上编译通过。该轮仅验证编译。

**唯一目标是让这台 iPad mini 5 Wi-Fi 64 GB（J210，A12）原生运行 Linux。** 先从 Mac 通过 USB 网络登录，再让 iPad 内屏运行可操作的 Debian XFCE 桌面。最终目标包括硬件渲染、独立外屏、触控输入和独立启动。

当前版本 **v0.3.8**。真机已识别为 iPad11,1 / J210AP。安装前系统为 iPadOS 26.0.1（23A355）。当前已整盘写入 Debian，再次启动仍需这台 Mac、DFU 和引导板。[设备与验收依据](docs/J210.md) · [接手指南](HANDOFF.md) · [当前阻塞](STATUS.md)

| 里程碑 | 已有证据 | 尚缺的真机证据 |
|---|---|---|
| M1 · 原生 Linux SSH | [内核与 150 个模块已构建](docs/results/T03-J210-LAB.md)，[当日安装记录](docs/results/J210-INSTALL-2026-12-16.md)中 USB 网络 SSH 已登录并完成会话重连。拔插后 USB 设备和串口恢复，主机地址需重新写入后 SSH 才恢复 | DHCP 自动配址和独立启动 |
| M2 · 内屏桌面 | [当日安装记录](docs/results/J210-INSTALL-2026-12-16.md)中内屏 XFCE 已打开终端并刷新窗口。软件渲染，SSH 输入 | 触控、GPU 加速和独立启动 |
| A12 图形与外屏 | [图形源码复核](docs/results/J210-GRAPHICS-FEASIBILITY.md)。真机桌面目前是软件渲染 | GPU 合成、应用加速和独立输出分别实测 |

## 从这里开始

- [接手指南](HANDOFF.md) · [任务清单](TASKS.md) · [路线图](ROADMAP.md) · [当日安装记录](docs/results/J210-INSTALL-2026-12-16.md)
- [研发总计划与 30 项验收](iPhoneDock.md) · [设备数据](compatibility/hardware.json) · [驱动状态](compatibility/drivers.json)
- [上游资料](research/UPSTREAM.md) · [实验报告模板](docs/TEST-REPORT.md) · [辅助板外壳](hardware/RP2350-A1/README.md)
- [变更记录](CHANGELOG.md) · [讨论索引](docs/history/README.md) · [协作规则](AGENTS.md) · [推送规则](docs/PUSH.md)

在仓库根目录使用 Node.js 20+ 执行 `node tools/check.mjs` 离线检查文档、目标机型和审计元数据。检查不会启动设备或验证真机功能。

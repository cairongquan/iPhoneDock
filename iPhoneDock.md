# iPhoneDock · J210 原生 Linux 桌面计划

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

[第 236 轮 · 窗口动画与离线验证](docs/results/J210-MOTION-236.md) · 当前桌面使用 XPresent，应用可使用 A12。隔离合成实验不改变 M2 与驱动矩阵的验收要求。

唯一目标为机主的 **iPad mini 5 Wi-Fi 64 GB**，实机识别为 iPad11,1 / J210AP，芯片 A12（T8020）。[设备档案](docs/J210.md)记录实机系统、来源及证据边界。[旧版方案](docs/history/D79-PLAN.md)仅用于追溯早期设计。

## 先验证什么

| 阶段 | 实验 | 通过条件 |
|---|---|---|
| 启动前 | 复核目标、内核、恢复材料和授权 | 确认机型匹配、可恢复，记录主机或辅助设备依赖 |
| M1 | 最小 Linux 用户空间，通过 USB 网络连接 Mac | SSH 登录、确认 J210 和 Linux 内核、断开后重连。单独记录 USB 拔插结果 |
| M2 | Debian 13 ARM64、XFCE，优先 X11 | iPad 内屏打开终端、执行命令并刷新窗口。记录输入来源和渲染器 |
| 图形 | 固定分辨率与工作负载，对比 CPU 软件渲染与 AGX | 分别证明 GPU 任务、桌面合成和真实应用加速 |
| 日用 | 供电、持久化、外屏、输入及独立启动 | 每项单独留证，按下表验收 |

M1 和 M2 允许外部辅助启动。最终独立冷启动仍需通过第 01 项。M2 可先使用软件渲染和远程输入。虚拟机、iPadOS SSH、串口和远程桌面均不能替代相应真机验收。

## 系统与存储

优先复用[已构建的内核、模块和设备树](docs/results/T03-J210-LAB.md)，先核对恢复环境。默认恢复包禁用 SSH，网络可用性和登录能力要分开记录。首套桌面复用 [Debian 13.8 虚拟机实验](docs/results/v0.3.4/README.md)的软件清单。Ubuntu 暂缓，尚无同机性能对照。

先测 CPU、GPU 和内屏。整盘 Debian 已写入，M1 和 M2 已通过。内部存储如需再次写入或改分区，须单独确认。保留温控和电池保护。当前不执行新的刷写或抹除。

## 三十项日用验收

[机器可读矩阵](compatibility/drivers.json)保留原编号。P0 为日用关键项，P1 为办公体验，P2 为扩展能力。M1、M2 是阶段演示，不能批量提升驱动状态。

| 编号 | 优先级 | 能力 | J210 通过条件 |
|---|---|---|---|
| 01 | P0 | 原生内核 | J210 关机后无需主机或引导板自主进入原生 Linux，保留内核日志、版本及本地 Shell 证据 |
| 02 | P0 | 六核 CPU | 六核上线，负载测试无异常 |
| 03 | P0 | 动态调频 | 空闲、负载和降温时频率变化可观测 |
| 04 | P0 | 内存与 ZRAM | 容量合理，压力测试和内存不足恢复可复现 |
| 05 | P0 | 内置存储 | 先只读验证，经确认后只在测试区写入、校验并重启复查 |
| 06 | P0 | AGX GPU | Mesa 硬件渲染器、GPU 任务执行证据及渲染正确性复测 |
| 07 | P0 | 内屏显示 | DRM/KMS 模式设置、刷新、熄屏恢复 |
| 08 | P0 | 电池监测 | 电量、电压、温度与参考读数一致 |
| 09 | P0 | 持续供电 | 键鼠与外屏工作时插电 8 小时无持续掉电 |
| 10 | P0 | 温控 | 负载下监测温度、降频和恢复，保护机制有效 |
| 11 | P0 | Wi-Fi | 文件传输校验、断线重连、休眠恢复 |
| 12 | P0 | USB Host | iPad作为主机完成设备枚举与反复插拔 |
| 13 | P0 | 外接显示器 | J210 输出独立 1080p 桌面，热插拔后恢复，内屏输入与键鼠共存，注明输出路径 |
| 14 | P1 | 蓝牙 | 键鼠配对、并用、重连 |
| 15 | P1 | USB HID | 键盘组合键、鼠标滚轮及拖动正常 |
| 16 | P1 | USB Hub | 键鼠和存储并用、断电恢复 |
| 17 | P1 | USB 网卡 | DHCP、持续传输、拔插恢复 |
| 18 | P1 | USB 存储 | 测试盘读写、文件校验与安全卸载 |
| 19 | P1 | 内置扬声器 | 保护和音量控制可验证后低音量播放 |
| 20 | P1 | 外接音频 | USB 或蓝牙音频切换与重连 |
| 21 | P1 | 硬件视频解码 | H.264、HEVC 分别核对硬件路径、掉帧和 CPU 负载 |
| 22 | P1 | 硬件视频编码 | 录制或共享桌面，记录硬件路径、延迟和资源占用 |
| 23 | P1 | 休眠唤醒 | 多次恢复网络、显示、输入和存储 |
| 24 | P0 | 触摸屏 | 边缘定位、手势和多点触控 |
| 25 | P2 | 背光 | 亮度调节与熄屏恢复 |
| 26 | P2 | 实体按键 | 电源、音量、Home 普通输入 |
| 27 | P2 | 麦克风 | 录音、回放与会议输入 |
| 28 | P2 | 前摄 | 连续预览、视频采集及会议应用识别 |
| 29 | P2 | 后摄 | 成像、拍照与视频采集，分别验证传感器及 ISP |
| 30 | P2 | 方向传感器 | 旋转与方向锁定，插入底座后外屏方向稳定 |

## A12 图形验证

同芯片设备仅提供对照。先读[图形证据与风险](docs/results/J210-GRAPHICS-FEASIBILITY.md)。同一场景记录分辨率、合成器、帧时间中位数与 P95、CPU 占用、内存余量和温度。无法确认硬件路径时保留未验证。

| 阶段 | 工作 | 证据 |
|---|---|---|
| G1 | 比较 J210 和 N841 的 GPU 描述、电源、内存及固件依赖 | 差异表及上游提交号 |
| G2 | 在 J210 验证 GPU 初始化、固件状态与失败退出 | 初始化日志、温度记录、恢复结果 |
| G3 | 完成最小 GPU 任务并得到正确结果 | 输出校验、完成信号和超时记录 |
| G4 | 接入 Linux DRM 和 Mesa，绘制离屏图形 | 设备节点、驱动名称、渲染结果校验 |
| G5 | 加速桌面合成与真实应用 | 渲染器信息、合成器日志、浏览器图形诊断、帧时间 |
| G6 | 长时运行与恢复 | 负载、温度、内存、挂起及恢复记录 |

在 Linux 实机上按图形环境检查。工具需在测试系统中可用。

~~~sh
uname -a
lscpu
ls -l /dev/dri
eglinfo -B
glxinfo -B
vulkaninfo --summary
~~~

Wayland 优先看 EGL 和合成器，GLX 只代表 X11 或 XWayland 路径。Vulkan 单独记录，首版以 OpenGL ES 3.x 为争取目标。出现 llvmpipe、softpipe 或其他软件渲染时，GPU 项不通过。仅看到设备节点、桌面截图或流畅鼠标也不够。需要同时确认应用选择的驱动、实际 GPU 任务和图形结果。硬件视频编解码独立验证。

**停止投入的条件**：若 J210 无法复现基本启动，先查设备差异。若无法完成 G3，暂缓购买显示硬件及制作最终机箱。若只能软件渲染，保留研究原型，不宣称可以日用。

## 外接显示与输入

先区分内屏、独立外屏、镜像及远程显示。分别记录 Lightning 转接、USB 显示适配器和辅助显示终端的实际信号来源。仅镜像或其他主机出图不能通过第 13 项。内外屏与触控均可用后，再验证本屏键盘、触摸板和组合模式。断开底座应恢复本屏窗口与输入焦点，释放所有按键。

## 日用验收

| 场景 | 建议通过条件 |
|---|---|
| 开机 | 连续 5 次完整关机后自主进入 Linux 桌面，无主机、引导板、底座代启动或换线。记录每次连接条件 |
| 无实体键鼠 | 只接电源和外屏，用 iPad 完成启动终端、中英文输入、窗口切换、拖动及掉线回退 |
| 输出与交互 | 1080p 外屏、键鼠并用，记录刷新率、帧时间、输入延迟及热插拔结果 |
| 办公 | 浏览网页、编辑文档、Git 操作、终端与代码编辑器并行，记录峰值内存、卡顿和异常退出 |
| 多媒体 | 播放高清视频并完成音视频通话，验证前后摄像头、麦克风和音画同步 |
| 供电与稳定性 | 插电办公 8 小时无持续掉电，连续运行 24 小时无崩溃、异常过热或存储错误 |
| 恢复 | 测试网络中断、底座拔插、睡眠唤醒与正常关机，验证文件完整性 |

每轮报告至少包括日期、设备代号、上游与补丁版本、测试条件、预期、实测、证据路径、是否通过、恢复结果和下一项阻塞。缺少实机证据一律保留“未验证”。

[路线与依赖](ROADMAP.md) · [任务清单](TASKS.md) · [报告模板](docs/TEST-REPORT.md)

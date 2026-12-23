# J210 当前状态 · v0.3.8

第 313 轮 · [阶段性封板并同步 GitHub](docs/results/J210-STAGE-FREEZE-313.md)。当前阶段成果准备入库并推送。版本保持 v0.3.8。第 13 项仍为实验会话结论。扬声器 P0 仍阻塞。复核 `node tools/check.mjs`、`git diff --check`。

第 312 轮 · [外屏中文界面和输入法](docs/results/J210-DISPLAYLINK-312.md)。外屏已恢复中文界面和 Fcitx5。OpenCode 汉字可显示。手指输入待确认。第 13 项仍为实验会话结论。复核 `node tools/check.mjs`、`git diff --check`。

第 311 轮 · [封板并整合正式启动命令](docs/results/J210-DISPLAYLINK-311.md)。机主确认缩放、热插拔、充电和扩展屏都正常。正式命令已覆盖 USB Host 和外屏。在线重连通过。整合后的 DFU 冷启动未测。第 13 项仍为实验会话结论。第 9 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 310 轮 · [外屏图标缩放](docs/results/J210-DISPLAYLINK-310.md)。外屏已单独缩小 DPI 和图标。内屏未改。物理观感待机主确认。热插拔未测。第 13 项仍为实验会话部分通过。第 9 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 309 轮 · [HDMI 独立 XFCE 桌面](docs/results/J210-DISPLAYLINK-309.md)。机主确认物理 1080p。外屏截图已是 XFCE 桌面。物理外屏桌面待机主确认。热插拔未测。第 13 项仍为实验会话部分通过。第 9 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 308 轮 · [HDMI 提升到 1080p](docs/results/J210-DISPLAYLINK-308.md)。软件已切到 1920x1080 绿色测试画面。物理显示器待机主确认。独立 XFCE 未测。第 13 项仍为实验会话部分通过。第 9 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 307 轮 · [DL-6950 HDMI 外屏](docs/results/J210-DISPLAYLINK-307.md)。机主确认外接显示器为绿色。HDMI 为 1280x720 第二块 X 屏。独立 1080p XFCE 未测。第 13 项为实验会话部分通过。第 9 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 306 轮 · [DFU 后进入 USB Host](docs/results/J210-USB-HOST-306.md)。USB Host 已发布，接收器已枚举。本会话同时在充电。第 9 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 305 轮 · [DFU 后日常 gpu-dma 充电对照](docs/results/J210-USB-HOST-305.md)。日常入口已充电。当前会话不是 USB Host。第 9 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 304 轮 · [充电口重新插上后只读复核](docs/results/J210-USB-HOST-304.md)。充电口重新插入后，外电仍离线，电池仍放电，Tristar 仍是 `0xe0`。USB 仍枚举。第 9 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 303 轮 · [供电口已插，只读核对充电通路](docs/results/J210-USB-HOST-303.md)。供电口已确认插入。外电仍离线，电池仍放电，Tristar 仍未见 VBUS。USB 仍枚举。第 9 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 302 轮 · [USB 已通，只读核对供电](docs/results/J210-USB-HOST-302.md)。USB 下游已枚举。外电离线，电池放电。第 9 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 301 轮 · [正式桌面入口整合 USB Host](docs/results/J210-USB-HOST-301.md)。`./iphonedock.sh desktop` 已改用 client 选择内核和完整 Host 路径。在线重连通过。整合后的冷启动未测。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/launch/test.sh`。

第 300 轮 · [机主确认滚轮和指针操作](docs/results/J210-USB-HOST-300.md)。接收器和鼠标仍在，机主确认滚轮等操作正常。第 15 项为实验会话部分通过。当前走 Wi-Fi SSH。复核 `node tools/check.mjs`、`git diff --check`。

第 299 轮 · [核对多次拔插记录](docs/results/J210-USB-HOST-299.md)。接收器 4 次断开后均重枚举，当前在线。第 12 项为实验会话通过，日常入口未切换。复核 `node tools/check.mjs`、`git diff --check`。

第 298 轮 · [插回 G903 接收器](docs/results/J210-USB-HOST-298.md)。插回后接收器和 HID 重新出现。一次拔插通过。复核 `node tools/check.mjs`、`git diff --check`。

第 297 轮 · [拔下 G903 接收器](docs/results/J210-USB-HOST-297.md)。接收器和 HID 已消失，转接头 Hub 仍在。client 仍为 4。第 12 项不提升到已验证。复核 `node tools/check.mjs`、`git diff --check`。

第 296 轮 · [发布主机节点并识别 G903 接收器](docs/results/J210-USB-HOST-296.md)。EHCI 枚举到 USB Hub 和 Logitech USB Receiver `046d:c539`，HID 已绑定。第 12 项不提升到已验证。复核 `node tools/check.mjs`、`git diff --check`。

第 289 轮 · [client 选择内核内存启动](docs/results/J210-USB-HOST-289.md)。`j210-usb-client` 已引导。`usbdev` 禁用，EHCI/OHCI 未发布，client 为 1。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/launch/test.sh`。

第 288 轮 · [准备 client 选择内核](docs/results/J210-USB-HOST-288.md)。独立启动项 `j210-usb-client` 已写入并回读。默认项和日常树未变。未启动新内核。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/launch/test.sh`。

第 287 轮 · [转接头识别与 Power ACK](docs/results/J210-USB-HOST-287.md)。识别和握手通过。G903 仍未枚举。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 286 轮 · [打开附件 bm3](docs/results/J210-USB-HOST-286.md)。`bm3` 写入通过。G903 仍未枚举。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 285 轮 · [打开附件供电](docs/results/J210-USB-HOST-285.md)。`rLD6` 请求成功。G903 仍未枚举。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 284 轮 · [按方向写入 USB 路由](docs/results/J210-USB-HOST-284.md)。方向 1 路由回读为 `0xa1` / `0x30`。G903 仍未枚举。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 283 轮 · [启用 i2c3 并只读 Tristar](docs/results/J210-USB-HOST-283.md)。G903 仍未枚举。Tristar 三次读数一致：路由 `0x00`，状态 `0xa0`，修订号 `0x89`。未写供电，未改路由，未改 client。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 282 轮 · [G903 与计划对照](docs/results/J210-USB-HOST-282.md)。接收器已插上，端口仍未连接，无 USB HID。J210 附件电源是 `rLD6`，Tristar 在 i2c3。未写供电，未改 client。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 281 轮 · [插入转接头后只读观察](docs/results/J210-USB-HOST-281.md)。测试树会话仍在。根 Hub 保持，插入转接头后端口仍未连接，下游设备为 0。未写供电，未启用 Tristar。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 280 轮 · [测试 DTB 内存启动](docs/results/J210-USB-HOST-280.md)。`j210-usb-host-dtb` 已引导。EHCI/OHCI 根 Hub 出现，端口未连接，下游设备为 0。当前走 Wi-Fi SSH，USB SSH 不可用。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/launch/test.sh`。

第 279 轮 · [独立启动项已写入](docs/results/J210-USB-HOST-278.md)。`j210-usb-host-dtb` 已安装并回读。默认项和日常 `j210-gpu-dma` 未变。未启动，根 Hub 未验证。下一步先取得 DFU 确认。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/peripherals/build-j210-usb-host-dtb.sh`。

第 277 轮 · [专用 USB Host DTB 测试](docs/results/J210-USB-HOST-277.md)。已按日常 `j210-gpu-dma` 树生成独立测试 DTB。`./iphonedock_test.sh usb-host-dtb` 只核对产物，不安装、不启动。第 274 轮源码树 DTB 不能直接引导。下一步先取得写入启动项和 DFU 确认。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/peripherals/build-j210-usb-host-dtb.sh`。

第 274 轮 · [PHY 与 usb-complex 审查](docs/results/J210-USB-HOST-274.md)。参数 3 不选择设备模式。固定内核不做 client 选择。正式基线 DTB 未变。测试 DTB 已离线生成，未启动，根 Hub 未验证。下一步等设备在身边并确认 Wi-Fi SSH 后，再申请内存启动测试 DTB。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/peripherals/build-j210-host-dtb.sh`。

第 272 轮 · [EHCI/OHCI 离线编译](docs/results/J210-USB-HOST-272.md)。J210 设备树已加入禁用的主机节点并完成 DTB 编译。节点未启用，实机未验证，根 Hub 不会出现。下一步仍不改角色切换，不引导该 DTB。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/peripherals/build-j210-host-dtb.sh`。

第 271 轮 · [t8020 设备树节点](docs/results/J210-USB-HOST-271.md)。固定内核已有 USB 复合总线、PHY、DWC2、USB DART 和 i2c3，没有 EHCI、OHCI 或 Tristar。先核对运行镜像是否仍对应该锁，再按移植计划做内核适配。当前禁用节点草案不可引导。复核 `node tools/check.mjs`、`git diff --check`。

第 270 轮 · [USB Host 移植计划](docs/J210-USB-HOST-PLAN.md) · [操作手册](docs/J210-USB-HOST-RUNBOOK.md) · [主机检查](docs/results/J210-USB-HOST-270.md)。先核对 J210 运行镜像来源与 complex 接口，缺少受控接口则走内核适配。当前禁用节点草案不可引导。复核 `node tools/check.mjs`、`git diff --check`。

[第 269 轮 · A12 主机选择对照](docs/results/J210-USB-HOST-269.md) · 先对照 Linux #559，核对 changeset 生效前的主机选择与回滚。XS 已出 HID，J210 尚未验证，供电路径不同。复核 `node tools/check.mjs`、`git diff --check`。

[第 268 轮 · DL-6950](research/J210-DISPLAYLINK.md) · 先核对坞型号和 USB 2.0 回退。在线运行 `/usr/bin/python3 -B tools/full/desktop.py host-status`，待真实下游枚举与 16 KB 页驱动验证。复核 `node tools/check.mjs`、`git diff --check`。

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

[第 239 轮 · 三项联合推进](docs/results/J210-THREE-239.md) · GPU timeline 触发隔离断言，分段计时仍阻塞；MAX98728 保护实现缺失；J210 Host 审计和禁用节点合并通过，PHY/附件/DMA 链未完成。未安装启动项，无新重启命令。复核 `node tools/check.mjs`、`git diff --check`、`/usr/bin/python3 -B tools/peripherals/test_host_audit.py`。

[第 238 轮 · 启动、动画和桌面文档](docs/results/J210-MOTION-238.md) · desktop 在线 A12/XPresent 通过，区域裁剪两轮约 4.1 ms，嵌套 GL 仍有长帧。先拆分复制耗时，实屏延迟待验。J210 Tristar 在 i2c3，不能照搬 XS Max 总线。内放保持禁用。复核 `node tools/check.mjs`、`git diff --check`、`/usr/bin/python3 -B tools/motion/test_motion.py`。

[第 237 轮 · 完成度与前后摄](docs/results/J210-PROGRESS-CAMERA-237.md) · M1/M2 已通过，整机探针通过率不能代表总体完成度。摄像头有 ISP 移植参考，J210 前后摄仍未出图。保持现有优先级，摄像头先离线核对传感器、ISP 代际和驱动差异。复核 `node tools/check.mjs`、`git diff --check`。

[第 236 轮 · 窗口动画与离线验证](docs/results/J210-MOTION-236.md) · 先在隔离 Linux 目录准备 Wayland 开发依赖并运行 `sh build.sh`，再对照缓存与裁剪。实屏延迟和漏采待验，日常保留 XPresent。MAX98728 保护未齐，保持禁用。复核 `/usr/bin/python3 -B tools/motion/test_motion.py`、`node tools/check.mjs`、`git diff --check`。

[第 234 轮 · 拖动回归](docs/results/J210-DRAG-234.md) · 已回到 XPresent，应用 A12 保留。先在隔离环境消除整屏读取，再对比移动延迟和漏采。内放仍缺保护。复核 `sh tools/full/test-xfwm.sh`、`node tools/check.mjs`、`git diff --check`。

[第 233 轮 · GLX 与 IIS 时钟](docs/results/J210-GLX-233.md) · 实屏 XRender + A12 GLX 16/16，Firefox WebGL 1 六组通过。内放未通，先核实 128 位帧候选和反馈保护。下次自然启动检查 `./iphonedock.sh desktop` 的 GLX 接管。复核 `sh tools/full/test-xfwm.sh`、`node tools/check.mjs`、`git diff --check`。

[第 232 轮 · 日常桌面](docs/results/J210-DESKTOP-232.md) · `./iphonedock.sh desktop` 跳过整机测试。原入口冷启动面板 A12、XPresent 4/4、11 项保留。新入口在线实测，冷启动仅模拟。优先离线核对 MAX98728 保护与校准，再查默认 WebGL 和全局合成。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/launch/test.sh`。

[第 231 轮 · Dock 与 GPU 实测](docs/results/J210-DOCK-231.md) · 恢复 11 项，在线 25/30。下次 `./iphonedock_test.sh gpu-dma` 首登核对 saved_launchers 11 项无缺、面板 A12、XPresent 与 login_overlay 4/4。隔离拷贝未接入全局合成，默认 WebGL 与功放保护仍阻塞。复核 `node tools/check.mjs`、`git diff --check`。

[第 230 轮 · 冷启动与实屏合成](docs/results/J210-XPRESENT-230.md) · 首次面板 GL A12 通过，XPresent 已启用。下次 `./iphonedock_test.sh gpu-dma` 验证合成设置与 login_overlay 4/4。全局 GPU 合成、默认 WebGL、MAX98728 保护仍阻塞。复核 `node tools/check.mjs`、`git diff --check`。

[第 229 轮 · 实机复测](docs/results/J210-GPU-DMA-229.md) · tx1a 配置和修复后的面板 GL 通过。下一次冷启动用 `./iphonedock_test.sh gpu-dma` 验证首次登录自动继承；合成、默认 WebGL 和 MAX98728 保护未通过。勿直接启用合成或试音。复核 `node tools/check.mjs`、`git diff --check`。

[第 228 轮 · GPU 与 MCA DMA](docs/results/J210-GPU-DMA-228.md) · 已撤销保护绕过并恢复原默认配置。下一步按辅助板与 DFU 流程运行 `./iphonedock_test.sh gpu-dma`，核对面板 GL、运行树 tx1a、SIO 44 和保护状态。合成、WebGL 和 MAX98728 保护未通过，勿试音。复核 `node tools/check.mjs`、`git diff --check`。

[第 226–227 轮 · GPU 与内放](docs/results/J210-GPU-AUDIO-227.md) · 暂停实机操作。音频默认项和保护绕过尚未处理，勿直接重启试音。下次先离线核对 full 引导路径，再分项验证默认桌面 GPU 与受保护内放，最终单命令启动。复核 `node tools/check.mjs`、`git diff --check`。

第 224–225 轮 · [DisplayLink 外屏方案](research/J210-DISPLAYLINK.md)仅作候选，未接机。扬声器 P0 优先级不变。外屏先离线核对 A12 Host 控制器、PHY 和附件供电，第 220 轮仅见 peripheral。获准后先验键盘反复插拔，再核对 Debian ARM64 用户态和 EVDI，验证独立 1080p、热插拔及键鼠共存。持续供电另验。复核 `node tools/check.mjs`、`git diff --check`。

[第 223 轮 OpenCode 命令入口](docs/results/J210-OPENCODE-PATH-223.md) · 桌面终端原先找不到 `opencode`。已补 PATH 和系统链接，命令可启动。登录未测。扬声器 P0 仍优先。

[第 221 轮软键盘拼音与 OpenCode](docs/results/J210-IME-OPENCODE-221.md) · 已安装 Fcitx5 拼音，自动测试打出汉字。OpenCode 2.6.6 已安装。手指点按待确认。扬声器 P0 仍优先。

[第 220 轮 USB 键盘只读核对](docs/results/J210-USB-HID-220.md) · 机主已拔出本机并用 Lightning 转 USB 接键盘。运行树只有外设 USB，键盘未枚举。未切换角色、未进 DFU。扬声器 P0 仍优先。

[第 219 轮 USB 只读核对](docs/results/J210-USB-219.md) · 当时 Mac 看不到 USB 设备。第 220 轮机主更正为接键盘，该轮连线结论保留备查。

[第 218 轮内置扬声器 P0](docs/results/J210-SPEAKER-P0.md) · 已确认 AppleMAX98728Amp、16 位寄存器和左右槽候选 0/1。保护未就绪，声卡保持禁用。下一步先补 BCLK、复位实测和 Linux 保护，再考虑绑定。复核 `sh tools/peripherals/test-max98728.sh`、`node tools/check.mjs`。

[第 217 轮内放与帧时间](docs/results/J210-SPEAKER-FRAMES.md) · 实机无声卡，先查 MAX98728 驱动、TDM 和保护。游戏已备份更新，54.54 FPS，真人触摸待验。复核 `/usr/bin/python3 -B tools/peripherals/j210-media-lab.py`、`node tools/check.mjs`。

[第 216 轮面板、小游戏与恢复](docs/results/J210-METER.md) · 已安装，双轮约 40 FPS。下一步对照面板和截图开关查掉帧及触摸，再核对功放、外设与显示。全局加速、默认 WebGL 和硬解未通过。复核 `/usr/bin/python3 -B tools/meter/test_meter.py`、`node tools/check.mjs`。

[第 215 轮实测](docs/results/J210-VAO.md) · USB 已验证，Firefox 位置 1 通过，位置 0 仍失败。先用 `./iphonedock_test.sh online` 复核新增项，再比较同帧双目标。登录桌面、硬解和内放未验收。复核 `node tools/check.mjs`、`/usr/bin/python3 -B tools/full/test_integration.py`。

第 214 轮 · `./iphonedock_test.sh online` 立即显示 USB 进度，连接限时 20 秒，连接失败保留旧结果。先见 DFU，后无 USB，实测 20.08 秒退出 1，未进入硬件测试。下一步在已启动 Debian 上验证 SSH 成功与整机测试衔接，再续第 213 轮。复核 `/usr/bin/python3 -B tools/full/test_full.py`、`node tools/check.mjs`。

[第 213 轮实测与交接](docs/results/J210-XFCE-REBIND.md) · 可见画布重绑及嵌套 XFCE 继承通过，默认网页、登录桌面全局加速、硬解和内放仍阻塞。先跑 `./iphonedock_test.sh online`，再对照 GLES 顶点状态与菜单继承，核对 T8020 固件及功放保护。复核 `node tools/check.mjs`、`/usr/bin/python3 -B tools/full/test_integration.py`。

[前台实测与下一位 Agent 任务](docs/results/J210-PANEL-WEBGL.md) · 内屏工作区、原生 GLES 及 Firefox 离屏合成通过，默认 WebGL 第 3 帧失败。下一步在 `./iphonedock_test.sh online` 基线上单独比较未挂载 DOM 的画布，继续核对 AVD 和功放。复核 `node tools/check.mjs`、`/usr/bin/python3 -B tools/full/test_integration.py`。

[在线整合](docs/results/J210-ONLINE.md) · 已开机用 `./iphonedock_test.sh online`。Xwayland 工作区隔离显示通过，待实屏。下一步对比 Firefox 第 3 帧与 GLES，继续核对 AVD 固件及功放支持。复核 `node tools/check.mjs`、`/usr/bin/python3 -B tools/full/test_integration.py`。

[2026-12-20 · 应用加速与媒体](docs/results/J210-SESSION-MEDIA.md) · A12 GPU 用户入口已装，GLX 连续测试与横屏通过。下一步查 Wayland EGL 静帧、T8020 AVD 固件与双 MAX98728 保护参数。默认 XFCE 不变。复核 `node tools/check.mjs`、`/usr/bin/python3 -B tools/full/test_full.py`。

[2026-12-20 · J210 实机](docs/results/J210-FULL-NATIVE.md) · full 已引导。A12 Vulkan 与六进程 CPU 并发，1536×2048 连续 24 帧及末帧窗口通过。蓝牙已上电，授权安装两包后 A2DP 双向服务已注册，待配对实播。保留软件桌面，下一步查内置声卡和硬解节点、持续负载。复核 `node tools/check.mjs`、`/usr/bin/python3 -B tools/full/test_full.py`。

[2026-12-20 · 整机实验](docs/results/J210-FULL.md) · 已安装独立项，未重启。CPU 双簇达峰，软件整帧通过，旧 AGX 卡死，声卡和硬解缺节点。下次用 `./iphonedock_test.sh full` 自动检查蓝牙及 Vulkan，取代分步 VBO 计划。复核 `node tools/check.mjs`、`sh tools/launch/test.sh`、`/usr/bin/python3 -B tools/full/test_full.py`。

[2026-12-20 · 第三轮 GFX](docs/results/J210-GFX-DRAW.md) · 普通纹理无读回绘制卡 TA。当前停测，下一次干净 GPU 引导查日志后仅测 scene.py --vbo --draw-sync。复核 `node tools/check.mjs`、`python3 -B tools/perf/test_perf.py`。

[2026-12-20 · 第二轮 GFX](docs/results/J210-GFX-SYNC.md) · 清屏同步返回，线性绘制 TA 超时。当前停测，下一次干净 GFX 引导核验日志后仅测 scene.py --draw-sync。复核 `node tools/check.mjs`、`python3 -B tools/perf/test_perf.py`。

[2026-12-20 · GFX 实测](docs/results/J210-GFX-READBACK.md) · 桌面正常，首次清屏读回时 AGX 超时。本次引导停止提交。下次干净 GFX 引导先查日志，再单测 scene.py --clear-sync。复核 `sh tools/launch/test.sh`、`node tools/check.mjs`。

[2026-12-20 · GFX 对照](docs/results/J210-GFX-TEST.md) · 机主确认普通桌面和触摸正常。下一步手动引导 `./iphonedock_test.sh gpu-test`，先查内核超时。回退 wifi-power，旧 gpu 仍暂停。复核 `sh tools/launch/test.sh` 和 `node tools/check.mjs`。

[2026-12-20 · 普通引导复测](docs/results/J210-XORG-1220.md) · glamor 已禁用，软件窗口通过。复核 `grep -Ei "AccelMethod|glamor" /var/log/Xorg.0.log` 和 `node tools/check.mjs`。待机主确认触摸及单独 GFX 对照，旧 gpu 仍暂停。

[2026-12-20 · P0 至 P2](docs/results/J210-P2-1220.md) · Xorg 配置已安装，未重启。下一次允许普通引导时检查 `grep -Ei "AccelMethod|glamor" /var/log/Xorg.0.log` 和 SSH。旧 gpu 仍停用，待验证 AGX 首次派发及 AVD 固件与子窗口。基础复核 `node tools/check.mjs`、`sh tools/launch/test.sh`、`python3 -B tools/perf/test_perf.py`。

[2026-12-20 · 黑屏与硬解](docs/results/J210-AGX-1220.md) · **旧 gpu 入口已暂停**，下方旧启动建议失效。AGX 曾卡死，AVD 缺 T8020 匹配。下一步先验证禁用 Xorg glamor 的普通桌面，再安排 GFX 对照。复核 `sh tools/launch/test.sh`、`python3 tools/perf/test_perf.py` 和 `node tools/check.mjs`。

[2026-12-18 · GPU](docs/results/J210-GPU.md) · `./iphonedock_test.sh gpu` + 日常 XFCE 已恢复。GLES 整屏合成/读回仍未过。

[2026-12-18 · J210 性能与硬解离线验证](docs/results/J210-PERFORMANCE.md) · CPU、双路 EGL 对照、视频解码及浏览器掉帧测试已准备。下次先核实固件交接和设备节点。AGX、AVD 和真机性能未验收。

[无线供电测试](docs/results/J210-WIFI-POWER.md) · 正式 `./iphonedock.sh`，调试 `./iphonedock_test.sh` 默认 j210-wifi-power，回退 `./iphonedock_test.sh touch-v2`。**内置 Wi-Fi 已通过 5 GHz 关联、独立 HTTPS、文件校验及 Firefox 实测**。下次复核冷启动自动连接、断线重连和休眠恢复。以下按版本保留历史结果。

[12 月 18 日实机更新](docs/results/J210-TABLET.md) · 已确认 Home 和锁屏，GTK 收到输入，Firefox 经 USB 上网。优先核实 WLAN 供电和 DART，复查 tools/peripherals/wifi-status.sh。未识别声卡，冷启动待验。

[v0.3.8 · 扬声器核查与方向适配](docs/results/J210-AV.md) · 已安装方向判断与手动回退。扬声器、自动旋转、Wi-Fi 尚未在实机打通，GPU 暂缓。

[v0.3.7 · J210 无线总线诊断](docs/results/J210-RADIO.md) · 识别 BCM4377 与端口 2，禁用拓扑离线检查通过。真机未枚举无线网卡。

[v0.3.6 · 触摸启动项与 XFCE 平板界面](docs/results/J210-DESKTOP-INPUT.md) · 新增 ./iphonedock_test.sh touch-v2，镜像回读通过，冷启动待验。已调整软键盘和桌面。

**最新实机** · [第三版 SMC 与 Z2 复测](docs/results/J210-SMC.md)。机主确认 XFCE 手指触摸可用，Z2 中断从 15 增至 430。当前为临时 9D 模块。下次用 `./iphonedock_test.sh touch-v2` 验证独立项，不自动重启。

[横屏、软键盘与外设](docs/results/J210-DESKTOP-INPUT.md) · XFCE 已横屏，Onboard 窗口已显示。锁屏后切横屏可能需要重新呼出键盘。未枚举 Wi-Fi、蓝牙和声卡。

[双会话与触摸补验](docs/results/J210-DUAL-LAB.md) · 隔离 VM 通过双 XFCE 和 kmod 别名对照。真机先采样 SIO、SPI、SMC，绑定后再测触摸事件。

[v0.3.5 离线验证](docs/results/J210-V035.md) · 两个驱动目标在历史 ARM64 基线上编译通过。该轮仅验证编译。

唯一目标为 iPad mini 5 Wi-Fi 64 GB。**M1 已通过 USB 网络 SSH 登录和会话重连。M2 已通过内屏 XFCE 终端和窗口刷新。拔插后 USB 设备和串口恢复，主机地址需重新写入后 SSH 才恢复。独立启动仍未验收。** 第三版配合临时 9D 模块已确认基本触摸。

| 来源 | 已确认 | 尚不能证明 |
|---|---|---|
| [T02 实机](docs/results/T02-J210.md) | iPad11,1、J210AP、64 GB、安装前系统 26.0.1（23A355），机主已确认备份 | 还原可用性 |
| [T04 iPadOS](docs/results/T04-J210-DOPAMINE.md) | 安装前曾在原系统通过 USB 登录 | 该登录不能代替原生 Linux；现系统已是整盘 Debian |
| [T03 构建](docs/results/T03-J210-LAB.md) | 16 KiB 内核配置、Image.gz、J210 DTB、150 个模块 | 目标设备上全部模块都已加载 |
| [恢复候选](docs/results/PRE-J210.md) | 离线打包、错误机型拒绝、虚拟机 SSH 回环 | 该候选不是当前整盘 Debian 的启动证据 |
| [桌面实验](docs/results/v0.3.4/README.md) | Debian 13.8 ARM64 双核虚拟机运行 XFCE，llvmpipe 软件渲染。四核试验出现过崩溃 | 虚拟机结果不能代替真机；真机 M2 已另在内屏通过软件渲染 |
| [当日安装](docs/results/J210-INSTALL-2026-12-16.md) | 整盘 Debian 已写入并再次启动。M1、M2 通过。拔插后设备侧 USB 恢复 | DHCP 自动配址、GPU、触控、充电和独立启动 |
| [上游资料](research/UPSTREAM.md) | 有 mini 5 启动报告及 J210 设备条目 | 上游条目不能代替本机 GPU、外屏和独立启动证据 |

辅助板已通过 Mac Type-C 只读识别，RP2350、QFN60、4 MB Flash。预装程序的编译目标与商品图品牌不同。整盘安装和再次启动已实际用到引导板 USB 路径。USB 计数已修复。
[离线复核](docs/results/J210-DESKTOP-RECHECK.md)通过 SSH 回环与 XFCE 输入、刷新测试。1120 个 ARM64 文件未发现 16 KiB 加载段对齐告警。真机已运行对应 16 KiB 内核，对齐告警仍以该离线检查为限。

## 当前阻塞与下一步

- [第 313 轮阶段性封板](docs/results/J210-STAGE-FREEZE-313.md)：当前阶段成果入库并推送。扬声器 P0 仍阻塞。整合后的 DFU 冷启动和外屏手指输入未测。
- [第 218 轮扬声器 P0](docs/results/J210-SPEAKER-P0.md)：实机仍无声卡。阻塞是 MAX98728 Linux 驱动、BCLK、复位实测和扬声器保护。未完成前不播放。
- [第 221 轮拼音与 OpenCode](docs/results/J210-IME-OPENCODE-221.md)：Fcitx5 拼音自动测试通过。手指点按软键盘未测。
- [第 223 轮 OpenCode 命令入口](docs/results/J210-OPENCODE-PATH-223.md)：桌面终端已能启动 OpenCode。登录未测。
- GPU 读回、触摸保留和硬解后置，不压过 HDMI 1080p 与扬声器验收。
- 2026-12-17 [触摸首测](docs/results/J210-TOUCH.md)进入 XFCE，SPI 别名未触发自动加载，手工加载后模拟供电超时。已更新同名测试项 j210-touch-test 提前加载模块与固件，下一次启动验证。默认项未变。

Debian 已整盘写入，并曾再次启动到内屏 XFCE。M1 已通过 USB 网络 SSH 登录和会话重连。M2 已通过内屏 XFCE、终端命令和窗口刷新。X11/XFCE 仍为 llvmpipe；GBM/Wayland/labwc 路径已见 G11P。启动仍需 Mac、DFU 和引导板。触控基本可用。HDMI 外屏已是 1080p XFCE 桌面，机主确认缩放和热插拔正常。外屏已恢复中文界面和拼音输入法，手指输入待确认。正式命令已覆盖 USB Host 和外屏，整合后的 DFU 冷启动、单桌面扩展、读回验收、AVD 和独立启动另验。

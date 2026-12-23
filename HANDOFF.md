# J210 接手指南 · v0.3.8

第 313 轮 · [阶段性封板并同步 GitHub](docs/results/J210-STAGE-FREEZE-313.md)。日常入口仍是 `./iphonedock.sh desktop`。本轮只提交并推送可公开文件。项目版本保持 v0.3.8。整合后的 DFU 冷启动、外屏手指输入和扬声器仍未完成。复核 `node tools/check.mjs`、`git diff --check`、`node tools/publish.mjs`。

第 312 轮 · [外屏中文界面和输入法](docs/results/J210-DISPLAYLINK-312.md)。外屏已恢复中文 locale 和 Fcitx5 拼音。OpenCode 汉字可显示。内屏未改。手指输入待确认。不要自动重启。复核 `node tools/check.mjs`、`git diff --check`。

第 311 轮 · [封板并整合正式启动命令](docs/results/J210-DISPLAYLINK-311.md)。机主确认缩放、热插拔、充电和扩展屏都正常。`./iphonedock.sh desktop` 已覆盖 USB Host 和外屏。在线重连通过，双屏配置已收起。整合后的 DFU 冷启动未测。不要自动重启。复核 `node tools/check.mjs`、`git diff --check`、`/usr/bin/python3 -B tools/full/test_desktop.py`、`sh tools/launch/test.sh`。

第 310 轮 · [外屏图标缩放](docs/results/J210-DISPLAYLINK-310.md)。机主确认双 X 屏可用，但外屏图标过大。已只缩小外屏 DPI 和图标。内屏未改。物理观感待机主确认。不要自动重启。复核 `node tools/check.mjs`、`git diff --check`。

第 309 轮 · [HDMI 独立 XFCE 桌面](docs/results/J210-DISPLAYLINK-309.md)。机主确认物理 1080p 绿色。外屏已启动独立 XFCE，截图为 1920x1080 桌面。物理外屏桌面待机主确认。热插拔未测。第 13 项仍为实验会话部分通过。不要自动重启。复核 `node tools/check.mjs`、`git diff --check`。

第 308 轮 · [HDMI 提升到 1080p](docs/results/J210-DISPLAYLINK-308.md)。第二块 X 屏已切到 1920x1080，截图为绿色。物理显示器待机主确认。独立 XFCE 未测。第 13 项仍为实验会话部分通过。不要自动重启。复核 `node tools/check.mjs`、`git diff --check`。

第 307 轮 · [DL-6950 HDMI 外屏](docs/results/J210-DISPLAYLINK-307.md)。机主确认外接显示器为绿色。HDMI 已出 1280x720 第二块 X 屏。独立 1080p XFCE 和热插拔未测。第 13 项为实验会话部分通过。不要自动重启。复核 `node tools/check.mjs`、`git diff --check`。

第 306 轮 · [DFU 后进入 USB Host](docs/results/J210-USB-HOST-306.md)。已引导 `j210-usb-client` 并发布 Host。Hub、图形坞和接收器已枚举，HID 已绑定。外电上线，电池充电，Tristar `0xe3`。不要自动重启。复核 `node tools/check.mjs`、`git diff --check`、`/usr/bin/python3 -B tools/full/test_desktop.py`、`sh tools/launch/test.sh`。

第 305 轮 · [DFU 后日常 gpu-dma 充电对照](docs/results/J210-USB-HOST-305.md)。机主确认 DFU 后已引导日常 `j210-gpu-dma`。外电上线，电池充电，Tristar `0xa3`。USB Host 未发布。不要自动重启。复核 `node tools/check.mjs`、`git diff --check`。

第 304 轮 · [充电口重新插上后只读复核](docs/results/J210-USB-HOST-304.md)。机主说明充电口又插上了。外电仍离线，电池仍放电，Tristar 仍是 `0xe0`。USB 仍枚举。下一对照需先确认 DFU。不要自动重启。复核 `node tools/check.mjs`、`git diff --check`。

第 303 轮 · [供电口已插，只读核对充电通路](docs/results/J210-USB-HOST-303.md)。机主确认供电口已插。外电仍离线，电池仍放电，Tristar 仍是 `0xe0`。USB 仍枚举。未写充电寄存器，未绑定 D2652。不要自动重启。复核 `node tools/check.mjs`、`git diff --check`。

第 302 轮 · [USB 已通，只读核对供电](docs/results/J210-USB-HOST-302.md)。接收器、Hub 和图形坞已枚举。外电离线，电池放电，Tristar 状态 `0xe0`。先确认供电口是否插着充电器。不要自动重启。复核 `node tools/check.mjs`、`git diff --check`。

第 301 轮 · [正式桌面入口整合 USB Host](docs/results/J210-USB-HOST-301.md)。日常命令改为 `./iphonedock.sh desktop`。在线重连通过，当前 Host 仍在。整合后的冷启动未测。不要自动重启。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/launch/test.sh`。

第 300 轮 · [机主确认滚轮和指针操作](docs/results/J210-USB-HOST-300.md)。接收器和鼠标节点仍在，机主确认滚轮等操作正常。第 15 项为实验会话部分通过，键盘组合键未测。当前走 Wi-Fi SSH。不要自动重启。复核 `node tools/check.mjs`、`git diff --check`。

第 299 轮 · [核对多次拔插记录](docs/results/J210-USB-HOST-299.md)。内核日志记录接收器 4 次断开和随后重枚举，当前 `046d:c539` 与 HID 在线。第 12 项提升为实验会话通过，日常入口未切换。复核 `node tools/check.mjs`、`git diff --check`。

第 298 轮 · [插回 G903 接收器](docs/results/J210-USB-HOST-298.md)。插回后 `046d:c539` 和 HID 重新出现。一次拔插通过。复核 `node tools/check.mjs`、`git diff --check`。

第 297 轮 · [拔下 G903 接收器](docs/results/J210-USB-HOST-297.md)。接收器 `046d:c539` 和 HID 已消失，转接头 Hub 仍在。client 仍为 4。第 12 项不提升到已验证。复核 `node tools/check.mjs`、`git diff --check`。

第 296 轮 · [发布主机节点并识别 G903 接收器](docs/results/J210-USB-HOST-296.md)。client 为 4 后发布 EHCI/OHCI。EHCI 枚举到 USB Hub 和 Logitech USB Receiver `046d:c539`，HID 已绑定。第 12 项不提升到已验证。复核 `node tools/check.mjs`、`git diff --check`。

第 295 轮 · [探测前选择 client 4](docs/results/J210-USB-HOST-295.md)。client 从 1 写成 4 并回读。主机节点尚未发布。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 294 轮 · [转接头识别与 Power ACK](docs/results/J210-USB-HOST-294.md)。识别和握手通过。主机节点尚未发布。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 293 轮 · [打开附件 bm3](docs/results/J210-USB-HOST-293.md)。`bm3` 写入通过。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 292 轮 · [打开附件供电](docs/results/J210-USB-HOST-292.md)。`rLD6` 请求成功。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 291 轮 · [按方向 2 写入 USB 路由](docs/results/J210-USB-HOST-291.md)。方向 2 路由回读为 `0x1a` / `0x03`。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 290 轮 · [新内核会话启用 i2c3 并只读 Tristar](docs/results/J210-USB-HOST-290.md)。三次读数一致，状态 `0xe0`，路由 `0x00`。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 289 轮 · [client 选择内核内存启动](docs/results/J210-USB-HOST-289.md)。`j210-usb-client` 已引导。`usbdev` 禁用，EHCI/OHCI 未发布，client 为 1。当前走 Wi-Fi SSH。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/launch/test.sh`。

第 288 轮 · [准备 client 选择内核](docs/results/J210-USB-HOST-288.md)。独立启动项 `j210-usb-client` 已写入并回读。默认项和日常树未变。未启动。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/launch/test.sh`、`sh tools/peripherals/build-j210-usb-client-dtb.sh`。

第 287 轮 · [转接头识别与 Power ACK](docs/results/J210-USB-HOST-287.md)。识别和握手通过。G903 仍未枚举。当前会话主机控制器已按默认 client 探测。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 286 轮 · [打开附件 bm3](docs/results/J210-USB-HOST-286.md)。`bm3` 写入通过。G903 仍未枚举。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 285 轮 · [打开附件供电](docs/results/J210-USB-HOST-285.md)。`rLD6` 请求成功，不能证明实际 VBUS。G903 仍未枚举。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 284 轮 · [按方向写入 USB 路由](docs/results/J210-USB-HOST-284.md)。方向 1 路由回读为 `0xa1` / `0x30`。G903 仍未枚举。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 283 轮 · [启用 i2c3 并只读 Tristar](docs/results/J210-USB-HOST-283.md)。G903 仍未枚举。Tristar 三次读数一致：路由 `0x00`，状态 `0xa0`，修订号 `0x89`。未写供电，未改路由，未改 client。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`。

第 282 轮 · [G903 与计划对照](docs/results/J210-USB-HOST-282.md)。接收器已插上，端口仍未连接，无 USB HID。J210 附件电源是 `rLD6`，Tristar 在 i2c3。未写供电，未改 client。第 12 项不提升。下一步先确认是否只读读取 Tristar。复核 `node tools/check.mjs`、`git diff --check`。

第 281 轮 · [插入转接头后只读观察](docs/results/J210-USB-HOST-281.md)。测试树会话仍在。根 Hub 保持，插入转接头后端口仍未连接，下游设备为 0。未写供电，未启用 Tristar。第 12 项不提升。下一步若继续，先确认是否只读读取 Tristar。复核 `node tools/check.mjs`、`git diff --check`。

第 280 轮 · [测试 DTB 内存启动](docs/results/J210-USB-HOST-280.md)。`j210-usb-host-dtb` 已引导。EHCI/OHCI 根 Hub 出现，端口未连接，下游设备为 0。当前走 Wi-Fi SSH，USB SSH 不可用。第 12 项不提升。回退需 DFU 后改用 `j210-gpu-dma`。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/launch/test.sh`。

第 279 轮 · [独立启动项已写入](docs/results/J210-USB-HOST-278.md)。`j210-usb-host-dtb` 已安装并回读。默认项和日常 `j210-gpu-dma` 未变。未启动，根 Hub 未验证。下一步先取得 DFU 确认，再改专用命令为真正引导。观察走 Wi-Fi SSH。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/peripherals/build-j210-usb-host-dtb.sh`。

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

[2026-12-18 · GPU](docs/results/J210-GPU.md) · 启动：`./iphonedock_test.sh gpu`（GFX）。日常桌面已恢复 **XFCE**。乱会话时：`sh tools/gpu/install-desktop.sh`。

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

只推进机主的 iPad mini 5 Wi-Fi 64 GB（iPad11,1 / J210AP，A12）。[设备记录](docs/J210.md)已确认身份。先读 [协作规则](AGENTS.md)、[最新讨论](docs/history/README.md)、[状态](STATUS.md)和[任务](TASKS.md)。

## 新克隆先做离线检查

在仓库根目录使用 Git 和 Node.js 20+。基础检查无需上游缓存、外部服务或连接 iPad。

~~~sh
git status --short --branch
git log -1 --oneline --decorate
node tools/check.mjs
~~~

新克隆可以完成上述离线检查。真机 SSH、凭据和修补安装器只存在于做过安装的那台 Mac 的忽略目录，不会随仓库一起到来。

## 当前实机状态

- 唯一目标仍是这台 J210。机主已授权并完成整盘 Debian 安装。iPadOS 已被替换。
- 恢复路径仍是 DFU 后用 Finder/iTunes 还原。若 Mac 弹出更新或还原对话框，请机主点取消。
- 已安装 Debian 不会自己开机。每次重新启动仍需这台 Mac、DFU 和 usbliter8 引导板。
- M1 已通过 USB 网络 SSH 登录和会话重连。拔插后已安装 Debian、串口和 USB 网卡会重新出现；主机地址不会自动恢复，写入静态地址后 SSH 才恢复。该项记为部分通过。
- M2 已通过。内屏运行 Debian 13 ARM64 XFCE，终端可执行命令，窗口每秒刷新。分辨率 1536x2048，modesetting，软件 GL。输入来源为 Mac 经 USB 网络的 SSH。触控不可用。
- 第 262 轮重启后：Wi-Fi SSH 可达。运行期主机模块已消失，DWC2 gadget 为 `not attached`，USB 总线为空。外电离线，电池放电。当前不是 host。
- 线应继续连着这台 Mac。主机 DHCP 经常配不好 USB 网卡，Mac 侧会停在链路本地地址。该静态地址只在当前会话有效。
- 登录账户、口令和设备标识只放忽略目录 `diagnostics/`。修补安装器也只放忽略目录。官方 `~/.local/bin/orchard` 保持未改。
- 当日过程见 [安装记录](docs/results/J210-INSTALL-2026-12-16.md)。历史审计和旧报告不改写。

## 接手顺序

1. 先完成离线检查，再看 Git 状态。保留机主未提交修改。
2. 明确本轮是纯软件、主机测试，还是实机操作。首次接机只读。
3. 涉及 DFU、刷写、分区、持久化修改、电源硬件和不可逆操作时，先列明目标、恢复路径和数据风险，取得机主明确确认。不得绕开电池和温度保护。无人值守只做离线工作。
4. 只读核对当前连接后，再决定是否恢复 SSH。SSH 不通时先查 USB 网卡地址，不要先拔线或进 DFU。
5. 每轮按 [报告模板](docs/TEST-REPORT.md) 记录结果，并同步本页、STATUS、TASKS 和讨论索引。驱动状态提升必须关联脱敏证据。

## 只读核对当前连接

1. 用 Orchard 查看设备。已安装系统应显示 Linux、已安装、产品名 Debian。
2. 查看 Mac 上对应的 USB 网卡。若只有链路本地地址，SSH 会失败。恢复登录前需要本机管理员授权写入静态地址，然后再 ping 和密钥 SSH。
3. 串口出现登录提示，只证明控制台还在，不计入 M1。
4. 若 Mac 只看到引导板、看不到已安装 Debian，先请机主报告屏幕和线缆，再决定是否只做一次 USB 重插。不要在未确认时进 DFU。

## 重新启动已安装 Debian

仅在机主确认后进行。确认内容至少包括：目标是重新启动已安装 Debian，恢复路径仍是 DFU 后用 Finder/iTunes 还原，数据风险是当前系统可能暂时起不来，以及 Finder 还原会抹掉现有 Debian。未确认前只做只读核对，不进 DFU，不发送启动命令。

这台 iPad 不会自己开机进入 Debian。按键重启、拔插 USB、只接 Mac，都不能代替下面的完整启动链。官方 `~/.local/bin/orchard` 保持未改。实际启动用忽略目录里的修补启动器 `diagnostics/orchard-patched/orchard`。官方 0.4.20 曾把 Mac 掉线码当成启动失败，并在修补 iBoot 起来之前就结束等待。

### 先判断现在该不该启动

1. 运行 `orchard devices` 和 USB 枚举。已安装 Debian 在跑时，应看到 Linux、已安装、产品名 Debian，串口通常是 `/dev/cu.usbmodem*` 之一。
2. 若 Debian 已在跑，不要启动。先恢复 SSH。直接 `orchard launch` 会因系统已在运行而立即退出。
3. 若 Mac 什么都没枚举到，先请机主报告屏幕、线缆和引导板是否接着。不要连续盲按，也不要先重装。
4. 若只看到引导板，说明 iPad 当前不在 Mac 的数据通路上。先确认 iPad 是否已接回 Mac。
5. 若看到未完成入口的 DFU，先做引导板入口，不要直接发送启动命令。

### 完整步骤

1. **接线准备。** 引导板 Type-C 接到这台 Mac。iPad 先用数据线接到这台 Mac。引导板 USB-A 先空着。若 Mac 弹出更新或还原，点取消。
2. **启动修补启动器并等待。** 已安装系统如果还在或刚掉线，使用：
   `diagnostics/orchard-patched/orchard launch --entry debian-22a31a18-7.3.0-rc1-orchard-apple-16k --wait 0 --log diagnostics/j210-install/launch-relaunch.log`
   `--wait 0` 表示一直等 DFU。原始日志只留在忽略目录。
3. **在 Mac 上进入全黑 DFU。** mini 5 有 Home 键。iPad 先接在这台 Mac 上，不要先接引导板。同时按住 Home 和顶部电源键约 10 秒，松开电源键，继续按住 Home 约 10 秒。成功时屏幕保持全黑。出现 Apple 标志、恢复模式线缆画面或亮着的背光，都还不是 DFU。若当前已经停在恢复模式，仍用同一套按键；若仍回到恢复画面，先拔线，按住 Home 再插回 Mac，继续按住 Home 约 10 到 15 秒。按键计时可用 `tools/j210-dfu-timer.sh`，备用插线计时加 `--plug`。脚本只报时，不向设备发送命令。`orchard devices` 应显示 DFU。未完成入口的 DFU 还不能启动。
4. **做引导板入口。** 屏幕保持全黑。从 Mac 拔下 iPad，接到引导板 USB-A，等待几秒。紫色常亮不能当作入口成功。成功后把 iPad 接回这台 Mac。Mac 应看到已完成入口的 pwned DFU。启动器界面若仍提示等待 iPadOS、Trust 或 Apple 标志，不要照做。整盘后不会再回到 iPadOS。
5. **让启动器走完已验证启动链。** 看到 pwned DFU 后，修补启动器应依次准备并发送修补 iBSS、等待修补 iBoot、发送设备树和 m1n1，再送出上述 Debian 启动命令。成功标志是日志出现该 entry 的 start command sent，并且随后 USB 产品回到 Debian。大约 20 秒后复查 `orchard devices`。
6. **恢复主机 USB 网络和 SSH。** Debian 起来后，Mac 上对应 USB 网卡常常停在链路本地地址。需要本机管理员授权，把该网卡写成 `172.16.42.2/30`。设备端保持 `172.16.42.1/30`。然后再 ping 和密钥 SSH。串口登录提示只证明控制台还在。登录账户和口令只在忽略目录，不写进仓库。
7. **确认桌面。** SSH 可用后，核对 XFCE 会话是否仍在。M2 已通过，但重新启动后仍要再看内屏是否回到桌面。触控仍然不可用，操作继续走 SSH。

### 已经踩过的坑

- 未完成入口就启动，会反复失败。先确认 pwned DFU。
- 启动器提示 “Hold the Home and power buttons until the Apple logo appears” 时，整盘后不要按这个提示去等 Apple 标志。
- 2026-12-17 有一次 pwned DFU 启动在 m1n1 代理超时处停下，没有送出 Debian 启动命令。随后设备停在 m1n1 代理，再次 launch 仍超时，之后 Mac 不再枚举到设备。遇到这种情况，先停下来核对屏幕和接线，再在确认后从全黑 DFU 重做入口。不要把它写成系统盘已被清空。
- 若启动器提示 ChatGPT 或其他程序占用 iPad，先停掉占用 USB 的会话，再重试。
- 主机 DHCP 经常配不好 USB 网卡。链路本地地址不能当成网络已恢复。

## 下一项工作

- [第 313 轮阶段性封板](docs/results/J210-STAGE-FREEZE-313.md)：仓库可公开文件应已推到 GitHub。新克隆先跑基础检查。设备侧下一步仍是机主自行 DFU 后运行 `./iphonedock.sh desktop`，并确认外屏中文和拼音。
- [第 312 轮外屏中文](docs/results/J210-DISPLAYLINK-312.md)：外屏已恢复中文和拼音输入法。先请机主确认外屏显示和输入。当前会话不要自动重启。
- [第 311 轮封板](docs/results/J210-DISPLAYLINK-311.md)：正式命令已覆盖 USB Host 和外屏。在线重连通过。整合后的 DFU 冷启动未测。机主下次自行 DFU 后只运行 `./iphonedock.sh desktop`。
- [第 218 轮扬声器 P0](docs/results/J210-SPEAKER-P0.md)：保护、BCLK 和复位实测未完成前，保持 I²C2、功放和声卡禁用，不设置 `unsafe_speakers`。
- [第 221 轮拼音与 OpenCode](docs/results/J210-IME-OPENCODE-221.md)：拼音自动测试已通过。下一步请机主用软键盘手指点按确认。
- [第 223 轮 OpenCode 命令入口](docs/results/J210-OPENCODE-PATH-223.md)：桌面终端已能找到 `opencode`。登录和实际编程会话未测。

1. 当前会话保持。先不要自动重启。先请机主确认外屏已是中文，并能用拼音输入。
2. 若机主已自行 DFU 并运行正式命令，先只读确认 SSH、USB Host、HDMI 1920x1080、外屏中文 XFCE 和 Fcitx5。
3. 不要改默认启动项，不要写充电寄存器，不要把 DisplayLink 专有用户态放进仓库。不要把外屏缩放改动写回内屏配置。
4. 第 13 项不要写成已验收。第 9 项 8 小时供电未测。键盘组合键仍未测。单桌面跨屏拖动未做。
5. 项目版本保持 v0.3.8，除非机主要求提升。Wi-Fi 地址只放在忽略目录，不要写入仓库。

## 不要做

- 不要把虚拟机、软件渲染、串口控制台、iPadOS SSH 或远程桌面写成 J210 已具备的原生能力。
- 不要宣称 GPU、触控、充电、Wi-Fi 或独立启动已经通过。
- 不要提交凭据、设备标识、原始日志、照片、固件、镜像、修补安装器源码或机主目录里的其他文件。
- 不要改写历史审计和旧版实测报告。新结论另存。

每轮用[报告模板](docs/TEST-REPORT.md)记录结果，更新状态与任务。历史报告不改写。涉及版本或发布时按[推送规则](docs/PUSH.md)处理。

# 变更记录

第 313 轮 · [阶段性封板并同步 GitHub](docs/results/J210-STAGE-FREEZE-313.md)。归档 USB Host、DisplayLink 外屏和正式启动入口。版本保持 v0.3.8。诊断数据和专有用户态不入库。复核 `node tools/check.mjs`、`git diff --check`。

第 312 轮 · [外屏中文界面和输入法](docs/results/J210-DISPLAYLINK-312.md)。外屏独立会话补上中文 locale 和 Fcitx5。OpenCode 汉字可显示。内屏未改。复核 `node tools/check.mjs`、`git diff --check`。

第 311 轮 · [封板并整合正式启动命令](docs/results/J210-DISPLAYLINK-311.md)。`./iphonedock.sh desktop` 在 USB Host 之后自动拉起 DisplayLink 外屏。在线重连通过。双屏配置在成功后收起。整合后的 DFU 冷启动未测。复核 `node tools/check.mjs`、`git diff --check`。

第 310 轮 · [外屏图标缩放](docs/results/J210-DISPLAYLINK-310.md)。外屏单独改用 DPI 96 和较小图标、面板。内屏平板缩放未改。物理观感待机主确认。复核 `node tools/check.mjs`、`git diff --check`。

第 309 轮 · [HDMI 独立 XFCE 桌面](docs/results/J210-DISPLAYLINK-309.md)。机主确认物理 1080p。外屏启动独立 XFCE，截图为 1920x1080 桌面。物理外屏桌面待机主确认。热插拔未测。第 13 项不提升到已验收。复核 `node tools/check.mjs`、`git diff --check`。

第 308 轮 · [HDMI 提升到 1080p](docs/results/J210-DISPLAYLINK-308.md)。第二块 X 屏从 1280x720 切到 1920x1080，截图仍为绿色。物理显示器待机主确认。独立 XFCE 未测。第 13 项不提升到已验收。复核 `node tools/check.mjs`、`git diff --check`。

第 307 轮 · [DL-6950 HDMI 外屏](docs/results/J210-DISPLAYLINK-307.md)。EVDI 1.15.1 与 DisplayLink 用户态接到第二块 X 屏。机主确认 1280x720 绿色画面。独立 1080p XFCE 未测。第 13 项为实验会话部分通过。复核 `node tools/check.mjs`、`git diff --check`。

第 306 轮 · [DFU 后进入 USB Host](docs/results/J210-USB-HOST-306.md)。正式入口冷启动后发布 Host，下游已枚举。本会话同时充电。Host 脚本补上 `i2c-dev`。复核 `node tools/check.mjs`、`git diff --check`。

第 305 轮 · [DFU 后日常 gpu-dma 充电对照](docs/results/J210-USB-HOST-305.md)。日常入口外电上线，电池充电。USB Host 未发布。复核 `node tools/check.mjs`、`git diff --check`。

第 304 轮 · [充电口重新插上后只读复核](docs/results/J210-USB-HOST-304.md)。重新插入后外电仍离线，Tristar 仍是 `0xe0`。未写充电寄存器。复核 `node tools/check.mjs`、`git diff --check`。

第 303 轮 · [供电口已插，只读核对充电通路](docs/results/J210-USB-HOST-303.md)。供电口已确认插入后，外电仍离线，Tristar 仍是 `0xe0`。未写充电寄存器。复核 `node tools/check.mjs`、`git diff --check`。

第 302 轮 · [USB 已通，只读核对供电](docs/results/J210-USB-HOST-302.md)。USB 下游已枚举。外电离线，电池放电，Tristar 未见 VBUS。未改供电寄存器。复核 `node tools/check.mjs`、`git diff --check`。

第 301 轮 · [正式桌面入口整合 USB Host](docs/results/J210-USB-HOST-301.md)。`./iphonedock.sh desktop` 改为引导 `j210-usb-client` 并完成探测前 client 选择和主机节点发布。在线重连通过。整合后的冷启动未测。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/launch/test.sh`。

第 300 轮 · [机主确认滚轮和指针操作](docs/results/J210-USB-HOST-300.md)。机主确认滚轮等操作正常。第 15 项为实验会话部分通过，键盘组合键未测。复核 `node tools/check.mjs`、`git diff --check`。

第 299 轮 · [核对多次拔插记录](docs/results/J210-USB-HOST-299.md)。内核日志确认接收器 4 次拔插后重枚举。第 12 项提升为实验会话通过，日常入口未切换。复核 `node tools/check.mjs`、`git diff --check`。

第 298 轮 · [插回 G903 接收器](docs/results/J210-USB-HOST-298.md)。插回后接收器和 HID 重新出现。一次拔插通过。复核 `node tools/check.mjs`、`git diff --check`。

第 297 轮 · [拔下 G903 接收器](docs/results/J210-USB-HOST-297.md)。拔下后接收器和 HID 消失，Hub 仍在。第 12 项不提升到已验证。复核 `node tools/check.mjs`、`git diff --check`。

第 296 轮 · [发布主机节点并识别 G903 接收器](docs/results/J210-USB-HOST-296.md)。探测前选择 client 4 后发布主机节点。EHCI 枚举到 Hub 和 Logitech USB Receiver。第 12 项不提升到已验证。复核 `node tools/check.mjs`、`git diff --check`。

第 289 轮 · [client 选择内核内存启动](docs/results/J210-USB-HOST-289.md)。`j210-usb-client` 已引导。延迟主机树生效，client 为 1。改正了 client 接口路径。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/launch/test.sh`。

第 288 轮 · [准备 client 选择内核](docs/results/J210-USB-HOST-288.md)。写入独立启动项 `j210-usb-client`，并增加专用启动命令。默认项和日常树未变。第 12 项不提升。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/launch/test.sh`。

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

[第 236 轮 · 窗口动画与离线验证](docs/results/J210-MOTION-236.md) · 补齐第 218–223 轮报告和 MAX98728 审计，收录第 235 轮图层缓存、动画采样与嵌套 Weston 配置。42 项 Python 测试通过，未复测实机。版本保持 v0.3.8。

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

[2026-12-18 · GPU](docs/results/J210-GPU.md) · `./iphonedock_test.sh gpu`；日常桌面改回 XFCE。labwc 仅作试验；GLES 整屏仍黑。

[2026-12-18 · J210 性能与硬解离线验证](docs/results/J210-PERFORMANCE.md) · CPU、双路 EGL 对照、视频解码及浏览器掉帧测试已准备。下次先核实固件交接和设备节点。AGX、AVD 和真机性能未验收。

[无线供电测试](docs/results/J210-WIFI-POWER.md) · 正式 `./iphonedock.sh`，调试 `./iphonedock_test.sh` 默认 j210-wifi-power，回退 `./iphonedock_test.sh touch-v2`。**内置 Wi-Fi 已通过 5 GHz 关联、独立 HTTPS、文件校验及 Firefox 实测**。下次复核冷启动自动连接、断线重连和休眠恢复。以下按版本保留历史结果。

[12 月 18 日实机更新](docs/results/J210-TABLET.md) · 已确认 Home 和锁屏，GTK 收到输入，Firefox 经 USB 上网。优先核实 WLAN 供电和 DART，复查 tools/peripherals/wifi-status.sh。未识别声卡，冷启动待验。

**最新实机** · [第三版 SMC 与 Z2 复测](docs/results/J210-SMC.md)。机主确认 XFCE 手指触摸可用，Z2 中断从 15 增至 430。当前为临时 9D 模块。下次用 `./iphonedock_test.sh touch-v2` 验证独立项，不自动重启。

[横屏、软键盘与外设](docs/results/J210-DESKTOP-INPUT.md) · XFCE 已横屏，Onboard 窗口已显示。锁屏后切横屏可能需要重新呼出键盘。未枚举 Wi-Fi、蓝牙和声卡。

### v0.3.6 随附离线补验

- [双会话与触摸补验](docs/results/J210-DUAL-LAB.md) · 隔离 VM 通过双 XFCE 和 kmod 别名对照。真机先采样 SIO、SPI、SMC，绑定后再测触摸事件。

## v0.3.8 · 2026-12-17 · 扬声器核查与方向适配

[v0.3.8 · 扬声器核查与方向适配](docs/results/J210-AV.md) · 已安装方向判断与手动回退。扬声器、自动旋转、Wi-Fi 尚未在实机打通，GPU 暂缓。

## v0.3.7 · 2026-12-17 · J210 无线总线诊断

[v0.3.7 · J210 无线总线诊断](docs/results/J210-RADIO.md) · 识别 BCM4377 与端口 2，禁用拓扑离线检查通过。真机未枚举无线网卡。

## v0.3.6 · 2026-12-17 · 触摸启动项与 XFCE 平板界面

[v0.3.6 · 触摸启动项与 XFCE 平板界面](docs/results/J210-DESKTOP-INPUT.md) · 新增 ./iphonedock_test.sh touch-v2，镜像回读通过，冷启动待验。已调整软键盘和桌面。

## v0.3.5 · 2026-12-17 · J210 触摸与 SMC 诊断

- [v0.3.5 离线验证](docs/results/J210-V035.md) · 两个驱动目标在历史 ARM64 基线上编译通过。该轮仅验证编译。

- [SMC 调查](docs/results/J210-SMC.md)与触摸优先。首版供电初始化超时，第二版待测。先运行 `sh tools/touch/test-smc.sh` 和 `sh tools/touch/test-touch.sh`。真机在线后按报告联合采样，先保持第二版不变。尚未验证手指输入。
- 2026-12-17 [触摸首测](docs/results/J210-TOUCH.md)进入 XFCE，SPI 别名未触发自动加载，手工加载后模拟供电超时。已更新同名测试项 j210-touch-test 提前加载模块与固件，下一次启动验证。默认项未变。
- 记录 J210 整盘 Debian 再次启动。USB 网络 SSH 登录和会话重连通过，M1 通过。
- 开始 M2。已安装系统原先没有桌面软件。桌面安装的 SSH 会话超时后，登录通道一度中断。重新启动后 SSH 恢复。内屏 XFCE 打开终端并每秒刷新窗口。M2 通过。软件渲染，输入来源为 SSH。触控不可用。
- 机主拔插 USB 后，已安装 Debian、串口和 USB 网卡恢复。主机地址没有自动恢复。重新写入静态地址后 SSH 登录和重连成功。
- 整理接手文档。写明当前实机状态、只读核对、重新启动条件和下一任事先做 GPU 对照。
- 新增 J210 DFU 按键计时脚本。只提示何时按下和松开，不向设备发送命令。
- 在 Debian XFCE 虚拟机中新增 16 KiB ELF 加载段对齐筛查与四项回归测试。
- 修复 macOS USB 设备树未读取属性导致的漏报，增加实板计数回归测试。
- 将研发和验收范围限定为机主的 iPad mini 5 Wi-Fi（J210），移除其他平板备选路线。设备能力状态不变。
- 统一首页、设备档案、任务与日用验收矩阵。M1 优先原生 Linux SSH，M2 采用 Debian ARM64 XFCE。保留原方案和历史实测。
- 硬件清单顶层字段改为 J210，旧字段移至 historicalTargets.D79。检查脚本校验目标、实测身份、驱动条目和交接文档。

## v0.3.4 · 2026-12-15 · A12 显示和桌面实验

- [源码研究与实测](docs/results/v0.3.4/README.md) 对比 AGX G11P、H11P、设备树、Mesa 和实际构建产物。
- 新增 Debian ARM64 隔离启动与 XFCE 回归脚本，保存截图和包清单。2 核 VM 通过，4 核出现一次内核崩溃。未变更 J210 真机验收状态。

## v0.3.3 · 2026-12-15 · 到板前软件验证

- [PRE-01 至 06](docs/results/PRE-J210.md) 新增 Pico 2 示例、只读 USB 检查和脱敏报告。
- 移除串口管理员命令行，候选默认关闭 SSH。修复构建审计目录，增加 ELF 对齐和 SSH 服务重启回归。

## v0.3.2 · 2026-12-14 · 引导入口、恢复审计与 USB 候选

- [引导与恢复报告](docs/results/T04-J210.md)固定上游资料，明确 RP2350 外部入口和系统内越狱的证据边界。
- 生成可重复的 USB 诊断 initramfs，归档检查与非 J210 拒绝测试通过。模块依赖诊断显示构建元数据缺失，完整恢复包和真机 SSH 仍待验证。

## v0.3.1 · 2026-12-14 · J210 内核与 ARM64 实验环境

- [ARM64 构建实验](docs/results/T03-J210-LAB.md)增加离线工具链、跨平台 DTB 复核、内存镜像和隔离 SSH 回环测试。已校验完整源码、默认配置、Kbuild DTB、Image.gz 与 150 个模块。保留显示节点和 PowerVR 原型告警。实机 M1 仍待验证。
- [T02 首次真机核对](docs/results/T02-J210.md)通过，目标为 J210AP、iPadOS 26.0.1（23A355）。仅验证正常系统连接。

## v0.3.0 · 2026-12-14 · J210 源码审计与设备树验证

- [v0.3.0 J210 审计](docs/audits/v0.3.0/README.md) · [构建过程](docs/audits/v0.3.0/PROCESS.md) · 独立 DTB 已复现，完整内核与恢复环境待构建。现在可安排 T02 只读核对，原生启动和 SSH 尚未实测。
- 新增 37 份输入哈希、独立构建与隔离回归。保留显示节点地址告警。完整源码下载遇限流，Git 拉取无进展，未接机。

## v0.2.1 · 2026-12-14 · iPad mini 5 Wi-Fi 与研发计划 v0.5

- 新增 [J210 验证计划](docs/J210.md)，将机主报告和预期机型分开记录。硬件清单新增 j210 对象，原顶层 expected、reported、verified 和 measurements 仅对应 D79。
- 同步 M1 SSH 重连、M2 内屏桌面验收与交接顺序。保留 SE2 审计与构建证据。本轮未接机、未构建 J210 镜像。

## v0.2.0 · 2026-12-14 · 首个 D79 设备树构建

- 新增[D79 设备树构建记录](docs/results/T03-D79.md)、15 份补充输入哈希、主机工具准备和离线回归测试。
- 现有 AGX 驱动限定 A12 计算。完整 Linux 内核与模块仍待构建，独立启动未通过，未接机。

## v0.1.5 · 2026-12-14 · 初代 Zero W 角色评估

- 新增[初代 Zero W 评估](research/ZERO-W.md)和 T05 验证步骤，保留独立冷启动要求，未部署或调整实机验收状态。

## v0.1.4 · 2026-12-14 · D79 冷启动调研与研发计划 v0.4

- 新增[D79 独立冷启动调研](research/BOOT-D79.md)，复核 Apple 启动与恢复文档及七个 GitHub 仓库，区分存储、原生运行和自主冷启动。
- 收紧 P0 第 01 项及连续五次开机验收。T04 留在阻塞状态，T03 可并行。未联网操作手机、未刷写，实机仍为 0/30。

## v0.1.3 · 2026-12-14 · GitHub 推送规则

- [发布流程](docs/PUSH.md) 支持默认预检、显式原子推送、全量标签核对和失败后安全重试。
- 增加隔离的本地 Git 回归测试。未改变内核、驱动或设备验收状态。

## v0.1.2 · 2026-12-14 · 对话与变更留痕

- 新增[对话与改动记录](docs/history/README.md)、本地追加工具、Codex 项目钩子和手动补记流程。GitHub 仅保留脱敏摘要。
- 已回填项目讨论与既有提交。钩子需要客户端信任，实际事件覆盖仍需逐轮核对。

## v0.1.1 · 2026-12-14 · Agent 交接

- 新增 [接手指南](HANDOFF.md)，同步计划、任务与状态，列明 T03 交付标准和实机边界。
- 支持按固定提交恢复审计样本，校验 SHA-256，保留已有修改。基础检查可在新克隆离线运行。
- 保留 v0.1 原始证据及标签。未新增驱动、镜像或实机验证。

## v0.1 · 2026-12-14 · D79 源码审计

- [审计报告](docs/audits/v0.1/README.md) 与 [复核记录](docs/audits/v0.1/PROCESS.md) 覆盖四个固定提交、两种板型和 30 个源文件。
- 新增离线证据检查和强制版本提交、标签及远端验证规则。未生成镜像，未进行 SE2 实测。

## 2026-12-14 · 仓库初始化

- 总计划 v0.1 汇总三十项驱动、原生系统和插拔底座目标。
- v0.2 引入手机横置控制面板、五种模式、触控升为 P0、插拔回退与阶段预算。
- v0.3 整合 GitHub 调研、A13 GPU 空任务进展、源文件索引、AI 协作与测试矩阵。项目研发阶段仍为 v0.1。

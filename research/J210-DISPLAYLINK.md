# J210 通过 DisplayLink 外接显示器

**结论：保留为单屏候选，暂缓采购。** 目标是让 iPad mini 5 Wi-Fi（J210，A12）上的 Debian ARM64 XFCE 输出独立 1080p 桌面，内屏继续承担输入。照片可见 StarTech 和 DisplayLink 4K 标识，无法确认型号、芯片或 USB 2.0 回退能力。双 4K 不作为验收目标。

## 为什么先查 USB 主机

DisplayLink 通过 USB 数据传送桌面更新，由扩展坞输出 HDMI 或 DP。纯 USB 显示路径无需依赖 DP Alt Mode。混合扩展坞要逐个确认端口走哪条路径。图形渲染仍由 J210 承担。

[第 220 轮只读实测](../docs/results/J210-USB-HID-220.md)中，运行树仅启用 peripheral，USB 主机总线为空，键盘未枚举。Wi-Fi SSH 可用，可作为后续调试通道。转接头型号和键盘供电未确认。没有测试扩展坞。

## 选型和验证顺序

1. 离线对照 [A12 Host 研究](https://github.com/OrchardLinux/orchard/blob/main/docs/bring-up/usb-host-a12.md)和本机设备树，列出 EHCI/OHCI、PHY、时钟、复位、Lightning 附件识别和供电缺口。实机切换前说明风险及恢复路径，取得确认。
2. 先接键盘，验证反复插拔后能枚举并输入，记录实际协商速率。再单独验证自供电 Hub。扩展坞有电不代表 iPad 在充电。
3. 按铭牌、VID/PID 和芯片选型。先查 DL-165、DL-195 与目标内核 DRM udl 的匹配及输出模式，参考 [Linux 早期 USB 显示驱动说明](https://www.kernel.org/doc/html/latest/fb/udlfb.html)。现代 DL-6950 类设备另查 [EVDI](https://github.com/DisplayLink/evdi) 和 [Synaptics 用户态驱动](https://www.synaptics.com/products/displaylink-graphics/downloads/ubuntu) 对 Debian ARM64、Orchard 16 KB 页内核的支持。模块编译成功仍需实测用户态和出图。未引入驱动或第三方二进制。
4. 单屏从 720p 静态画面开始，确认 DRM 输出、持续刷新，再测独立 1080p XFCE、热插拔恢复、内屏输入与键鼠共存。软件渲染结果单列。
5. 若链路为 USB 2.0 High-Speed，理论上限 480 Mb/s。1080p、24 位、每秒 30 帧全屏原始数据约 1.49 Gb/s。分别测终端、滚动和视频，记录有效更新帧率、输入延迟、CPU 和温度。另验插电工作 8 小时无持续掉电。

按[总计划](../iPhoneDock.md)第 9、12、13、15 项分别留证。当前不提升驱动状态，不改变扬声器 P0 优先级。

## 第 268 轮 · 2026-12-23 · DL-6950 离线核对

[Synaptics](https://www.synaptics.com/products/displaylink-graphics/integrated-chipsets/dl-6000) 确认纯 USB 图形传输。[StarTech MOD4DOCKACPD](https://www.startech.com/en-eu/products/mod4dockacpd) 明列 DL-6950、USB-A 接法和 USB 2.0 降速支持，仅作例证。待确认实际坞型号、独立供电及显示口归属。优先在正常电脑经 USB 2.0 Hub 验证同一坞的显示功能和 480M 连接。

[第 267 轮](../docs/results/J210-USB-HOST-267.md) 已更新主机进展。控制器能绑定，下游仍未枚举。在线先运行 `/usr/bin/python3 -B tools/full/desktop.py host-status`，再用 `lsusb -t` 和 `lsusb` 区分坞内 Hub 与显示芯片。[Nixpkgs](https://github.com/NixOS/nixpkgs/blob/master/pkgs/os-specific/linux/displaylink/default.nix) 有 aarch64 打包路径。[官方 Ubuntu 驱动](https://www.synaptics.com/products/displaylink-graphics/downloads/ubuntu) 和 [EVDI](https://github.com/DisplayLink/evdi) 在 J210 Debian ARM64、Orchard 7.3.0-rc1、16 KB 页上仍需验证。本轮未装驱动、未接机、未出图。

## 第 307 轮 · 2026-12-23 · J210 已出 720p HDMI 测试画面

[第 307 轮](../docs/results/J210-DISPLAYLINK-307.md)在当前 USB Host 会话装入 EVDI 1.15.1 和 DisplayLink 6.4 用户态。坞 `17e9:6000` 仍以 480M 枚举。HDMI 接到第二块 X 屏，模式 1280x720。机主确认外接显示器为绿色。独立 1080p XFCE、热插拔和单桌面扩展未测。第 13 项只记为实验会话部分通过。专有用户态不进入仓库。

## 第 308 轮 · 2026-12-23 · HDMI 软件路径已切到 1080p

[第 308 轮](../docs/results/J210-DISPLAYLINK-308.md)只把 `DVI-I-1` 从 1280x720 切到 1920x1080@60。X 屏和截图均为 1920x1080 绿色。内屏 XFCE、鼠标和充电仍在。物理 1080p 画面待机主确认。独立 XFCE 未测。第 13 项不提升到已验收。

## 第 309 轮 · 2026-12-23 · HDMI 已出现独立 XFCE 桌面

[第 309 轮](../docs/results/J210-DISPLAYLINK-309.md)机主确认物理 1080p 绿色和鼠标可移动。随后只在 `DISPLAY=:0.1` 启动独立 XFCE。外屏截图已是 1920x1080 桌面，内屏原桌面仍在。当前是双 X 屏，窗口不能跨屏拖动。物理外屏桌面待机主确认。热插拔未测。第 13 项不提升到已验收。

## 第 310 轮 · 2026-12-23 · 外屏图标已单独缩小

[第 310 轮](../docs/results/J210-DISPLAYLINK-310.md)机主确认双 X 屏可用，同时指出外屏图标过大。外屏改用独立 XFCE 配置，DPI 96、桌面图标 48、面板缩小。内屏仍是平板缩放。物理观感待机主确认。热插拔未测。

## 第 311 轮 · 2026-12-23 · 外屏已收进正式启动命令

[第 311 轮](../docs/results/J210-DISPLAYLINK-311.md)机主确认缩放和热插拔正常，包括充电加扩展屏。`./iphonedock.sh desktop` 在 USB Host 之后自动拉起 DisplayLink。在线重连通过。双屏配置成功后收起。整合后的 DFU 冷启动未测。专有用户态不进入仓库。第 13 项不写成已验证。

## 第 312 轮 · 2026-12-23 · 外屏已恢复中文和拼音输入法

[第 312 轮](../docs/results/J210-DISPLAYLINK-312.md)外屏独立会话原先没有中文 locale 和输入法。现已补上 `zh_CN.UTF-8` 和 Fcitx5。截图可见中文界面，OpenCode 汉字可显示。手指输入待确认。内屏未改。

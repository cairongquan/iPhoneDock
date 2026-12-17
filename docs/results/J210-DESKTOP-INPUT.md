# J210 横屏、软键盘与外设检查

2026-12-17，J210，Debian ARM64 XFCE X11，沿用 [SMC 测试项及内存中的 9D 模块](J210-SMC.md)。未重启，未更换驱动。用户授权安装和保存桌面配置。桌面设置持久化与内核模块持久化独立。

## 实机变更

- Orchard 键盘只面向控制台。通过 Mac 按设备 APT 索引下载并校验 19 个包。首次直接指定本地文件配合禁止下载参数失败，改为指定离线缓存安装 Onboard 1.4.1-10 和 xinput 1.6.4-1+b2，dpkg 审计无输出。临时包已从设备清理。
- 当前登录页为单独 LightDM 会话。临时横屏与键盘用于本次登录。为后续登录在 /etc/lightdm/lightdm-gtk-greeter.conf 设置 keyboard=onboard、keyboard-position 和 +keyboard，原件在同目录的 .before-j210-osk 后缀文件。未重启显示管理器，后续登录页自动键盘待验证。登录页旋转未持久化。
- XFCE 用户目录的 .local/bin/j210-screen 与[源脚本](../../tools/desktop/j210-screen.sh)散列一致。.config/autostart/j210-screen.desktop 调用 start。Desktop 目录下 j210-keyboard.desktop 切换键盘，j210-rotate.desktop 循环两个横向与竖向，方向保存在 .config/iphonedock/orientation。三个启动文件均通过 desktop-file-validate。Onboard 使用 Compact、底部停靠、浮动入口，关闭单词学习和建议。没有安装中文输入法。
- 机主另要求更新 Debian 登录凭据。已同步本地维护凭据并独立重新认证。无口令入库。
- 机主登录后 XFCE 活跃，None-1 为 2048×1536 right，手指设备启用且坐标矩阵为 [0 1 0; -1 0 1; 0 0 1]。Onboard 可见性属性为真，窗口已映射到 (0,1046)，大小 2048×490。真实打字、点按方向和下次登录仍需机主验证。脚本以当前 X11 输出名与触摸设备名为准，驱动后加载时需再次应用方向。没有校准笔。
- 回退方向可在桌面执行 `~/.local/bin/j210-screen normal`。移除上述自动启动入口可停止下次登录时应用。登录页改动可用备份恢复，避免在当前临时触摸会话重启。模拟测试 `sh tools/desktop/test-j210-screen.sh` 覆盖方向循环和写坐标失败回退。

## 只读硬件清单

- 仅有 lo、sit0、usb0，无 IPv4 默认路由、无线接口或无线 PHY。运行树 pcie@610000000 为 disabled，无显式 WLAN 节点。内核启用 PCIE_APPLE、BRCMFMAC 模块及 PCIe 支持。与[此前离线结论](J210-V035.md)相符。尚未确认无线芯片、总线、复位、板级固件与校准。未改 PCIe 或供电。优先从 J210 自身设备树资料补齐证据。
- 蓝牙控制器未枚举，ALSA 无声卡，未看到 IIO 传感器和视频采集设备。未排除缺失设备树或驱动。当前仅内屏，Xorg 为 DRISWRAST。背光接口可读 1549/1973，电池与两组 CPU 温度可读，未改亮度或测试充电保护。

## v0.3.6 · 横屏平板界面与独立触摸启动项

机主授权新增独立项、保存界面并发布，不重启。下一次机主自行启动可用仓库根目录的 `./iphonedock_test.sh touch-v2`。它选择 j210-touch-v2，复用原内核，复制 SMC 树，仅替换早期镜像中的 Z2 模块。原三项和默认配置校验未变。回退选原有入口。SSH 和设备登录状态不进入仓库。

[制作工具](../../tools/touch/j210-touch-v2.py)只接受该机型、内核及固定源散列，先 --check 后 --install，拒绝覆盖已有项。第一次检查发现 newc 头十六进制大小写不一致，已保留原大写格式。逆向替换恢复原包逐字节一致。新 initrd 回读 SHA256 25a00cf7b108198e0bc368098054912afa237eeaf4c6161da9ec32cdd63d765d，独立 cpio 再提取得到已验证的 71f5830a… 模块。没有重启，不能将热加载成功视作冷启动验收。

[桌面配置](../../tools/desktop/tablet-style.sh)使用 Adwaita-dark、Papirus-Dark、文泉驿正黑、144 DPI、56 像素主面板和 76 像素图标。原始用户设置归档在用户目录 .local/state/iphonedock/before-v036/xfce.tar，按需离线恢复其中的对应文件。新增原创矢量壁纸，Onboard 使用 Nightshade、Charcoal，横屏 440、竖屏 540 像素高度。实机回读主面板、图标主题、中文字体、壁纸路径与键盘窗口尺寸。再次锁屏观察到登录页自动启动 Onboard。登录页与 XFCE 方向独立。未关闭锁屏、未改默认启动、未验收所有应用布局。

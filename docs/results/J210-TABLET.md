# J210 平板桌面与网络复测 · 2026-12-18

环境为 iPad mini 5 Wi-Fi，Debian XFCE X11，7.3.0-rc1-orchard-apple-16k。沿用本次已开机的触摸环境。没有重启，没有改变启动项。v0.3.8 之后的工作记录，未发布新版本。

## 当前可用

- 保留 XFCE 和现有内核。Yaru 深色主题，顶部电池读取 macsmc 电量及供电，30 秒刷新，复核时 100% 接电。左侧第二项 Firefox ESR，第六项键盘。工具见 tools/desktop/tablet，先安装 Yaru、genmon、wmctrl、Onboard、AT-SPI 绑定、Firefox ESR 和中文语言包。已有桌面配置备份在用户目录 ~/.local/state/iphonedock/before-yaru-*/desktop.tar。恢复前退出图形会话，核对归档内容及目标路径，仅还原需要的配置。
- 仅自动显示键盘时机主仍报告按键无反应。改为 GTK 单触点和 XTest 合成键，启用反馈。GTK 测试框收到七次非空变化，不记录输入文本，不能推断七个字符或所有应用都正常。仍需手指验证浏览器地址栏、退格和锁屏解锁。
- Home 与顶部原始按键都报 116。只添加桌面映射仍误锁。根据 [Orchard 按键说明](https://github.com/OrchardLinux/orchard/blob/main/docs/buttons.md)，XFCE 会话由 systemd-inhibit 接手短按处理。SMC 0x7201 的 6 与 1 分别映射 F14/F15，当前 XKB 为 XF86Launch5/6。机主确认 Home 回桌面、顶部锁屏。长按不生成额外短按，未测试长按关机。
- tools/buttons/build.sh 依赖本机实验缓存，构建缺 Module.symvers 有 modpost 警告，另核对 16 个导出符号及 vermagic。外置模块会标记内核。已保存 iphonedock-buttons.service，检查板型、内核、模块摘要和桌面条件。服务 active、enabled，尚未冷启动验证。回退先执行 sudo systemctl disable --now iphonedock-buttons.service，再 sudo rmmod j210_keys，原 orchard-buttons 仍在运行，可能恢复 Home 误锁。不要在新内核强载旧模块。
- 音量键已上报。实机 audio-status.sh 复查 I²C 2、AOP disabled，无 MAX98728 别名、无 card0，Pulse 只有 auto_null。此时只提示不可用。下一步见[功放与方向](J210-AV.md)，不试写相邻型号的保护参数。

## 临时网络

Mac 在项目根目录运行 ./iphonedock.sh --net，保留终端，完全退出 Firefox 后从左侧重开。Ctrl+C 或 USB 断开结束。只将设备 127.0.0.1:18481 作为反向 SOCKS 入口，设备本地进程均可使用，未修改 Mac 默认路由。只给专用 Firefox 配置自动选择代理，不为系统所有应用联网。使用已有 Orchard 主机记录，异常时停止。实测 HTTPS Debian 200、Firefox 窗口加载 Debian。后续复查有超时，重试恢复 200。另用临时端口验证脚本监听及退出释放。

## 无线仍优先

实机 wifi-status.sh 复查 PCIe 和 DART2 disabled，PCI 设备、PHY、无线接口均为零。详见[总线证据](J210-RADIO.md)。Apple 22G100 设备树 bluetooth 节点有 gP11，未找到 WLAN 对等供电函数。不能直接套用 iPad 8 的 gP13。

从 [21H16 元数据](https://api.ipsw.me/v4/ipsw/iPad11,1/21H16) 定位 Apple CDN，通过 Orchard fw ls/cat 读取 J210AP OS 中 C-4377__s-B2 的 MeekoA 文件。5 个 WLAN 文件包括两套板级文本，4 个蓝牙文件区分 MUR 和 USI。仅在本地保存。tools/peripherals/meekoa.json 记录本次提取的 SHA256 和参考 D331 copy 规则推导的候选名称，没有验证完整 IPSW 哈希或实机供应商。不要部署两套候选来猜型号。

将清单中原名文件放入被忽略的 build/tablet/radio，运行 /usr/bin/python3 tools/peripherals/prepare-j210-radio.py。首次暂存到同级 radio-candidates，再次校验，已连续通过。sh tools/peripherals/test-radio.sh 通过禁用拓扑和五个模拟状态。下一步核实 J210 WLAN 供电、两功能 DART 映射、时钟中断和实际校准来源，再单独确认隔离启动测试。验收需拔掉 USB 后通过内置网卡关联、获取地址并访问 HTTPS。未向设备写入无线固件。

# J210 无线供电 · 2026-12-18

## 证据修正

[仅总线测试](J210-P0.md)发现根端口，链路未激活。此前解析器过滤掉了 /arm-io 之外的节点，漏掉同级 /amfm。对原有 SHA256 固定的 22G100 J210 Apple 设备树重新读取，确认以下关联。

1. /arm-io/wlan 声明 amfm-managed-port-control。/amfm 的 function-pcie_port_control 同时引用 apcie 和 pci-bridge2。
2. function-reg_on 引用 smc/iop-smc-nub/smc-pmu，键为 gP13。Linux gpio-macsmc 按十六进制编码偏移，对应 SMC GPIO 19。蓝牙的 gP11 不用作 Wi-Fi 开关。
3. 当前内核内建 CONFIG_PCI_PWRCTRL_APPLE_WIFI。参考同 SoC 的 t8020-xs.dtsi，候选 PCI ID 14e4:4488 会选中稳定等待 100 ms 的路径。供电 GPIO 取自 J210 自己的树。仍需实测芯片 ID、供电极性、时序和 OTP 固件匹配。

## 变更与验证

机主授权新增独立供电项、对应固件与联网工具，不自动重启。新调试默认项 j210-wifi-power，原仅总线项用 ./iphonedock_test.sh wifi，触摸回退用 ./iphonedock_test.sh touch-v2。正式项及其他入口不改。供电项复用 touch-v2 的早期镜像。

- 在 Mac 上用 /usr/bin/python3 tools/peripherals/test-wifi-power.py 验证 PMU、端口引用、五个错误输入和五份 MeekoA 文件，再用 sh tools/peripherals/build-wifi-power.sh 复核合并结果。供电树 SHA256 为 8d9fff09b603d246d3ae3eef21efd5a92b002c0d9cf48df708d46c1c7d4d8646。
- 仅部署清单中五个 brcmfmac 文件至设备 /lib/firmware/brcm，按设备 OTP 匹配候选 NVRAM，不写入其他设备的个体校准。固件不进 Git。设备端 install-wifi-test.py --power --check 和 --power --install 只负责设备树与启动项。实机校验启动配置、五个文件和设备树回读一致。
- 原 iwd 启动时报告加密功能缺失，已通过 Debian 软件包管理器安装 iw 6.9 和 wpa_supplicant 2.10。第一次下载 iw 超时，重试成功。未修改 USB 网卡。
- tools/peripherals/verify-wifi.py 在 J210 检查内置 PCIe Broadcom 网卡、载波与 IPv4，使用绑定该接口的 TLS 连接校验证书和 HTTPS 200。DNS 解析使用系统设置。仅总线启动时已做负例测试，没有网卡时明确失败。网络名称和密码不写入报告。

## 机主手动启动后的实测结果

启动项 j210-wifi-power 已在真机进入 XFCE 桌面。PCIe 端口 2 报 Link up。根端口下枚举 14e4:4488 和 14e4:5fa0，分别是 WLAN 和蓝牙功能。两者都报告 PCI 028000 类别，诊断脚本按设备 ID 区分。蓝牙驱动仍缺 brcm,board-type，未测试配对。

### 问题与修正

1. 内核识别 BCM4377/3，但首次启动和自动复位均报告 FW failed to initialize。临时启用固件加载诊断，确认驱动选择了 MeekoA 固件、DTCK-m-5.3、CLM 和 TXCAP。诊断已关闭。
2. 设备树未提供有效的本机地址，板级文本也没有 macaddr。以原厂 M 版为基线，在内存副本末尾补入本机随机生成的本地管理单播地址后，固件约 0.38 秒启动，wlan0 扫到 38 个 BSS。该地址仅保留在设备上，不能把一台设备生成的配置复制给其他设备。
3. 机主同意保存。tools/peripherals/save-wifi-address.py 从已经成功运行的 wlan0 读取已验证地址，先 --check 再 --save。原厂文件不变，派生文件放在 /lib/firmware/updates/brcm 下。撤销临时固件路径，未关联时重新绑定驱动，确认从 updates 目录加载成功。此测试未覆盖保存后整机断电重启。
4. 安装 Debian NetworkManager 和 nm-applet。tools/peripherals/90-j210.conf 放在 /etc/NetworkManager/conf.d 下，usb0 仍由原服务管理。设置备份在 /var/backups/j210-wifi.*，Firefox 启动器备份在用户目录 .local/state/iphonedock/before-wifi.*。网络菜单扫描 46 个 BSS，机主自行输入凭据。未记录网络名称、硬件地址或密码。
5. 实测 wlan0 已关联 5 GHz，获得 IPv4 及默认路由。使用 tools/peripherals/verify-wifi.py 绑定接口，先后在有、无 USB 代理时取得 TLS 验证成功的 HTTP 200。USB 调试线仍接着，代理端口已关闭。再用绑定 wlan0 的 TLS 请求获取 Debian iw 6.9-1+b1 ARM64 包 102332 字节，SHA256 与 APT 索引一致。机主授权重开 Firefox，确认 network.proxy.type 为 0 并加载 Debian 官网。NetworkManager 已启用，连接自动重连选项已打开。

### 下次使用与回退

运行 ./iphonedock_test.sh 选中供电项。登录后在顶栏网络菜单检查连接。Firefox 启动时优先选择 wlan0 默认 IPv4 路由，没有无线默认路由且 USB 代理存在时才用代理。切换网络后可重开浏览器。正式脚本仍保留原 Debian 项。遇到启动异常，使用 ./iphonedock_test.sh touch-v2 回退，该项不启用本次无线供电。要撤销派生固件，可将 updates/brcm 下对应的 MeekoA DTCK-m-5.3 文本移出搜索路径，保留原始文件，预期下次加载会再次初始化失败。

尚待验证保存后的完整冷启动、热点断线重连与休眠恢复。不要据此将蓝牙、休眠或完整稳定性标为通过。

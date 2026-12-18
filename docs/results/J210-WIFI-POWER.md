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

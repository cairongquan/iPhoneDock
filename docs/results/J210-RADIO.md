# J210 无线总线与固件核查 · 2026-12-17

v0.3.7 提供机型识别、无线诊断和禁用状态的拓扑草案。**Wi-Fi 未通，蓝牙未通。** 真机仅读取设备树、内核模块元数据和设备统计。未启用 PCIe、发射无线信号、改网络或写入无线配置。

## 证据

Mac 运行 `/usr/bin/python3 tools/peripherals/j210-board.py`，仅读取 Orchard 缓存中的 Apple 22G100 J210 DeviceTree，固定 SHA256 e48c5e9bb9200ec7dfa8b41090518f5fb1436d6aaaac39c09a581299f56deee0。也可指定同一文件为参数。读取失败就停止，输出不含地址、个体校准或标识。

- apcie/pci-bridge2 的 apcie-port 和 maximum-link-speed 都是 2。wlan 和 bluetooth-pcie 分别是同槽功能 0 和 1，两者的 iommu-parent 都指向 dart-apcie2 的 mapper。WLAN 兼容串指向 BCM4377，module-instance 为 meekoa。尚未实测芯片修订和 PCI ID。
- 复位、时钟请求、设备唤醒三条 GPIO 记录依次为 106、101、39。参考 [iPad 8 定义](https://github.com/OrchardLinux/linux/blob/189dc4e4c75b911aa3a927b86d360fd8c15bf166/arch/arm64/boot/dts/apple/t8020-ipad8.dtsi)用的是 BCM4355 C1 和唤醒脚 40。不能复制该机型的供电和校准。
- [brcmfmac PCIe 驱动](https://github.com/OrchardLinux/linux/blob/189dc4e4c75b911aa3a927b86d360fd8c15bf166/drivers/net/wireless/broadcom/brcm80211/brcmfmac/pcie.c)含 4377 系列，实机 modinfo 列出 brcmfmac4377b3-pcie.bin 和 clm_blob。它们是驱动声明，不足以确定板级文件组合。
- 实机 `sh tools/peripherals/wifi-status.sh` 对照得到 pcie=disabled、dart2=disabled、PCI 设备 0、名称含 4377 的固件文件 0、PHY 0、无线接口 0。USB 网络仍用于 SSH。没有连接 AP 或测试网络吞吐。

## 验证与缺口

`sh tools/peripherals/test-radio.sh` 在固定 SMC 测试树副本上编译合并草案，核对两个功能、GPIO 和禁用状态，另测五种模拟诊断结果。初次编译缺少总线范围，补充草案 bus-range 后复测通过。功能号来自 Apple 树，总线 1、GPIO 极性是待验证假设。草案不能部署。缺少 J210 电源控制依据、DART 流映射、时钟与中断、匹配的固件及板级 NVRAM、地区与天线校准。先取得这些证据，再申请独立测试。未将第三方固件加入版本库。

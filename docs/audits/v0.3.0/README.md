# v0.3.0 · J210 原生引导与 SSH 审计

2026-12-14 · [过程与复现](PROCESS.md) · [37 份输入及 SHA-256](sources.json) · [设备计划](../../J210.md) · [实机报告模板](../../TEST-REPORT.md)

**设备树构建通过。尚无可启动镜像，未接机，M1 和 M2 均未验收。** 机主报告 iPad mini 5 Wi-Fi、64 GB、iPadOS 26。预期 A2133、iPad11,1、J210，实机身份与系统构建号待核对。

## 原生启动的证据到哪一步

| 环节 | 固定源码与观察 | 判定 |
|---|---|---|
| 机型 | [设备描述](https://github.com/OrchardLinux/orchard/blob/571870824185064137822d968991831e394f7859/devices/j210/device.toml#L5-L26) 指向 apple-16k 和 t8020-j210 | 有明确目标 |
| 平台 | [内核平台](https://github.com/OrchardLinux/orchard/blob/571870824185064137822d968991831e394f7859/platforms/apple-16k.toml) 声明 arm64、Image.gz、orchard_apple16k_defconfig 和 m1n1。内核锁与本项目固定提交相符 | 仅为构建描述 |
| 设备树 | [Makefile 第 76 行](https://github.com/OrchardLinux/linux/blob/6f022a996b9d5a4696cd5aa183085788641af508/arch/arm64/boot/dts/apple/Makefile#L76) 注册 [J210 板级入口](https://github.com/OrchardLinux/linux/blob/6f022a996b9d5a4696cd5aa183085788641af508/arch/arm64/boot/dts/apple/t8020-j210.dts)。本地独立生成并反查 DTB | 通过，尚无 Kbuild 结果 |
| 启动资源 | [设备资源清单](https://github.com/OrchardLinux/orchard/blob/571870824185064137822d968991831e394f7859/devices/j210/boot.json#L1-L9) 引用 18.6.2 / 22G100 | 这是资源版本，不能推断已装系统必须降级，也不能确认 iPadOS 26 兼容 |
| 实机 | [固定版测试记录](https://github.com/OrchardLinux/orchard/blob/571870824185064137822d968991831e394f7859/docs/devices/j210.md) 无测试者。[设备指南](https://orchardlinux.org/devices/ipad-mini-5-wi-fi/) 仍标待测，安装流程涉及存储调整 | 缺该机原生启动、恢复和免主机冷启动证据 |

DTB 只描述硬件。还缺最终内核配置、可加载内核、模块、恢复用户空间、加载器交接及同机启动记录。上游安装流程与只读识别分开评估。没有执行上游安装器、下载固件或改动 iPad。

## M1 的关键路径

1. **控制器**。[T8020 SoC](https://github.com/OrchardLinux/linux/blob/6f022a996b9d5a4696cd5aa183085788641af508/arch/arm64/boot/dts/apple/t8020.dtsi#L559-L578) 定义 Apple USB PHY 和 DWC2。DTB 反查为 peripheral。[驱动匹配](https://github.com/OrchardLinux/linux/blob/6f022a996b9d5a4696cd5aa183085788641af508/drivers/usb/dwc2/params.c#L389) 含 apple,dwc2。设备端通信不代表支持接入 USB 键鼠。
2. **内核功能**。[defconfig](https://github.com/OrchardLinux/linux/blob/6f022a996b9d5a4696cd5aa183085788641af508/arch/arm64/configs/orchard_apple16k_defconfig#L400-L408) 请求 DWC2、Gadget、ConfigFS、ACM、NCM。Kconfig 与函数 Makefile 有对应选择和编译项。尚未核对最终 .config、驱动绑定或枚举。
3. **恢复环境**。[USB 脚本](https://github.com/OrchardLinux/orchard/blob/571870824185064137822d968991831e394f7859/boot/initramfs/recovery/usb-gadget) 预期恰好一个 UDC，同时提供 NCM 网卡和 ACM 串口。[init](https://github.com/OrchardLinux/orchard/blob/571870824185064137822d968991831e394f7859/boot/initramfs/recovery/init#L20-L32) 配置 usb0 和串口，DHCP 预期设备端 172.16.42.1/30、主机端 172.16.42.2。这些是配置值，没有实测租约。
4. **认证**。[公钥检查](https://github.com/OrchardLinux/orchard/blob/571870824185064137822d968991831e394f7859/boot/initramfs/recovery/authorize-key) 与 [SSH 服务](https://github.com/OrchardLinux/orchard/blob/571870824185064137822d968991831e394f7859/boot/initramfs/recovery/start-ssh) 表明，首次使用需要通过物理串口提供 Ed25519 公钥，缺少授权文件会退出。Dropbear 禁用密码登录，绑定设备端 USB 地址的 22 端口。应经串口核对主机公钥。只有网卡时仍可能无法登录。
5. **验收**。以上针对恢复环境。即便成功，也需注明根文件系统位于 RAM 还是持久存储。恢复环境的 SSH 不代表安装后的服务自启。记录 Mac 发起的登录、内核与 ARM64 架构、设备树机型、用户空间和断开重连结果。串口单独可用不能通过 M1。

## 何时接真机

| 阶段 | 进入条件 | 停止条件 |
|---|---|---|
| T02 只读核对，现可安排 | 先确认备份。可在设置的“关于本机”查看完整系统版本、构建号、型号及容量。要在 Mac 核对时，用数据线直连并由机主处理信任提示 | 型号不符、要求更新或恢复时停下。共享记录排除序列号、UDID、配对记录和密钥 |
| T04 / T07 临时启动，尚未就绪 | 确认实机系统兼容性、可复现的完整产物和恢复路径，复核写入范围、风险及单独授权 | 没有可验证的恢复方案或需要未经授权的存储改动时停止。RAM 环境设计不能保证整个引导过程无写入 |
| M1 SSH，尚未就绪 | 本机 Linux 控制台可用，先确认 ACM 与 NCM，再核对网络、认证和重连 | 记录首个失败环节。无网络时不推定为 SSH 故障 |
| M2 内屏，尚未就绪 | M1 通过后观察本机桌面、终端及动态刷新 | 仅有启动标志或远程画面不通过 |

当前没有足以给出首次 Linux 登录日期的实机证据。独立冷启动、GPU 桌面加速和长期供电单独验收。暂缓底座、Zero W 和打印。

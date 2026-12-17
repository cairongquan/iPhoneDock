# J210 触摸试验 · 2026-12-17

**首版已进入 XFCE，触摸未通过。第二版提前加载待验证。** 机主确认安装 XFCE 前手指点击控制台软键盘也无法输入。尚无已验证可用的触摸基线。见 [SMC 调查](J210-SMC.md)。

原启动项及 loader.conf 回读与原始字节一致。默认模式 debian-22a31a18-* 不匹配 j210-touch-test。

## 基线与设计

通过 SSH 读取 7.3.0-rc1-orchard-apple-16k。原内核只报告电源、gpio-keys，两个 SPI 节点禁用，没有触摸设备。apple_z2 模块可用，SIO 和触摸时钟已绑定。当前配置文件系统没有在线覆盖接口。

Mac 对照 Orchard J210 配方中 22G100 的 DeviceTree.j210ap.im4p，解出 spi3/multi-touch，K1F1A,2，HBPP。CS 51、复位 27、中断 208、同步 57/58，供电 rLD5 和 rLDn。Apple 同版 Firmware/J210_Multitouch.im4p 含匹配的配置。对照 [iPad 8 定义](https://github.com/OrchardLinux/linux/blob/HEAD/arch/arm64/boot/dts/apple/t8020-ipad8.dtsi)，试用其 Z2 兼容项、DMA 和 2.67 MHz 参数。驱动别名解析通过。J210 校准传递、电源时序、读帧及坐标尚未实测。

[覆盖源码](../../tools/touch/j210-touch.dtso)由 dtc -@ 编译，经 fdtoverlay 合并到实机原 DTB，fdtget 核对 SPI3、别名、兼容项、复位、中断与固件名。固件转换采用 Orchard z2fw-from-mtfw@2，profile K1F1A,2，otp_preflight true，hbpp_version 260，blob_size 1008。输出摘要由本地生成，只验证复现和传输一致性。

| 文件 | SHA-256 |
|---|---|
| 原 DTB | 3aae8afe5b22f49654926766d31e3cadbf4bfc16dc80d236c12af431b85032ae |
| /boot/j210-touch-test/t8020-j210.dtb | d951b611eeba2bfbb83cb438b54c2ef0f06e95b77185fa919657501083e2fc59 |
| /lib/firmware/apple/dfrmtfw-j210-k1f1a-2.bin | f712478bba062badcd146449f6dd30b05e62433b14e46d43027129d940a40528 |

## 下一次测试

在机主安排的启动窗口选择 j210-touch-test。它复用原内核、initrd 和根文件系统。核对运行时 touchscreen0、SPI3、驱动绑定、校准属性是否存在、固件加载和中断。只在识别到触摸输入后测试四角、拖动、抬手与多点，记录事件数量和坐标方向，不采集用户输入内容。若无法启动，下一次选择原 Debian 默认项。不要覆盖原 DTB 或将测试项设为默认。

## 2026-12-17 · 首次启动与第二版测试项

首版已进入 XFCE。运行时存在 touchscreen0、SPI3、spi0.0、K1F1A,2 和四项校准属性。系统实际发送 spi:j210-touchscreen，无法自动解析模块。之前只核对了 OF 别名，未覆盖 SPI 总线的实际别名。手工加载 apple_z2 时出现临时输入节点，随后 analog supply enable failed，错误 -110，驱动解绑，触控未通过。

内核在 0.351 秒运行 /init，约 2.337 秒记录首次 SMC 命令超时。电池与供电查询也持续报错。提前初始化能否改善仍待验证。没有修改供电参数或禁用保护。

在机主已授权的 j210-touch-test 内更新独立 initrd。以原 Debian initrd 解包加入同内核 apple_z2.ko 与 J210 固件，控制台准备后先 insmod，失败时继续原流程。BusyBox 语法检查、重新解包逐文件比较及部署回读通过。新文件 /boot/j210-touch-test/initrd-early，SHA256 fa5bbe3776b97f38c184a7f646788a80ff9dba78dbeff9bb41b131f93eeec449。首版项备份在同目录 entry-v1.bak。默认项、原 initrd 和 loader.conf 哈希不变。

下次单次选择同名测试项，记录 apple-z2 与 SMC 首次报错的先后顺序、驱动是否保持绑定、固件和输入事件。若失败，选原默认 Debian 项。未重启。

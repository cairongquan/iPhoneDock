# J210 的 GPU 加速与外接显示可行性

2026-12-16 · iPad mini 5 Wi-Fi（iPad11,1）· [构建与虚拟机证据](v0.3.4/README.md)

**结论**　继续研究 A12 图形加速有同芯片实测依据。J210 还没有可据以承诺交付的加速桌面或 Lightning 外屏方案。此前对日常办公可用性的预期偏高。本次复核不提升任何真机验收状态。此后本机 M2 已用软件渲染通过内屏桌面，GPU 和外屏仍未验收。下一步在当前真机桌面上比较 CPU 与 GPU。

## 证据与缺口

| 问题 | 已有证据 | 尚需确认 |
|---|---|---|
| A12 能否运行 GPU 桌面 | [Orchard 的 iPhone XR 记录](https://orchardlinux.org/devices/iphone-xr/)和[开发日志](https://orchardlinux.org/news/)报告 N841 已用 Mesa OpenGL 加速桌面 | [J210 支持页](https://orchardlinux.org/devices/ipad-mini-5-wi-fi/)仍标为未实测，GPU 与触控缺失。需比较运行时设备树、固件接口、渲染资源与 Mesa 支持 |
| 项目目前验证到哪一步 | 内核已编出 agx.ko，静态 DTB 中 GPU 节点禁用。[Debian 试验](v0.3.4/checks.txt)使用虚拟屏幕、无 GPU 渲染节点，实际渲染器为 llvmpipe | 没有 A12 真机性能数据。虚拟机画面变化不能证明真机渲染、桌面合成或内屏扫描输出 |
| 内屏能否显示 | [H11P 的 T8020 配置](https://github.com/OrchardLinux/linux/blob/3a428a61ff75714f06f3106294b65f74b3dd91d4/drivers/gpu/drm/tiny/apple-h11p.c#L167-L181)声明 DSI。实编设备树有显示管线和 DSI | 核对帧缓冲、背光、格式和 hilo 电源域。内屏可先用软件渲染验收 |
| Lightning 能否外接屏幕 | [Apple 产品规格](https://support.apple.com/en-ge/111904)列出通过相应影音或 VGA 转接器最高 1080p 视频输出 | 未查到 J210 原生 Linux 成功驱动此输出的可靠记录。USB-C iPad Pro 的成果不能外推，物理转接头也不能证明协议和驱动可用 |

## 下一轮如何判断是否继续投入

1. 优先对照 N841 与 J210 的图形配置。原生 Linux 和内屏 XFCE 现已可用。在同分辨率、场景和持续时间下比较 CPU 软件渲染与 GPU 路径。记录在线核心、频率、CPU 占用、帧时间中位数与 P95、温度及异常。用渲染节点、实际渲染器、像素读回和合成器证据交叉核验。
2. 单独记录内屏刷新、外屏镜像、独立扩展桌面三个结果。只有外屏运行独立工作区、内屏可持续输入且互不干扰，才支持原设想的键盘与触摸板模式。
3. 若直接外接缺少驱动，可用现有 Zero W 探索 USB 网络远程桌面，由接收端输出 HDMI。单列延迟、帧率、主机负载和键鼠回传结果。USB 图形适配器另需核对 Host 模式、供电、带宽和 ARM64 驱动。两条备选均未实测，不据此采购。

内部存储持久化保持后置。当前不改分区，不承诺完成日期或成功率。

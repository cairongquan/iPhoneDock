# J210 上游研究与源码索引

唯一目标为 iPad mini 5 Wi-Fi（J210）。以下上游资料用于复查，不改变本机验收状态。

内置扬声器对照：J210 使用双 MAX98728，原厂驱动是 `AppleMAX98728Amp`。Orchard 现有 MAX98721、MAX98723 和 t8020-speakers 不能直接绑定该机。公开 MAX98728 数据手册仍缺。详见[第 218 轮](../docs/results/J210-SPEAKER-P0.md)。

USB 对照：本机 Linux 把 DWC2 配成外设 gadget，供 Mac 看到网卡和串口。第 220 轮和第 243 轮只读核对时，运行树没有主机控制器，现有 S8000 角色驱动未绑定。第 244 轮在授权后加载了运行期主机模块。第 245 轮已绑定 EHCI/OHCI。第 247 轮换成 G903 接收器后仍未枚举。第 248 轮已写入方向 1 的 USB 路由。第 249 轮已写入 rLD6 三步开启码。第 250 轮做完剩余软件步骤后，USB 仍为 SE0。第 251 轮只读复核时，Lightning 身份重新识别为 USB2 相机转接头，路由已回到 0x00，USB 仍只有根集线器。第 252 轮机主报告同一套转接头在 SE2 上可工作；J210 当时识别到相机转接头且外电上线，USB 仍只有根集线器。第 253 轮在外电上线后写入方向 2 路由并完成握手和供电重开，USB 仍为 SE0。第 254 轮机主确认 USB 口有电后，PHY 线缆位仍为 0，USB 仍为 SE0。第 255 轮 G903 插回后扫完 Tristar mux，仍未枚举；当时外电离线。第 256 轮外电重新上线后复扫 mux 并重进 host，仍未枚举。第 257 轮只读复核仍是 host、外电 online、`status=0xe3`、路由 `0x1a`/`0x03`；主机 PHY 复位后仍未枚举。第 258 轮连续做完 PHY errata、ID 握手和 uart7 ACK 后仍未枚举。第 262 轮重新开机后，运行期模块消失，系统回到默认外设 USB。SE2 成功不能代替 J210 验收。详见[第 258 轮](../docs/results/J210-USB-HOST-258.md)和[第 262 轮](../docs/results/J210-USB-HOST-262.md)。上游 [A12 USB Host 研究](https://github.com/OrchardLinux/orchard/blob/main/docs/bring-up/usb-host-a12.md)仍是未上 J210 实测的计划，不能代替本机证据。

| 证据 | 能确认的范围 | 下一项核对 |
|---|---|---|
| [Orchard v0.3.20](https://github.com/OrchardLinux/orchard/releases/tag/v0.3.20) | 发布记录提到 mini 5 可以启动。本机已用 Orchard 工具完成整盘安装和再次启动 | 上游公开日志仍可追溯，不改变本机已记录的启动依赖 |
| [J210 目录](https://github.com/OrchardLinux/orchard/blob/main/docs/devices/j210.md)与[设备页](https://orchardlinux.org/devices/ipad-mini-5-wi-fi/) | 目录标注可安装，设备页仍标记未经验证。本机 M1、M2 已按当日记录验收 | 继续分别核实 GPU、触控、外屏和独立启动 |
| [固定源码](../docs/audits/v0.3.0/README.md)与[构建报告](../docs/results/T03-J210-LAB.md) | 可按固定输入复查设备树、内核和模块 | 对比新旧源码，保留原报告 |
| [图形审计](../docs/results/J210-GRAPHICS-FEASIBILITY.md) | 同芯片设备可作参考。本机桌面目前是软件渲染 | 在当前真机桌面上对比 CPU 与 GPU，再分别核实外屏 |

[iPad Linux](https://ipadlinux.org/) 用于发现线索。优先核对对应硬件、上游版本和原始日志。[Debian ARM64 桌面](../docs/results/v0.3.4/README.md)作为首套 XFCE 实验基线。

## 历史研究

下列内容保留原始背景，不安排其他机型适配。旧计划见[归档](../docs/history/D79-PLAN.md)。

新增 [T04 独立冷启动调研](BOOT-D79.md)，记录后续检索和固定提交。下方 T01 快照保留原始基线。

调研日期 2026-12-14。下文区分设备配置、作者报告与本项目复测。三个核心仓库的 HEAD 已记录在 [版本快照](upstream.json)。随后 [T01 定向审计](../docs/audits/v0.1/README.md) 追加锁定 OrchardLinux/linux，复核请使用[四仓库清单](../docs/audits/v0.1/sources.json)。下文分支链接适合追踪后续进展。尚无本项目实机复现。

### 1. D79 从哪里开始

[Orchard 仓库](https://github.com/OrchardLinux/orchard) 的 [D79 目录](https://github.com/OrchardLinux/orchard/tree/main/devices/d79) 已有 boot.json、device.toml 和 firmware.json。先看 [设备说明](https://github.com/OrchardLinux/orchard/blob/main/docs/devices/d79.md) 和 [特性字段](https://github.com/OrchardLinux/orchard/blob/main/devices/d79/device.toml)。配置支持该型号不等于成功装机。

- 内屏沿用启动帧缓冲的路线尚未实测。触摸部分指向 iPhone 8 后端，先对照控制器、固件和时钟依赖。不能由外形相似推断面板通用。
- USB 串口和网络被列为预计支持，但报告也出现没有驱动绑定的说明。首轮以实际枚举和通信为准。USB Device 能连电脑，不等于 USB Host 能接键鼠。
- GPU 桌面、充电控制、USB Host 等仍是缺口。[SE2 安装页](https://orchardlinux.org/devices/iphone-se-2020/) 标记未实测，流程涉及存储分区和再次连接电脑。不能把该安装流程当成无写入的启动测试。
- [Orchard 兼容矩阵](https://github.com/OrchardLinux/orchard/blob/main/docs/compatibility.md) 和 [XR 页面](https://orchardlinux.org/devices/iphone-xr/) 报告 A12 XR 已有 GPU 桌面、声音、麦克风和充电等成果，摄像头仍缺失。XR 可做对照，不能替 D79 验收。若已有 XR 可作辅助测试，无需先购买。

### 2. 内核、GPU 与电源

| 参考 | 已有线索 | 要核对的差异 |
|---|---|---|
| [Cascadia A13](https://github.com/rzxvx/Project-Cascadia/tree/main/devices/a13) | iPhone 11 N104，六核、触摸、Wi-Fi、蓝牙、内置存储、USB 串口与 CDC-ECM 网络。参考 [首启动设备树](https://github.com/rzxvx/Project-Cascadia/blob/main/devices/a13/dts/t8030-n104-firstboot.dts) | 对照 D79 的内存、面板、触控、电源、存储与外设连接。其文档有额外引导板要求，先确认实际成本和型号依赖 |
| [Hoolock A13](https://github.com/yhavry/Hoolock-Docs-A13/blob/master/features/A13.md) | T8030 部分 CPU 频率状态、SMC 电压/电流/温度/功耗传感器、RTC、GPIO 和 MIPI 命令。D421 有背光研究 | 未验证的高频状态保持禁用。传感器读数不能替代充电闭环，OLED 背光成果不能直接用于 SE2 LCD |
| [Asahi AGX](https://asahilinux.org/docs/hw/soc/agx/) | GPU 架构、固件接口、Linux 图形栈的研究参照 | 核对 G12 与后续芯片的 ISA、任务结构、内存管理及固件差异 |
| [Omarchy A](https://github.com/OrchardLinux/omarchy-a) | [系统集成流程](https://github.com/OrchardLinux/omarchy-a/blob/main/docs/how-it-works.md)、根文件系统和桌面部署 | 独立评估 3 GB 内存压力、启动方式和设备支持范围 |

#### GPU 进度容易误读的地方

[Cascadia 路线图](https://github.com/rzxvx/Project-Cascadia/blob/main/devices/a13/docs/ROADMAP.md) 的概述滞后于 [GPU 专项实验记录](https://github.com/rzxvx/Project-Cascadia/blob/main/devices/a13/docs/research/gpu.md)。后者报告 2026-11-03 已完成 G5.1 空计算任务。可查 [tools/gpu](https://github.com/rzxvx/Project-Cascadia/tree/main/devices/a13/tools/gpu) 中的 g5compute.py 和 ISA 研究文件。

| 上游节点 | 研究状态 | 对本项目的意义 |
|---|---|---|
| G1–G4、G5.0 | 固件分析、加载、上电及持续运行有研究记录 | 先确认同代平台依赖，D79 未复测 |
| G5.1 | 空任务通过队列并结束 | 不能证明有效计算或绘制 |
| G5.2–G5.4 | 计算写回、清屏、三角形为后续目标 | 需要分别留存数值校验和画面证据 |

历史方案里的 G1–G6 是 iPhoneDock 自身的验收编号。任何上游记录都不能自动推进本地状态。首个关键证据是 D79 的可校验 GPU 任务，之后再判断 Mesa 和应用实测进度。

### 3. 交互与扩展件

| 项目 | 借鉴内容 | 边界 |
|---|---|---|
| [LinuxRunner](https://github.com/lunaisine/linuxrunner) | iPhone 外屏桌面与手机触摸板切换 | iOS 用户空间兼容层，非原生 Linux；实验性 Metal 桌面的内存要求高于 SE2 |
| [TouchpadEmulator](https://github.com/CalcProgrammer1/TouchpadEmulator) 及 [Wayland 分支](https://github.com/CFM880/TouchpadEmulator) | PinePhone 等设备输入、uinput 和旋转坐标修正 | 在目标合成器验证焦点、误触、键盘切换 |
| [InpuDeck](https://github.com/keefeere/InpuDeck) | 全屏和组合输入，蓝牙或 ESP32-S3 HID 桥 | 控制其他设备的范例，不能承担图形渲染或 HDMI 输出 |
| [wvkbd](https://github.com/jjsullivan5196/wvkbd) | 轻量 wlroots 虚拟键盘 | 需验证中文候选框、组合键和焦点 |
| [第一代 SE USB-C 改造](https://hackaday.com/2022/07/22/now-theres-usb-c-on-the-iphone-se/) | 接口机械布局参考 | 机型不同，不能证明 SE2 的视频、Host 或供电共存能力 |

首版之外的候选功能包括数字小键盘、演示遥控、手柄和无线桌面。先验证核心交互。没有找到同时完成 D79 原生启动、GPU 桌面、外屏、持续供电与内屏键鼠的可复现实例。

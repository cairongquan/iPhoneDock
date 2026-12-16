# 当前状态 · v0.3.4 · 2026-12-16

当前只推进 iPad mini 5 Wi-Fi（J210）。M1 与 M2 均待真机验证。

[iPad Linux](https://ipadlinux.org/) 报告 mini 5 可启动，尚未确认板号和 SSH。[J210 上游页面](https://orchardlinux.org/devices/ipad-mini-5-wi-fi/)仍标注安装未经实测。

J210 硬件加速、Lightning 外屏和独立双屏均未验收。[证据与验收方法](docs/results/J210-GRAPHICS-FEASIBILITY.md)

2026-12-16 · 优先验证 A12 CPU 与 GPU 在相同场景下的渲染性能，内部存储持久化后置。详见[任务](TASKS.md)。

[v0.3.4 · A12 图形审计与 Debian XFCE 实测](docs/results/v0.3.4/README.md) · 本机运行 `bash tools/desktop/run.sh` 复核。2 核虚拟机通过，使用 llvmpipe，4 核曾崩溃。下一步核对 J210 帧缓冲与显示电源域，M1、M2、GPU 加速仍待真机验收。

[到板前检查](docs/results/PRE-J210.md) · 运行 `/usr/bin/python3 tools/preflight/report.py --verify` 复核。默认恢复包禁用 SSH。下一步只读核对开发板与 USB 枚举，原生启动及 M1 仍待验证。

2026-12-15 · [RP2350A 保护壳](hardware/RP2350-A1/README.md) 已重建验证，未切片、试印或装配。

[v0.3.0 J210 审计](docs/audits/v0.3.0/README.md) · [构建过程](docs/audits/v0.3.0/PROCESS.md) · [ARM64 构建实验](docs/results/T03-J210-LAB.md)已生成 Image.gz、J210 DTB 及 150 个 ARM64 模块。SSH 回环只在隔离虚拟机内通过。[T02 真机核对](docs/results/T02-J210.md)已通过，原生启动和 SSH 尚未实测。

完整构建已结束。本机可运行 `/usr/bin/python3 tools/arm64-lab/status.py` 复核产物。[v0.3.2 引导与恢复审查](docs/results/T04-J210.md)已完成，USB 诊断候选可重复打包。真机准入受外部入口、加载器和恢复条件阻塞。

[J210 验证计划](docs/J210.md) · 实机 iPad mini 5 Wi-Fi 64 GB，iPad11,1 / J210AP，iPadOS 26.0.1（23A355）。M1 先从 Mac 经 USB 网络 SSH 登录原生 Linux 并重连，M2 再在内屏展示可操作的本机 GNU/Linux 桌面。两项均待测，软件渲染可用于 M2。独立启动与 GPU 加速单独验收。

## SE2 对照设备的历史进度

[v0.1 源码审计](docs/audits/v0.1/README.md) 已完成，设备识别、构建和恢复审查尚未完成。30 项驱动均未在本项目的 SE2 上验证，暂无可部署版本。更新状态时同时维护 [任务](TASKS.md) 和 [驱动证据](compatibility/drivers.json)。

| 事项 | 当前证据 | 解除阻塞需要什么 |
|---|---|---|
| 设备识别 | 机主描述为已越狱 SE2，iOS 18，容量可能为 128 GB | 核实型号、版本、构建、容量、备份和工具环境 |
| 独立冷启动 | [D79 独立冷启动调研](research/BOOT-D79.md)。现有方案仍需外部主机，未找到 D79 免板实证 | 核实同机型独立启动、持久化及恢复证据 |
| T03 部分通过 | [D79 设备树构建记录](docs/results/T03-D79.md)，独立编译及反查通过 | 完整内核源码和 Linux 工具链就绪后编译 Image.gz、模块和 Kbuild DTB |
| 触控与无线 | D79 有 apple_z2 匹配和 fiti 无线配方 | 核对模块、固件与实机事件 |
| USB | 共享设备树为 peripheral，Host 缺失 | 分开验证设备端通信及键鼠接入方案 |
| GPU | 锁定的 AGX 仅匹配 A12 计算，A13 上游空任务为另一实验 | D79 实机初始化、可校验的计算和图形结果 |
| 供电 | 有传感器参考，缺充电控制证据 | 安全供电、温控、掉电和恢复测试 |
| 双屏 | 只有候选路线和软件交互参考 | 独立工作区、输入焦点和断线恢复实测 |
| Zero W | 已有初代板，未部署 | 按[初代 Zero W 评估](research/ZERO-W.md)确认配件和测试环境 |
| 机箱 | 已有试片尺寸，未出 CAD | 实测机身、侧插余量，确认辅助板是否可接受 |

## 当前下一步

[v0.3.2](docs/results/T04-J210.md)已核对 RP2350 入口依赖。[越狱 SSH 核对](docs/results/T04-J210-DOPAMINE.md)确认 Dopamine 3.0.13 与 iPadOS OpenSSH 可登录。再次进入系统后仍无免板 Linux 交接实证。USB 候选仅通过非 J210 拒绝测试，M1 未通过。

按 [交接指南](HANDOFF.md) 继续审计系统内交接依据和 23A355 恢复条件，暂缓交互、底座和打印。未授权前不进入 DFU、不刷写、不改分区。当前未安排自动化或后台研发。

[对话与改动记录](docs/history/README.md) 已回填。项目钩子须在受信任的客户端中启用，未确认前手动记录。

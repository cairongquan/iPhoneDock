# J210 当前状态 · v0.3.4

唯一目标为 iPad mini 5 Wi-Fi 64 GB。**M1 已通过 USB 网络 SSH 登录和会话重连。M2 已通过内屏 XFCE 终端和窗口刷新。拔插后 USB 设备和串口恢复，主机地址需重新写入后 SSH 才恢复。独立启动仍未验收。** 下表按证据来源区分已完成的工作。

| 来源 | 已确认 | 尚不能证明 |
|---|---|---|
| [T02 实机](docs/results/T02-J210.md) | iPad11,1、J210AP、64 GB、安装前系统 26.0.1（23A355），机主已确认备份 | 还原可用性 |
| [T04 iPadOS](docs/results/T04-J210-DOPAMINE.md) | 安装前曾在原系统通过 USB 登录 | 该登录不能代替原生 Linux；现系统已是整盘 Debian |
| [T03 构建](docs/results/T03-J210-LAB.md) | 16 KiB 内核配置、Image.gz、J210 DTB、150 个模块 | 目标设备上全部模块都已加载 |
| [恢复候选](docs/results/PRE-J210.md) | 离线打包、错误机型拒绝、虚拟机 SSH 回环 | 该候选不是当前整盘 Debian 的启动证据 |
| [桌面实验](docs/results/v0.3.4/README.md) | Debian 13.8 ARM64 双核虚拟机运行 XFCE，llvmpipe 软件渲染。四核试验出现过崩溃 | 虚拟机结果不能代替真机；真机 M2 已另在内屏通过软件渲染 |
| [当日安装](docs/results/J210-INSTALL-2026-12-16.md) | 整盘 Debian 已写入并再次启动。M1、M2 通过。拔插后设备侧 USB 恢复 | DHCP 自动配址、GPU、触控、充电和独立启动 |
| [上游资料](research/UPSTREAM.md) | 有 mini 5 启动报告及 J210 设备条目 | 上游条目不能代替本机 GPU、外屏和独立启动证据 |

辅助板已通过 Mac Type-C 只读识别，RP2350、QFN60、4 MB Flash。预装程序的编译目标与商品图品牌不同。整盘安装和再次启动已实际用到引导板 USB 路径。USB 计数已修复。
[离线复核](docs/results/J210-DESKTOP-RECHECK.md)通过 SSH 回环与 XFCE 输入、刷新测试。1120 个 ARM64 文件未发现 16 KiB 加载段对齐告警。真机已运行对应 16 KiB 内核，对齐告警仍以该离线检查为限。

## 当前阻塞与下一步

Debian 已整盘写入并再次启动。M1 已通过 USB 网络 SSH 登录和会话重连。M2 已通过内屏 XFCE、终端命令和窗口刷新。当前为软件渲染，输入来源为 SSH，触控不可用。启动仍需 Mac、DFU 和引导板。

拔插后已安装 Debian、串口和 USB 网卡重新出现。主机地址没有自动恢复。重新写入静态地址后，SSH 登录和重连成功。下一步在当前桌面上比较 CPU 和 GPU。触控、外屏和独立启动另验。持久化和机箱后置。接手步骤见 [HANDOFF](HANDOFF.md)。图形对照见 [图形复核](docs/results/J210-GRAPHICS-FEASIBILITY.md)。

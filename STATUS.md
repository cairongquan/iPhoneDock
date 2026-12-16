# J210 当前状态 · v0.3.4

唯一目标为 iPad mini 5 Wi-Fi 64 GB。**原生启动、M1 和 M2 均未通过实机验收。** 下表按证据来源区分已完成的工作。

| 来源 | 已确认 | 尚不能证明 |
|---|---|---|
| [T02 实机](docs/results/T02-J210.md) | iPad11,1、J210AP、26.0.1（23A355），机主已确认备份 | 还原可用性 |
| [T04 iPadOS](docs/results/T04-J210-DOPAMINE.md) | 在原系统通过 USB 登录 | Linux 已启动或能独立开机 |
| [T03 构建](docs/results/T03-J210-LAB.md) | 16 KiB 内核配置、Image.gz、J210 DTB、150 个模块 | 目标设备加载及驱动运行 |
| [恢复候选](docs/results/PRE-J210.md) | 离线打包、错误机型拒绝、虚拟机 SSH 回环 | M1 所需的 USB 网络和 SSH 重连 |
| [桌面实验](docs/results/v0.3.4/README.md) | Debian 13.8 ARM64 双核虚拟机运行 XFCE，llvmpipe 软件渲染。四核试验出现过崩溃 | M2 内屏刷新、触控和 GPU 加速 |
| [上游资料](research/UPSTREAM.md) | 有 mini 5 启动报告及 J210 设备条目 | 此机型和系统构建的完整安装、SSH、独立外屏 |

辅助板已通过 Mac Type-C 只读识别，RP2350、QFN60、4 MB Flash。预装程序的编译目标与商品图品牌不同，USB-A 数据连接和供电待实板原理图核实。USB 计数已修复，尚无 J210 Linux 诊断接口。
[离线复核](docs/results/J210-DESKTOP-RECHECK.md)通过 SSH 回环与 XFCE 输入、刷新测试。1120 个 ARM64 文件未发现 16 KiB 加载段对齐告警，仍需目标内核运行验证。
## 当前阻塞与下一步

先运行 `node tools/check.mjs`，再按 [T03/T04 清单](TASKS.md)核对缺失的模块索引、恢复材料和目标系统兼容性。外部启动所需条件尚未实机确认。默认恢复包禁用 SSH。完成恢复审查前不写入设备。

先验证 M1，再验证 M2。图形优先比较 CPU 和 GPU，持久化和机箱后置。[图形复核](docs/results/J210-GRAPHICS-FEASIBILITY.md) · [交接](HANDOFF.md)

# iPhoneDock

**唯一目标是让这台 iPad mini 5 Wi-Fi 64 GB（J210，A12）原生运行 Linux。** 先从 Mac 通过 USB 网络登录，再让 iPad 内屏运行可操作的 Debian XFCE 桌面。最终目标包括硬件渲染、独立外屏、触控输入和独立启动。

当前版本 **v0.3.4**。真机已识别为 iPad11,1 / J210AP，记录系统为 iPadOS 26.0.1（23A355）。[设备与验收依据](docs/J210.md) · [当前阻塞](STATUS.md)

| 里程碑 | 已有证据 | 尚缺的真机证据 |
|---|---|---|
| M1 · 原生 Linux SSH | [内核与 150 个模块已构建](docs/results/T03-J210-LAB.md)，[iPadOS 登录成功](docs/results/T04-J210-DOPAMINE.md) | J210 启动 Linux、USB 联网、SSH 登录和重连 |
| M2 · 内屏桌面 | [Debian 13.8 ARM64 虚拟机](docs/results/v0.3.4/README.md)可操作 XFCE | 本机图形会话在 iPad 内屏交互并刷新 |
| A12 图形与外屏 | [图形源码复核](docs/results/J210-GRAPHICS-FEASIBILITY.md) | GPU 合成、应用加速和独立输出分别实测 |

## 从这里开始

- [接手指南](HANDOFF.md) · [任务清单](TASKS.md) · [路线图](ROADMAP.md)
- [研发总计划与 30 项验收](iPhoneDock.md) · [设备数据](compatibility/hardware.json) · [驱动状态](compatibility/drivers.json)
- [上游资料](research/UPSTREAM.md) · [实验报告模板](docs/TEST-REPORT.md) · [辅助板外壳](hardware/RP2350-A1/README.md)
- [变更记录](CHANGELOG.md) · [讨论索引](docs/history/README.md) · [协作规则](AGENTS.md) · [推送规则](docs/PUSH.md)

在仓库根目录使用 Node.js 20+ 执行 `node tools/check.mjs` 离线检查文档、目标机型和审计元数据。检查不会启动设备或验证真机功能。

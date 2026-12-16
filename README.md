# iPhoneDock

唯一目标设备为机主的 **iPad mini 5 Wi-Fi 64 GB（J210，A12）**。其他机型只作技术参考，不安排适配或验收。

[v0.3.4 · A12 图形审计与 Debian XFCE 实测](docs/results/v0.3.4/README.md) · 本机运行 `bash tools/desktop/run.sh` 复核。2 核虚拟机通过，使用 llvmpipe，4 核曾崩溃。下一步核对 J210 帧缓冲与显示电源域，M1、M2、GPU 加速仍待真机验收。

[到板前检查](docs/results/PRE-J210.md) · 运行 `/usr/bin/python3 tools/preflight/report.py --verify` 复核。默认恢复包禁用 SSH。下一步只读核对开发板与 USB 枚举，原生启动及 M1 仍待验证。

[RP2350A 两片式保护壳 · A1 打印包和设计资料](hardware/RP2350-A1/README.md)

[对话与改动记录](docs/history/README.md) · [GitHub 推送规则](docs/PUSH.md) · 接手时先核对最后一轮，交付前追加本轮记录。

**当前版本 v0.3.4** · [新 Agent 从这里开始](HANDOFF.md) · [研发计划 v0.5](iPhoneDock.md)

[v0.3.0 J210 审计](docs/audits/v0.3.0/README.md) · [构建过程](docs/audits/v0.3.0/PROCESS.md) · [ARM64 构建实验](docs/results/T03-J210-LAB.md)已生成 Image.gz、J210 DTB 及 150 个 ARM64 模块。SSH 回环只在隔离虚拟机内通过。[T02 真机核对](docs/results/T02-J210.md)已通过，原生启动和 SSH 尚未实测。

[J210 验证计划](docs/J210.md) · 实机 iPad mini 5 Wi-Fi 64 GB，iPad11,1 / J210AP，iPadOS 26.0.1（23A355）。M1 先从 Mac 经 USB 网络 SSH 登录原生 Linux 并重连，M2 再在内屏展示可操作的本机 GNU/Linux 桌面。两项均待测，软件渲染可用于 M2。独立启动与 GPU 加速单独验收。

[v0.3.2 引导与恢复报告](docs/results/T04-J210.md) · 诊断候选已打包，外部入口及完整恢复环境仍待验证。

## SE2 对照设备与远期底座构想

**[v0.1 源码审计已完成](docs/audits/v0.1/README.md)** · [审计过程](docs/audits/v0.1/PROCESS.md)。这里提供研发计划、上游研究与测试基线，尚无可刷写镜像或已验证的 D79 驱动。[D79 设备树构建记录](docs/results/T03-D79.md)仅适用于 SE2。

```text
                     1080p 外接显示器
                             ↑
          HDMI 直出 / USB 显卡 / 辅助板转发（待选）
                             ↑
  USB-C 供电 ── 3D 打印底座 ── 可选的 USB 键鼠和网卡
                             ↕
           SE2 · A13 · 原生 Linux · 本地 GPU
             横屏键盘 / 触摸板 / 控制面板
```

## 从这里开始

[初代 Zero W 评估](research/ZERO-W.md) · 已暂缓输入、底座及 3D 打印，未部署。

| 要了解什么 | 入口 |
|---|---|
| 产品范围、30 项驱动、双屏交互、机箱尺寸与验收 | [iPhoneDock 总计划](iPhoneDock.md) |
| 哪些已经在 SE2 上验证 | [当前状态和阻塞](STATUS.md) · [设备基线](compatibility/hardware.json) · [驱动矩阵](compatibility/drivers.json) |
| 可复用的开源成果和限制 | [上游研究与源码索引](research/UPSTREAM.md) · [版本快照](research/upstream.json) |
| 工期、P1 分批计划和投入决策 | [路线图](ROADMAP.md) |
| 首轮开发和实机操作 | [任务清单](TASKS.md) · [实机记录模板](docs/TEST-REPORT.md) |
| AI 交接、测试和代码边界 | [协作规则](AGENTS.md) · [变更记录](CHANGELOG.md) |

## SE2 原方案的日用验收目标

1. SE2 不接主机、无需引导板，连续五次完整关机后自主进入原生 Linux 桌面，Lightning 留给扩展坞。
2. 真实应用由 A13 GPU 渲染，能在独立外屏工作，手机触控可完成输入和窗口操作。
3. 插电办公 8 小时无持续掉电，24 小时稳定运行。手机原生接口能力和辅助底座代办能力分别记录。

新克隆无需下载上游源码即可做基础检查。运行 `node tools/check.mjs` 可离线检查文档链接、清单和版本记录，无需连接手机。

本仓库未引入第三方源码、固件或设备备份。许可证待机主确定，复用代码前逐项检查上游许可。

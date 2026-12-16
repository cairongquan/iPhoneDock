# iPhoneDock · Agent 接手指南

唯一目标设备为机主的 **iPad mini 5 Wi-Fi 64 GB（J210，A12）**。其他机型只作技术参考，不安排适配或验收。

先追溯 [iPad Linux](https://ipadlinux.org/) 收录的 Omarchy A v0.4.6 启动报告，核对板号与启动阶段。

并行复核图形可行性，区分 XR 成果、J210 实测与外屏备选。[证据与验收方法](docs/results/J210-GRAPHICS-FEASIBILITY.md)

2026-12-16 · 机主优先关注 A12 CPU 与 GPU 的实际渲染性能。先准备同场景软件与硬件渲染对照，核对 Mesa、AGX 和 H11P 的适配条件。真机记录渲染器、帧时间、CPU 占用及持续负载表现，单独验证桌面合成和内屏。持久化保留为后续任务，暂不改分区。

[v0.3.4 · A12 图形审计与 Debian XFCE 实测](docs/results/v0.3.4/README.md) · 本机运行 `bash tools/desktop/run.sh` 复核。2 核虚拟机通过，使用 llvmpipe，4 核曾崩溃。下一步核对 J210 帧缓冲与显示电源域，M1、M2、GPU 加速仍待真机验收。

[到板前检查](docs/results/PRE-J210.md) · 运行 `/usr/bin/python3 tools/preflight/report.py --verify` 复核。默认恢复包禁用 SSH。下一步只读核对开发板与 USB 枚举，原生启动及 M1 仍待验证。

[RP2350A 保护壳](hardware/RP2350-A1/README.md) 已归档。先核对实板尺寸，离线模型检查不代表完成试装。

[对话与改动记录](docs/history/README.md) · [GitHub 推送规则](docs/PUSH.md) · 接手时先核对最后一轮，交付前追加本轮记录。

**v0.3.4 · 2026-12-15**

[v0.3.0 J210 审计](docs/audits/v0.3.0/README.md) · [构建过程](docs/audits/v0.3.0/PROCESS.md) · [ARM64 构建实验](docs/results/T03-J210-LAB.md)已生成 Image.gz、J210 DTB 及 150 个 ARM64 模块。SSH 回环只在隔离虚拟机内通过。[T02 真机核对](docs/results/T02-J210.md)已通过，原生启动和 SSH 尚未实测。

完整构建已结束。本机可运行 `/usr/bin/python3 tools/arm64-lab/status.py` 复核产物。[v0.3.2 引导与恢复审查](docs/results/T04-J210.md)已完成，USB 诊断候选可重复打包。[越狱 SSH 核对](docs/results/T04-J210-DOPAMINE.md)已登录 iPadOS，免板 Linux 交接仍未成立。真机准入受外部入口、加载器和恢复条件阻塞。

[J210 验证计划](docs/J210.md) · 实机 iPad mini 5 Wi-Fi 64 GB，iPad11,1 / J210AP，iPadOS 26.0.1（23A355）。M1 先从 Mac 经 USB 网络 SSH 登录原生 Linux 并重连，M2 再在内屏展示可操作的本机 GNU/Linux 桌面。两项均待测，软件渲染可用于 M2。独立启动与 GPU 加速单独验收。

## SE2 对照资料

目标是让 SE2 原生运行 ARM64 Linux，在 A13 GPU 上渲染独立外屏桌面，手机横屏负责键盘与触摸板。不依赖底座代为引导，显示转发模块另行评估。机主接受最终放弃 iOS 和手机用途，未授权本轮抹机。Touch ID 和蜂窝网络不在当前范围。完整验收标准见 [总计划](iPhoneDock.md) 和 [驱动矩阵](compatibility/drivers.json)。

机主已有初代 Zero W。T05 暂缓，保留[初代 Zero W 评估](research/ZERO-W.md)供以后参考，不假定它能代替引导板。

## 先花两分钟确认环境

1. 阅读 [协作规则](AGENTS.md)、[状态](STATUS.md)、[任务](TASKS.md)。先确认仓库根目录、工作区改动和当前提交。不要在其他项目中操作。
2. 用 Git 和 Node.js 20+ 在仓库根目录执行以下离线检查。全新克隆不需要手机、上游缓存、第三方 npm 包或环境变量。

```sh
git rev-parse --show-toplevel
git status --short --branch
git log -1 --oneline --decorate
node --version
node tools/check.mjs
```

3. 查看 [T01 结论](docs/audits/v0.1/README.md) 和 [过程](docs/audits/v0.1/PROCESS.md)。版本 v0.1 对应 ec036b1，保留为原始证据。继续开发使用最新 main。项目版本与研发计划修订号独立。

## 复查 D79 历史源码时

原始文件在被 Git 忽略的 upstream/ 中。已有完整缓存可直接运行最后一行。缺少缓存时，从下列两种来源任选其一。联网恢复只请求清单中的公开文本文件，默认匿名访问。若匿名 API 返回 403 或原始文件请求超时，可在已安全配置 GITHUB_TOKEN 的终端重试。工具只向 api.github.com 发送该令牌，不把它写入文件。不要粘贴凭据到聊天或仓库。

```sh
# 在线，从固定提交下载缺少的文件
node tools/restore-audit-v0.1.mjs --download
# 或离线，指定包含 o、k、c、h 四个子目录的旧缓存根目录
# node tools/restore-audit-v0.1.mjs --from /path/to/upstream
node tools/audit-v0.1.mjs
```

正常应通过 30 个 SHA-256 和板型声明检查。下载中断后可重跑。已有文件哈希不符时工具会保留原件并失败，先排查本地修改，勿改清单绕过校验。缓存只是 [四仓库的 30 个样本](docs/audits/v0.1/sources.json)，缺完整内核及依赖，不能在其中直接编译。样本数与硬件验收数量相同，含义不同。

## T03 旧构建流程（仅 D79）

| 顺序 | 操作和证据 | 完成标准 |
|---|---|---|
| 1 | 记录主机系统、架构、磁盘空间、Python 3.11+、LLVM 19 和 Linux 构建环境。先读 Orchard 的 kernel/build 及其容器依赖 | 列出可用版本和缺项。上次默认 python3 静默退出，Homebrew Python 3.12 已返回正确结果，检查标准输出 |
| 2 | 复核 [解析结果](docs/audits/v0.1/PROCESS.md)。使用清单 o、k 的固定提交，另备完整源码树，保持样本目录只读 | d79 → apple-16k / t8030-d79。不要按当前上游 HEAD 或 N104 构建 |
| 3 | 先验证设备树，再验证 Image.gz 和模块。保存最终 .config、构建命令、工具版本、文件大小及 SHA-256 | 核对 DTB 的 apple,d79、触控固件名、Z2 和无线模块、AGX 配置及实际产物。记录重复构建差异 |
| 4 | 在 docs 下新增构建记录，按 [测试模板](docs/TEST-REPORT.md) 写明实测、失败阶段和下个可复现动作 | 更新 STATUS、TASKS、CHANGELOG。未构建成功就保留 T03 未完成。原始日志和构建产物留在忽略目录 |

本轮优先完成 T03 和核对 T04，暂缓 T05、T06、底座与 3D 打印。J210 身份已确认，T04 的引导依赖和恢复路径仍未核实。未经机主明确确认，不做 DFU、刷写、改分区或其他持久修改。

## 别重复踩的坑

- SE2 的触控为 apple_z2，板型 fiti 用于无线模块。N104 的触控驱动和 moana 固件不能直接替代。
- 锁定的 DRM_AGX=m 只匹配 A12，功能为计算，不能作为 A13 图形驱动。USB 固定为外设模式，Host、充电控制、独立外屏都未跑通。
- 研发计划中的阶段日期属于估算。下一版本按实际交付判定。每次版本变动必须执行 [提交和带说明标签规则](AGENTS.md)，并验证远端。不得移动旧标签。

## 可直接交给下一位 Agent 的任务

> 先读 AGENTS.md、docs/audits/v0.3.0/README.md 与 PROCESS.md。执行 node tools/check.mjs。先看 docs/results/T03-J210-LAB.md，复用已核验的内核、Kbuild DTB 与模块，先读 docs/results/T04-J210.md 与 docs/results/T04-J210-DOPAMINE.md。Dopamine 越狱和 iPadOS SSH 已实测，继续审计系统内交接依据。补齐完整恢复环境元数据。T02 已完成，按 23A355 检查兼容性，未完成 T04 及授权前不启动或写入设备。遵守留痕与发布规则。

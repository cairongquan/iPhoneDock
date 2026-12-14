# iPhoneDock · Agent 接手指南

[对话与改动记录](docs/history/README.md) · [GitHub 推送规则](docs/PUSH.md) · 接手时先核对最后一轮，交付前追加本轮记录。

**v0.2.0 · 2026-12-14**　先读 [D79 独立冷启动调研](research/BOOT-D79.md)。T04 的免主机、免引导板要求尚无已验证方案。先看[D79 设备树构建记录](docs/results/T03-D79.md)。接着做 **T03 完整内核和模块构建**。无需接手机、采购扩展板或重做上游调研。没有可安装的镜像，SE2 实机验收为 0/30。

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

## 需要复查源码时

原始文件在被 Git 忽略的 upstream/ 中。已有完整缓存可直接运行最后一行。缺少缓存时，从下列两种来源任选其一。联网恢复只请求清单中的公开文本文件，默认匿名访问。若匿名 API 返回 403 或原始文件请求超时，可在已安全配置 GITHUB_TOKEN 的终端重试。工具只向 api.github.com 发送该令牌，不把它写入文件。不要粘贴凭据到聊天或仓库。

```sh
# 在线，从固定提交下载缺少的文件
node tools/restore-audit-v0.1.mjs --download
# 或离线，指定包含 o、k、c、h 四个子目录的旧缓存根目录
# node tools/restore-audit-v0.1.mjs --from /path/to/upstream
node tools/audit-v0.1.mjs
```

正常应通过 30 个 SHA-256 和板型声明检查。下载中断后可重跑。已有文件哈希不符时工具会保留原件并失败，先排查本地修改，勿改清单绕过校验。缓存只是 [四仓库的 30 个样本](docs/audits/v0.1/sources.json)，缺完整内核及依赖，不能在其中直接编译。样本数与硬件验收数量相同，含义不同。

## T03 从哪里下手

| 顺序 | 操作和证据 | 完成标准 |
|---|---|---|
| 1 | 记录主机系统、架构、磁盘空间、Python 3.11+、LLVM 19 和 Linux 构建环境。先读 Orchard 的 kernel/build 及其容器依赖 | 列出可用版本和缺项。上次默认 python3 静默退出，Homebrew Python 3.12 已返回正确结果，检查标准输出 |
| 2 | 复核 [解析结果](docs/audits/v0.1/PROCESS.md)。使用清单 o、k 的固定提交，另备完整源码树，保持样本目录只读 | d79 → apple-16k / t8030-d79。不要按当前上游 HEAD 或 N104 构建 |
| 3 | 先验证设备树，再验证 Image.gz 和模块。保存最终 .config、构建命令、工具版本、文件大小及 SHA-256 | 核对 DTB 的 apple,d79、触控固件名、Z2 和无线模块、AGX 配置及实际产物。记录重复构建差异 |
| 4 | 在 docs 下新增构建记录，按 [测试模板](docs/TEST-REPORT.md) 写明实测、失败阶段和下个可复现动作 | 更新 STATUS、TASKS、CHANGELOG。未构建成功就保留 T03 未完成。原始日志和构建产物留在忽略目录 |

本轮优先完成 T03 和核对 T04，暂缓 T05、T06、底座与 3D 打印。T02 的实机身份、T04 的引导依赖和恢复路径仍未核实。未经机主明确确认，不做 DFU、刷写、改分区或其他持久修改。

## 别重复踩的坑

- SE2 的触控为 apple_z2，板型 fiti 用于无线模块。N104 的触控驱动和 moana 固件不能直接替代。
- 锁定的 DRM_AGX=m 只匹配 A12，功能为计算，不能作为 A13 图形驱动。USB 固定为外设模式，Host、充电控制、独立外屏都未跑通。
- 研发计划中的阶段日期属于估算。下一版本按实际交付判定。每次版本变动必须执行 [提交和带说明标签规则](AGENTS.md)，并验证远端。不得移动旧标签。

## 可直接交给下一位 Agent 的任务

> 请先读 AGENTS.md 和 HANDOFF.md，执行离线检查，先核对 T04 的独立启动约束，再推进 T03。D79 独立设备树已通过。先取得完整固定源码并检查 Linux 构建环境，再编译内核与模块，对照复核 DTB。暂缓底座、交互和打印。将通过项、失败日志摘要和后续步骤写回项目。保持设备离线，涉及实机操作时遵守 AGENTS.md。版本变更按仓库规则提交、打标签并推送。

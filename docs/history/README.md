# 对话和改动记录

仅限 iPhoneDock。原始聊天保存在会话应用中，仓库本地另有可见消息的脱敏副本。共享索引记录需求、答复要点、决定、失败和变更依据。仅有讨论也要追加一行。没有可靠原文时注明缺口，不凭印象伪造。更正追加新行并指明旧条目。

## 接手时先看这里

| 轮次 | 用户主题 | 答复要点与决定 | 对应记录 |
|---|---|---|---|
| 01 | SE2 能否作为 Linux 主机 | 初步比较运行方式及外设需求，尚无设备验证 | [范围](../../iPhoneDock.md) |
| 02 | 128 GB、原生系统和 USB-C | 容量待确认，区分物理接口和实际可用协议 | [设备](../../compatibility/hardware.json) |
| 03 | 3D 打印插入式机箱 | 保留手机机身，验证供电、视频、键鼠三条路径 | [总计划](../../iPhoneDock.md) |
| 04 | AI 能否完善 SE2 支持 | 先核对开源实现与设备差异，硬件能力需实测 | [上游](../../research/UPSTREAM.md) |
| 05 | 驱动和 GPU 是日用前提 | 将真实硬件渲染纳入验收 | [矩阵](../../compatibility/drivers.json) |
| 06 | 功能取舍 | 排除 Touch ID 和蜂窝，保留前后摄目标 | [矩阵](../../compatibility/drivers.json) |
| 07 | 何时接机 | 先准备环境，首次识别只读 | T02 |
| 08 | 建立 iPhoneDock 文档 | 汇总目标及研发计划 | [总计划](../../iPhoneDock.md) |
| 09 | 内屏变键盘和触摸板 | 外屏独立桌面，内屏五种控制模式 | T05 |
| 10 | P1 与阶段工期 | 拆分细项、预算和验收 | [路线图](../../ROADMAP.md) |
| 11 | AI 主导研发 | 分开软件工作与人机配合，工期为估算 | [路线图](../../ROADMAP.md) |
| 12 | 查找类似项目 | 索引 Orchard、Cascadia、Hoolock 等技术参考 | [调研](../../research/UPSTREAM.md) |
| 13 | 创建 GitHub 仓库 | 私有仓库和离线检查。常规推送失败后用 API 同步 | 7290b7a、ab2f495 |
| 14 | 评估整体可行性 | 值得探索，GPU、外屏、供电和重启仍有风险。历史概率仅为主观估计 | [状态](../../STATUS.md) |
| 15 | v0.1 审计并要求版本留痕 | 验证两板型和 30 个样本，未编译。建立版本提交和标签规则 | ec036b1 · v0.1 |
| 16 | 下一位 Agent 快速接手 | 增加指南和源码恢复。匿名限流后经认证完成 | 32b3c61 · v0.1.1 |
| 17 | 每轮对话、回答、改动留痕 | 回填历史消息，增加本地事件日志、项目钩子与共享索引。钩子信任待确认 | v0.1.2 |
| 18 · 2026-12-14 | 完善推送规则并同步 GitHub | 新增发布工具与本地回归。测试继承全局配置时出现额外标签，隔离后通过，增加远端全标签比对。上一轮 0724cc8 | [流程](../PUSH.md) · v0.1.3 |

前 17 轮于 2026-12-14 按可见项目会话回填，编号为主题顺序。早期尚未建仓的文件编辑没有独立 Git 快照。后续按日期、序号、需求、答复、改动和验证追加。当前提交可用标签或 git log -- docs/history/README.md 定位，后续轮次可补前一轮哈希。纯讨论不必提升项目版本。

## 本地自动记录与补记

- [Codex 配置](../../.codex/hooks.json) 仅对加载该项目配置并已信任钩子的会话生效。在该项目启动支持 hooks 的 Codex，运行 /hooks 审阅并信任 UserPromptSubmit、PostToolUse、Stop，再发一条测试消息，核对本地统计。具体行为见 [官方说明](https://developers.openai.com/codex/hooks/)。其他客户端或从其他目录打开的会话需要手动记录。
- UserPromptSubmit 记录问题，Stop 记录可用的最终回答。工具调用后检查 Git 工作区，变化时记 HEAD、状态、已跟踪差异摘要哈希。未跟踪文件只记录路径状态。中间进度、未送达的事件和取消的回合由 Agent 补记，不能靠 Stop 保证。不要在本项目会话处理其他私事。
- [记录工具](../../tools/journal.mjs) 使用 Node.js 20+。在根目录运行以下命令。每段消息通过标准输入传入，结束用 Ctrl-D。先核对已有记录，避免重复。只记录用户可见内容，不导入内部推理、工具原始输出、设备标识、凭据或其他项目对话。基础过滤不能保证识别所有敏感数据，输入前先脱敏。
- 事件保存在 .journal/events.jsonl，逐条追加，按 recordedAt 记录写入时间。补录轮次另有 turnStartedAt。目录被 Git 忽略，默认仅本机用户可读，未加密。不要将原文、日志或凭据加入版本库。迁移机器时默认只继承共享索引和 Git 历史。
- Git 提交是可回放的代码版本。每个独立改动及时提交，记录失败尝试和回退原因。运行 commits 可按完整 SHA 补录所有当前分支可达提交及路径，重复运行不新增相同 SHA。用 git show 查看实际补丁。工具间未保存的逐键编辑、忽略文件和未提交就被覆盖的中间版本无法保证恢复。

```sh
node tools/journal.mjs status
node tools/journal.mjs user
node tools/journal.mjs progress
node tools/journal.mjs assistant
node tools/journal.mjs decision
node tools/journal.mjs correction
node tools/journal.mjs change
node tools/journal.mjs commits
git log --oneline --decorate
```

当前开发机在本仓库安装了本地 post-commit 钩子，每次提交后运行 commits。该钩子不会随克隆迁移。换机后若无此钩子，提交后手动执行同一命令即可补齐。v0.1.2 在临时仓库中模拟验证了三种 Codex 事件、重复事件去重、测试凭据遮盖和 Git 忽略规则，客户端真实调用仍需启用后核对。

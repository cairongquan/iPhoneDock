# T04 · iPhone SE2 能否从关机状态独立启动原生 Linux？

> 历史研究，仅供追溯。目前只推进 [J210](../docs/J210.md)，下文不作为当前任务或验收条件。

2026-12-14 · iPhone12,8 / D79 / A13 T8030 · 公开资料审查 · **阻塞，未上机**

**结论：本次没有找到 D79 在完整关机后，仅按电源键即可进入原生 Linux 的可复现实证。** Orchard 的上层安装方案明确依赖外部主机再次启动；底层 D79 配置只报告了构建情况。现有公开证据不足以给出符合要求的安装方案。这一结论限于本轮所查资料，不断言未来不可能。

## 1. 产品决定

机主可以放弃 iOS、蜂窝通话及其他手机用途。保留 iOS 不作为交付条件，删除 iOS 也不是通过条件。安装、开发和日常冷启动分开记录。Mac 可用于编译和一次性安装研究。日常冷启动必须由 SE2 自行完成，不依赖电脑、外部引导板、底座代启动、网络主机或人工先打开 iOS 应用。Lightning 留给供电、显示和外设，冷启动时不能要求改接调试线。

机主接受最终设备用途改变。本轮只授权调研、文档和仓库同步，不执行清除、恢复、刷写、接机或分区变更。

## 2. 真正缺失的环节

[Apple 的 iPhone 启动说明](https://support.apple.com/zh-cn/guide/security/secb3000f149/1/web/1) 描述了硬件信任根与逐级验证。正常开机时，芯片中的 Boot ROM 验证 iBoot，后续环节继续校验系统内核。改变用户存储布局不会改变芯片内的第一段程序。iOS 会话中的权限也不能证明下次冷启动具有相同能力。

| 需要回答的问题 | 现有证据 | 尚缺什么 |
|---|---|---|
| 关机后谁先运行？ | Apple 的启动链先于 Linux 文件系统运行 | D79 无外部参与时能自动进入本机 Linux 加载流程的证据 |
| 内核和设备树能否准备好？ | [T01](../docs/audits/v0.1/README.md) 已确认专属目标和匹配项 | T03 的实际构建产物、版本和哈希 |
| Linux 的文件放在哪里？ | RAM 可以承载临时系统，内置存储可以保留根文件系统 | D79 的存储可靠性、读写安全和跨冷启动持久性 |
| 进入 Linux 后能否独立工作？ | 其他型号有原生运行报告 | D79 实机日志、图形、充电、外设和长时间复测 |

**最容易混淆的两次启动。** 第一次安装时，主机可以在设备 RAM 中启动临时环境。安装后即便系统和启动条目已在内置存储，仍要有人先启动读取这些条目的加载器。Omarchy A 的[安装架构](https://github.com/OrchardLinux/omarchy-a/blob/6ed997775565265835e044738df3411928da7b5d/docs/how-it-works.md#L22-L48)和[每次冷启动的说明](https://github.com/OrchardLinux/omarchy-a/blob/6ed997775565265835e044738df3411928da7b5d/docs/how-it-works.md#L94-L98)分别覆盖这两步。当前这条路线仍由主机发起后一步。把 Linux 文件从 RAM 搬到存储，解决的是文件能否保留。

## 3. GitHub 交叉核对

| 来源 | 本次确认的内容 | 对 SE2 的判断 |
|---|---|---|
| [Orchard D79 配置](https://github.com/OrchardLinux/orchard/blob/93b6b79f37659ff2cd0fd82b40114b79cf857022/devices/d79/device.toml#L6-L30)及 [A13 工程记录](https://github.com/OrchardLinux/orchard/blob/93b6b79f37659ff2cd0fd82b40114b79cf857022/docs/bring-up/a13.md#L1-L6) | 明确对应 iPhone12,8。工程记录把 RAM 启动列为首轮尝试，专属配置尚未报告在该板启动 | 与 [SE2 安装页](https://orchardlinux.org/devices/iphone-se-2020/) 的未实测标注一致。网页只列通用准备项，不能据此判定只有电脑和线就能成功 |
| [OrchardLinux/linux PR 144](https://github.com/OrchardLinux/linux/pull/144) | 增加 A13 板级设备树及共享驱动支持 | 内核获得执行后才用到这些描述。该 PR 不能证明独立冷启动 |
| [Omarchy A](https://github.com/OrchardLinux/omarchy-a/blob/6ed997775565265835e044738df3411928da7b5d/docs/how-it-works.md#L94-L98) | 说明持久安装后的冷启动仍需主机 | 即使安装完全成功，也无法按现有公开流程通过本项目的免主机要求 |
| [Project Cascadia A13](https://github.com/rzxvx/Project-Cascadia/blob/c277add24f9b5e5606a116595e59d653fa18f8a0/devices/a13/README.md#L1-L16) | N104 iPhone 11 报告内置存储与原生桌面，仍需外部启动硬件 | 同一 SoC 提供运行阶段参考，不能证明 D79 成功，也不能证明 D79 必须采购某块板 |
| [iDroid openiBoot](https://github.com/iDroid-Project/openiBoot/blob/866562fdb1cfd019bcd77885c80fbf0af65d5c15/README.md#L35-L62) | 列出早期 iPhone、iPod 和 iPad 构建目标 | 历史案例的机型和代际与 D79 不同，不把旧机的引导菜单计入本机能力 |
| [Corellium Project Sandcastle](https://github.com/corellium/projectsandcastle/blob/03db9c6ae04141eb940f3b9f56d446f50d57fadf/README.md#L1-L25) | 区分内核、RAM 磁盘和支持工具 | 可参考系统构成，所查说明未给出 D79 无外设冷启动记录 |
| [AsahiLinux m1n1](https://github.com/AsahiLinux/m1n1/blob/1c6e5d8914628250709350418546f6bdc426f8cd/README.md) | Apple Silicon 加载器及平台研究项目 | 加载器能装载内核，仍需证明它在 SE2 上如何由设备自行启动。Mac 上能使用的启动策略不能直接推定适用于 iPhone |

检索覆盖 D79、iPhone12,8、SE 2020 与 Linux、untethered、cold boot 等组合，并复查 [Orchard 组织 D79 记录](https://github.com/search?q=org%3AOrchardLinux+D79&type=issues) 及 [Omarchy A 讨论](https://github.com/OrchardLinux/omarchy-a/issues?q=untethered)。后两项仅供继续追踪，检索结果会变化。上表的源码链接固定在调研提交。本轮查阅的 Orchard 版本与 [T01 原始锁](../docs/audits/v0.1/sources.json) 分开保存，未改变 T03 构建基线。

## 4. 通过条件与复查表

沿用[总计划](../iPhoneDock.md)的连续五次要求。先取得能够复核的独立启动路径和恢复评估，再安排实机验证。下表是空白记录格式，当前成功次数为零，尚未开展试验。

| 阶段 | 可接受的证据 | 不足以通过的情形 |
|---|---|---|
| 机型 | 脱敏的 iPhone12,8 / D79 身份、内核与构建标识 | 仅有 A13、iPhone 11 或第一代 SE 的演示 |
| 启动前 | 完整关机，先在无底座、无数据线、无网络引导的条件下检查 | 熄屏唤醒、热重启、电脑启动后再拔线 |
| 内核与用户空间 | 连续记录从关机、按电源键到原生内核日志、系统版本和本地 Shell；可在开机后导出脱敏日志 | 只有 Linux 桌面截图、虚拟机、远程终端或运行于 iOS 的应用 |
| 持久性 | 记录根文件系统来源和无敏感信息的测试文件在关机前后的哈希 | 只看到内置分区或只有 RAM 系统 |
| 最终桌面 | 连续五次从关机进入 Linux 桌面，无引导板、无主机、无插拔换线，另测接入正常扩展坞时的表现 | 只能启动一次，或底座需要另一台设备替手机发起启动 |

每次记录日期、机型、构建、启动前状态、连接物、是否人为启动 iOS 应用、内核版本、根文件系统来源、到达 Shell/桌面的时间、结果和脱敏证据路径。证据不足保留未验证状态。单次 Shell 只算开发里程碑。

## 5. 下一步与停止条件

- T04 继续追踪同板型公开实证。优先向上游核实三件事：D79 是否已有真机 Linux 日志；关机后再次启动到底需要哪些外部设备；是否有不改变现有存储、可恢复的评估路径。本轮未向维护者发送消息。
- T03 可并行做离线构建，保留可复用产物。独立启动仍受阻时暂缓采购、改分区、删除 iOS、锁定底座结构及承诺交付日期。
- [Apple 的恢复说明](https://support.apple.com/en-us/118107) 指出电脑恢复会抹掉数据并安装最新系统。不能承诺回到当前 iOS 版本、保留越狱状态或恢复所有本地数据。后续要先确认备份、所有权和恢复能力，再单独决定是否上机。

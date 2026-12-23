# 第 270 轮 · J210 Host 移植准备

2026-12-23 · Codex · Mac 主机离线测试 · 第 12 项不提升。仅新增[移植计划](../J210-USB-HOST-PLAN.md)和[操作手册](../J210-USB-HOST-RUNBOOK.md)及交接记录。对照[第 269 轮](J210-USB-HOST-269.md)固定的 Linux 6f022a99 与 #559 230f02a3。未修改驱动或上游版本。

- 核对基线 J210 DTS、16 KB 配置文件路径以及参考分支角色配置和主机选择顺序。7 个 shell 代码块通过 sh -n。源码下载、Linux 内核构建、故障注入和上机步骤未执行。
- 本机运行手册第 1 节。资源审计识别 J210 的 i2c3 与 SMC rLD6，ready_for_host_boot 为 false。禁用节点合并通过一次，输出 SHA-256 为 `89df5818f9ae77ac741f2ba1519b252e8426ca4a68e78e5935a337ae76774b84`。默认 shasum 遇到 locale 错误，指定 LC_ALL=C 后通过。
- git archive 副本缺少 .git，check.mjs 失败。改用独立 Git 克隆复核基础检查、6 项资源测试、3 项拓扑测试、7 项桌面测试和启动模拟。原工作区另有未提交的桌面测试，未计入克隆结果。
- 未接机，供电、温度、枚举、恢复和 DL-6950 均未测。下一步确认实际运行镜像来源和模块导出接口，再开始独立内核构建。复核 `node tools/check.mjs` 和 `git diff --check`。

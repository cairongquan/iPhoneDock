# J210 接手指南 · v0.3.4

只推进机主的 iPad mini 5 Wi-Fi 64 GB（iPad11,1 / J210AP，A12）。[设备记录](docs/J210.md)已确认身份。先读 [协作规则](AGENTS.md)、[最新讨论](docs/history/README.md)、[状态](STATUS.md)和[任务](TASKS.md)。

## 新克隆先做离线检查

在仓库根目录使用 Git 和 Node.js 20+。基础检查无需上游缓存、外部服务或连接 iPad。

~~~sh
git status --short --branch
git log -1 --oneline --decorate
node tools/check.mjs
~~~

## 下一项工作

1. 对照[上游记录](research/UPSTREAM.md)和[固定源码审计](docs/audits/v0.3.0/PROCESS.md)，找出与 J210 对应的启动阶段和缺失证据。保留固定版本，另记新的上游提交。
2. 核查[内核与模块](docs/results/T03-J210-LAB.md)、[恢复审查](docs/results/T04-J210.md)及[离线检查](docs/results/PRE-J210.md)。有原实验缓存的 Mac 可用 `/usr/bin/python3 tools/preflight/report.py --verify` 复核。缺缓存时记录未运行，不能据此判定硬件失败。
3. 原生启动与恢复条件未确认，默认包禁用 SSH。先列明风险和恢复路径，按操作取得授权。M1 需从 Mac 经 USB 网络登录本机 Linux 并重连，排除 [iPadOS SSH](docs/results/T04-J210-DOPAMINE.md)。
4. M1 通过后再做 M2。先复用 [Debian ARM64 XFCE 实验](docs/results/v0.3.4/README.md)，在内屏验证操作和刷新。GPU、外屏及独立启动另验。

每轮用[报告模板](docs/TEST-REPORT.md)记录结果，更新状态与任务。历史报告不改写。涉及版本或发布时按[推送规则](docs/PUSH.md)处理。

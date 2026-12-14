# v0.1 审计过程与复核

2026-12-14 · macOS · 只读源码检查 · [审计结果](README.md)

## 取证顺序

1. 从 [调研快照](../../../research/upstream.json) 的三个提交读取 GitHub 仓库树，按设备、平台、构建、图形和许可证筛选。原始文件请求部分超时，改用同一提交的 GitHub Blob 或 Contents API，按 Git blob ID 校验。原始材料仅存放在已忽略的 upstream 目录。
2. 从 Orchard 平台描述及 kernel/upstream.lock 追到第四个仓库 OrchardLinux/linux，按锁定提交读取 Makefile、defconfig、DTS、DTSI 和两份触控驱动。对照 N104 时区分 Orchard 的板级描述和 Cascadia 自己的首启动树。
3. 阅读解析器后，只运行其型号和平台查询。默认 python3 返回 0 却无输出，未采信。改用 Homebrew Python 3.12，验证两个正例和一个反例。静态追踪 kernel/build、platform_layer.py 与 assemble.py，未执行构建或安装。
4. 将最终选作复核输入的 30 个文件按原始字节计算 SHA-256，写入 [清单](sources.json)。按触控 compatible、模块配置、固件路径、无线板型、USB 角色与 GPU 声明交叉检查。文件数与 30 项硬件验收数量恰巧相同，两者没有一一对应关系。
5. 本次范围到静态声明和解析结果为止。未生成最终 .config，未验证链接、模块加载、设备枚举、GPU、外屏、供电或恢复。上游实验结果没有升级为本机状态。

## 复核方法

在项目根目录下，按清单 repos 的 o、k、c、h 对应 Orchard、Linux、Cascadia、Hoolock。将各自固定提交的清单文件按仓库相对路径放在 upstream/对应字母/ 下，保留换行和原始字节。也可传入包含这四个目录的其他根目录。工具只读取本地文件，无网络请求。

```sh
node tools/audit-v0.1.mjs upstream
node tools/check.mjs
git diff --check
```

首项实测通过，核对 30 个哈希、内核版本锁和静态声明。缺少文件、内容变化或断言失败都应返回非零。普通仓库检查不要求下载上游文件。

复查上游查询使用 Python 3.11 以上。本轮使用 Python 3.12，工作目录为 upstream/o。

```sh
python3.12 -IB kernel/series.py --resolve d79
python3.12 -IB kernel/series.py --resolve n104
python3.12 -IB kernel/series.py --platform d79
python3.12 -IB kernel/series.py --platform n104
python3.12 -IB kernel/series.py --resolve invalid-board
```

| 查询 | 本轮输出摘要 | 退出码 |
|---|---|---|
| resolve d79 | apple-16k t8030-d79 | 0 |
| resolve n104 | apple-16k t8030-n104 | 0 |
| 两次 platform | 均为 arm64、Image.gz、arch/arm64/boot/dts/apple、kernel/upstream.lock、orchard_apple16k_defconfig、main、m1n1 | 0 |
| resolve invalid-board | Unknown device or platform 后跟无效名称 | 1，预期拒绝 |

下一轮按 [任务清单](../../../TASKS.md) 进入 T03。保留独立的构建日志和产物哈希，避免覆盖本标签的审计基线。

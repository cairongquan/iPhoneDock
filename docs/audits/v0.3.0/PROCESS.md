# J210 审计过程与构建记录

2026-12-14 · [结论及真机门槛](README.md) · [输入清单](sources.json) · [检查与构建脚本](../../../tools/j210.mjs) · [回归测试](../../../tools/test-j210.mjs)

## 过程

1. 在 v0.2.1 基线检查旧审计、设备计划、工具和缓存。隔离使用 upstream/j210 和 build/j210，保留 D79 证据。
2. 依据 Orchard 提交 571870824185064137822d968991831e394f7859 的平台锁选择 Linux 6f022a996b9d5a4696cd5aa183085788641af508。固定 13 份 Orchard、24 份 Linux 文件。获取部分样本时连接失败，重试成功。复用同内核的 6 份绑定头文件并比对旧清单。Orchard 的 LICENSE 标注 GPL-2.0-or-later，内核 COPYING 为 GPL-2.0 WITH Linux-syscall-note，J210 板级 DTS 为 GPL-2.0+ OR MIT。复用前逐文件核对 SPDX。仓库只保存哈希、分析和本项目工具。
3. 从机型追到平台、内核锁、Makefile、DTS 与共享 SoC、iPad、PMGR、PMIC 文件。跟踪 DWC2、ConfigFS、USB 网络、串口和恢复 SSH 声明。只读取上游脚本文本。未运行这些脚本，未连接 SSH 服务。
4. macOS arm64，Apple Clang 17.0.0、DTC 1.7.2。仅从已核对的输入复制 DTS 和头文件，按内核别名将 input-event-codes.h 映射到 dt-bindings/input/linux-event-codes.h。Clang 隔离预处理，DTC 使用 -@ 保留符号，fdtget 反查。首次系统 shasum 受 locale 影响，改用 LC_ALL=C 并以 Node SHA-256 复核。
5. 完整内核归档的 HEAD 返回 200，实际 GET 返回 HTTP 429。改用固定提交的浅层 Git fetch，两分钟未收到对象后停止。主机 GNU Make 3.81，未发现 Linux 构建容器运行时 Docker、Podman 或 ld.lld。没有完成内核源码获取和 Linux 工具链准备，未执行完整 Kbuild。不得将此写成内核编译失败或成功。

## 离线结果

| 项目 | 观察 |
|---|---|
| 哈希及声明检查 | 37/37。检查依据是固定快照，不能证明真实硬件行为 |
| DTB | build/j210/t8020-j210.dtb，55,744 字节。两次临时目录编译逐字节一致，离线恢复后再次一致 |
| SHA-256 | `14f30ac4ba45dd8e6a4c45789f5d52076c1ddb4800a9d7dd03e204d04816823f` |
| 机型 | Apple iPad mini 5 (Wi-Fi)，apple,j210、apple,t8020、apple,arm-platform，tablet，6 个 CPU 节点 |
| USB | apple,t8020-dwc2、apple,dwc2，peripheral。上游仍未实测串口和网络 |
| 显示告警 | unique_unit_address。backlight 与 dsi 共用 0x230400000 起始地址，两个节点及 chosen 下 framebuffer 均为 disabled。保留告警，待核查加载后状态，不能推定点屏结果 |
| 负例 | 模拟错误机型标识和 Host 模式均被拒绝。改动 SSH 样本后哈希失败，恢复器拒绝覆盖已有文件 |
| 旧基线 | D79 的 45 份输入、v0.1 源码检查、静态模块检查和 D79 回归通过 |

## 复现

在仓库根目录使用 Node 20+、Git、Apple 命令行工具、curl、tar 和 shasum。仅首次准备需要网络。源码与产物均忽略，未发布镜像。

```sh
node tools/check.mjs
node tools/restore-audit-v0.1.mjs --j210 --download
sh tools/prepare-dtc.sh
node tools/j210.mjs
node tools/j210.mjs --build
node tools/j210.mjs --verify build/j210/t8020-j210.dtb
node tools/test-j210.mjs
```

离线时用 `--j210 --from /path/to/upstream/j210` 替代下载参数，准备好 build/t03/bin 下的 dtc 和 fdtget 后跳过工具下载。测试实际使用离线恢复。新下载模式未从空缓存完整复跑。若源文件不匹配先查明原因，不跳过校验。独立 DTB 的哈希只用于上述流程，不能要求 Kbuild 产物完全相同。

下一轮先在具备完整源码与 Linux 工具链的环境核对最终 .config、Image.gz、模块、Kbuild DTB 与恢复环境所需的文件，再审查实际设备版本和恢复边界。结果更新到 [任务清单](../../../TASKS.md)。

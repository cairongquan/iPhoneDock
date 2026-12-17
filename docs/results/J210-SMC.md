# J210 SMC 超时调查 · 2026-12-17

## 证据边界

机主提供安装 XFCE 前的控制台照片。约 578.28–590.95 秒可见 macsmc 23e400000.smc 反复发送失败，电池 status、外接电源 online 均返回 -110。相邻发送失败可相隔约 512 ms。照片没有首次故障、命令参数、版本和触摸事件。机主确认手指点击软键盘无法输入。没有同期触摸事件记录，无法单独据此归因。照片与[首版触摸测试](J210-TOUCH.md)的约 2.337 秒命令超时分属不同观察，不能拼成一次启动。

对照 OrchardLinux/linux 189dc4e4c75b911aa3a927b86d360fd8c15bf166，Makefile 为 7.3.0-rc1，apple_z2.c 与本地触摸研究副本逐字节一致。尚未证明实机和照片内核来自该提交。原版和候选 DTB 的 SHA-256 与触摸记录一致。两者 SMC 节点同为 /soc/smc@23e400000，compatible 同为 apple,t8020-smc、apple,t8103-smc，mboxes 均为 0x5b。候选新增 regulators 子节点。

## 驱动路径

- [macsmc.c](https://github.com/OrchardLinux/linux/blob/189dc4e4c75b911aa3a927b86d360fd8c15bf166/drivers/mfd/macsmc.c#L575-L590) 先读 #KEY，再尝试启用 NTAP 通知，然后注册电源子设备。若照片内核沿用此逻辑，至少一次读取成功。NTAP 返回值未检查，不能据此判断它成功或失败。
- [命令函数](https://github.com/OrchardLinux/linux/blob/189dc4e4c75b911aa3a927b86d360fd8c15bf166/drivers/mfd/macsmc.c#L127-L136) 区分发送返回错误和发送成功后 500 ms 没等到完成信号。前者经过 [RTKit](https://github.com/OrchardLinux/linux/blob/189dc4e4c75b911aa3a927b86d360fd8c15bf166/drivers/soc/apple/rtkit.c#L670-L699)。[邮箱](https://github.com/OrchardLinux/linux/blob/189dc4e4c75b911aa3a927b86d360fd8c15bf166/drivers/soc/apple/mailbox.c#L168-L211) 发现队列满后等待发送空闲中断，500 ms 可返回 -ETIMEDOUT。符合照片节奏，但报错没打印发送返回值，无法断言队列堵塞、漏中断或固件停滞。
- [电源查询](https://github.com/OrchardLinux/linux/blob/189dc4e4c75b911aa3a927b86d360fd8c15bf166/drivers/power/supply/macsmc-power.c#L568-L571) online 读 CHIS，status 涉及多次读取。[触摸供电](https://github.com/OrchardLinux/linux/blob/189dc4e4c75b911aa3a927b86d360fd8c15bf166/drivers/input/touchscreen/apple_z2.c#L3599-L3623) 先模拟电源，后 LDO。[T8020 映射](https://github.com/OrchardLinux/linux/blob/189dc4e4c75b911aa3a927b86d360fd8c15bf166/drivers/regulator/macsmc-regulator.c#L91-L98) 分别写 rLD5 和 rLDn。共同依赖支持优先检查 SMC。尚无首个失败键或证据证明触摸控制器响应。
- [上游 kexec 修改](https://github.com/OrchardLinux/linux/commit/e12cd630b) 针对 XR 切换内核时的关闭流程。未确认 J210 经历该路径，不直接套用。

## 下次只读验证

在项目根目录对单次启动的完整单调时间内核日志运行 `awk -f tools/touch/smc.awk < 单次日志`。原始日志留在忽略目录。确认日志覆盖启动初期，否则只称最早可见错误。分别比较默认项和早加载测试项。记录首个回复超时的操作和白名单键名、发送失败、供电错误的顺序。若早加载仍晚于故障，检查依赖就绪时间。若供电通过，再验证绑定和触摸事件。若默认项也失败，先排查邮箱收发中断及 RTKit 状态。不要反复轮询电池或写电源键值。

`sh tools/touch/test-smc.sh` 使用合成日志，覆盖发送失败计数、回复键解码、未知键隐藏及空日志。不能代替实机验证。

## 第二轮 · 区分启动失败和运行中失去响应

[XR 上游报告 #480](https://github.com/OrchardLinux/linux/pull/480) 发生于 kexec 后唤醒，错误 -62，两项电源设备均缺失。照片里两项设备已经注册且属性读取为 -110。暂不套用该修复。[共享邮箱修复 c96a209](https://github.com/OrchardLinux/linux/commit/c96a209929fb10fc60272fa4edc6b9730f4b128b) 针对多发送者等待同一完成信号和超时后中断未关闭。对照源码已包含 tx_mutex、tx_irq_armed 和超时清理。实机内核是否包含需检查包来源，版本号不足以判断。该问题也无法单独解释首个回复超时。

用 dtc 分别反编译 installed.dtb 和 candidate.dtb，SMC 的 0x5b 均指向 mbox@23e408000。硬件中断顺序 253、254、255、256，触发标志均为 4。匹配表走 t8015 兼容项。[邮箱驱动](https://github.com/OrchardLinux/linux/blob/189dc4e4c75b911aa3a927b86d360fd8c15bf166/drivers/soc/apple/mailbox.c#L486-L516) 按名字使用 send-empty 和 recv-not-empty。Linux 虚拟中断号可变。对比只能说明覆盖未改变这些字段，不能证明原配置正确。

### 实机一次采样

在 Mac 项目目录运行 `sh tools/touch/observe.sh` 只生成脚本文本。将其标准输出通过已有 Debian 管理会话送入 sh 标准输入，无需复制文件。刚启动且未休眠时采样，保持清醒。读取注册目录、两次中断计数及本次启动内核日志，不轮询电池、不写控制器、不输出原始日志。优先使用 journalctl，退回 dmesg 时早期记录可能已被覆盖。window_count 是按 uptime 对齐的约 10 秒区间，经历休眠后不可靠。无对应行不能推定成功。

| 观测 | 判读 |
|---|---|
| 出现 wake_error 或 init_timeout | 单独调查唤醒或初始握手 |
| 同期持续报错且 recv 增长 | 仍有邮箱中断，检查序号、端点与通知，不能证明目标回复到达 |
| 同期持续报错且 recv 无增长 | 核对通信停滞、接收中断及 RTKit 状态，无法区分固件未回复和中断未送达 |
| send 无增长 | 仅队列满后才临时启用该中断，单独为零无诊断意义 |
| IRQ_UNAVAILABLE | 快照不完整、名称不匹配或计数不可比，不当成零 |
| rail_reply_timeout | 只对白名单命令的回复超时解码。原始发送失败没有键值。v0.3.5 候选可另报 rail_send_failure，限速后计数仅代表可见日志 |

合成测试已覆盖多核求和、不同邮箱隔离、缺失行、首次与后续超时、时间窗口、无关字段过滤和非 J210 拒绝。尚未在实机执行。

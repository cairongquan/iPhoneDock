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

## 2026-12-17 · 第二版实机失败与独立对照项

J210 Debian 7.3.0-rc1-orchard-apple-16k，第二版 initrd-early 哈希与记录一致，含 Z2 模块与固件，未列出 SIO 模块。当前 SPI 与 SIO 已绑定，四项校准存在，根文件系统固件通过。apple_z2 已加载但 spi0.0 未绑定，最终仅剩电源和 GPIO 输入。没有手指输入可验。

以本次 dmesg 内核时间为准，journal 的早期消息显示时间不同。0.343 秒系统开始关闭未使用电源域，1.025 秒 B0AT 温度读取首次超时，2.520 秒出现 SIO 协议，2.588 秒临时注册触摸，5.441 秒首次发送失败，5.956 秒模拟供电使能失败，5.963 秒探测退出 -110。245.380 秒内核停用 macsmc-battery 温度监测，回读 disabled。不能据此推断电池真实温度或其他保护状态。

六次可见启动均记录 8 次回复超时，随后大量发送失败。首次超时 2 次 B0AT、4 次 CHIS。最近两次有触摸注册与供电错误。当前 10 秒窗口 19 次发送失败，收发中断增量均 0。约 330 秒时 smc-i2cm1 为 off-0，累计 active 230 ms，设备列表为空。上述关联不证明因果。

获授权仅新增 j210-smc-test。复用现有内核和第二版 initrd，设备树只增加 SMC 对现有 smc-i2cm1 域的引用。由 [校验脚本](../../tools/touch/verify-smc-test.sh) 比较排序后的树。实机回读 DTB SHA-256 b8f7bfc611f8b6158cc092c7e8562b7d83fe068cb334b9a9d99ee70c02def27a。正式项、原测试项、默认配置、原测试树与 initrd 校验不变。未重启，未验证改动有效性。

下次确认 SMC_I2CM1_LINK_PRESENT 和域状态，再比较 B0AT、CHIS、邮箱中断、温度监测和 Z2 绑定。温度监测异常时停止负载测试，避免无人照看充电。异常时改选原启动项。未改动现有快捷命令。

## 2026-12-17 · 第三版实机与一次临时复测

机主启动 j210-smc-test 后仍无法触摸。J210 的 SMC_I2CM1_LINK_PRESENT 成立，域为 ON，消费者含 23e400000.smc。启动约 176 秒时累计开启约 175.76 秒。被动观察 10 秒邮箱计数未动，但读取电源属性时接收计数从 282 增至 298。电量 100%，19.2 °C，Full，外接电源在线。约 270 秒仍在监测温度，观察期间未见上轮发送超时。仅证明本次采样正常，长期充电保护未验收。

SIO 和 SPI 已绑定。Z2 在 2.71 秒短暂注册输入设备，11.75 秒以 -71 退出。经机主许可仅重试绑定一次，临时打开 13 个阶段日志点，结束后已核对恢复，驱动仍未绑定。未改启动项或重启。

- 267.08 秒收到固件就绪中断。平台 32，接口 17，最大包 4402。D9 成功，面板范围 11980 × 15974，DB 和 73 也读成功。
- 270.05 秒，9D 返回状态 2、长度 0，随后初始化失败。对照 OrchardLinux/linux 的 189dc4e4c75b911aa3a927b86d360fd8c15bf166 中 drivers/input/touchscreen/apple_z2.c 第 2717–2726 行，该组合仅在 J71b 被接受。J210 回退匹配 J171A，进入 EPROTO。该回复是否表示不支持此报告仍是推断。
- 离线候选只为兼容 apple,j210-touchscreen 的 J171A 路径接受上述组合，沿用 J71b 的跳过 9D/BF 写入分支。未验证后续中断或真实手指事件。

### 离线复核

在 Mac 的 build/j210-protocol 放入上述版本 apple_z2.c 和对应 d21、j72、n61 头文件，以及实机解压的 config、原模块 original.ko。沿用 build/v031 离线缓存，运行 `sh tools/touch/lab/build-j210-9d.sh`。源码散列由生成器校验。模拟测试编译实际条件，三种驱动分组、两种设备匹配及状态和长度分别 0–255，共 393216 例通过。

历史内核树 6f022a99，Alpine clang 19.1.7。原模块与重建基线的 .text SHA-256 均为 ab1f10e01a2002b811ff46a1534ad2e2fe2cb6693e2dd44ff04164035c0262cb，未定义符号列表相同。候选 .text 为 54165e224a4d5a8ec18031c7e6fc628b37edaeec86478a2a90313f82f31393e5。三者 vermagic 一致，完整模块散列不同。历史树 olddefconfig 有差异，缺 Module.symvers，modpost 允许警告。候选新增 of_device_is_compatible 依赖，不能据此认定可加载。

下一步先核对目标内核导出符号和构建配置，匹配后另行授权实机试验。验收依次检查绑定保持、手指触发中断、连续多点坐标与抬手事件、XFCE 点击。未安装候选，原启动项不变。

## 2026-12-17 · J210 9D 候选首次实机绑定

机主同意一次临时换入。运行内核 7.3.0-rc1-orchard-apple-16k 对候选全部 120 个未定义符号均有导出记录，含新增 of_device_is_compatible。原驱动无绑定且引用计数为零，核对磁盘原件、候选 SHA-256 和 vermagic 后正常卸载原模块，从 tmpfs 加载候选一次，未强载。候选 SHA-256 为 71f5830a85581b689910c7b5d34d548f223510ae83ad5cceaaa6560fba073946。临时文件及目录已删除。原模块和启动项未改，重启不会保留修正。若需恢复，正常重启选原 SMC 测试项即可回到原模块。

- 784.32 秒注册手指设备，793.32 秒注册笔设备，spi0.0 保持绑定 apple-z2。此次未复现 -71。udev 标注 ID_INPUT_TOUCHSCREEN=1，Xorg 用 libinput 添加 TOUCHSCREEN。显示名 iPad 8 Touchscreen 来自兼容驱动，实际设备仍为 J210。笔设备注册不代表笔功能通过。
- 本次 event2 是手指，event3 是笔。触摸中断 apple-z2-irq 为 GPIO 208、IRQ 65。三个观察窗口（25、60 和 45 秒）内 IRQ 合计保持 15，未读到手指事件。尚无同时段操作确认，不能认定手指测试失败或通过。
- 下一次采样先按设备名和 SPI 路径重新定位节点，机主同步点按、滑动和抬手。对比中断增量、ABS_MT_TRACKING_ID、X/Y 和 SYN_REPORT。若无中断先查控制器上报与 GPIO，若有中断无事件再查包解析，若有事件再看桌面映射。未进行第二次重载。

## 2026-12-17 · 首次确认 XFCE 手指触摸可用

机主在上述临时换入后确认手指能操作桌面。约 1081.37 秒再次只读检查，spi0.0 仍绑定 apple-z2，event2 仍为手指设备。IRQ 65 各核累计 419 + 2 + 0 + 5 + 2 + 2 = 430，比此前 15 增加 415。这个增量支持机主反馈，不能换算为点击次数。此前三个静默窗口没有同步操作确认。本次未录制实际坐标，未单独验收多点、笔、休眠唤醒和冷启动。

Mac 已在忽略目录 build/j210-protocol/verified/apple_z2.ko 留存上节同一散列的模块。已验证组合为 j210-smc-test 加临时 9D 模块，单独运行原快捷命令不会加载该修正。下一步建议经确认后新增独立测试启动项，保留原有入口，验证重启后无需手动换入即可触摸。本轮未写设备或更改默认项。

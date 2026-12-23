# 第 269 轮 · A12 USB complex 主机选择对照

2026-12-23 · Codex · J210 / iPad11,1 · 第 12 项。离线源码核对，未接机、构建、改电源或读写寄存器。第 258 轮保留原文，本轮修正其仅靠 PHY 选择角色的判断。

[Orchard #654 最新成功对照](https://github.com/OrchardLinux/orchard/issues/654#issuecomment-7971272110) 来自 iPhone XS d321 的 RAM 实验版，Linux [6f022a99](https://github.com/OrchardLinux/linux/commit/6f022a996b9d5a4696cd5aa183085788641af508)、m1n1 66477459、Orchard ba02c55c。项目历史内核锁见 [sources.json](../audits/v0.1/sources.json)，未确认在线镜像 SHA。

| 条件 | USB_CTL 低三位 | PORTSC | 结果 |
|---|---|---|---|
| d321 已供电，路由、握手一致 | 1 | 0x1000 | 仅根集线器 |
| d321 同条件切换 client | 4 | 0x1803 | 高速 Hub 与全速键盘 |
| [J210 第 258 轮](J210-USB-HOST-258.md) 结束采样 | 1 | 0x1000 | 仅根集线器 |

d321 正反各三次见 HID，一次确认输入。断开 ACC 与供电时选择 4 仍失败。J210 采样时点不同，不能据数值相同断言同因。原评论已更正时钟与 EIS 仲裁判断。

[Linux PR #559](https://github.com/OrchardLinux/linux/pull/559) 目标 OrchardLinux/linux main，来源 smbdsbrain/linux 分支 xs-host-lab/t8020-usb-host-lab。核对时未合并，集成版仅离线验证。固定 230f02a342403a305356307cb0b7aac0766825d5，[角色驱动](https://github.com/smbdsbrain/linux/blob/230f02a342403a305356307cb0b7aac0766825d5/drivers/usb/roles/apple-t8020-usb-role.c#L189-L237) 为 GPL-2.0-only。未引入第三方源码。

[本地模块](../../tools/peripherals/j210-usb-host.c) 在 of_changeset_apply 后才查找控制器，绑定后才调用 phy_sig_host。apply 已可能触发探测。未看到对应的 [complex 选择与恢复](https://github.com/smbdsbrain/linux/blob/230f02a342403a305356307cb0b7aac0766825d5/drivers/bus/apple-usbcomplex.c#L369-L413)。先离线设计在 DWC2 已解绑且两主控均未绑定时完成 PHY host、complex 选择、二次复位及抖动处理、EHCI INCR 掩码配置，随后才允许探测。验证失败回滚和退出时恢复 INCR、设备选择、PHY、DWC2 与 gadget。保留 DMA 重映射，另核对 [m1n1 #57](https://github.com/OrchardLinux/m1n1/pull/57) 的依赖。

J210 使用 i2c3 与 rLD6，不移植 XS 的 smc-i2c1 和 FAN53740 供电参数。不在运行中的 Host 裸写，不写 USB_CTL=3，不做晚期 EHCI MMIO 读取（XS 曾 SError）。涉及电源或引导须先说明风险与恢复方案并取得确认。后续固定供电、附件方向、路由和 Power ACK，在绑定时采样，对比仅改变 client 的两组。验收看 J210 下游 Hub、HID 输入和回切 SSH，DL-6950 另验。

复核通过 `node tools/check.mjs`、`git diff --check`。无 J210 新实测。

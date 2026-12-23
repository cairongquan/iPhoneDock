# 第 243 轮 · USB Host 只读核对与启用阻塞

2026-12-22 · Cursor · J210 / iPad11,1，原生 Debian ARM64，7.3.0-rc1-orchard-apple-16k。机主要求解决当前 USB 模式，使 Lightning 转接头能接受 USB 设备，并表示准备好后再拔掉与 Mac 的连接。本轮只读核对当前会话，未切换角色、未改设备树、未写 SMC 或 USB 寄存器、未进 DFU、未重启。版本 v0.3.8，第 12 项 USB Host 仍为待研究。原始连接记录留在本机忽略目录。

## 当前连接

Mac 识别已安装 Debian，USB 网卡地址可用，SSH 登录且机型匹配。运行中 gadget 为 configured、high-speed。Wi-Fi 与 USB 在同一启动实例上的双路 SSH 复核通过。电池报告 Full，外电在线。温区约 28.3、31.9、30.8 °C。

Lightning 口此时仍接着这台 Mac。转接头尚未接入，本轮没有新的键盘或存储枚举试验。第 242 轮已在拔线后接入转接头和键盘，主机控制器、角色开关和 USB 总线设备均为零。

## 运行为何不能接受 USB 设备

运行设备树的 USB 复合节点只有 AUSB PHY 和 DWC2 `usbdev`，`dr_mode` 为 `peripheral`。没有 EHCI、OHCI、角色开关或 Tristar 节点。`i2c@23501c000` 为 disabled。平台设备只有 `239100000.usbdev`。`/sys/bus/usb/devices` 为空，`/sys/class/usb_role` 不存在。

内核已内建 EHCI/OHCI 平台驱动、DWC2 双角色、USB HID、`USB_ROLE_SWITCH`、`PHY_APPLE_AUSB` 和 `USB_ROLES_APPLE_S8000`。`apple,t8020-usb-complex` 已绑定复合总线，AUSB PHY 与 DWC2 已绑定。`apple-s8000-usb-role` 驱动已注册，但没有任何设备绑定。`CONFIG_OF_OVERLAY=y`，未见 `CONFIG_OF_CONFIGFS`，当前也没有可用的 configfs 设备树叠加目录。因此不能在本会话里靠改一个模式开关变成主机。

固定原厂 ADT 再次确认：EHCI `0x239200000` / AIC 446，OHCI `0x239300000` / AIC 447，DART 流分别为 1 和 2；PHY 调谐值 `cfg0-device=0x27373bf3`、`cfg0-host=0x27373b53`、`cfg1` 均为 `0x00020c44`，`errata=1`。Tristar 为 i2c3 上的 CBTL1612，地址 `0x1a`。`/dock` 为 `dock,9pin`，附件电源指向 SMC `rLD6`。i2c0 无子节点，原厂树没有 FAN53740 `accbuck`。PMU 为 D2652。这些与 XS Max 研究稿中的 `smc-i2c1` 和独立升压芯片路径不同，不能照搬。

现有角色驱动只匹配 `apple,s8000-usb-role-switch` 与 `apple,t8011-usb-role-switch`。EHCI/OHCI 主机路径还要求父节点为 `apple,s5l8960x-usb-complex`，并按旧 PMIC LDO5 打开附件电源。本机复合节点是 `apple,t8020-usb-complex`。T8020 AUSB 的 `sig_device_bits` 仍为关闭，主机切换时不会按 T8011 路径清除设备位。禁用草案里的两个主机节点保持 disabled，不能当作可启用的启动产物。

[上游 A12 USB Host 研究](https://github.com/OrchardLinux/orchard/blob/main/docs/bring-up/usb-host-a12.md)针对 XS Max 写出，并注明未上设备运行。它不能代替本机主机验收。普通 Lightning 线也不能给转接头后的 USB 设备供电。

## 本轮未做

- 未让机主拔掉与 Mac 的连接，也未插入转接头。
- 未解绑 gadget，未把 PHY 切到 Host，未给 `usb2host0` 上电，未写 `rLD6`。
- 未安装主机设备树，未编译或替换内核，未新增启动项。

若此时拔线并插入转接头，预期仍与第 242 轮相同：USB 设备不会枚举，Mac 侧 USB SSH 中断，只能依赖仍保持的 Wi-Fi SSH。这不能解决主机模式。

## 复核

```sh
node tools/check.mjs
git diff --check
/usr/bin/python3 -B tools/peripherals/j210-host-audit.py
sh tools/peripherals/build-host-draft.sh
/usr/bin/python3 -B tools/peripherals/test_host_audit.py
/usr/bin/python3 -B tools/peripherals/test_host_observe.py
/usr/bin/python3 -B tools/full/wifi-recovery.py
```

本轮上述检查通过。审计继续给出 `ready_for_host_boot=false`。禁用草案合并只证明离线资源节点，不证明主机模式。

## 结论与下一步

USB Host 未就绪。当前 iPad 仍是 USB 外设，不能接受转接头上的 USB 设备。请继续保持与这台 Mac 的连接。

下一次主机试验必须先取得机主对目标、恢复路径和数据风险的明确确认。恢复路径仍是：Wi-Fi SSH 作为拔线后的维护通道；若系统无法起来，用 DFU 后 Finder/iTunes 还原，还原会抹掉现有 Debian。数据风险包括：切换 Host 会断开当前 USB 网络；错误的附件供电或 PHY 切换可能影响充电和再次回到设备模式；重做引导会结束当前会话。

确认后的首个可执行动作仍不是直接启用主机，而是补齐 T8020 角色路径：主机控制器节点、DART 流 1/2 的运行期管理、AUSB Host 切换与回到 Device、以及独立于充电策略的 `rLD6` 只读核对。在这些条件满足前，不写 SMC，不切换角色，不进 DFU。

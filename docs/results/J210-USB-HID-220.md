# J210 Lightning 转 USB 键盘只读核对 · 2026-12-20

- 日期、负责人、任务和驱动编号：2026-12-20。机主说明 iPad 已从本机拔出，并用 Lightning 转 USB 连接键盘。只读核对 USB Host 与 USB HID。对应验收第 12、15 项，本轮不提升状态。
- 设备代号、系统版本、测试平台和上游提交：J210 / iPad11,1。实机 Debian，内核 `7.3.0-rc1-orchard-apple-16k`。项目 v0.3.8。
- 变更变量、构建配置、产物校验值：无软件、设备树或 USB 角色变更。
- 前置条件、供电、温度、恢复路径：Debian 已在跑。iPad 不在本机 USB 上。本轮不切换主机模式、不改设备树、不进 DFU。恢复路径仍是 DFU 后 Finder/iTunes 还原，未使用。
- 复现步骤及对照组：Mac 确认已无 USB 设备。Wi-Fi SSH 读运行设备树、UDC、USB 主机总线、HID 和输入设备。对照是当前 gadget 外设路径，以及上游 A12 USB Host 研究说明。
- 预期与实际、重复次数、失败点：若键盘已被识别，应出现 USB 主机设备和 HID 输入。实际 USB 总线为空，输入设备只有机身按键、触摸和触控笔。
- M1 记录主机依赖、USB 网络状态、Linux 内核与机型、登录和重连结果：本轮 iPad 已离开本机 USB。Wi-Fi SSH 只读登录成功。这不能代替 USB 网络重连。
- 脱敏证据、恢复结果及遗留问题：原始摘录在忽略目录 `diagnostics/j210-install/220-usb-hid.log`。未改配置。键盘未被识别。
- 结论（未测 / 部分通过 / 通过 / 失败）、下次行动：USB 键盘识别失败。原因是当前 Linux 没有把 Lightning 配成 USB 主机。下次若继续，先离线核对 A12 主机控制器、PHY 角色和附件供电，再单独申请实机主机试验。扬声器 P0 仍优先。

## 机主更正

第 219 轮把“Lightning 转 USB 好像没有起作用”按本机 USB 连接理解。机主本轮说明：iPad 已从本机拔出，当前是用 Lightning 转 USB 接键盘。Mac 看不到 USB 在这种接法下是预期结果，不再作为键盘失败的原因。

## 实机结果

Wi-Fi SSH 仍能登录这台 J210。运行设备树的 USB 复合节点只有 PHY 和外设控制器 `usbdev`，`dr_mode` 为 `peripheral`。没有 EHCI、OHCI 或角色切换节点。平台设备里也只有 `239100000.usbdev`。

UDC 仍绑定 gadget `orchard-system`，状态 `not attached`。`usb0` 无载波。`/sys/bus/usb/devices` 为空，没有 HID 设备。输入设备只有 SMC 事件、gpio-keys、触摸屏、短按键和触控笔。键盘接入后，3788 秒之后没有新的 USB 内核事件。

内核已包含 `CONFIG_USB_HID=y`、DWC2 双角色，以及平台 EHCI/OHCI。这些配置不能代替设备树里的主机控制器，也不能把当前外设模式变成主机。

## 原因

键盘要被识别，iPad 必须作为 USB 主机给键盘供电并枚举。当前 J210 Linux 把唯一的 USB 控制器配成外设，用来连接电脑时提供网卡和串口。Lightning 转接头把键盘接到 iPad 后，系统不会进入主机模式，所以键盘不会出现。

上游 [键盘说明](https://github.com/OrchardLinux/orchard/blob/main/docs/keyboards.md)写明，USB 键盘只在 `usb_host` 可用的板子上，通过 Lightning 转 USB Camera Adapter 工作。普通线不能给键盘供电。[A12 USB Host 研究](https://github.com/OrchardLinux/orchard/blob/main/docs/bring-up/usb-host-a12.md)说明 A12 的主机路径是另一组 EHCI/OHCI，还要切 PHY 角色、处理 Lightning 控制器和附件供电。该文针对 XS Max 写出，并注明其他 A12 板可能相同，但未对照本机 ADT，也没有实机结果。本轮只把它当作对照，不把它写成 J210 已具备的能力。

本轮没有核对转接头是否为官方 Camera Adapter，也没有测键盘是否得电。即使转接头和键盘本身正常，当前软件也不会枚举它们。

## 结论与下一步

USB 键盘识别失败。第 12 项 USB Host 和第 15 项 USB HID 仍为待研究。未切换角色，未改设备树，未进 DFU。若继续做主机模式，先离线核对本机 ADT 的 EHCI/OHCI、Tristar 和附件供电，再列明断电、角色切换和恢复路径，取得确认后才能做实机试验。扬声器保护未就绪，声卡保持禁用。

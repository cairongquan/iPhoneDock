# 第 282 轮 · G903 接收器、计划对照与附件材料

2026-12-23 · Cursor · J210 实机 Wi-Fi SSH · 第 12 项不提升。机主确认转接头上插着 G903 接收器，并要求对照移植计划、操作手册、Orchard #654 和三份附件。本轮只读。未写供电，未启用 i2c3 或 Tristar，未改 client，未进 DFU。附件只作本机阅读，不入库。未保存地址、序列号或凭据。

## 当前实测

测试树会话仍在。Wi-Fi SSH 可达。G903 接收器已插上后：

| 项 | 结果 |
|---|---|
| 根 Hub | `usb1` OHCI、`usb2` EHCI 仍在 |
| 根端口 | 都是 `not attached` |
| 下游 USB 设备 | 0 |
| USB HID | 无。现有输入节点是 SMC、按键和触摸 |
| `i2c3` | 仍 `disabled` |
| 附件供电模块 | 未加载 |
| 外电 | 离线，电池放电 |

G903 没有被枚举。现象仍停在操作手册第 7 节的“只有根 Hub，端口未连接”。

## 三份附件说明了什么

`usb-nodes.txt` 实际是 J210 ADT 摘录，不是当前 Linux 的 `/sys/bus/usb`。它和 `j210-dtree.txt` 一致：

- Tristar 是 `tristar,cbtl1612`，挂在 `i2c3`，地址 `0x1a`，`dock` 指向附件节点。J210 不是 XS 的 `smc-i2c1`。
- `usb-device` 的 `publish-criteria` 为 3，EHCI/OHCI 为 4。
- EHCI `0x239200000` / IRQ 446 / DART 1，OHCI `0x239300000` / IRQ 447 / DART 2。
- `otgphyctrl` 带 host/device 调谐。

`power-hits.txt` 指向 dock 的 `function-acc_pwr` 等，键名是 SMC `rLD6`。这与 XS 的 FAN53740 不同，不能照搬。

这些材料证明板级资源，不证明当前已经供电或改过路由。

## 和计划、手册、#654 的关系

计划第一目标仍是识别一个外置 USB 设备。手册要求端口未连接时，先核路由、实际 VBUS、Power ACK、client 回读和探测顺序。

#654 在 iPhone XS 上的对照是：供电、路由和握手相同，`USB_CTL[2:0]=1` 只有根 Hub，改成 4 后出现 Hub 和键盘。关闭附件通路后单选 4 也失败。J210 第 258 轮在供电、路由和握手都做过之后，结束时仍是 `USB_CTL=1`、`PORTSC=0x1000`，只有根 Hub。两机时点不同，不能把 XS 结论直接写成 J210 已证实。

本轮测试树已经让根 Hub 在开机时出现，这只完成了主机控制器可见。它没有做：

- 附件供电
- Tristar 路由
- 探测前的 client 选择

因此现在看不到 G903，还不能把原因单独归到 client 选择。

XS 上后期读 EHCI MMIO 曾 SError。本轮没有读 PORTSC 或 `USB_CTL`。

## 结论分层

- **根 Hub 保持通过**。
- **G903 枚举未通过**。第 12 项不提升。
- 下一步按手册，先取得确认后只读核对附件条件：是否启用 i2c3 并读取 Tristar。开 `rLD6`、改路由、写 client 都要另确认。

## 复核

```sh
node tools/check.mjs
git diff --check
```

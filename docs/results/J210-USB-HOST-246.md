# 第 246 轮 · 转接头键盘已接入后的主机端口复核

2026-12-23 · Cursor · J210 / iPad11,1，原生 Debian ARM64。机主确认转接头 USB 口接着键盘。本轮经 Wi-Fi SSH 只读复核主机枚举，并只读取 SMC `rLD6` 键信息。版本 v0.3.8，第 12 项在真实外设枚举前仍为待研究。原始日志留在本机忽略目录。

## 实测

Wi-Fi SSH 可达，本地桌面会话仍在。角色保持 host。`usb2host0` 为 on，`usb2dev` 为 off。EHCI 调试口状态为 `501000`，POWER、无连接、线状态 SE0。OHCI 端口仅有电源位。`usb1-port1` 与 `usb2-port1` 均为 `not attached`。USB 总线上仍只有根集线器。无 DART 故障日志。

输入设备里新出现的键盘是蓝牙 HID，总线类型为 Bluetooth，不是 USB。不能把它记成转接头后的 USB 枚举成功。

只读模块查询 SMC：共 643 个键。`rLD6`、对照键 `rLD5` 和 `rLDn` 均为 `ui32`、4 字节、功能键，标志 `0xf0`。普通 `apple_smc_read` 均返回 `-5`（EIO）。这与现有 SMC 电源开关说明一致：功能键不能靠普通读取得到当前开关状态。本轮没有对 `rLD6` 做写入或功能调用。探针加载后已卸载。

i2c0 至 i2c3 电源域仍为 off-0，debugfs 中没有 I2C 适配器。Tristar 未访问。

## 本轮未做

- 未写入附件供电，未调用 `rLD6` 功能码。
- 未启用 i2c3，未改 Tristar 路由。
- 未把角色切回 device。
- 未进 DFU，未重启。桌面保持可用。

## 复核

```sh
node tools/check.mjs
git diff --check
```

本轮基础检查通过。主机端口在机主确认键盘已接入后仍无连接。第 12 项不提升。

## 结论与下一步

转接头 USB 已接键盘，但 J210 主机端口仍看不到设备。当前系统能用的键盘是蓝牙键盘，不是 USB 键盘。`rLD6` 存在且为功能键，普通读取不能证明附件电源开或关。下一步只启用 i2c3 读取 Tristar 状态和路由，不写 `rLD6`，不改 mux。

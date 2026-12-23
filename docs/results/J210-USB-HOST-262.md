# 第 262 轮 · 重启后只读 USB 基线

2026-12-23 · Cursor · J210 / iPad11,1，原生 Debian ARM64。机主重新开机后要求再看当前状态，并按外部清单收集四项原始信息。本轮只读。版本 v0.3.8，第 12 项仍为待研究。原始日志留在本机忽略目录 `diagnostics/262/`。未保存序列号、地址或凭据。

## 只读复核

Wi-Fi SSH 可达。Mac 侧 USB 未看到已安装 Debian。启动标识已更换，符合重新开机。内核如下。

Orchard Linux 7.3.0-rc1-orchard-apple-16k，ARM64。

重启后运行期模块都已消失：没有 `/sys/kernel/j210_usb_host`，`lsmod` 过滤结果里没有 ehci、ohci、dwc2 或自定义 `j210_*` 模块。`dwc2` 是内建驱动，已绑定 `239100000.usbdev`。gadget 为 `orchard-system`，UDC 状态 `not attached`。外电 offline，电池放电，电量 100%。输入设备没有新增 USB HID。

`/sys/bus/usb/devices` 为空。因此 `1-0:1.0` / `2-0:1.0` 端口节点不存在，对应 grep 无输出。`lsusb` 未安装。`/sys/class/usb_role` 为空。`apple-s8000-usb-role` 驱动在，但未绑定任何设备。`ehci-platform` 与 `ohci-platform` 驱动在，同样未绑定。PHY 节点只有 `phy-239000060.phy.0`。`/sys/class/mux` 为空。

启动日志显示 DWC2 作为外设枚举：high-speed，随后出现 USB reset，再变为 full-speed。当前 gadget 未连接。

验收未通过。本轮没有切回 host。

## 第 244 轮后改过的模块

这些都是运行期自编模块，没有改 Orchard 内核树里的 `ehci-platform`、`ohci-platform`、`dwc2`。本机没有 `apple_hydra`，也没有 `dwc3`。

| 模块 | 作用 | 何时加载 |
|---|---|---|
| `j210-usb-host` | 设备树 changeset 加入 EHCI/OHCI，sysfs 切 host/device | 第 244 轮准备，第 245 轮切 host |
| `j210-i2c3-enable` | 运行期打开 i2c3，便于读 Tristar | 第 247 轮 |
| `j210-acc-pwr` | 写 SMC `rLD6` 附件供电 | 第 249 轮 |
| `j210-uart7-enable` | 运行期加入 uart7 | 第 258 轮 |

第 245 轮切 host 的顺序是：清空 gadget UDC，解绑 DWC2，再向 `/sys/kernel/j210_usb_host/role` 写 `host`。对应脚本是 `tools/peripherals/j210-host-switch.py`。写 `device` 会销毁 EHCI/OHCI 节点并恢复 PHY 设备态；脚本随后重绑 DWC2。模块自己的 `leave_host` 仍不重绑 DWC2。

设备上编译命令形态是 `make -C /home/tablet/j210-host/src M=<模块目录> modules`，然后 `insmod`。重启后这些模块都要重新加载才会再出现。

## 本轮未做

- 未加载主机模块，未切 host，未写 Tristar 或 `rLD6`。
- 未执行 `dmesg -C`，未做拔插对照。清空日志和拔插需要机主操作。
- 未安装 `usbutils`。
- 未提升第 12 项。
- 未提交，未推送。

## 复核

```sh
node tools/check.mjs
git diff --check
```

## 结论与下一步

重启后系统回到默认外设 USB。第 258 轮的 host、路由和 uart7 状态已经不在。若继续 USB Host，先只读确认转接头和 G903 是否仍插着，再单独决定是否重载运行期模块。未枚举前不提升第 12 项。

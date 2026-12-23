# 第 264 轮 · 插着状态下重采四项前三项

2026-12-23 · Cursor · J210 / iPad11,1，原生 Debian ARM64。机主确认转接头仍插着，要求继续完成四项。本轮只读复核当前 host，并补齐第 1–3 项。第 4 项拔插对照要等机主操作。版本 v0.3.8，第 12 项仍为待研究。原始日志留在本机忽略目录 `diagnostics/264/`。未保存序列号、地址或凭据。

## 插着时的现场

Wi-Fi SSH 可达，启动标识未变。角色仍是 host。机主说转接头插着，但主机端口仍是 `not attached`，`lsusb` 只有两个根集线器，没有下游设备。外电离线，电池放电 100%。输入设备没有新增 USB HID。

为完成第 2 项，本轮在设备上安装了 Debian `usbutils` 1:018-2。这只补用户态查看工具，不改内核模块，也不改 USB 路由。

## 四项脱敏摘要

### 1. 第 244 轮后改过的模块

这些都是运行期自编模块，没有改 Orchard 内核树里的 `ehci-platform`、`ohci-platform`、`dwc2`。本机没有 `apple_hydra`，也没有 `dwc3`。`dwc2`、`ehci-platform`、`ohci-platform` 都是内建驱动。

| 模块 | 作用 | 本轮 |
|---|---|---|
| `j210-usb-host` | 设备树 changeset 加入 EHCI/OHCI，sysfs 切 host/device | 已加载，角色 host |
| `j210-i2c3-enable` | 运行期打开 i2c3 | 未加载 |
| `j210-acc-pwr` | 写 SMC `rLD6` 附件供电 | 未加载 |
| `j210-uart7-enable` | 运行期加入 uart7 | 未加载 |

切 host 仍走第 245 轮顺序：清空 gadget UDC，解绑 DWC2，再写 `/sys/kernel/j210_usb_host/role` 为 `host`。脚本是 `tools/peripherals/j210-host-switch.py`。`./iphonedock.sh desktop` 现在会在桌面检查后做同样的加载和切换。

### 2. 上线后的状态基线

Orchard Linux 7.3.0-rc1-orchard-apple-16k，ARM64。

EHCI 和 OHCI 各有一个根集线器，未看到下游设备。

### 3. 根端口与相关控制器的 sysfs 节点状态

两个根端口均为 `not attached`，未见过流计数增加。

补充：`role=host`，`dwc2_bound=0`，`hosts=11`。`/sys/class/usb_role` 为空。`/sys/class/mux` 为空。EHCI/OHCI 已绑定，DWC2 未绑定。

### 4. 对照拔插时的实时内核日志

未做。需要机主拔插。本轮没有执行 `dmesg -C`。

插着时的当前 USB 相关缓冲仍只有启动期 gadget、切 host 和两个根集线器，没有下游枚举。完整拔插对照等机主操作后再采。

## 本轮未做

- 未做第 4 项拔插对照，未清空 dmesg。
- 未写 Tristar 或 `rLD6`，未加载 i2c3 / 附件供电 / uart7。
- 未把角色切回 device。
- 未提升第 12 项。
- 未提交，未推送。

## 复核

```sh
node tools/check.mjs
git diff --check
```

## 结论与下一步

第 1–3 项已在机主确认插着的状态下重采。主机侧仍看不到下游设备。第 4 项必须由机主拔插：先拔下转接头和 G903，等这边清空 dmesg 后再按顺序插回。未枚举前不提升第 12 项。

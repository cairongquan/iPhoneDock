# 第 265 轮 · 拔插对照 dmesg

2026-12-23 · Cursor · J210 / iPad11,1，原生 Debian ARM64。机主先回复已拔下，这边清空 dmesg 后再按顺序插回。版本 v0.3.8，第 12 项仍为待研究。原始日志留在本机忽略目录 `diagnostics/265/`。未保存序列号、地址或凭据。

## 对照步骤

1. 机主拔下转接头和 G903。SSH 仍可达，角色仍是 host，端口仍是 `not attached`。
2. 执行 `sudo dmesg -C`。清空后缓冲为空。
3. 机主按顺序插回：转接头、G903，如有供电口再插供电。
4. 插回后立即采集，并再等 3 秒复核。

清空发生在拔下之后，所以这次完整 dmesg 覆盖的是插回窗口，不含拔下瞬间。本轮没有改路由、供电或角色。

## 四项脱敏摘要

### 1. 第 244 轮后改过的模块

与第 264 轮相同。当前只加载了 `j210-usb-host`。`j210-i2c3-enable`、`j210-acc-pwr`、`j210-uart7-enable` 未加载。没有改内核树里的 `ehci-platform`、`ohci-platform`、`dwc2`。

### 2. 插回后的状态基线

Orchard Linux 7.3.0-rc1-orchard-apple-16k，ARM64。

EHCI 和 OHCI 各有一个根集线器，未看到下游设备。

### 3. 插回后的端口与控制器 sysfs

两个根端口均为 `not attached`，未见过流计数增加。

插回后仍是 `role=host dwc2_bound=0 hosts=11`。外电离线，电池放电 100%。没有新增 USB HID。

### 4. 拔插对照的完整 dmesg

清空后，插回窗口的完整 `dmesg` 输出为空。

再等 3 秒后仍为空。`journalctl -k` 在清空之后也没有新内核记录。没有 `usb usb` 下游枚举，没有 `new high-speed USB device`，也没有 disconnect。

## 结论

四项现已收齐。主机控制器在，插回后内核完全没有看到连接事件。端口仍是 `not attached`。第 12 项不提升。

这说明当前阻塞在主机根端口收到连接之前：不是枚举到一半失败，而是插回后连 connect 日志都没有。

## 本轮未做

- 未写 Tristar 或 `rLD6`，未加载 i2c3 / 附件供电 / uart7。
- 未把角色切回 device。
- 未提升第 12 项。
- 未提交，未推送。

## 复核

```sh
node tools/check.mjs
git diff --check
```

## 下一步

保持 host，不要重复第 258 轮已失败的 PHY、mux、握手和 ACK 步骤。未枚举前不要长期切回 device。A12 不要写 `USB_CTL=3`。

# 第 244 轮 · USB Host 运行期模块准备

2026-12-22 · Cursor · J210 / iPad11,1，原生 Debian ARM64，7.3.0-rc1-orchard-apple-16k。机主明确授权并接受风险。本轮目标仍是让当前会话接受 Lightning 转接头上的 USB 设备。版本 v0.3.8，第 12 项 USB Host 仍为待研究。原始连接记录留在本机忽略目录。

## 授权与边界

机主确认接受：拔线后 USB 网络中断、改走 Wi-Fi SSH、PHY/角色切换，以及系统无法起来时 DFU 后 Finder/iTunes 还原并抹掉现有 Debian。本轮已加载运行期模块，但尚未切换角色，未解绑 gadget，未写 SMC `rLD6`，未进 DFU，未重启。

恢复路径保持：拔线后用同一启动实例上的 Wi-Fi SSH 维护；若系统无法起来，DFU 还原。电池保持保护，未绕过温度或充电限制。

## 准备结果

Orchard 发布页 `dev-20261216.1159` 的源码包当前返回 404，GitHub 直连也不稳定。改用本机已保存的 T03 内核源码树：版本同为 7.3.0-rc1，并用设备当前 `/proc/config.gz` 做 `modules_prepare`。空模块的 vermagic 与运行内核一致，加载和卸载通过。这只证明本会话可加载模块，不证明源码树与安装包逐文件相同。

新增 `tools/peripherals/j210-usb-host.c`。加载后角色保持 `device`，gadget 仍为 configured。模块提供 `/sys/kernel/j210_usb_host/{role,status}`。写入 `host` 前必须先解绑 gadget 和 DWC2；随后用设备树 changeset 加入 EHCI `0x239200000` / AIC 446 / DART 流 1 和 OHCI `0x239300000` / AIC 447 / DART 流 2，电源域为 `usb2host0`。主机绑定后再按 iOS 离开设备模式的方式清除 AUSB SIG 设备位。`tools/peripherals/j210-host-switch.py` 只做角色切换和观察，不写 `rLD6`。

加载后只读状态：`role=device`，`dwc2_bound=1`，AUSB `CFG0=0x27373bf3`（设备调谐），`CFG1=0x20c44`，`SIG=0x1c10003`。`usb2host0` 仍为 off。Wi-Fi 与 USB 在同一启动实例上的双路 SSH 复核通过。

设备端只读寄存器与上述 PHY 状态一致。`USB_CTL` 为 1。当前 Linux AUSB 驱动在设备模式只设置了 VBUS 强制位，没有看到 T8011 的设备位。

## 本轮未做

- 未让机主在模块就绪前拔线。现在模块已加载、双路 SSH 已复核，可以拔掉与 Mac 的连接并插入转接头。
- 未切换 Host，未观察转接头后的 USB 枚举。
- 未写 `rLD6`。若主机控制器起来后总线供电设备仍无电，再只读核对附件供电。
- 未启用 i2c3 / Tristar 策略。

若此时仍不拔线，系统继续作为 USB 外设连着 Mac，转接头试验无法开始。

## 复核

```sh
node tools/check.mjs
git diff --check
/usr/bin/python3 -B tools/peripherals/j210-host-audit.py
/usr/bin/python3 -B tools/full/wifi-recovery.py
```

本轮基础检查和双路 SSH 通过。审计仍给出 `ready_for_host_boot=false`，因为启动设备树没有主机节点；本轮走的是运行期 changeset，不是新的启动项。

## 结论与下一步

运行期主机模块已加载，当前仍是外设模式。请现在拔掉与这台 Mac 的连接，插入 Lightning 转接头，并接上要测试的 USB 设备，然后告知已插好。随后经 Wi-Fi SSH 切换 Host 并观察枚举。若 Wi-Fi 也中断，使用 DFU 还原。第 12 项在真实枚举前不提升。

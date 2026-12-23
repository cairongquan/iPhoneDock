# 第 263 轮 · 切 Host、日常桌面带上 USB Host，并重采四项

2026-12-23 · Cursor · J210 / iPad11,1，原生 Debian ARM64。机主要求立刻切到 host，让 `./iphonedock.sh desktop` 启动后也进入 USB Host，并按上一轮四项清单重新生成报告。版本 v0.3.8，第 12 项在真实外设枚举前仍为待研究。原始日志留在本机忽略目录 `diagnostics/263/`。未保存序列号、地址或凭据。

## 本轮做了什么

当前会话经 Wi-Fi SSH 加载 `/home/tablet/j210-host/mod/j210-usb-host.ko`，再按第 245 轮顺序切 host：清空 gadget UDC，解绑 DWC2，再写 `role=host`。切换后 `usb1`/`usb2` 出现，`dwc2_bound=0`，`hosts=11`。未写 Tristar，未写 `rLD6`，未加载 i2c3 / 附件供电 / uart7。

日常桌面入口已改：USB 网卡不可用时走忽略目录中的 Wi-Fi SSH，避免 host 拆掉 gadget 后误进 DFU。`desktop.py online` 或冷启动检查完成后，会加载主机模块并切到 host。本轮实机跑过 `./iphonedock.sh desktop`：Wi-Fi SSH 可达，桌面就绪，USB Host 保持 host。冷启动路径未在本轮再引导一次。

地址只放在本机忽略目录，不写入仓库。重启后运行期模块仍会消失，下次 `./iphonedock.sh desktop` 需要设备上仍有对应 `.ko`。

## 四项脱敏摘要

采集时间：桌面入口跑完之后。`lsusb` 仍未安装。端口都是 `not attached`。拔插对照未做，也未执行 `dmesg -C`。原始缓冲仅留本机。

### 1. 第 244 轮后改过的模块

这些都是运行期自编模块，没有改 Orchard 内核树里的 `ehci-platform`、`ohci-platform`、`dwc2`。本机没有 `apple_hydra`，也没有 `dwc3`。`dwc2` 是内建驱动，不会出现在 `lsmod`。

| 模块 | 作用 | 本轮 |
|---|---|---|
| `j210-usb-host` | 设备树 changeset 加入 EHCI/OHCI，sysfs 切 host/device | 已加载并切到 host |
| `j210-i2c3-enable` | 运行期打开 i2c3 | 未加载 |
| `j210-acc-pwr` | 写 SMC `rLD6` 附件供电 | 未加载 |
| `j210-uart7-enable` | 运行期加入 uart7 | 未加载 |

切 host 命令形态：

```sh
sudo insmod /home/tablet/j210-host/mod/j210-usb-host.ko
sudo python3 -B tools/peripherals/j210-host-switch.py host
```

设备上实际使用的是同一脚本内容。`j210-host-switch.py` 先清空 gadget UDC，解绑 DWC2，再向 `/sys/kernel/j210_usb_host/role` 写 `host`。模块自己的 `leave_host` 仍不重绑 DWC2。

### 2. 上线后的状态基线

Orchard Linux 7.3.0-rc1-orchard-apple-16k，ARM64。

`ehci-platform` 与 `ohci-platform` 同样是内建驱动，所以 `lsmod` 过滤结果里只有自定义的 `j210_usb_host`。

### 3. 根端口与相关控制器的 sysfs 节点状态

两个根端口均为 `not attached`，未见过流计数增加。

`role=host dwc2_bound=0 hosts=11`。

`/sys/class/usb_role` 仍为空。`/sys/class/mux` 仍为空。`apple-s8000-usb-role` 未绑定。PHY 仍是 `phy-239000060.phy.0`，现在同时连到 EHCI 和 OHCI。外电离线，电池放电 100%。

### 4. 对照拔插时的实时内核日志

本轮没有清空 dmesg，也没有做拔插。当前缓冲如下：

启动后切换到 EHCI/OHCI，仅看到根集线器。

切 host 之后没有新的下游设备枚举日志。没有 `new high-speed USB device` 这类外设记录。

## 实测结论

Host 控制器已经起来。USB 总线上只有根集线器，G903 或其他外设都没有出现。桌面入口可以在 host 模式下经 Wi-Fi 重连，并保持 USB Host。外设枚举仍未通过，第 12 项不提升。

## 本轮未做

- 未做拔插 dmesg 对照，未执行 `dmesg -C`。
- 未安装 `usbutils`。
- 未加载 i2c3、附件供电或 uart7，未写 Tristar 或 `rLD6`。
- 未把角色切回 device。当前保持 host。
- 未再做一次 DFU 冷启动来验证 `desktop.py boot`。
- 未提升第 12 项。
- 未提交，未推送。

## 复核

```sh
node tools/check.mjs
git diff --check
/usr/bin/python3 -B tools/full/test_desktop.py
sh tools/launch/test.sh
./iphonedock.sh desktop
```

本轮桌面单元测试、启动入口模拟和实机 `./iphonedock.sh desktop` 通过。外设枚举未通过。

## 结论与下一步

当前已是 USB Host，日常桌面命令也会带上 host。端口仍是 `not attached`。若要补第 4 项，请机主按原清单做拔插，不要清日志以外的持久化修改。未枚举前不提升第 12 项。A12 不要写 `USB_CTL=3`。不要重复第 258 轮已失败的 PHY、mux、握手和 ACK 步骤。

# 第 271 轮 · 固定内核 t8020 设备树节点核对

2026-12-23 · Cursor · Mac 离线 · 第 12 项不提升。只核对固定内核源码里的 t8020 设备树，未接机、未构建、未改驱动。

## 源码位置

本机没有已展开的完整内核工作树。核对对象是项目锁定的 Orchard Linux 对象库 `build/v031/offline.git`，分支 `pinned`，提交 `6f022a996 Merge pull request #336 from OrchardLinux/battery-vmax-adt`。该提交与 [sources.json](../audits/v0.1/sources.json) 的内核锁一致。该库的 `HEAD` 仍指向空的 `main`，因此 `git log --oneline -1` 必须指定 `pinned`。

为按原命令检索，从该提交导出 `arch/arm64/boot/dts/apple/` 到忽略目录。`t8020.dtsi` 与 `upstream/j210/k`、`build/av-audit`、`build/v031/exchange/inputs` 的同名文件 SHA-256 均为 `2174a794429361228c730c3214dd804e8fc2c31f3484ce3e123fec907fe7b4bc`。`t8020-j210.dts` 与历史快照一致。

## 地址检索

`grep -rnE '2391[0-9a-f]{5}|2392|2393|2399' arch/arm64/boot/dts/apple/t8020*` 只命中两处：

| 匹配 | 文件 | 节点 |
|---|---|---|
| `239900000` | `t8020.dtsi` | `dart_usb: iommu@239900000` |
| `239100000` | `t8020.dtsi` | `usbdev: usbdev@239100000` |

`2392` 和 `2393` 无匹配。源码树里没有 `ehci@239200000` 或 `ohci@239300000`。

## USB、i2c3、Tristar 检索

已有：

- USB 复合总线 `bus@239000000`，`compatible = "apple,t8020-usb-complex"`。
- AUSB PHY `phy@239000060`。
- DWC2 设备控制器 `usbdev@239100000`，`dr_mode = "peripheral"`，IOMMU 流编号 0。
- USB DART。源码注释写明流 0 对应设备控制器。
- PMGR 电源域 `usb`、`usbctlreg`、`usb2host0`、`usb2dev`。
- `i2c3: i2c@23501c000`，默认 `status = "disabled"`。只有 `t8020-xs.dtsi` 启用该总线，用于触控模拟供电，没有 Tristar 子节点。
- `t8020-j210.dts` 只包含公共文件，没有启用 i2c3，也没有 USB 主机节点。

没有：

- EHCI、OHCI、USB 角色切换节点。
- 任何 `tristar` 或 CBTL1612 节点。全部 `t8020*` 文件对 `tristar` 的检索为零。

项目里的运行期模块和禁用草案会在源码树之外补 `ehci@239200000`、`ohci@239300000`。那些节点不属于这份固定内核设备树，也不能当作已可引导的内核集成。

## 结论

固定内核的 J210 设备树已经具备 USB 设备模式所需的复合总线、PHY、DWC2、DART 和电源域。主机控制器、Tristar，以及板级启用的 i2c3 都还不在源码树中。第 12 项不提升。

## 复核

```sh
node tools/check.mjs
git diff --check
```

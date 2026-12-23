# 第 272 轮 · J210 EHCI/OHCI 设备树离线编译

2026-12-23 · Cursor · Mac 离线 · 第 12 项不提升。第一阶段目标是让 EHCI/OHCI 具备出现根 Hub 的设备树条件。本轮只审查、打补丁和编译 DTB，未接机、未改角色切换、未启用配件供电、未启用 Tristar。

## 草案审查

对照项目禁用草案 [j210-usb-host-draft.dtso](../../tools/peripherals/j210-usb-host-draft.dtso)、J210 原厂 ADT 审计和固定内核 `6f022a996`。

| 项 | 草案 | 原厂 / 固定内核 | 结论 |
|---|---|---|---|
| EHCI 地址 | `0x239200000`，大小 `0x10000` | ADT `usb-ehci0` 偏移 `0x200000` | 一致 |
| OHCI 地址 | `0x239300000`，大小 `0x10000` | ADT `usb-ohci0` 偏移 `0x300000` | 一致 |
| EHCI 中断 | AIC 446，电平高 | ADT IRQ 446 | 一致 |
| OHCI 中断 | AIC 447，电平高 | ADT IRQ 447 | 一致 |
| DART | EHCI 流 1，OHCI 流 2 | ADT mapper 流 0/1/2 对应 device/EHCI/OHCI | 一致 |
| PHY | 共享 `ausbphy0`，参数 3 | 与现有 DWC2 相同 | 一致 |
| 电源域 | 两者都绑 `ps_usb2host0` | T8020 PMGR 只有 `usb2host0`，没有 A10 那种独立 `usb2host0_ohci` | 与 T8020 一致 |
| 时钟 | 草案无 `clocks` | A10 主机节点也无 `clocks`，由电源域开关 | 不补时钟 |
| 状态 | `disabled` | 固定内核原先没有这两个节点 | 保持禁用 |

草案本身资源正确。它仍是运行树叠加，不是内核源码节点，也不能引导。

## A10 对照

固定内核 A10 `t8010.dtsi` 把主机节点放在角色切换节点下面：

- EHCI `compatible = "apple,t8010-ehci", "generic-ehci"`，电源域 `usb2host0`
- OHCI `compatible = "apple,t8010-ohci", "generic-ohci"`，电源域 `usb2host0_ohci`
- 主机节点自身没有 `phys` 和 `iommus`；PHY 挂在角色切换上，DMA 走 `dma-ranges`
- 角色切换默认 `disabled`，主机节点只在主机角色时创建

T8020 不能照搬这套父节点：

- 现有 `apple-s8000-usb-role` 要求父节点兼容 `apple,s5l8960x-usb-complex`。J210 复合节点是 `apple,t8020-usb-complex`。
- 平台驱动实际匹配的是 `generic-ehci` 和 `generic-ohci`。本轮因此沿用草案的 generic 兼容字，不新增驱动。
- T8020 主机控制器走 USB DART，必须写 `iommus`。PHY 由控制器自己引用，因为本轮不改角色切换。
- `apple,t8020-usb-complex` 驱动已经会做 T8020 remap。固定提交里没有主机 client 选择接口。根 Hub 出现不依赖本轮补 complex 代码；下游枚举仍待后续角色和 client 选择。本轮不改驱动。

`orchard_apple16k_defconfig` 已打开 `CONFIG_USB_EHCI_HCD_PLATFORM`、`CONFIG_USB_OHCI_HCD_PLATFORM` 和 `CONFIG_PHY_APPLE_AUSB`。后者会选上 `APPLE_USBCOMPLEX`。本轮不改配置。

## 补丁和编译

最小补丁只改 `t8020-j210.dts`，在 USB 复合总线下加入两个禁用的主机节点。DWC2 保持 `peripheral`。i2c3 保持禁用。没有 Tristar。

```sh
sh tools/peripherals/build-j210-host-dtb.sh
```

固定内核对象库导出 DTS 后，基线与候选各编两次，产物逐字节一致。保留已知的 backlight/DSI 地址重叠告警。

| 产物 | 字节 | SHA-256 |
|---|---:|---|
| 基线 `t8020-j210.dtb` | 55744 | `14f30ac4ba45dd8e6a4c45789f5d52076c1ddb4800a9d7dd03e204d04816823f` |
| 候选 DTB | 56192 | `7d3ec1c847d8516a461424c0e51d7a3f04183a07c7f8d94774a04b0ab21460bd` |

反查确认候选含禁用的 `ehci@239200000` 与 `ohci@239300000`，地址、中断、流编号、共享 PHY 和 `usb2host0` 均符合上表。基线哈希与 [v0.3.0 J210 DTB](../audits/v0.3.0/PROCESS.md) 一致。

第一次补丁因 hunk 行数写短被截断，候选 DTB 语法失败。改正行数后重编通过。该失败产物未保留为结果。

## 结论

- **编译通过**：禁用主机节点的 J210 DTB 已生成并反查。
- **实机验证**：未做。节点仍是 disabled，引导后不会探测 EHCI/OHCI，也不会出现根 Hub。
- 根 Hub 要等后续在 DWC2 解绑之后启用这些节点。本轮不做这一步。
- 第 12 项不提升。候选 DTB 不安装、不引导。

## 复核

```sh
node tools/check.mjs
git diff --check
sh tools/peripherals/build-j210-host-dtb.sh
```

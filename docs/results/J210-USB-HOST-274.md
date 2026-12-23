# 第 274 轮 · PHY、usb-complex 与测试 DTB 离线审查

2026-12-23 · Cursor · Mac 离线 · 第 12 项不提升。机主本轮称为第 273 轮。共享索引已有第 273 轮补发 diff，本轮记为第 274 轮。未接机、未启用配件供电、未改角色切换、未启用 Tristar。源码来自固定内核 `6f022a996b9d5a4696cd5aa183085788641af508`。行号均指该提交。

## 1. 补丁修订

按审查意见更新禁用补丁 [j210-usb-host-nodes.patch](../../tools/peripherals/patches/j210-usb-host-nodes.patch)：

- 节点标签改为 `usb_ehci`、`usb_ohci`
- compatible 改为 `apple,t8020-ehci` + `generic-ehci`，以及 `apple,t8020-ohci` + `generic-ohci`
- 节点保持 `disabled`

平台驱动仍按 generic 字匹配：`drivers/usb/host/ehci-platform.c:513`，`drivers/usb/host/ohci-platform.c:336`。前面的 Apple 字用于标识，不新增驱动。

## 2. `bus@239000000` 的 `ranges` 和 `dma-ranges`

- `arch/arm64/boot/dts/apple/t8020.dtsi:543-549`：复合总线有空 `ranges`，把子节点地址 1:1 译到父总线。
- 同一节点没有 `dma-ranges`。基线 DTB 反查 `/soc/bus@239000000` 属性列表含 `ranges`，不含 `dma-ranges`。
- `/soc` 也是空 `ranges`：`t8020.dtsi:337-342`。该文件没有 `dma-ranges`。
- 对照：A10 `t8010.dtsi:639` 的 USB 复合总线有 `dma-ranges`。T8020 不走这条。
- 驱动因此把 T8020 标成 behind IOMMU：`drivers/bus/apple-usbcomplex.c:70-75`、`329-330`。没有 `dma-ranges` 时写入 `hi_bits = 0x8`：`apple-usbcomplex.c:193-196`。

## 3. `phy-apple-ausb`：参数 3 写哪些寄存器，会不会配成设备模式

**参数 3 不选择主机或设备。** `PHY_TYPE_USB2` 等于 3：`include/dt-bindings/phy/phy.h:16`。AUSB 用 `of_phy_simple_xlate`：`drivers/phy/apple/ausb.c:227-228`。该函数忽略 phandle 参数，只按节点返回同一个 PHY：`drivers/phy/phy-core.c:759-769`。

主机节点引用 `ausbphy0` 后，真正写寄存器的是 PHY 回调，不是参数 3。

首次上电 `ausb_phy_usb2_power_on`（`ausb.c:148-166`）在 `host == false` 时：

| 寄存器 | 动作 | 行号 |
|---|---|---|
| `AUSB_CFG0` `0x08` | 写 `cfg0_device` | `ausb.c:77-80`、`153` |
| `AUSB_CFG1` `0x0c` | 写 `cfg1_device` | `ausb.c:81-82`、`153` |
| `AUSB_CTL` `0x00` | 置复位、清 `PWRDOWN`/`SIDDQ`、清复位 | `ausb.c:155-159` |
| `AUSB_TRIM` `0x1c` | T8020 抖动序列 `0x388` / `0x2388` / `0x388` | `ausb.c:139-145`、`161-162` |
| `AUSB_SIG` `0x04` | 置 `VBUSDET_FORCE_EN` | `ausb.c:163` |

`aphy->host` 由 `devm_kzalloc` 得到，默认假：`ausb.c:201`。注释写明默认设备调谐：`ausb.c:152`。

HCD 随后会改模式。`usb_add_hcd` 顺序是 `phy_init`、`PHY_MODE_USB_HOST_SS`、失败再试 `PHY_MODE_USB_HOST`、然后 `phy_power_on`：`drivers/usb/core/hcd.c:2826-2838`。`phy_init` 调用 `.init`，也就是上述 `power_on`：`drivers/phy/phy-core.c:241-242`，`ausb.c:191`。AUSB 没有独立 `.power_on`，`phy_power_on` 只加计数：`phy-core.c:322-329`，`ausb.c:188-192`。

`set_mode(PHY_MODE_USB_HOST)` 把 `host` 设为真：`ausb.c:96-101`、`118`。PHY 已上电时再写：

| 寄存器 | 动作 | 行号 |
|---|---|---|
| `AUSB_CFG0` / `AUSB_CFG1` | 改写 host 调谐 | `ausb.c:79-82`、`123` |
| `AUSB_TRIM` | 写 0 | `ausb.c:124` |
| `AUSB_CTL` | 复位脉冲 | `ausb.c:125-127` |

`AUSB_SIG` 在 `set_mode` 中保持不动：`ausb.c:85-87`。

**结论：参数 3 本身不会把 PHY 配成设备模式。** 首次 `phy_init` 会短暂写入设备调谐；EHCI/OHCI 绑定成功后，HCD 会再切到 host 调谐。DWC2 只 `phy_init` / `phy_power_on`，没有 `phy_set_mode`：`drivers/usb/dwc2/platform.c:122-124`、`242`。测试 DTB 禁用 `usbdev`，避免 DWC2 与主机控制器同时占用 PHY。

未确认：

- 内核 `t8020.dtsi:559-564` 没有 `apple,cfg0-*`。绑定文档写明由加载器填写：`Documentation/devicetree/bindings/phy/apple,ausb-phy.yaml:71`。本轮未重读 m1n1 填写路径。
- `set_mode` 不清 SIG 设备位。根 Hub 是否依赖这些位，本轮未确认。
- 测试 DTB 上电后的 CFG0 实值未测。

## 4. `apple-usbcomplex`：访问 EHCI/OHCI 前要不要 client 选择或开时钟

**固定内核没有 host client 选择接口。** `apple-usbcomplex.c` 只做 remap 和 enable。T8020 enable 清 `USB_CTL` 低三位并置 bit 0：`apple-usbcomplex.c:119-125`。探测时先 `pm_runtime_resume_and_get`，再 `devm_of_platform_populate`：`apple-usbcomplex.c:234`、`252`。子设备随后才会访问 EHCI/OHCI 寄存器。

时钟：

- 复合节点没有 `clocks`：`t8020.dtsi:543-557`。
- 驱动用 `devm_clk_bulk_get_all`：`apple-usbcomplex.c:224-226`。没有时钟时计数为 0，`clk_bulk_prepare_enable` 为空操作：`apple-usbcomplex.c:269`。
- 设备树注释把 `USBCTLREG` 写成 usb-complex 的第一道时钟门：`t8020.dtsi:552-556`。
- EHCI/OHCI 节点也没有 `clocks`。平台驱动只打开节点上的 clock：`ehci-platform.c:87-98`，`ohci-platform.c:44-55`。
- USB 功能时钟由 PMGR 电源域开关。`usb2host0` 的父域是 `usbctlreg`：`t8020-pmgr.dtsi:582-588`。平台探测前会附着并打开电源域：`drivers/base/platform.c:1501-1502`，`drivers/pmdomain/core.c:3448-3461`、`3411-3414`。PMGR 上电写 `PS_ACTIVE`：`drivers/pmdomain/apple/pmgr-pwrstate.c:122-129`。

挂死：

- 源码没有“未做 client 选择就禁止访问 EHCI”的检查。
- 第 245 轮历史实测在 `USB_CTL=1` 时读到了根 Hub，说明当时访问 EHCI 寄存器没有挂死。那不是本轮实测。
- 下游枚举是否依赖 client 4：第 269 轮只在 XS 上看到对照，J210 未确认。
- 电源域关闭时读 EHCI 是否 SError：第 269 轮记录 XS 曾发生。J210 本轮未确认。

**结论：没有发现必须先改 usb-complex 才能避免挂死的证据。** 访问前需要的是 `usb2host0` 电源域，不是独立 clock 节点，也不是固定内核里不存在的 client 选择。测试节点已带 `power-domains = <&ps_usb2host0>`。

## 5. 测试 DTB

第 3、4 项没有发现必须先改驱动的挂死风险，因此另生成测试 DTB。正式基线 DTB 不变。

```sh
sh tools/peripherals/build-j210-host-dtb.sh
```

| 产物 | 字节 | SHA-256 | 状态 |
|---|---:|---|---|
| 正式基线 `t8020-j210.dtb` | 55744 | `14f30ac4ba45dd8e6a4c45789f5d52076c1ddb4800a9d7dd03e204d04816823f` | 与 v0.3.0 一致，无主机节点 |
| 禁用候选 | 56370 | `1c44e1ae27b8df2cae377f2882b461a77e36017af5d18f016eebe321cb8f3630` | EHCI/OHCI `disabled`，`usbdev` 仍为 peripheral |
| 测试 DTB | 56386 | `14f2f2ab9c2ef2543d3e587a6ca04aaf5941dfbb8bf6d1c83702b17c41adf6e8` | EHCI/OHCI `okay`，`usbdev` `disabled` |

测试补丁：[j210-usb-host-test.patch](../../tools/peripherals/patches/j210-usb-host-test.patch)。第一次正式补丁 hunk 写成 36 行，实际 35 行，`patch` 报 malformed。改正后重编通过。失败产物未保留。

## 6. 结论分层

- **编译通过**：正式基线、禁用候选、测试 DTB 均已生成并反查。
- **实机验证**：未做。根 Hub 未出现。测试 DTB 未安装、未从内存启动。
- 第 3、4 项没有发现必须先改 PHY 或 usb-complex 才能避免挂死。下一步等设备在身边、Wi-Fi SSH 能自动连上后，再申请从内存启动测试 DTB，只看根 Hub。
- 下游枚举、client 选择、SIG 位、配件供电仍是后续变量。第 12 项不提升。

## 复核

```sh
node tools/check.mjs
git diff --check
sh tools/peripherals/build-j210-host-dtb.sh
```

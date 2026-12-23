# 第 258 轮 · 连续主机路径与 uart7 排查

2026-12-23 · Cursor · J210 / iPad11,1，原生 Debian ARM64。机主要求不停顿做到总线上出现真实 USB 设备；随后要求停止无边界排查，并把本轮全部操作简短记下，方便下一位继续。版本 v0.3.8，第 12 项仍为待研究。原始日志留在本机忽略目录 `diagnostics/258/`，共 87 个文件。未保存序列号、地址或凭据。这些日志可能含 Tristar 身份字节，不要提交。

## 开始与结束状态

开始时沿用第 257 轮：host，`dwc2_bound=0`，`hosts=11`，外电 online，电池充电 93%。方向 2 路由 `dx=0x1a` / `acc=0x03`，`status=0xe3`，修订 `0x89`。附件供电 `on=1 bm3=1`。USB 只有根集线器。`SIG=0xd17003`，`TRIM=0x08000000`，`USB_CTL=1`，`PORTSC=0x1000`，POWER / SE0。当时尚未加载 uart7。

结束时只读复核：host，`dwc2_bound=0`，`hosts=11`，`SIG=0xd3700d`，`CFG0=0x27373b53`，`CFG1=0x20c44`，`TRIM=0x388`，`USB_CTL=1`，`PORTSC=0x1000`，OHCI 端口 `0x100`。Tristar 修订 `0x89`，`status=0xe3`，路由仍是 `0x1a` / `0x03`。附件供电 `on=1 bm3=1`。电池充电，电量 98%。GPIO 118 / 119 已回到 uart7 态 `0x472221` / `0x743a1`。模块 `j210_usb_host`、`j210_acc_pwr`、`j210_i2c3_enable`、`j210_uart7_enable`、`j210_keys` 仍加载。总线上仍只有 `usb1` / `usb2`。桌面和 Wi-Fi SSH 仍在。

相对第 257 轮留下的差异：`SIG` 停在主机强制态 `0xd3700d`，`TRIM` 停在 T8020 errata `0x388`，uart7 仍在运行树。GPIO 118/119 驱动和路由已恢复。

验收未通过。

## 本轮做过的操作

按时间顺序。每步之后都看过 USB，均未出现根集线器以外的设备。

1. 只读复核 host、供电、PHY、EHCI/OHCI、输入设备。无 USB HID。开始日志是 `start.txt`。
2. 按运行内核主机路径重打 PHY 复位脉冲；随后跑 T8020 errata：`TRIM 0x388 → 0x2388 → 0x388`。TRIM 停在 `0x388`。未枚举。后又在主机已醒时重做同一 errata。
3. 写过 SIG 主机强制位，得到 `0xd3700f`；再清回 `0xd3700d`。未枚举。随后又打过一次主机 PHY 重初始化。
4. 清 SIG 的 VBUSVLDEXT 强制位 bit2/bit3，回读变成 `0xd17001`，等待后恢复 `0xd3700d`。未枚举。
5. 重绑 EHCI/OHCI，再按方向 2 重走 `0x18 → 0x1a` 和 `acc=0x03`。重绑后 `PORTSC` 曾为 `0x501000`，仍无 CCS。未枚举。
6. 把 EHCI 拉到 RUN，并重做路由、identify 和电源握手。EHCI 端口复位。未枚举。
7. 确认 EHCI/OHCI 已在 IOMMU 组，DART 可读。CCS 在 DMA 之前，DART 不能解释无连接。
8. 把 OHCI 设为 operational。帧号和 EHCI FRINDEX 在走，主机功能时钟是开的。`usb2host0` / `usbctlreg` / `usb` 为 on，`usb2dev` 为 off。T8020 remap `0x28`/`0x38`=`0xff002288`，`0x48`=`0x03000088`。未改这些值。
9. 读运行设备树和 live FDT。FDT 里的 `uart7` 只是 PMGR 电源域名，不是串口节点。运行树后来动态加上了 `serial@23521c000`。
10. 读原厂 ADT：dock UART 是 `uart7/iap`，TX 为 GPIO 118。RX 实测为 GPIO 119。J210 树没有 EIS AFE 节点。EHCI/OHCI 的第二段寄存器是 complex `+0x20`，现值为 `0x1`。未改该寄存器。
11. 在设备上编译并加载运行期模块 `j210-uart7-enable`，得到 `/dev/ttySAC1`。源码在仓库 `tools/peripherals/j210-uart7-enable.c`。19200 8N1 持续收到合法 StartIDPS，约 2 秒一次，transID 递增。加载前用 57600 / 9600 听过，当时无字节。
12. uart7 内部回环：先误用 UCON 位失败，后用 TIOCM_LOOP 成功。
13. 按内核相机转接头顺序做 identify、`0x76`/`0x78`/`0x7a`、SystemInfo 超时当成功并 abort/BREAK、再电源握手。identify 为 USB2 相机转接头分类。握手 `0x72` 得到 `0x73`，状态字节 `0x80 0x00 0xc0 0x00`；`0x70` 得到 `0x71`。握手成功后等待，仍未枚举。握手后再发 ACK，适配器仍重发 StartIDPS。
14. 按 iOS 方向 2 顺序写 ACC `0x03`、`dx 0xda → 0x1a`，再做 ID 总线和 SystemInfo/握手。未枚举。
15. 附件供电关开后重做路由、识别、SystemInfo 和握手。另有一次供电关开只为恢复 UART：GPIO 119 恢复翻转，19200 再次收到 StartIDPS。未枚举。
16. 扫若干 `dx`，对照 SIG 和线状态后恢复 `0x1a`。试过 `0x1a` / `0xda` / `0x18` / `0x10` / `0x11` / `0x12` / `0x0a` / `0x2a` / `0xa1` / `0x01` / `0x00`。`0xda` / `0x11` / `0x01` / `0xa1` 会改 SIG 位，但 CCS 一直为 0。
17. UART 只在 `dx` 低半字节带 UART 的值上收到 StartIDPS：`0x1a` / `0x12` / `0x0a` / `0x2a`。对这些值发 ACK 后，适配器仍重发 StartIDPS。其余试过的 `dx` 无 UART 字节。
18. ACC 扫描：`0x01` 时 UART 窗口变静默。另试过 `0x10` / `0x11` / `0x13` / `0x31`，无新 USB 设备。已恢复 `acc=0x03`，StartIDPS 回来。
19. 核对 uart7 与 uart0 的 pinmux 寄存器同类。GPIO 118 可拉高拉低。StartIDPS 期间 GPIO 119 翻转；同一次采样还看到 GPIO 197 翻转，未把它当成 RX。ACK 发出时 GPIO 118 有波形。GPIO 位bang 解出的 ACK 字节与发出内容一致，只是个别位采样不准。
20. GPIO 位bang 普通 ACK 和反相 ACK。偶校验会把 8N1 StartIDPS 解成乱码，已恢复 8N1。无新 iAP 包，未枚举。
21. 立即 ACK 循环、tty 发送、MMIO 直接写 TX FIFO。适配器仍只回 StartIDPS。
22. RX 保持 19200，TX 改 115200 / 57600 / 38400 / 9600 / 19200。另用 19200 / 38400 / 57600 / 115200 / 9600 只听，无额外字节。无新包。
23. 经典 ACK、去帧头 ACK、len3 ACK、swapped ACK、trans ACK、badparam、RequestIdentify、iAP2 detect、30 ms break。无新包。
24. GPIO 118 的 periph 0/1/2/3 轮换后发 ACK。已恢复 periph1。无新包。
25. 拉高 GPIO 118 驱动强度后发 ACK。已恢复原驱动 `0x472221`。无新包。
26. 握手成功后再改 USB-only `dx=0x10`，等 8 秒，再恢复 `0x18 → 0x1a` / `0x03`。此前也单独做过 SIG 强制加 USB-only。未枚举。
27. 读设备内核：A12 角色在 PHY，不在 `USB_CTL`。禁止写 `USB_CTL=3`。相机转接头策略是 ID、信息、SystemInfo、host、电源握手。内核注释称 iOS 在握手完成前就会枚举 hub；本机未发生。A9/A10 角色驱动要求 Tristar 修订 `0x8a`，本机是 `0x89`。
28. 机主询问剩余时间并要求停止耗 token 后，停止继续实机穷举。本轮随后只做了只读复核和文档记录。结束日志是 `handoff-live.txt`。

过程中的失败和回退，已改回可用状态：

- `/dev/mem` 须页对齐 mmap；PHY/GPIO 写用 `pack_into` 且不 flush。
- 本机 PATH 的 `/usr/local/bin/python3` 无输出，改用 `/usr/bin/python3`。
- 非 sudo 读 `/dev/i2c-0` 与 `/sys/firmware/fdt` 会 PermissionError，改 sudo。
- 第一次 live Tristar 读取用错寄存器映射，后改用 `j210-tristar-read.py` 的 `0x01`/`0x02`/`0x0C`/`0x0F`。
- 第一次 EHCI PORTSC 误读 `0x239200044` 得 `0x0`，正确地址是 `0x239200054`。
- `cfg-incr` 地址 mmap 返回 EINVAL，未再读。
- 设备端 `import` 连字符文件名失败，改 `importlib`。
- 写 SIG `0xd37001` 时回读变成 `0xd17001`，已恢复 `0xd3700d`。
- GPIO 118 驱动强度试验后已恢复。USB-only `dx=0x10` 试验后已恢复 `0x18 → 0x1a` / `0x03`。

## 本机忽略目录里的日志

下一位只在本机查看，不要提交。按主题：

- 复核：`start.txt`，`resume-live.txt`，`resume-live2.txt`，`handoff-live.txt`，`continue-live-src.txt`
- PHY / 控制器：`phy-host-repulse.txt`，`phy-errata-overrides.txt`，`errata-awake.txt`，`sig-force-and-usb-only.txt`，`sig-clear-and-regs.txt`，`sig-vldext-and-tx-drive.txt`，`rebind-and-route.txt`，`ehci-run-and-powercycle.txt`，`dart-and-port-reset.txt`，`ohci-operational.txt`，`ohci-frame-and-handshake.txt`，`debugfs-ehci.txt`，`debugfs-regs.txt`，`usb-dart-iommu.txt`，`usb-dart-regs.txt`，`complex-live.txt`，`complex-second-reg.txt`
- 路由 / 握手 / 供电：`idbus.txt`，`kernel-order-info-handshake.txt`，`ios-order-da-1a-idbus.txt`，`ios-da-route-systeminfo-ack.txt`，`systeminfo-mp2g2.txt`，`handshake-state-bytes.txt`，`acc-powercycle-systeminfo.txt`，`dx-sig-linestate.txt`，`usb-only-after-handshake.txt`，`acc-scan-uart-ack.txt`，`acc-urt1-ack-verify.txt`
- uart7 / GPIO / ACK：`uart7-build.txt`，`uart7-enable.txt`，`uart7-19200.txt`，`uart7-read.txt`，`iap-startidps-ack.txt`，`loopback-ack-after-systeminfo.txt`，`gpio118-toggle.txt`，`gpio-rx-during-startidps.txt`，`tx-waveform-during-ack.txt`，`gpio-ack-verified-polarity.txt`，`uart-inverted-ack.txt`，`uart-immediate-ack-loop.txt`，`mmio-immediate-ack.txt`，`uart-ack-tx-baud-scan.txt`，`uart-classic-break-variants.txt`，`uart7-tx-periph-sweep.txt`，`uart-ack-dx-scan.txt`
- 源码与设备树：`ausb-and-tristar-full.txt`，`kernel-host-path.txt`，`role-host-entry-src.txt`，`cbtl-route-src.txt`，`route-header.txt`，`fdt-uart-search.txt`，`fdt-uart7-context.txt`，`live-and-adt.txt`

其余文件是上述步骤的辅助读取，结论已并入上文。

## 已排除或已降级

- `USB_CTL=3`：A12 上有害，未再写。
- 仅改 SIG VBUS 强制位、清 bit2/bit3、PHY 复位、T8020 errata：未枚举。
- mux 全错导致完全看不见：多种 `dx` 仍 SE0，但 SIG 会随部分 `dx` 变化，且 UART RX 只在 UART 路由上出现。
- 主机控制器没时钟：帧号在走。
- ACK 太慢、极性反了、TX 波特不匹配、常见 iAP 变体、TX 脚 periph 选错、驱动太弱、tty 没真正发出：均已试过，适配器仍重发 StartIDPS。
- GPIO 118 没在驱动：ACK 期间 118 有波形。
- GPIO 119 不是 RX：StartIDPS 期间 119 翻转。

## 仍成立的阻塞

SoC 侧 pad 已收到 StartIDPS，也已发出 ACK，但适配器不认为 Apple 主机应答完成，内部 hub 不拉 D+。或者 hub 上拉与 iAP 无关，但 USB 路由和主机 PHY 已就绪时仍看不到上拉。两种情况都还没有被本轮软件步骤打破。

## 本轮未做

- 未进 DFU，未重启，未写 `USB_CTL=3`。
- 未改 complex `+0x20`，未碰 PMP。
- 未提升第 12 项。
- 未把角色长期留在 device。结束时仍是 host。
- 未提交，未推送。

## 复核

```sh
node tools/check.mjs
git diff --check
```

写本报告后执行。第 12 项不提升。原始日志在忽略目录，不要提交。

## 给下一位的操作要点

1. 先只读复核：host、`0x1a`/`0x03`、`status=0xe3`、供电、`PORTSC`、USB 设备列表。SSH 目标、密钥和口令只在本机忽略目录，不要写进仓库。不要一上来重做本轮已失败的 ACK / mux / PHY 步骤。
2. 保持 host。未枚举前不要长期切回 device。`leave_host` 仍不重绑 DWC2。当前 uart7 仍加载；若要卸，先确认不影响 Wi-Fi SSH。
3. A12 不要写 `USB_CTL=3`。`/dev/mem` 映射须页对齐，PHY/GPIO 写后不要依赖 flush。本机解析设备树用 `/usr/bin/python3`。
4. 若继续，一次只改一个未做变量。验收仍是 `/sys/bus/usb/devices` 出现根集线器以外的真实设备。
5. 当前软件主机路径已穷尽到：路由、供电、ID 总线、握手、PHY host/errata、控制器时钟、uart7 RX/TX pad。下一步需要新证据，而不是重复本轮表格。
6. 恢复路径仍是 Wi-Fi SSH；起不来则须机主确认后 DFU，再用 Finder/iTunes 还原。还原会抹掉现有 Debian。

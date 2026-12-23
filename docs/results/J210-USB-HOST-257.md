# 第 257 轮 · CBTL1612 到 AUSB 数据线通路

2026-12-23 · Cursor · J210 / iPad11,1，原生 Debian ARM64。机主要求先只读复核 host、外电、`status=0xe3` 和路由 `0x1a`/`0x03`，再继续查 CBTL1612 到 AUSB 的数据线通路。验收仍是总线上出现真实 USB 设备。版本 v0.3.8，第 12 项仍为待研究。原始日志留在本机忽略目录。未保存序列号。

## 只读复核

Wi-Fi SSH 可达。角色保持 host。EHCI/OHCI 已绑定，DWC2 未绑定。转接头缓存身份仍带 USB2 相机转接头分类字节。路由为 `dx=0x1a`、`acc=0x03`。`status=0xe3`，方向 2，VBUS 指示位已置位。`0x03=0x00`。修订号 `0x89`。外电 online，电池充电，电量 93%，温度约 28.7 °C。附件供电保持打开，`bm3=1`。桌面仍在。

USB 仍只有根集线器。EHCI `PORTSC` 为 `001000`，POWER、SE0、无连接。OHCI 端口只有电源位。AUSB `CFG0` 为主机值 `0x27373b53`，`SIG=0xd17003`，host 位和 VBUS 强制位打开，线缆位为 0。`USB_CTL` 为 1。PHY `CTL=0x10`，未掉电。`TRIM=0x08000000`。

用户给出的四项复核都成立。验收未通过。

## 通路核对

原厂 ADT 里，Lightning 数据通路是 `i2c3/tristar`（`tristar,cbtl1612`，地址 `0x1a`）接到 `/dock`，再进 `usb-complex` 的 AUSB PHY、EHCI 和 OHCI。没有第二级 `usb_hs_enable` GPIO，也没有独立 USB mux 节点。设备模式经同一 Lightning 口连 Mac 的历史结果说明，CBTL1612 的 USB0 到 AUSB 的物理通路曾经通过。

当前阻塞仍是 SoC 侧看不到设备上拉：Tristar 已按方向 2 把 USB 路由写上，PHY 和主机控制器也在主机状态，但线缆位和端口连接位都是 0。第 255、256 轮已经扫完 `dx`/`acc`，本轮没有重扫。

运行内核的 AUSB 驱动在主机切换时应写主机调谐、`TRIM=0`，再打复位脉冲。本轮只读看到 `TRIM=0x08000000`，既不是 0，也不是 T8020 上电 errata 留下的 `0x388`。

## 本轮唯一变量

按运行内核的主机 `set_mode` 顺序，重写主机调谐，写 `TRIM=0`，再打 CTL 复位脉冲。不改路由、供电和角色。

第一次 `/dev/mem` 映射写入后执行 flush 失败，回读确认寄存器未变。随后改用不 flush 的写入：主机调谐保持不变，CTL 复位位能够置位再清除，但 `TRIM` 写成 0 后回读仍是 `0x08000000`。连续约 8 秒，端口仍未连接，线缆位仍为 0。

随后为确认 TRIM 是否可写，短暂写入 `0x388`，回读成功，随即恢复为 `0x08000000`。再写 0，回读仍是 `0x08000000`。这次探测没有让 USB 设备出现。结束时 TRIM 已回到本轮开始时的 `0x08000000`。

## 结束状态

角色仍是 host。路由仍为 `dx=0x1a`、`acc=0x03`。`status=0xe3`。`SIG=0xd17003`，线缆位仍为 0。EHCI 仍为 POWER / SE0。总线上仍只有根集线器。没有新增 USB HID。外电 online，电池充电。主机、附件供电和方向 2 路由保持打开。桌面和 Wi-Fi SSH 仍在。

## 本轮未做

- 未进 DFU，未重启。
- 未提升第 12 项。
- 未重扫 mux，未改路由，未切回 device。
- 未跑完整 T8020 errata 脉冲序列。
- 未写 `AUSB_SIG` 的 bit 2/3。

## 复核

```sh
node tools/check.mjs
git diff --check
```

本轮基础检查通过。第 12 项不提升。

## 结论与下一步

只读复核通过：仍是 host，外电 online，`status=0xe3`，路由 `0x1a`/`0x03`。CBTL1612 到 AUSB 之间没有原厂树可配置的第二级开关。主机 PHY 复位脉冲已经打过，TRIM 写成 0 不会停留。USB 仍未枚举。下一步只在内核侧补 T8020 PHY errata 或核对主机 SIG 的其余强制位，一次只改一项。未枚举前不提升第 12 项。

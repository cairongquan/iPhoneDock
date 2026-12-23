# 第 249 轮 · 附件供电

2026-12-23 · Cursor · J210 / iPad11,1，原生 Debian ARM64。机主确认任何操作并承担风险，直到转接头加鼠标接收器验收。本轮唯一变量是按 ADT 功能码打开 SMC `rLD6` 附件供电。版本 v0.3.8，第 12 项在真实外设枚举前仍为待研究。原始日志留在本机忽略目录。

## 授权与边界

目标是给已接入的相机转接头提供附件电源，使 G903 接收器能够枚举。恢复路径：向 `/sys/kernel/j210_acc_pwr/control` 写 `off`，必要时把 Tristar 路由写回 `0x00`；当前仍靠 Wi-Fi SSH。若系统无法起来，DFU 还原会抹掉现有 Debian。未绕过电池和温度保护，未写其他 SMC 键，未进 DFU，未重启。

## 实测

写入前：角色保持 host，Tristar 为 `dx=0xa1`、`acc=0x30`、`status=0xa0`，端口未连接，EHCI `PORTSC` 为 `501000` / SE0。外电 offline，电池放电，电量 99%，电池温度约 29.4 °C。本地桌面会话仍在。

`rLD6` 键信息：`ui32`、4 字节、标志 `0xf0`、功能键且可写。模块加载后电源保持未改。

按 ADT 顺序写入，三次 `apple_smc_write` 均返回 0：

1. `acc_pwr` 开：`0x00000001`
2. `acc_sw_en` 开：`0x05000001`
3. `acc_sleep_pwr` 开：`0x05020001`

写入后连续约 6 秒观察，端口仍为 `not attached`，总线上仍只有根集线器。EHCI 仍为 POWER / SE0。Tristar 仍为 `status=0xa0`、`dx=0xa1`、`acc=0x30`。输入设备没有新增 USB HID。AUSB `SIG` 从 `0x1c00001` 变为 `0xd00001`，`cfg0` 仍为主机值。电池继续放电，电量 98%，温度约 29.2 °C。桌面仍在。

本轮没有写 `acc_sw_ldobm3_en`，也没有做 ID 总线电源握手。附件供电保持打开，便于下一步复测。关闭命令是 `echo off > /sys/kernel/j210_acc_pwr/control`。

## 本轮未做

- 未写 `acc_sw_ldobm3_en`。
- 未做相机转接头 ID 总线电源握手。
- 未把路由恢复到 `0x00`。
- 未提升第 12 项。

## 复核

```sh
node tools/check.mjs
git diff --check
```

本轮基础检查通过。第 12 项不提升。

## 结论与下一步

`rLD6` 三步开启码已被 SMC 接受，但 G903 接收器仍未枚举。下一步只打开 ADT 中剩余的 `acc_sw_ldobm3_en` 并复测端口；仍不提升第 12 项。

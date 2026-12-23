# 第 303 轮 · 供电口已插，只读核对充电通路

2026-12-23 · Cursor · J210 实机 Wi-Fi SSH · 只读。机主确认转接头 Lightning 供电口已经插着。本轮唯一变量是在该前提下只读核对充电通路。未改路由，未写 `rLD6`，未改 client，未写充电寄存器，未绑定 D2652 充电器，未重启。未保存序列号、地址或凭据。原始快照留在本机忽略目录 `diagnostics/303/`。

## 实测

Wi-Fi SSH 仍在。client 仍为 `4`，主机节点 `published=1 hosts=11`。附件供电回读 `on=1 bm3=1`。USB 下游仍在：转接头 Hub `1a40:0101`，两级下游 Hub `2109:2813`，图形坞 `17e9:6000`，Logitech 接收器 `046d:c539`。

供电侧连续复核：

| 项 | 结果 |
|---|---|
| `macsmc-ac` | `online=0`，`current_max=0` |
| 电池 | `Discharging`，电量 83%，电流约 -541 mA 到 -632 mA，温度约 26.0 °C |
| Tristar 三次 | `dx=0x1a`，`acc=0x03`，`status=0xe0`，修订 `0x89` |
| SMC 日志 | `charger.cpp:2638: Not charging:0` |

`0xe0` 表示附件在位、方向 2，低两位为 0。此前能充电的会话里，外电 online 时状态是 `0xe3`。本轮机主确认供电口已插，Tristar 仍未见 VBUS。

只读补充：

| 项 | 结果 |
|---|---|
| 运行树 `i2c@23501c000` | `okay`，无子节点 |
| `power_supply` | 仅 `macsmc-ac`、`macsmc-battery` |
| 平台驱动 | `apple-tristar-charger`、`apple-d2365-charger`、`apple-sn2400-charger` 已注册，未绑定 |
| 内核配置 | `CONFIG_APPLE_TRISTAR_CHARGER=y`，`CONFIG_APPLE_TRISTAR_ACCESSORY=y` |
| 设备内核匹配表 | 无 D2652；通用项 `apple,tristar-charger` 落到 D2365 |
| 原厂 ADT | Tristar `cbtl1612` 地址 `0x1a`，`function-brick_id_voltage`；dock `function-vbus_voltage` 指向 `VQ0u`；另有 `smc-charger`；PMU 为 D2652 |
| `VQ0u` | 只读模块可读，原始字节不能解释成 5 V；`aDVB` 键信息失败 |

`VQ0u` 读数只证明键存在，不证明充电口或 USB 口有 5 V。读完后已卸载该只读模块。

## 结论分层

- **USB 通过**：Hub、图形坞和接收器仍枚举。
- **iPad 充电未通过**：供电口已确认插入后，外电仍离线，电池仍放电，Tristar 仍是 `0xe0`。
- **缺 Linux Tristar 节点不是本轮直接原因**：第 252 到 258 轮在没有该节点时，只要状态是 `0xe3`，外电就能上线。当前卡在 Tristar 和 SMC 都看不到外电。
- **现在不能绑定 D2652**：固定匹配表没有 D2652，通用项会按 D2365 写充电控制。尚无兼容证据。
- 第 9 项持续供电不提升。第 12/15 项仍保持实验会话结论。

当前新内核 Host 会话从第 292/296 轮起就记录外电离线。本轮没有证明“插着充电器时 Host 枚举一定会挡住充电”，也没有证明日常 `j210-gpu-dma` 现在仍能充电。charge-through 仍未验证。

## 本轮未做

- 未写充电寄存器，未实例化 Tristar 子节点，未绑定 D2652。
- 未改路由，未关开 `rLD6`，未改 client。
- 未进 DFU，未重启。
- 未提升第 9/12/15 项。

## 下一步

保持当前会话。不要自动重启。下一独立变量优先做充电口对照，而不是先绑 D2652：

1. 保持 USB 和 client 不变，只复核充电口重新插紧后的 Tristar 和 `macsmc-ac`。目标是看到 `0xe3` 且 `online=1`。
2. 若仍是 `0xe0`，再在机主确认 DFU 后，用日常 `j210-gpu-dma` 对照同一套充电器和转接头是否恢复 `0xe3`。这能分开“当前 Host 会话”和“充电器本身”。
3. 只有外电已经重新上线后，才单独评估 D2652 充电节点。绑定前要先证明寄存器布局，不能把 D2365 路径直接套到 D2652。

## 复核

```sh
node tools/check.mjs
git diff --check
```

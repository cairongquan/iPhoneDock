# 第 302 轮 · USB 已通，只读核对供电

2026-12-23 · Cursor · J210 实机 Wi-Fi SSH · 只读。机主说明 USB 都可以了，供电还不行。本轮唯一变量是只读核对当前 USB、附件供电和电池外电。未改路由，未写 `rLD6`，未改 client，未重启。未保存序列号、地址或凭据。原始快照留在本机忽略目录 `diagnostics/302/`。

## 实测

Wi-Fi SSH 仍在。client 仍为 `4`，主机节点 `published=1 hosts=11`。附件供电回读 `on=1 bm3=1`。

USB 下游仍在：
    10|
| 设备 | 标识 | 供电描述 |
|---|---|---|
| 转接头 Hub | `1a40:0101` | 自供电，`bMaxPower=100mA` |
| 下游 Hub | `2109:2813` | 自供电，`bMaxPower=0mA` |
| 图形坞 | `17e9:6000` | 自供电，`bMaxPower=2mA` |
| Logitech 接收器 | `046d:c539` | 总线供电，`bMaxPower=98mA` |

HID 接收器仍枚举。图形坞出现只证明 USB 数据通路可用，不证明 iPad 在充电，也不证明外屏已出图。

    20|供电侧：

| 项 | 结果 |
|---|---|
| `macsmc-ac` | `online=0` |
| 电池 | `Discharging`，电量 84%，电流约 -535 mA 到 -563 mA |
| Tristar | `dx=0x1a`，`acc=0x03`，`status=0xe0`，修订 `0x89` |

`0xe0` 表示附件在位、方向 2，低两位为 0。此前能充电的会话里，外电 online 时状态是 `0xe3`，低两位表示 Tristar 看到了 VBUS。本轮 `rLD6` 请求成功，只能说明附件供电开关已打开，不能证明 iPad 正在接受外电。

    30|## 结论分层

- **USB 通过**：接收器、Hub 和图形坞都已枚举。
- **iPad 充电未通过**：外电离线，电池放电，Tristar 未见 VBUS。
- 第 9 项持续供电不提升。第 12/15 项仍保持实验会话结论。

## 下一步

先确认转接头的 Lightning 供电口现在有没有插着充电器。若已插上仍是 `0xe0` 和外电离线，再单独查充电通路。未确认前不写充电相关寄存器。

    40|## 复核

```sh
node tools/check.mjs
git diff --check
```

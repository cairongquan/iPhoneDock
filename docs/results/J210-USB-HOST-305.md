# 第 305 轮 · DFU 后日常 gpu-dma 充电对照

2026-12-23 · Cursor · J210 实机 · 机主确认进入 DFU。本轮唯一变量是改用日常 `j210-gpu-dma` 内存启动，再用同一套充电器和转接头只读核对充电。未改默认启动项，未发布 USB Host，未写充电寄存器，未绑定 D2652。未跑 `gpu-dma` 整机测试套件。未保存序列号、地址、启动标识或凭据。原始快照留在本机忽略目录 `diagnostics/305/`。

## 启动前

USB 只读看到 `Apple Mobile Device (DFU Mode)`。启动器确认 iPad mini 5 Wi-Fi 处于 pwned DFU。日志确认本次 GFX 发送，以及 `start command sent for j210-gpu-dma`。随后 USB SSH 恢复。

## 实测

| 项 | 结果 |
|---|---|
| 运行树 `usbdev` | `okay` |
| 运行树 EHCI/OHCI | 缺失 |
| client 接口 | 不存在，符合日常树 |
| `macsmc-ac` | `online=1` |
| 电池 | `Charging`，电量 73%，电流约 +409 mA 到 +576 mA，温度约 27.8 °C |
| SSH | USB SSH 和 Wi-Fi SSH 都可用 |

为读取 Tristar，临时加载 `j210-i2c3-enable`。三次只读一致：

| 寄存器 | 值 |
|---|---|
| `0x01` | `0x00` |
| `0x02` | `0x00` |
| `0x0c` | `0xa3` |
| `0x0f` | `0x89` |

`0xa3` 表示附件在位、方向 1，低两位已置位。先前 Host 会话里方向 2 且看到 VBUS 时是 `0xe3`。本轮方向位不同，但低两位同样表示 Tristar 看到了 VBUS。路由保持默认 `0x00` / `0x00`，未写 USB Host 路由。读完后已卸载 i2c3 模块，运行树回到 `disabled`。卸载后外电仍 online，电池仍在充电，电流约 +508 mA。

相对第 304 轮：同一套充电器，Host 会话是 `online=0`、`Discharging`、`0xe0`；日常 `j210-gpu-dma` 是 `online=1`、`Charging`、`0xa3`。

## 结论分层

- **日常入口充电通过**：外电上线，电池充电，Tristar 看到 VBUS。
- **充电器本身可用**：第 303/304 轮失败不能再归因于充电器没插上。
- **Host 会话充电失败仍成立**：失败发生在 `j210-usb-client` 会话，原因未在本轮拆开。
- 第 9 项持续供电不提升，8 小时未测。第 12/15 项仍只适用于先前实验会话。
- 当前会话是日常 `j210-gpu-dma`，USB Host 未发布。

## 本轮未做

- 未改默认启动项。
- 未引导 `j210-usb-client`，未发布 EHCI/OHCI。
- 未写充电寄存器，未绑定 D2652。
- 未跑 gpu-dma 整机测试。
- 未提升第 9/12/15 项。

## 下一步

保持当前日常会话。不要自动重启。充电已在 `j210-gpu-dma` 上恢复。若要同时用 USB Host，需另开一轮，并先确认 DFU。不要在未对照前把 Host 会话写成可充电。

## 复核

```sh
node tools/check.mjs
git diff --check
```

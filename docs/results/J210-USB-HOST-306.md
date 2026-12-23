# 第 306 轮 · DFU 后进入 USB Host

2026-12-23 · Cursor · J210 实机 · 机主要求进入 USB Host。启动前设备已在 DFU，SSH 不可达。本轮唯一变量是引导 `j210-usb-client` 并完成 USB Host。未改默认启动项，未写 `USB_CTL=3`，未写充电寄存器，未绑定 D2652。未保存序列号、地址、启动标识或凭据。原始快照留在本机忽略目录 `diagnostics/306/`。

## 启动

USB 只读看到 DFU。`./iphonedock.sh desktop` 引导 `j210-usb-client`。日志确认本次 GFX 发送和启动命令。约 10 秒后 Wi-Fi SSH 恢复。桌面就绪，应用 GL 为 A12，合成关闭。`usbdev` 为 `disabled`，USB SSH 不可用。

首次 Host 切换失败：i2c3 已启用，但 `/dev/i2c-0` 不存在。已在 [usb-client-host-remote.py](../../tools/peripherals/usb-client-host-remote.py) 补上 `i2c-dev`。随后一次识别失败时，Tristar 状态曾是 `0x2c`，附件位未置位。再读时附件出现，状态 `0xe0`。重试后 Host 发布成功。

## 实测

| 项 | 结果 |
|---|---|
| client | `4` |
| 主机节点 | `published=1 hosts=11` |
| 附件供电 | `on=1 bm3=1` |
| 转接头 Hub | `1a40:0101` |
| 下游 Hub | `2109:2813` |
| 图形坞 | `17e9:6000` |
| 接收器 | `046d:c539`，HID 接口已绑定 |
| Tristar | `dx=0x1a`，`acc=0x03`，`status=0xe3`，修订 `0x89` |
| `macsmc-ac` | `online=1` |
| 电池 | `Charging`，电量 73%，电流约 +453 mA，温度约 28.1 °C |

冷启动后、附件尚未被 Tristar 看到时，外电曾 online 且电池充电。附件出现、Host 发布后，外电再次 online，状态变为 `0xe3`。本轮 Host 会话可以同时枚举 USB 和充电。第 303/304 轮的不充电记录仍然有效，但不能再写成 Host 会话必然不能充电。

## 结论分层

- **USB Host 通过**：Hub、图形坞和接收器已枚举，HID 已绑定。
- **本会话充电通过**：外电上线，电池充电。8 小时未测，第 9 项不提升。
- **正式入口冷启动通过**：`./iphonedock.sh desktop` 从 DFU 引导 client 选择内核，桌面就绪后发布 Host。
- 第 12/15 项仍是实验会话结论。键盘组合键未测。

## 本轮未做

- 未改默认启动项。
- 未写充电寄存器，未绑定 D2652。
- 未做接收器反复插拔。
- 未提升第 9 项到已验证。

## 下一步

保持当前会话。不要自动重启。当前 USB Host 和充电都在。若继续，先只读复核，不要重复 Host 切换。回退需 DFU 后改用 `j210-gpu-dma`。

## 复核

```sh
node tools/check.mjs
git diff --check
/usr/bin/python3 -B tools/full/test_desktop.py
sh tools/launch/test.sh
```

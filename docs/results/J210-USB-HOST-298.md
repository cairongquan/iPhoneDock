# 第 298 轮 · 插回 G903 接收器

2026-12-23 · Cursor · J210 实机 Wi-Fi SSH · 第 12 项不提升到已验证。机主报告已插回接收器。本轮只读观察，不改 client，不重启。未保存序列号、地址或凭据。原始日志留在本机忽略目录 `diagnostics/298/`。

## 实测

Wi-Fi SSH 仍在。连续约 4 秒观察，结果稳定。client 仍为 `4`，主机节点仍为 `published=1 hosts=11`。

| 项 | 插回后 |
|---|---|
| `1-1` | `1a40:0101` USB2.0 HUB |
| `1-1.2` | `046d:c539` Logitech USB Receiver |
| HID | 3 个接口，均已绑定 |
| 输入 | Logitech USB Receiver、Mouse、Consumer Control、System Control |
| `usb1-port1` | `configured` |
| `usb2-port1` | `not attached` |

第 296 轮首次枚举、第 297 轮拔下消失、本轮插回重现，构成一次完整拔插。计划中的反复插拔建议仍是更多次，本轮只完成一次。

## 结论分层

- **插回重枚举通过**：接收器和 HID 再次出现。
- **一次拔插通过**。更多次反复插拔未测。第 12 项不提升到已验证。
- 当前会话保持。回退需 DFU 后改用 `j210-gpu-dma`。

## 复核

```sh
node tools/check.mjs
git diff --check
```

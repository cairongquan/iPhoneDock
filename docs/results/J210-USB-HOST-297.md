# 第 297 轮 · 拔下 G903 接收器

2026-12-23 · Cursor · J210 实机 Wi-Fi SSH · 第 12 项不提升到已验证。机主报告已拔下接收器。本轮只读观察，不改 client，不重启。未保存序列号、地址或凭据。原始日志留在本机忽略目录 `diagnostics/297/`。

## 实测

Wi-Fi SSH 仍在。client 仍为 `4`，主机节点仍为 `published=1 hosts=11`。

| 项 | 拔下后 |
|---|---|
| `046d:c539` Logitech USB Receiver | 消失 |
| HID 设备 | 无 |
| Logitech 输入设备 | 消失 |
| `1a40:0101` USB2.0 HUB | 仍在 |
| `usb1-port1` | `suspended` |
| `usb2-port1` | `not attached` |

根 Hub 和转接头上的 USB Hub 保持。接收器和对应 HID 已离开。

## 结论分层

- **拔下观察通过**：接收器从 USB 树消失。
- **插回未测**。第 12 项不提升到已验证。
- 下一步请机主把接收器插回转接头。

## 复核

```sh
node tools/check.mjs
git diff --check
```

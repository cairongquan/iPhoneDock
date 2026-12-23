# 第 296 轮 · 发布主机节点并识别 G903 接收器

2026-12-23 · Cursor · J210 实机 Wi-Fi SSH · 第 12 项不提升到已验证。本轮唯一变量是在 client 已为 4 后加载主机节点模块。未保存序列号、地址或凭据。原始日志留在本机忽略目录 `diagnostics/296/`。

## 实测

加载前 client 为 `4`。模块回读 `published=1 hosts=11`。连续约 6 秒观察，结果稳定：

| 设备 | 标识 | 说明 |
|---|---|---|
| `usb1` | `1d6b:0002` | EHCI 根 Hub |
| `usb2` | `1d6b:0001` | OHCI 根 Hub |
| `1-1` | `1a40:0101` | USB2.0 HUB，高速 |
| `1-1.2` | `046d:c539` | Logitech USB Receiver，全速 |

`usb1-port1` 为 `configured`，`usb2-port1` 为 `not attached`。下游设备 2。HID 接口 3 个已绑定。输入设备出现 `Logitech USB Receiver`、Mouse、Consumer Control 和 System Control。Wi-Fi SSH 仍在。USB SSH 不可用。电池温度约 26.6 °C，外电离线。

接收器描述符是 Logitech USB Receiver。机主确认插入的是 G903 接收器。本轮没有做反复插拔。

## 结论分层

- **下游枚举通过**：EHCI 看到 Hub 和 Logitech 接收器，HID 已绑定。
- **反复插拔未测**。第 12 项验收包含反复插拔，状态仍不提升到已验证。
- 当前会话保持 client 4、主机节点已发布、附件供电打开。回退需 DFU 后改用 `j210-gpu-dma`。

## 复核

```sh
node tools/check.mjs
git diff --check
```

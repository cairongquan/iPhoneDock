# 第 280 轮 · USB Host 测试 DTB 内存启动

2026-12-23 · Cursor · J210 实机 · 第 12 项不提升。机主确认 DFU 内存启动。未改角色切换，未启用配件供电或 Tristar，未加载运行期主机模块。未保存地址、ECID、启动标识或凭据。

## 启动前

核对时设备已在引导板完成后的 pwned DFU，产品为 iPad mini 5 Wi-Fi，板型 j210。Wi-Fi SSH 当时不可用。启动项已在第 279 轮写入。

专用命令改为真正引导 `j210-usb-host-dtb`，发送 GFX，起来后只走 Wi-Fi SSH。

前两次命令因 `name=USB Host 设备树测试` 未加引号立刻失败。日志未生成，启动命令未送出，设备仍停在 pwned DFU。改正后再次启动。启动器提示 Chrome 占用 iPad，本次仍完成发送。

## 实测

日志确认本次 GFX 发送，以及 `start command sent for j210-usb-host-dtb`。约 10 秒后 Wi-Fi SSH 恢复。运行内核 `7.3.0-rc1-orchard-apple-16k`。

| 项 | 结果 |
|---|---|
| 运行树 `usbdev` | `disabled` |
| 运行树 EHCI/OHCI | `okay` |
| DWC2 | 未绑定 |
| 主机控制器 | 2 |
| USB 总线 | `usb1`、`usb2` |
| 根端口 | `not attached`、`not attached` |
| 下游设备 | 0 |
| 运行期主机模块 | 未加载 |
| USB 网卡 / USB SSH | 不可用，符合 `usbdev` 禁用 |
| Orchard USB 模式 | 启动后未见 Linux/Debian 产品名，符合 gadget 关闭 |

根 Hub 已出现。端口无下游连接，不能写成外设枚举通过。

## 结论分层

- **第一阶段根 Hub 通过**：专用测试树内存启动后，EHCI/OHCI 根 Hub 出现。
- **下游枚举未测/未通过**：端口 `not attached`。第 12 项不提升。
- 回退仍需 DFU，改用日常 `j210-gpu-dma`。当前会话没有 USB SSH。

## 复核

```sh
node tools/check.mjs
git diff --check
sh tools/launch/test.sh
```

在线只读：Wi-Fi SSH 后运行 `tools/peripherals/usb-host-dtb-observe.py --once`。

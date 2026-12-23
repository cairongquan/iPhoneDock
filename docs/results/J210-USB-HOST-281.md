# 第 281 轮 · 插入转接头后只读观察

2026-12-23 · Cursor · J210 实机 Wi-Fi SSH · 第 12 项不提升。机主报告已插上转接头。本轮只读，未写供电，未启用 i2c3 或 Tristar，未切角色，未进 DFU。未保存地址或凭据。

## 实测

当前仍是第 280 轮测试树会话。Wi-Fi SSH 可达，USB SSH 不可用。运行树 `usbdev` 为 `disabled`，EHCI/OHCI 为 `okay`。运行期主机模块和附件供电模块都未加载。`i2c3` 仍为 `disabled`。

间隔约 8 秒的两次采样一致：

| 项 | 结果 |
|---|---|
| USB 总线 | 仅 `usb1` OHCI、`usb2` EHCI 根 Hub |
| 根端口 | `usb1-port1`、`usb2-port1` 都是 `not attached` |
| 下游设备 | 0 |
| dmesg | 启动后只有根 Hub 注册，没有新的 USB 连接记录 |
| 外电 | 离线 |
| 电池 | 放电 |

插入转接头后，Linux 没有看到端口连接。这与第 245 轮运行期 Host 的现象同类：控制器在，附件 USB 数据通路还没到 SoC。

## 结论分层

- **根 Hub 保持通过**：测试树会话仍有两个根 Hub。
- **下游枚举未通过**：转接头插入后端口仍未连接。第 12 项不提升。
- 下一步若继续，需机主确认是否只读启用 i2c3 并读取 Tristar。开 `rLD6` 仍要单独确认。

## 复核

```sh
node tools/check.mjs
git diff --check
```

在线只读：Wi-Fi SSH 后运行 `tools/peripherals/usb-host-dtb-observe.py --once`。

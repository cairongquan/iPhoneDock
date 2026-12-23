# 第 289 轮 · client 选择内核内存启动

2026-12-23 · Cursor · J210 实机 · 第 12 项不提升。机主确认进入 DFU。未改 client，未发布 EHCI/OHCI，未写供电或路由。未保存地址、ECID、启动标识或凭据。原始日志留在本机忽略目录 `diagnostics/289/`。

## 启动前

USB 只读看到 `Apple Mobile Device (DFU Mode)`。启动器确认 iPad mini 5 Wi-Fi 处于 pwned DFU。独立启动项已在第 288 轮写入。默认项仍是 `debian-22a31a18-*`。

专用命令：`./iphonedock_test.sh usb-client`。发送 GFX，起来后只走 Wi-Fi SSH。

## 实测

日志确认本次 GFX 发送，以及 `start command sent for j210-usb-client`。约 10 秒后 Wi-Fi SSH 恢复。运行内核版本串仍是 `7.3.0-rc1-orchard-apple-16k`。`/boot` 回读新内核和延迟主机树哈希与第 288 轮一致。

首次自动观察把 client 接口判为缺失，因为脚本查了 `/sys/devices/platform/239000000.bus/client`。实机路径是 `/sys/devices/platform/soc/239000000.bus/client`。改正后只读复核：

| 项 | 结果 |
|---|---|
| 运行树 `usbdev` | `disabled` |
| 运行树 EHCI/OHCI | 缺失 |
| DWC2 | 未绑定 |
| 主机控制器 | 0 |
| USB 总线 | 无 |
| client | `1` |
| USB 网卡 / USB SSH | 不可用，符合 `usbdev` 禁用 |

主机节点模块原先也写了同一条错误路径。已改成先找 `soc` 路径，再回退旧路径，并按当前内核树重编。新模块 SHA-256 `e385c8468f5fbd120f62980f155cdbecd1ed7d63f062c8a84c170f71af077834`。本轮未加载。

## 结论分层

- **新内核启动通过**：延迟主机树生效，client 默认为 1。
- **下游枚举未测**。主机节点尚未发布。第 12 项不提升。
- 运行期 i2c3、路由、供电和握手已随重启丢失。下一步只启用 i2c3 并只读 Tristar。
- 回退仍需 DFU，改用日常 `j210-gpu-dma`。

## 复核

```sh
node tools/check.mjs
git diff --check
sh tools/launch/test.sh
```

在线只读：Wi-Fi SSH 后运行 `tools/peripherals/usb-client-observe.py`。

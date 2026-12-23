# 第 301 轮 · 正式桌面入口整合 client 选择内核与 USB Host

2026-12-23 · Cursor · J210 实机 Wi-Fi SSH 与本机脚本 · 第 12/15 项仍为实验会话结论。机主要求把最新完整启动命令并入正式脚本。本轮唯一变量是正式 `./iphonedock.sh desktop` 的引导项和起来后的 Host 路径。未进 DFU，未改默认启动项，未改日常 `j210-gpu-dma` 内核和设备树。未保存序列号、地址或凭据。

## 使用

项目根目录执行：

```sh
./iphonedock.sh desktop
```

已启动时直接连接，不重新引导。当前 client 选择内核会话走 Wi-Fi SSH；该树禁用 `usbdev`，USB SSH 不可用。未启动时按原 Mac、辅助板与 DFU 流程引导 `j210-usb-client`，等待 Wi-Fi SSH，核对桌面后完成 USB Host：启用 i2c3，按方向写路由，请求附件供电和 `bm3`，识别与握手，探测前写 client 4，再发布 EHCI/OHCI。不写 `USB_CTL=3`，不加载旧的即时探测主机模块。无参数 `./iphonedock.sh` 仍引导原 Debian 项。回退仍是 DFU 后改用 `./iphonedock_test.sh gpu-dma`。

## 实测

模拟：`sh tools/launch/test.sh` 通过。正式桌面冷启动模拟改为 `j210-usb-client`。`/usr/bin/python3 -B tools/full/test_desktop.py` 9 项通过，覆盖延迟主机树走新路径、旧日常会话仍走原 Host 切换。

实机在线执行 `./iphonedock.sh desktop`：未重新引导。Wi-Fi SSH 连接，桌面就绪，应用 GL 为 A12。Host 回读 client `4`，`published=1 hosts=11`，附件供电保持打开。下游仍是转接头 Hub `1a40:0101` 和接收器 `046d:c539`，HID 接口 3 个已绑定。

整合后的冷启动本轮未做。键盘组合键仍未测。

## 结论分层

- **正式命令整合通过**：日常入口改为 `./iphonedock.sh desktop`，在线重连和已运行 Host 核对通过。
- **整合后的冷启动未测**。第 12 项和第 15 项不写成日常入口已验收。
- 默认 `loader.conf` 未改。

## 复核

```sh
node tools/check.mjs
git diff --check
sh tools/launch/test.sh
/usr/bin/python3 -B tools/full/test_desktop.py
```

# 第 311 轮 · 封板并把外屏收进正式启动命令

2026-12-23 · Cursor · J210 实机 Wi-Fi SSH · 驱动 13。机主确认外屏缩放和热插拔都正常，包括充电加扩展屏，并要求封板后只保留一条 DFU 启动命令。本轮唯一变量是把当前 DisplayLink 外屏路径并入 `./iphonedock.sh desktop`，起来后自动完成 USB Host 和外屏，不再另做一步。未改默认启动项，未写充电寄存器，未重启整机。未保存序列号、地址、EDID 原文、专有用户态或凭据。原始快照留在本机忽略目录 `diagnostics/311/`。

## 前置

机主本轮确认当前会话就是要保留的状态：内屏 XFCE、USB Host、G903、DisplayLink HDMI 1080p 独立 XFCE、外屏缩小图标、热插拔、充电。此前 DisplayLink 只在实验会话里手工拉起。双屏 Xorg 配置若留在 `xorg.conf.d`，下次冷启动可能在 `card2` 出现前让 LightDM 失败。

## 变更

- 新增 `tools/peripherals/j210-displaylink-up.py` 和设备端 `j210-displaylink-up-remote.py`。
- `tools/full/desktop.py` 在 USB Host 之后自动拉起外屏。
- 正式入口说明改为：DFU 后运行 `./iphonedock.sh desktop`，引导 `j210-usb-client`，走 Wi-Fi SSH，完成 USB Host，再拉起 DisplayLink。
- 双屏配置成功后从 `xorg.conf.d` 收起，只保留 hold 副本。下次冷启动先走单屏，等 DisplayLink 就绪后再切双屏。
- DisplayLink 专有用户态仍留在设备上，不进入仓库。

## 实测

在线重连，未重新引导。

| 项 | 结果 |
|---|---|
| 正式命令 | `./iphonedock.sh desktop` |
| 桌面 | 就绪，应用 GL 为 A12，合成关闭 |
| USB Host | `client=4`，已发布；接收器、图形坞、Hub 仍在 |
| DisplayLink | EVDI 已加载，管理进程已在运行，HDMI 已连接 |
| X 屏 | 2 块；HDMI `1920x1080` |
| 外屏 XFCE | 仍在 `DISPLAY=:0.1` |
| 双屏配置 | 已收起，hold 副本仍在 |
| 外屏图标 | 48；内屏仍为 96 |
| 外电 / 电池 | `online=1`，`Charging`，78% |
| 内核 | `7.3.0-rc1-orchard-apple-16k` |

整合后的 DFU 冷启动本轮未测。当前双屏会话保持，没有重启 LightDM。

## 失败尝试

- 第一次在线拉起时，正式命令会把双屏配置留在启动目录。已改为成功后收起，避免下次冷启动抢在 DisplayLink 之前。

## 结论分层

- **当前会话可用**：机主确认缩放、热插拔、充电和扩展屏都正常。
- **正式命令在线整合通过**：`./iphonedock.sh desktop` 已覆盖 USB Host 和外屏，当前会话未重引导。
- **整合后的 DFU 冷启动未测**。单桌面跨屏拖动未做。第 9 项 8 小时供电未测。
- 第 13 项保持实验会话结论，不写成已验证。

## 本轮未做

- 未进 DFU，未重新引导。
- 未改默认启动项。
- 未把 DisplayLink 专有用户态放进仓库。
- 未测单桌面跨屏拖动。
- 未测 8 小时供电。

## 下次启动

iPad 进入 DFU 后，在仓库根目录运行：

```sh
./iphonedock.sh desktop
```

该命令会引导 client 选择内核，起来后走 Wi-Fi SSH，完成 USB Host，并自动拉起当前 DisplayLink 外屏。不要再单独进入 USB Host。坞和 HDMI 需预先接好。内放仍未通。

## 复核

```sh
node tools/check.mjs
git diff --check
/usr/bin/python3 -B tools/full/test_desktop.py
sh tools/launch/test.sh
```

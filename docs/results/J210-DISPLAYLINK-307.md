# 第 307 轮 · DL-6950 HDMI 外屏

2026-12-23 · Cursor · J210 实机 Wi-Fi SSH · 驱动 13。机主说明 USB 相机转接 → DL-6950 → G903 已通，坞上已接 HDMI 显示器，要求查看外接显示器能否成功。随后确认外接显示器已经变成绿色。本轮唯一变量是为已枚举的 DisplayLink 设备补 EVDI 和用户态，并把 HDMI 接到第二块 X 屏，再写入绿色测试画面。未改默认启动项，未写充电寄存器，未重启整机。未保存序列号、地址、EDID 原文或凭据。原始快照留在本机忽略目录 `diagnostics/307/`。专有 DisplayLink 用户态只装在设备上，不进入仓库。

## 前置

当前会话仍是第 306 轮的 `j210-usb-client`。USB Host 已发布。G903 接收器工作正常。坞 `17e9:6000` 以 480M 枚举。视频接口原先没有驱动。DRM 只有内屏。Debian 自带 `evdi-dkms` 1.14.8，不适配当前 7.3.0-rc1 内核，因此改用 EVDI 1.15.1，并按设备上的 `src-client288` 树编译。vermagic 与现有模块一致。DisplayLink 6.4 的 aarch64 用户态放到 `/opt/displaylink`。

EVDI 源码包 SHA-256 为 `b120df303d14be09062157aab17a8598746c0caf2e076ff3388b4091186cf2d9`。DisplayLink 6.4 压缩包 SHA-256 为 `7e1a81d2194a40b20de704cb3846d66cbfb1e7837e30de23455729ba14f0296d`。

## 实测

| 项 | 结果 |
|---|---|
| 图形坞 | `17e9:6000`，480M |
| 接收器 | `046d:c539`，HID 仍绑定 |
| EVDI | 1.15.1 已加载 |
| DisplayLinkManager | 当前会话运行中 |
| 外接输出 | `card2-DVI-I-1` `connected` / `enabled` |
| X 屏 | Screen 1，`DVI-I-1`，1280x720@60 |
| 测试画面 | Screen 1 根窗口为绿色。机主确认后再次抓屏，像素均值仍为 r=0、g=0.666667、b=0.266667 |
| 物理显示器 | 机主确认外接显示器已经是绿色 |
| 内屏 | XFCE 仍在，横屏 2048x1536 |
| 外电 | `online=1` |
| 电池 | `Charging`，电量 75% |

内屏 simpledrm 的 RandR provider 只有 Sink Output。直接 `xrandr --setprovideroutputsource` 失败。因此临时把 EVDI 配成第二块 X 屏。这能让 HDMI 出图，还不是单屏扩展桌面。EDID 显示该显示器支持 3840x2160，本轮只启用了 1280x720。

## 失败尝试

- 启动 DisplayLinkManager 后，原 Xorg 会话退回登录界面。LightDM 自动登录后 XFCE 恢复。
- 第一次双屏布局引用了不存在的 Screen 名，Xorg 启动失败。已删除该配置并恢复内屏桌面。
- `xwd` 第一次抓屏超时。缩短超时后抓到 1280x720 画面。

## 结论分层

- **USB 枚举通过**：坞、Hub 和接收器同时在线。鼠标仍可用。
- **HDMI 720p 测试画面通过**：EVDI、用户态、EDID、第二块 X 屏和绿色画面已通。机主确认物理外接显示器为绿色。
- **独立 1080p XFCE 未测**。热插拔未测。1080p / 4K 未测。当前不是单桌面扩展。
- 第 13 项只记为实验会话部分通过，不写成独立 1080p 桌面已验收。第 9 项不提升。

## 本轮未做

- 未把 DisplayLink 做成开机服务。
- 未改默认启动项。
- 未把第三方驱动二进制纳入仓库。
- 未测 1080p、独立 XFCE 外屏桌面和热插拔。

## 下一步

保持当前会话。不要自动重启。下一轮只把 HDMI 提升到 1080p，再尝试独立 XFCE。回退需删掉设备上的双屏 Xorg 配置并重登桌面；整机回退仍是 DFU 后改用 `j210-gpu-dma`。

## 复核

```sh
node tools/check.mjs
git diff --check
```

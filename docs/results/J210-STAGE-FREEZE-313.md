# 第 313 轮 · 阶段性封板并同步 GitHub

2026-12-23 · Cursor · 本机仓库与 GitHub · 项目版本保持 v0.3.8。机主要求把仓库内可公开文件全部推到 GitHub，并完成阶段性封板。本轮唯一变量是审阅、提交并推送当前阶段成果。未改设备，未进 DFU，未重启。未提交诊断目录、凭据、设备地址、DisplayLink 专有用户态或原始日志。

## 封板范围

日常入口固定为：

```sh
./iphonedock.sh desktop
```

该命令引导 `j210-usb-client`，起来后走 Wi-Fi SSH，完成 USB Host，并自动拉起 DisplayLink 外屏。当前阶段已纳入仓库的能力包括：

- USB Host：client 选择内核、探测前选择 client 4、主机节点发布、G903 枚举与热插拔实验记录
- 充电对照：Host 会话可与外电充电共存的实验记录
- DisplayLink：EVDI 与用户态启动脚本、HDMI 1080p、双 X 屏独立 XFCE、外屏缩小图标、外屏中文和 Fcitx5
- 正式入口：在线重连会继续拉起 Host 和外屏

专有 DisplayLink 用户态和设备上的 `evdi.ko` 仍只留在设备，不进入仓库。

## 推送内容

- 先推送本地已有、远端尚未包含的 3 个 USB Host / DisplayLink 文档提交
- 再提交第 271–312 轮脱敏报告、启动脚本和交接文档
- 诊断目录、日志、密钥、固件和本机日志不入库
- 内核补丁保留原始 tab 与空上下文行，并用 `.gitattributes` 避免发布检查误伤

## 未纳入已验证

- 整合后的 DFU 冷启动未在本轮重测
- 外屏手指拼音输入待确认
- 扬声器 P0 仍阻塞
- 第 9 项 8 小时供电未测
- 第 13 项保持实验会话结论，不写成已验证
- 单桌面跨屏拖动未做

## 复核

```sh
node tools/check.mjs
git diff --check
/usr/bin/python3 -B tools/full/test_desktop.py
sh tools/launch/test.sh
node tools/publish.mjs
```

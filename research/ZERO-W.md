# 初代 Raspberry Pi Zero W 在 iPhoneDock 中的用途

> 历史研究，仅供追溯。目前只推进 [J210](../docs/J210.md)，下文不作为当前任务或验收条件。

2026-12-14 · 机主确认已有初代 Zero W。以下均为候选方案，未连接或部署设备。

## T04 · 启动判断

[Zero W 规格](https://www.raspberrypi.com/products/raspberry-pi-zero-w/)为单核 1 GHz、512 MB、Wi-Fi、蓝牙、Mini HDMI 和 Micro USB OTG。[Cascadia 的 iPhone 11 案例](https://github.com/rzxvx/Project-Cascadia/blob/c277add24f9b5e5606a116595e59d653fa18f8a0/devices/a13/README.md#L11-L16)依赖 RP2350 辅助硬件。现有资料没有证明 Zero W 可直接替代它或单板引导 SE2。即使未来可行，也归入外部辅助实验。[D79 独立冷启动](BOOT-D79.md)仍是 P0，不能依赖 Zero W 或底座。

## T05 · 优先验证输入体验

拟让 SE2 横屏 Safari 打开局域网控制页，经 Wi-Fi 把输入发给 Zero W。Zero W 运行轻量 Linux 桌面，Mini HDMI **输出**到显示器。手机仍运行 iOS，Lightning 不参与这条输入链路。该原型只能验证交互，不能计入 SE2 原生内核、GPU 或视频输出验收。

1. 先确认 MicroSD、操作系统、供电、网络及 Mini HDMI 转接线。缺少外屏时可先用 Mac 模拟交互，单独标明测试环境。
2. 先在专用测试窗口显示按键和指针反馈，再测键盘、触摸板、混合模式及横屏切换。控制页只允许已配对客户端，断线时释放所有按键与鼠标按钮。不要记录实际输入文本。
3. 对照 [测试模板](../docs/TEST-REPORT.md) 记录输入延迟、误触、中文输入、拖动、滚动和断线恢复，区分已测与待测。

## T09 · 后续选项

可评估底座状态显示、脱敏日志接收和外设管理。Mini HDMI 不能接收 iPhone 画面。若尝试网络视频转发，分别记录手机编码、网络传输和接收端解码的延迟、实际帧率与资源占用。当前没有 1080p 实测数据，暂不据此定型机箱或采购器件。

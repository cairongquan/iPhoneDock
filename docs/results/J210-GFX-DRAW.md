# J210 第三轮 GFX · 普通纹理绘制同样卡在 TA

2026-12-20 · Codex · 机主用 gpu-test 重新引导。原生 Debian ARM64 7.3.0-rc1-orchard-apple-16k，J210AP / T8020，Mesa 26.1.6-1~bpo13+1。经 Wi-Fi SSH 重连，温区抽查最高约 24 °C，未改变供电、温控、内核或 Xorg。对照[第二轮](J210-GFX-SYNC.md)。

## 唯一一次硬件提交实验

11:51 Mac 日志确认发送 GFX。Xorg 4.127 秒禁用 glamor，20G81 在 4.352 秒就绪。启动 128 秒时无超时，GPU okay，renderD128 绑定 agx。以普通用户在内存中执行上一版 scene.py，关闭 Mesa 磁盘缓存。对应命令为 `MESA_SHADER_CACHE_DISABLE=true python3 -B tools/perf/scene.py --draw-sync`。

- 136.79 至 142.11 秒，G11P B1 打开 renderD128，用 160×96 普通纹理 FBO、原着色器和客户端顶点数组清屏并绘制一次。未导入线性 DMA-BUF，未调用 glReadPixels，未读取像素。
- glFinish 用时 5163.216 ms，GL 错误码 0。142.055 秒内核报告 GPU wedged、render stuck in its TA job。TA 和 3D 均为 0 / 0x100。停止提交，没有重试。约 229 秒复核 LightDM、XFCE、xfwm4 均在，显示器 On，X11 为竖屏 1536×2048，Wi-Fi 与 SSH 可用。未验触摸和实际像素，未见 video 或 media 设备。
- 第二轮线性目标在 0x400 / 0x500 超时。两轮固件跟踪最后四条事件号及线程顺序相同。普通纹理也能复现，线性导入、像素读回和此前四次任务都不是复现的必要条件。没有证据认定具体着色器、内存映射或固件命令有误。

## 下一次对照

当前引导不再提交 AGX。保存工作后可用 wifi-power 恢复普通启动。若继续，机主重新 gpu-test 后先检查本次 GFX 和内核日志。仅在健康时，以普通用户单次跑 `MESA_SHADER_CACHE_DISABLE=true python3 -B tools/perf/scene.py --vbo --draw-sync`。只将相同四个顶点放入显式缓冲区。保持普通纹理、尺寸、着色器、无读回不变，随后先查内核。出现超时即停，保留 SSH。

原探针可能因 GL 返回 0 而退出成功。更新后分别计量清屏至同步总耗时和 glFinish 耗时。参照固定 AGX 源码 agx_drv.c 的 JOB_TIMEOUT_MS，硬件同步总耗时达到 5000 ms 即非零退出并提示 possible_agx_timeout，仍以当前内核日志判断是否卡死。13 项单元测试、启动脚本和仓库检查通过。bash tools/perf/lab.sh 在 ARM64 隔离虚拟机的 llvmpipe 验证客户端和 VBO 两种模式。VBO 尚未在 J210 验证。

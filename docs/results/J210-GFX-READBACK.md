# J210 · GFX 桌面正常，首次清屏读回超时

2026-12-20 · Codex · J210AP / A12，Debian ARM64 7.3.0-rc1-orchard-apple-16k。承接[独立启动](J210-GFX-TEST.md)。Wi-Fi 与 USB IPv6 SSH 重连成功，屏幕点亮，温区抽查最高约 24 °C。未更换驱动、调整供电、重启或更改系统配置。

## 两次引导

- 11:08 机主更正为普通引导。只发 SIO，GPU 与邮箱 disabled，只有 card0。此轮排查被新启动打断。启动脚本现明确区分普通启动，并只核对当次日志的 GFX 发送和启动命令，避免引用旧日志。
- 11:15 gpu-test 日志先发 SIO 再发 GFX。GPU okay，card1 和 renderD128 出现，后者绑定 agx。Xorg 在 4.184 秒禁用 glamor，20G81 在 4.388 秒就绪。机主确认桌面正常，XFCE 横屏 2048×1536。未重新验收触摸。未见 video 或 media 节点，AVD 仍阻塞。

## 一次实机试验，失败即停止

启动 140 秒后尚无超时。普通用户经 SSH 在内存运行 scene.py 原有 160×96 texture FBO 单帧路径，加阶段计时，禁用 Mesa 着色器磁盘缓存。152.507 秒开始创建 GBM，识别 G11P B1 并打开 renderD128。152.565 秒进入清屏后的第一次 glReadPixels，预期 RGBA 为 255/0/255/255，结果为 0/0/0/0。原缓冲初值也是全零，无法识别是否写回。未到应用 draw、窗口复制和帧率计时阶段。

157.672 秒内核报告 GPU wedged，需要重启。TA 和 3D 的实际值与目标值均为 0x100。与[此前 TA 卡住](J210-P2-1220.md)不同。渲染计数达标不证明读回或其他队列完成。清屏可能延迟至读回提交，尚不能判断具体失败命令或归因于 Mesa。停止所有 AGX 提交，后续核对只见一次 wedged，LightDM、XFCE、面板、窗口管理器和 SSH 仍运行。此轮支持软件桌面隔离有效，硬件绘制未通过。

## 恢复与下一轮

当前桌面无需为了测试强制重启。保存工作后，普通恢复用 wifi-power。下次经机主安排重新 gpu-test 引导，先查当次日志和节点。仅新引导且无超时时以普通用户运行 `python3 -B tools/perf/scene.py --clear-sync`，保持同一尺寸，清屏后仅 glFinish。查内核日志后再决定是否读回。无报错也不计作像素通过。若超时，停止并保留 SSH。读回测试现预填非零值并分别记录耗时和 GL 错误。

主机 `bash tools/perf/lab.sh` 在隔离 ARM64 VM 验证软件同步、无 AGX 节点拒绝、读回计时。新模式尚未在 J210 上运行。基础复核用 `sh tools/launch/test.sh`、`python3 -B tools/perf/test_perf.py`、`node tools/check.mjs`。

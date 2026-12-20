# J210 第二轮 GFX · 清屏同步返回，绘制卡在 TA

2026-12-20 · Codex · 原生 Debian ARM64 7.3.0-rc1-orchard-apple-16k，J210AP / T8020。对照[首轮读回](J210-GFX-READBACK.md)。机主重新 gpu-test，11:42 主机日志确认本次发送 GFX，Wi-Fi SSH 重连。GPU okay，renderD128 → agx，G11P B1。Xorg 4.125 秒禁用 glamor，20G81 4.357 秒就绪。温区抽查最高约 24 °C。未改电源、桌面、内核或启动配置。

## 实机顺序

普通用户，Mesa 磁盘着色器缓存关闭，160×96。各阶段独立进程，阶段间检查本次启动内核日志，未调用 glReadPixels。

| 顺序 | 操作 | 结果 |
|---|---|---|
| 1 | 原纹理 FBO 清屏再 glFinish，scene.py --clear-sync | 1.096 ms，GL 错误码 0。约 13 秒后无超时，未验像素 |
| 2 | 同测试换 GBM 线性 ABGR8888 缓冲，步长 640 | 0.978 ms，GL 错误码 0，未验像素 |
| 3 | 线性清屏后同步，DMA-BUF 只读映射并配对 CPU 访问同步 | 中心像素全零，预期 255/0/255/255。另一次全图统计 15360 个像素均为零，未报内核超时 |
| 4 | 线性目标清屏后追加一次 glDrawArrays，再同步和映射检查 | 约 5 秒停顿。启动后 225.255 秒内核报 GPU wedged、render stuck in its TA job，TA 和 3D 均为 0x400 / 0x500。立即停测 |

第 4 步是临时插入绘制的诊断运行，日志仍沿用 clear 标签，不能当成再次只清屏。未在卡死后重试。LightDM 与 XFCE 存活，显示器 On，Wi-Fi up。只证明软件桌面隔离在此轮有效。未测硬解。

## 判断与复核

清屏同步能返回，不能证明清屏内容正确。卡死可在不调用 glReadPixels 时出现。第一轮目标计数均达标，第二轮明确落后，不能断定相同根因。尚未排除线性目标、绘制命令或固件同步差异。

当前启动停止所有 AGX 提交。保存工作后可用 wifi-power 恢复普通桌面。下一次由机主重新 gpu-test，先查本次 GFX 日志、glamor、AGX 与超时。仅健康时用普通用户执行一次 `MESA_SHADER_CACHE_DISABLE=true python3 -B tools/perf/scene.py --draw-sync`。该模式保留原纹理和着色器，仅增加一次绘制，不读回、不映射，之后先核对内核。超时立即停止，保持 SSH。不要从同步耗时推算帧率。

[工具](../../tools/perf/scene.py)另支持 --linear --clear-sync 与 --linear --draw-sync，依赖同目录 linear.py，仅限独立测试进程。present.py --agx --linear 先验证清屏像素。Mac 运行 bash tools/perf/lab.sh，隔离 ARM64 VM 通过软件清屏、单次绘制同步和无节点负例。12 项主机单元测试通过。新增原纹理单次绘制同步尚未在 J210 上跑过。

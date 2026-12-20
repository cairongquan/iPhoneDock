# J210 内放、触摸和帧时间 · 2026-12-20

Codex 经 USB SSH 检查 J210AP，Debian ARM64，7.3.0-rc1-orchard-apple-16k，内屏 XFCE 横向 2048×1536。沿用[上轮](J210-METER.md)的驱动、供电条件、温度保护和 AGX 上限 4。未重启，不改内核、登录、全局触摸、服务或启动项。仅在授权并验证后替换游戏文件。内放未通过。

## 扬声器优先

运行系统的 ALSA 没有声卡，PulseAudio 仅 auto_null。ASoC debugfs 已列出 mca-pcm-0…5 和 mca-i2s-0…5，组件只有 MCA 与 dummy。实机 T8020 声卡模块存在，运行树没有对应声卡节点。I²C2 禁用，左 0x3a 右 0x39 均未绑定，无 MAX98728 模块别名。引脚 128、120、207、209 未占用。MCA1 已引用 NCO1，SIO 128 通道，未见 44 占用，缺 tx1a 和传输配置。没有向 I²C 总线发起扫描，未切换复位、供电或写校准。

在固定 J210 ADT 和 full DTB 上，检查 SCL 128、SDA 120、复位 207、中断 209、MCA1a aud2 → pin1、NCO 通道 1 和 SIO 44。临时合并[禁用拓扑](../../tools/peripherals/j210-speaker-lab.dtso)，读回 CPU DAI 索引 7、1 和两个功放引用，保留保护标记。功放和声卡无 compatible，未生成可启动产物。7 是六组端口后的 PCM1 数组位置，1 是 I2S1。设备树引用通过不等于总线电气连接、左右时隙或保护已验证。

核对 OrchardLinux/linux 提交 b2dfb67a1e8de318942ad45c8e872a2cda32bd6e，仅作上游对照，许可证见各文件 SPDX，未引入第三方代码。raw 下载部分超时后通过 GitHub Contents 获取同提交。参考 [MCA](https://github.com/OrchardLinux/linux/blob/b2dfb67a1e8de318942ad45c8e872a2cda32bd6e/sound/soc/apple/mca.c)、[SIO](https://github.com/OrchardLinux/linux/blob/b2dfb67a1e8de318942ad45c8e872a2cda32bd6e/drivers/dma/apple-sio-rtkit.c)、[声卡保护检查](https://github.com/OrchardLinux/linux/blob/b2dfb67a1e8de318942ad45c8e872a2cda32bd6e/sound/soc/apple/t8020-speakers.c)、[编解码器构建列表](https://github.com/OrchardLinux/linux/blob/b2dfb67a1e8de318942ad45c8e872a2cda32bd6e/sound/soc/codecs/Makefile)。SIO 只接受同一端点的首条记录，已校验 J210 44 的首条为 0x21、FIFO 192、阈值 96，并用反序记录做回归。该提交的 J210 DTS 和 iPad 公共树未提供内放定义，构建列表未见 MAX98728。不能套 MAX98721、iPad 8 MAX98357 或 iPad Pro CS35L91 的驱动参数。

新增在线检查已单独在实机执行，完整 online 未重跑。实机证据 diagnostics/j210-install/217-media.log。下一步先找可审计的 MAX98728 寄存器与保护实现，核实 J210 两路 TDM、复位极性、校准及电压电流反馈。验证保护有效、双功放绑定和 ALSA 播放设备后再做受控左右声道实播。不能仅凭地址、保护标记或声卡名通过。

## 触摸与帧时间

当前 XInput 左转矩阵匹配屏幕，libinput 校准为单位矩阵。游戏按 SDL 窗口坐标直接跟随第一根手指，忽略次指和模拟鼠标重复事件，松手或失焦停止跟随。实机运行两项合成事件测试，覆盖两侧边界、次指、释放、失焦及鼠标。未测真人触摸到显示延迟、旋转后精度或系统手势。

临时脚本首次后台工作目录错误，丢弃该轮。其后固定同一飞行路线，每轮 14 秒去掉前 2 秒，统计应用循环间隔。按组单独改变窗口、采样或 CPU 调度。面板开启的 800×600 基线 45.74 FPS，关闭 48.10，重新打开 42.52，额外抓图三次 37.45，慢于 33.33 ms 的比例从重新打开时 12.1% 升到 19.6%。640×480 两轮 53.03 和 53.84 FPS，未采用。仅限制主线程 P95 为 50.50 ms，未采用。

| 800×600，面板开，不抓图 | FPS | P95 毫秒 | 超过 33.33 毫秒 |
|---|---:|---:|---:|
| 原版 | 41.88 | 41.54 | 11.7% |
| 初始化前限定游戏进程 CPU 0、5 | 54.76 | 18.33 | 2.7% |
| 重复对照，限定 | 54.93 | 30.25 | 2.3% |
| 重复对照，原版 | 43.32 | 35.27 | 10.0% |
| 重复对照，限定 | 54.27 | 31.15 | 3.4% |
| 最终版 30 秒 | 54.54 | 31.25 | 2.55% |

最终版 P99 64.40 ms，仍有长帧。确认 A12 硬件渲染及内核健康，未测面板逐帧扫描。仅游戏进程和继承线程使用性能核，不调频，不扩展允许的 CPU 集，可能增加耗电，未测长时续航。游戏文件备份和新文件已逐字节回读，菜单启动后确认 CPU 0、5 与 Asahi 映射。恢复时关闭游戏，在 iPad 执行 `cp ~/.local/share/j210-meter/orbit.py.before-217 ~/.local/share/j210-meter/orbit.py`。

本机证据 diagnostics/j210-install/217-frame2.log、217-compare.log、217-repeat.log、217-final.log。复测在 iPad 桌面用 `python3 -B ~/.local/share/j210-gpu/gpu-session.py run python3 -B ~/.local/share/j210-meter/orbit.py --demo`。主机用 `/usr/bin/python3 -B tools/peripherals/j210-media-lab.py`、`/usr/bin/python3 -B tools/full/test_full.py`、`/usr/bin/python3 -B tools/full/test_integration.py`、`/usr/bin/python3 -B tools/meter/test_meter.py`、`/usr/bin/python3 -B tools/touch/test_contacts.py`、`node tools/check.mjs` 和 `git diff --check`。

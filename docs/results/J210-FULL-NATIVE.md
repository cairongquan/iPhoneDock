# J210 原生分辨率 Vulkan 实测 · 2026-12-20

Codex 与机主。iPad11,1 / J210AP，Debian ARM64 XFCE，内核 7.3.0-rc1-orchard-apple-16k。机主通过 `./iphonedock_test.sh full` 启动，日志确认 j210-full，Mac 经 USB SSH 回连，在同一次引导完成后续验证。硬件、上游、依赖和恢复见[安装报告](J210-FULL.md)。未重新引导、改动桌面配置或提高 GPU 上限。内屏 X11 1536×2048，GFX 20G81，max_pstate=4。

## 排障和实测

首次显示 Vulkan Apple A12 (G11P 11) 后退出 1。无提交探针复现厂商检查失败，驱动报告 VK_VENDOR_ID_MESA（0x10005），类型为集成 GPU。改为同时要求固定的 Orchard ICD 摘要、A12 型号、集成类型、Apple 或 Mesa 厂商、实际打开 renderD128 及内核 agx 绑定。通过启动后的测试程序在线复核，没有在修订后再次走 DFU。后续错误会提取失败的 C 检查行。旧 GLES 绘制超时仍未修复。

每组各一次，先强制 lavapipe 验证同一二进制，再切换到隔离的 Orchard ICD。以 Vulkan 动态渲染绘制三角形，传输至主机可见缓冲区，每帧同步并逐像素比对 RGBA。多帧使用不同片元偏移，重新提交前清空读回缓冲区。仅末帧通过 CPU 拷贝交给 Xlib 和 GTK，分别回读 RGB。

| AGX 绘制 | CPU 负载 | Vulkan 进程时间 | 结果 |
|---|---|---|---|
| 640×384 单帧 | 独立 | 未计时 | 全帧及窗口通过 |
| 640×384 单帧 | 六进程 | 35.36 ms | 全帧及窗口通过 |
| 640×384 连续 24 帧 | 六进程 | 166.65 ms | 5,898,240 像素及末帧窗口通过 |
| 1536×2048 连续 24 帧 | 六进程 | 1018.97 ms | 75,497,472 像素及末帧窗口通过 |

原生分辨率组中，六个 SHA-256 工作进程各运行两秒，实测各自区间均覆盖整个 Vulkan 子进程，后者时间包含初始化、像素检查与末帧文件写入。CPU 独立短测两簇 2376000 / 1572000 kHz 最高档新增 196 / 211 ticks。并发后采样电池 19.8 °C、性能簇 50.203 °C、能效簇 37.703 °C。末帧 X11 窗口 1536×2048、缩放 1，3,145,728 个像素全部匹配。提交前后均未见 AGX wedged、TA stuck 或 DART fault。未验证持续性能、桌面合成加速、直接扫描输出或面板光学结果。

## 外设和遗留

- 蓝牙 apple,meekoa，BCAL 存在，hci_bcm4377 绑定，HCI 数量 1，BlueZ 服务 active，控制器 Powered yes。未配对。现有 PulseAudio 只有 auto_null。Debian 13 arm64 pulseaudio-module-bluetooth 17.0+dfsg1-2+b1、libsbc1 2.1-1 对照 APT SHA-256 后仅解包到内存。首次临时实例与桌面 D-Bus 名冲突，隔离后注册 Audio Source / Audio Sink。退出后服务恢复原状，未安装或实播。
- ALSA 卡与播放节点均为零，MCA 无 DMA 属性。内置双功放继续保持不写入。H.264、HEVC 探针均报告 no_video_device。整机保留退出码 3。下步分别查音频路由与功放安全驱动、视频解码设备注册，另测 Vulkan 长时负载与实际应用。
- 基础复核 `node tools/check.mjs`、`sh tools/launch/test.sh`、`/usr/bin/python3 -B tools/full/test_full.py`、`/usr/bin/python3 -B tools/perf/test_perf.py`、`git diff --check`。实机重新构建工具为 tools/full/build-frame.sh。私有结果在 diagnostics/j210-install/full-result.log。出现 GPU 故障停止提交，需要恢复时选择 wifi-power。

## 追加 · 机主授权后的蓝牙音频安装与复测

以上临时验证后，机主明确同意持久安装两个软件包。校验 Debian APT 索引 SHA-256，模拟无推荐依赖安装，确认仅新增 libsbc1 2.1-1 与 pulseaudio-module-bluetooth 17.0+dfsg1-2+b1。实装后 dpkg --audit 无输出。当前桌面加载 module-bluetooth-policy、module-bluetooth-discover 及 module-bluez5-discover。系统原有 default.pa 已有按文件存在加载的配置，未改配置、未重启。再次 SSH 连接和整套在线测试均确认 A2DP Source / Sink 注册。没有配对或播放，默认输出仍为 auto_null。需要回退时卸载新增模块和无其他依赖的 libsbc1，恢复原会话配置。

第二次原生分辨率复测仍通过，六进程覆盖全部 24 帧，Vulkan 进程 1072.35 ms，末帧 X11 回读 3,145,728 个像素匹配。并发结束电池 20.1 °C，性能簇 58.843 °C，能效簇 44.531 °C。无新增 GPU 超时。内置音频和视频解码仍未通过。

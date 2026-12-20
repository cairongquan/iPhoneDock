# J210 图形、视频与 CPU 离线验证

2026-12-18 · Codex · iPad mini 5 Wi-Fi 64 GB · A12 T8020 · [工具](../../tools/perf/bench.py) · [先前图形研究](J210-GRAPHICS-FEASIBILITY.md) · [真机对照](J210-PERF-ONDEVICE-2026-12-18.md)

**离线部分没有接机。** 同日真机已完成 P0，并准备带 GFX 的本地 Orchard data。AGX render 与 asahi 仍未验收。见[真机对照](J210-PERF-ONDEVICE-2026-12-18.md)与[GPU 适配](J210-GPU.md)。声音另见[音频报告](J210-AV-OFFLINE.md)。

## 追查过程

用 audit.py 两次解析本地固定的 Apple 22G100 J210 树、三份 Orchard boot.json、测试 DTB、内核配置和两份驱动，结果一致。完整 SHA-256 在本地 audit.json。下表使用摘要前缀。驱动取自两个历史快照，不能据此认定当前运行模块与它们逐字相同。

| 输入 | 结果 | 下一步 |
|---|---|---|
| Apple 树 e48c5e9bb920 | sgx 为 gpu,t8020，gfx-asc 为 iop,ascwrap-v2。avd,t8020 版本 2，IRQ 317、318。iommu-parent 解析为 dart-avd/mapper-avd | 实机检查系统实际交给 Linux 的资源 |
| j210-wifi-power.dtb 8d9fff09b603 | gpu@206400000 匹配 apple,t8020-agx，已有 asc、sgx、fender。GPU 和 mbox@206408000 均 disabled。未找到 AVD 设备节点 | 核对动态树，单有 avd_sys 电源域不代表解码器已注册 |
| 内核配置 858af47f02af | ARM_APPLE_SOC_CPUFREQ=y，DRM_AGX=m，VIDEO_APPLE_AVD2=m | 查运行时频率策略、模块绑定和设备权限 |
| Orchard 清单 | J210 无 GFX 输入。N841、J171a 均列出 20G81，由 iBoot 加载，GFX 摘要相同 91e17c9165ac | 查 J210 实际固件段和版本，不能直接套另一板型 |
| [AGX](https://github.com/OrchardLinux/linux/blob/6f022a996b9d5a4696cd5aa183085788641af508/drivers/gpu/drm/agx/agx_drv.c) 68a823ed0d0f | 与缓存内核 tar 中该文件逐字节摘要相符。20G81 与 21B91 走不同初始化路径。代码在识别失败且缺少指定版本时可默认返回 20g81 | 仅凭默认值不能确认固件已加载。检查 32 字节记录中的 IOVA 和长度，再对照内核实际识别的 RTKit 版本 |
| [AVD2](https://github.com/OrchardLinux/linux/blob/189dc4e4c75b911aa3a927b86d360fd8c15bf166/drivers/media/platform/apple/avd2/avd-drv.c) 849f7ae6ae84 | 有 T8027 无 T8020，使用 V4L2 Request。驱动需要 code、mbox、ctrl 三个具名资源。原厂 J210 只列一个相对偏移 0x68000000、大小 32 MiB 的窗口 | 先确定 T8020 子窗口、DART、固件和配置差异。不能按 T8027 的 clover 固件及偏移直接移植 |

## 离线实跑

Mac 在仓库根目录执行，依赖此前留存的本机缓存、APFS 和 Virtualization.framework。离线审计和虚拟机不适用于仅有 Git 文件的新机器。样片生成需要含 libx264、libx265、libvpx 的 FFmpeg。生成脚本拒绝覆盖已有文件，复测直接使用同一批样片。

```sh
export LC_ALL=C
mkdir -p build/perf
/usr/bin/python3 tools/perf/audit.py > build/perf/audit.json
/usr/bin/python3 -B tools/perf/test_perf.py
bash tools/perf/lab.sh
sh tools/perf/make-clips.sh
sh tools/perf/remux.sh
/usr/bin/python3 tools/perf/bench.py --lab --clips build/perf/clips --stateless > build/perf/negative.json
```

- 7 个单元测试通过。非 J210 缺少 --lab 按预期拒绝。固件段测试区分 remap 和 size，脚本不输出物理地址。缺少证据、帧数不足或非目标渲染节点均不会被标成硬件候选。
- Debian ARM64 虚拟机用临时磁盘副本，2 vCPU、4 KiB 页、仅回环网络、无 render 节点。三轮开发试跑后最终配对跑一次，每项 2 秒。SHA-256 单进程 2277.05、双进程 4437.15 MiB/s。此负载受加密指令影响，不代表综合 CPU 性能。未读到频率与温度。
- 固定 Mesa 25.0.7 llvmpipe，两次均通过像素回读。640×360 强制软件 71.52 fps、P95 14.659 ms，继承实验环境 72.56 fps、P95 14.856 ms。实验环境本身强制软件。标准 DRI 目录只检测到 swrast、kms_swrast，未检出 asahi。不能外推 iPad 的用户态驱动或帧率。
- Mac CPU 软解 H.264、HEVC、VP9 各 1080p30/60，8 位 4:2:0，无音频，各 5 秒，合计 1350 帧完整结束。最后一条命令额外要求硬解，6 项均返回 no_video_device，整体退出 1 符合负对照预期。尚未在带真实设备的 GStreamer 上执行成功路径。
- 另用流复制生成 30 秒 MP4/WebM 各档样片，每段核对 900 或 1800 个视频包。Mac 无头 Chrome 单次实播 VP9 1080p30，30 秒结束，掉 2/900 帧，起播后等待 0 次。只验证页面统计流程。未测试 iPad Firefox、音画同步、HDR、网络和长期降频。

## 下次真机顺序

复制 tools/perf 和 build/perf/clips 到同一相对位置。在 XFCE 桌面普通用户终端执行，输出保留在本机。不要加 --lab。先检查清单，再分项跑，按设备温度和响应决定是否继续。停止用 Ctrl+C，关闭测试页，无系统设置需要恢复。

```sh
mkdir -p diagnostics/perf
python3 tools/perf/bench.py > diagnostics/perf/inventory.json
python3 tools/perf/bench.py --cpu --gpu --seconds 5 --size 1280x720 > diagnostics/perf/paired.json
python3 tools/perf/bench.py --clips build/perf/clips > diagnostics/perf/software.json
python3 tools/perf/bench.py --clips build/perf/clips --stateless > diagnostics/perf/video.json
```

1. 清单检查在线核心、频率策略、设备树、固件段形状、DRI 文件、render 和 video 驱动。固件段形状只说明存在候选。模块名和默认目录仅供提示。若未发现 GPU，先核对启动日志和固件交接，禁止用热解绑重绑试错。
2. 用系统 Python 3、libEGL 和 libGLESv2。单进程和最多六进程后，依次运行强制软件和继承桌面环境的相同场景。每 0.5 秒采集可读的频率与温度，缺失不按零处理。子进程 CPU 百分比含启动开销，多核可超过 100%。着色器使用离屏缓冲与逐帧同步，不能用来认定桌面刷新率。只有渲染器标识与进程打开的 AGX 节点共同匹配才给 agx_candidate。对照时保持电源、亮度、环境、分辨率一致，冷却后重复三轮，再测 1920x1080 和 2048x1536。
3. FFmpeg 和 ffprobe 先测本地软解吞吐。真实播放另用 Firefox 打开 [playback.html](../../tools/perf/playback.html)，选择 MP4 或 WebM，在前台跑到结束。记录掉帧、等待和浏览器格式支持。样片哈希随 JSON 输出，比较时用相同文件。
4. 只有出现视频节点后再做硬解正向验证。需要 Python GI、GStreamer、Matroska 解复用器、对应解析器和 v4l2codecs。固定 v4l2sl 解码器，要求读到 AVD 视频设备、完整帧数和 EOS。avd_candidate 还须核对画面正确性、驱动活动及 CPU 占用。缺插件、设备或权限需分开排查。成功退出只说明所选测试执行完成。

# J210 整机实验 · 2026-12-20

Codex 与机主，iPad11,1 / J210AP，Debian ARM64 XFCE，7.3.0-rc1-orchard-apple-16k。实机在线部分通过。机主授权新增独立项及配套固件，保持当前会话，不重启。未更改验收矩阵。

## 在线结果

- USB SSH 实机运行三次 control。电池满电，第三次负载结束电池 20.8 °C，性能簇 47.265 °C，能效簇 35.656 °C。六线程 SHA-256 各运行两秒，两簇最高档 2376000 / 1572000 kHz 均有新增驻留，末次分别 194 / 207 ticks。沿用 schedutil，未测持续满载和并发 GPU 性能。
- [上轮 TA 超时](J210-GFX-DRAW.md)仍在当前启动日志中，内核明确要求重启。20G81 与 renderD128 存在，未再向 AGX 提交。Orchard Vulkan 动态库及入口可在临时目录加载。三轮强制 lavapipe，Vulkan 1.3 三角形覆盖 640×384，逐像素 RGBA、CPU 拷贝至 Xlib pixmap 和 GTK 窗口 RGB 回读均为 245760/245760。不能证明屏幕面板、AGX 或桌面加速。保留禁用 glamor 的 Xorg 配置。AGX 源码 189dc4e4c75b911aa3a927b86d360fd8c15bf166 的 agx_fw.c 提醒缺少热节流，保留 max_pstate=4。
- 蓝牙 PCI 14e4:5fa0 在旧树缺少 brcm,board-type，HCI 为零。新增 bluetooth0 别名和 apple,meekoa 板型，由 [m1n1](https://github.com/OrchardLinux/m1n1/blob/664774596173cf0afe958547faad554375c4ed0a/src/kboot.c#L872-L917) 尝试注入本机校准。依据 [BCM4377 驱动](https://github.com/OrchardLinux/linux/blob/6f022a996b9d5a4696cd5aa183085788641af508/drivers/bluetooth/hci_bcm4377.c)。未验证校准、上电、配对或音频。
- ALSA 声卡、播放节点均为零，MCA 无 dmas。[板级记录](J210-AV-OFFLINE.md)的双 MAX98728 缺驱动与安全参数。未向功放写入或发声。H.264 和 HEVC 的 GStreamer V4L2 探针均返回 no_video_device，未进入解码。

## 独立项与恢复

已从 wifi-power 基树 8d9fff09… 用 dtc / fdtoverlay 添加蓝牙节点属性。实机回读 /boot/j210-full/t8020-j210.dtb 的 SHA-256 为 048c39278a75b3aba680bb4320b07ccafc5bfd2bd93dc8b813ea7ff7b4fa44a8。/boot/loader/entries/j210-full.conf 只改标题及树路径。/lib/firmware/brcm/ 下新增 brcmbt4377b2-apple,meekoa-m.bin 和同名 .ptb，均与 [21H16 摘要](../../tools/peripherals/meekoa.json)一致。原项和默认配置校验不变。恢复可选择 wifi-power，需完全撤销时核对摘要后仅移除上述新增项、树及固件。强制重启可能丢失未保存内容。

## 下次启动

本机保存工作后，按已有 DFU 和辅助板流程运行 `./iphonedock_test.sh full`，保持 USB。可能黑屏。启动器仅认本轮 GFX 与 j210-full 发送日志，随后等待已信任的 USB SSH。自动采集 CPU、声卡、蓝牙、视频，HCI 存在时尝试启动 BlueZ。先跑软件对照，新树、温度、AGX、日志等满足条件才尝试一次 Orchard Vulkan，故障不重试。相对软件对照更换 ICD，旧 GLES 与新 Vulkan 之间不能做单变量归因。日志在本地 diagnostics/j210-install/full-result.log。当前缺内置扬声器安全实播验证，整机结果固定保留未通过（3），GPU 结果单列。未进行真实新引导。若仍卡 TA，停止提交并调查固件接口与队列，若缺 BCAL 则查引导校准传递。

## 复核

基础检查为 `node tools/check.mjs`、`sh tools/launch/test.sh`、`/usr/bin/python3 -B tools/full/test_full.py`、`/usr/bin/python3 -B tools/perf/test_perf.py` 和 `git diff --check`。启动路由使用模拟器替身，安装测试用临时目录，缺私有缓存时跳过安装模拟。实机编译两次一致，使用 tools/full/build-frame.sh、Debian libvulkan-dev 1.4.309.0-1、glslang-tools 15.1.0+1.4.309.0-1、spirv-tools 2025.1~rc1-1、gcc 和系统 Vulkan loader。

完整运行依赖本机私有 Orchard 启动与 SSH 缓存、合成测试片和 build/full。隔离运行 Mesa Orchard 1:27.0.0.15-1（MIT 等）、libdisplay-info 0.3.0（MIT）、SPIRV-Tools 1.4.370.0（Apache-2.0）、Wayland 1.26.0（MIT）。后三项来自 Arch Linux ARM extra。文件摘要见 tools/full/run.py，摘要用于复查本地副本，未独立验证上游包签名。Apple 固件为专有文件。所有二进制、日志、凭据均不入库。

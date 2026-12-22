# 第 238 轮 · desktop 首启核对、动画与桌面文档

2026-12-22 · Codex · J210 / iPad11,1，Debian ARM64，7.3.0-rc1-orchard-apple-16k。机主已用 desktop 启动。本轮 USB SSH 重连通过，未重启、未改启动项、设备树或持久配置，未切换前台窗口管理器，未试音。恢复边界为隔离进程退出，日常 XPresent 会话保留。

## 桌面与音频

前台会话有效，登录应用 GL 为 A12，XFWM 合成设置为 XPresent，默认音频为 null，无 ALSA 声卡。起始温度读数范围 21.8–25.0 °C，末次 21.9–33.89 °C，各实验保留既有温度门限。MAX98728 离线审计和禁用拓扑检查通过，未验证受保护播放。没有将旧桌面报告“修复已安装”等同于内放通过。

## 隔离构建

仓库工具基于 d592f2a / 5180bac。在设备私有临时目录解包缓存 Debian ARM64 包，未安装至系统。Wayland 开发库和 scanner 1.23.1-3、协议 1.44-1，Wayland 代码按 MIT 许可核对。构建命令为 sh build.sh 临时依赖前缀，cc -Wall -Werror 通过。包摘要如下，缓存来源签名未独立复核，本轮仅固定现有文件。

| 包 | SHA-256 |
|---|---|
| libwayland-bin | fefa3c28220df0ea600456fd2300e248391f046c66934f134d17d3208cb8233d |
| libwayland-dev | 0f93e9f114479730d172c244289b983959159d22c1eeb954bead49a4e6072af2 |
| wayland-protocols | 3bbe8044f92fbf6822039064764d1d4b3a1dbb931083ab40ea189c9fd1d7a04f |

## 图层缓存与裁剪

私有 Xvfb 1536×2048，A12 Zink，顺序 shared、clip、shared、clip。每轮 120 帧像素验证通过。比较变量仅区域裁剪。

| 模式 | 轮次 | 绘制加复制中位 ms | P95 ms | 超预算帧 |
|---|---:|---:|---:|---:|
| shared | 1 | 6.86 | 7.15 | 1 |
| clip | 1 | 4.03 | 4.32 | 1 |
| shared | 2 | 6.77 | 7.32 | 1 |
| clip | 2 | 4.15 | 4.35 | 1 |

该耗时不含内屏扫描输出或触摸延迟。第一次手工运行漏传 J210_VIRTUAL=1，四次均被私有显示门限拒绝。补齐标志重跑成功。未删除或放宽保护检查。

## Wayland 呈现间隔

私有 Xvfb 2048×1536，Weston headless 或 x11 后端。GL 启动时核对 A12 renderer 与 renderD128 fd。每配置显示 132 帧，前 12 帧预热，统计 120 个间隔。首轮如下。

| 后端 | 渲染器 | repaint ms | 中位 ms | P95 ms | >25 ms |
|---|---|---:|---:|---:|---:|
| headless | A12 GL | 7 | 25.711 | 26.116 | 120 |
| headless | A12 GL | 16 | 18.193 | 18.857 | 0 |
| headless | Pixman | 16 | 23.249 | 37.964 | 9 |
| x11 | A12 GL | 7 | 20.496 | 32.362 | 36 |
| x11 | A12 GL | 16 | 24.937 | 30.316 | 59 |
| x11 | Pixman | 16 | 16.667 | 19.795 | 0 |

同序复跑一遍，结果如下。

| 后端 | 渲染器 | repaint ms | 中位 ms | P95 ms | >25 ms |
|---|---|---:|---:|---:|---:|
| headless | A12 GL | 7 | 25.702 | 26.029 | 120 |
| headless | A12 GL | 16 | 18.290 | 18.952 | 0 |
| headless | Pixman | 16 | 23.223 | 46.260 | 8 |
| x11 | A12 GL | 7 | 19.819 | 29.932 | 29 |
| x11 | A12 GL | 16 | 16.667 | 29.994 | 25 |
| x11 | Pixman | 16 | 16.667 | 19.818 | 1 |

重复试验中 GL 16 ms 的中位耗时明显变动，P95 仍约 30 ms，不能只按最好中位数判定通过。十二组 discarded=0，hardware completion=0。仅为合成器反馈，未验证像素与内屏实际发光，不能称为实屏 FPS。Zink 报缺 EXT_custom_border_color，另有缺光标主题警告。GPU 嵌套路径未胜过软件对照，不接入日常桌面。后续先拆分嵌套后端复制与合成耗时，再决定是否迁移到实屏。

## iPad 桌面文档复核

已读取 iPad-j210-文档 中六份 Markdown，覆盖系统改动、蓝牙、GPU、扬声器和两份 USB Host 方案。原始文档与现场证据包含个人配置，保存在忽略目录 diagnostics/238，未收录原文。旧文档含敏感信息，引用时只使用脱敏结论。

- GPU 报告记录的是旧软件配置，须结合本次 A12 应用探针看待。应用 GPU 成功不代表全局合成通过。
- 扬声器旧方案包含 unsafe_speakers，本轮运行状态没有声卡，未按旧方案启用或试音。
- USB 旧方案建议改 DWC2 dr_mode。新交接改为 EHCI/OHCI 路线，与公开研究方向一致，但该研究基于 XS Max，并注明其他板型未比较。[上游研究](https://github.com/OrchardLinux/orchard/blob/main/docs/bring-up/usb-host-a12.md)本身尚无设备验证。
- 固定 J210 ADT 的 SHA-256 为 e48c5e9bb9200ec7dfa8b41090518f5fb1436d6aaaac39c09a581299f56deee0。本轮只读解析发现 usb-complex/usb-ehci0、usb-ohci0，IRQ 446/447，与候选独立主机路径相符。但 Tristar 实际为 i2c3/tristar，父总线 reg=0x3501c000、clock-gates=0x44，CBTL1612、地址 0x1a。桌面交接引用 XS Max 的 smc-i2c1/0x23ed08000，不适用于直接生成 J210 修改。运行 Linux 树尚无该 Tristar compatible。
- 蓝牙菜单、亮度和桌面外观改动仅确认文档内容，未重新配对、点按或重装。

## 下一任务

优先分析嵌套 X11 的 GL 长帧，保持裁剪与缓存，按单变量对比复制路径。实际会话切换前仍须完成第 234 轮实屏移动延迟和漏采对照。内放继续核对校准与保护，不采用绕过。USB Host 另建 J210 板级清单，先修正总线与资源，再评估独立实验引导及恢复路径，不能照搬 XS Max。

复核 /usr/bin/python3 -B tools/motion/test_motion.py、sh tools/full/test-xfwm.sh、node tools/check.mjs、git diff --check。原始结果 diagnostics/238 不提交，新克隆可运行基础检查，实机复现需私有启动材料及上述依赖。

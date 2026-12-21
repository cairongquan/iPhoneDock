# 第 229 轮 · gpu-dma 首启与面板 GL 修复

2026-12-21，Codex，Mac 经 USB SSH 连接 J210（iPad11,1），Debian ARM64，沿用[第 228 轮构建](J210-GPU-DMA-228.md)。本轮机主已引导一次。目标为默认应用 GPU 和内放传输。未再重启、改分区、改引导项或试音。结论为部分通过。

## 实机基线与复测

- 启动器记录 GFX、j210-gpu-dma，内核参数 j210.gpu_apps=1。首次固定 IPv4 超时，按项目 USB 探测经直连 IPv6 和已有主机密钥复连。首轮 boot 24/30，修复后在线测试 25/30，二者退出 3。原始结果保存在本地忽略目录 diagnostics/j210-install 下 229-first 与 229-online。该统计是整机脚本检查项，不含实际显示合成验收。
- 面板探针首次 no-panel，稍后重测 renderer-failed。实际 xfce4-session、xfwm4、xfdesktop、面板均继承 Zink，但无 LD_LIBRARY_PATH。初始缺 libdisplay-info.so.3，单设私有 RUNPATH 后预加载系统 Wayland 仍缺 wl_display_dispatch_queue_timeout。
- 代码 2a30085。在设备用户目录 ~/.local/share/j210-gpu 用[私有副本构建脚本](../../tools/full/prepare-login-icd.sh)重现。Debian ARM64 patchelf 0.18.0-1.4（GPL-3.0+，包 SHA256 0c0f4fa523837615f649835ef9c396e5ae13095801980bffaf13351645f9075b），未全局安装。对校验后的 Asahi 副本设置相对搜索路径和明确的配套 Wayland 依赖。新 ICD 和登录脚本已安装，固定散列见[登录脚本](../../tools/full/j210-login.sh)。原驱动和系统库不变。需要回退时先创建同目录 disable-login，再恢复 rollback229 中原 icd.json、j210-login.sh，仍可用原 full。首次验证因 SSH 为 tty 自动回退，按 x11 环境重试通过。面板等待改为最多约 15 秒，实际冷启动待验。
- 真实面板环境 GLX 由失败变为 A12。按面板图形环境启动 glxgears，未补库路径。内屏 320×240，进程映射新副本且持有 renderD128，窗口取样 6/6 不同，四段约 56.85–60.59 FPS。Vulkan、内屏回读、CPU 并发通过。嵌套 XFCE 浏览器重绑 160 帧，仅作对照。
- 真实 XFWM4 GLX 合成仍退出。恢复为关闭合成、vblank auto，窗口管理器由临时用户服务 j210-restore229 接管，已确认有效。当前会话不要停该服务。原面板和会话保持运行。原生全局合成未通过。末次三路温度约 25.9、30.3、29.9 °C。未发现 AGX 卡死。
- 在线未过项为 H264、HEVC 无硬解节点，内置扬声器，Firefox A12 默认画布及属性 0。后续代码 3aa34c1 将测试颜色步长从 1 调至 17，保留 ±1 容差。单独 Xvfb 对照，第三帧预期红值 50，保留缓冲区时读到 33（旧帧），默认全零。关闭再开启属性数组无效。每帧重设顶点指针通过 140 帧，CPU 默认 120 帧，A12 属性 1 为 130 帧。未改普通网页，不能据此确定驱动责任层。

## 内放

运行树 tx1a → SIO 44 及首条配置匹配。MCA 12 个 DAI、SIO 驱动在线。DMA 44 空闲，传输字节 0，NCO1 父时钟 nco_ref，启用、准备计数与速率均为 0，不能推导播放 BCLK。启动时扬声器模块未加载，核对无声卡后按默认参数加载，unsafe_speakers=N。I²C2 关闭，功放绑定 0/2，未检出 MAX98728 别名，无 ALSA 声卡。

[GPIO 元数据检查](../../tools/peripherals/j210-audio-lines.c)在设备上以 gcc -std=c11 -D_GNU_SOURCE -Wall -Wextra -Werror 编译运行。按 AP 控制器标签和 222 线识别，120、128、209 为输入，207 为输出，均未被申请。只读 line info，未请求或驱动引脚，未确定电平、复位极性或功放保护。不可沿用 MAX98357A。

## 下一步

保存工作，按原辅助板、DFU 流程用 `./iphonedock_test.sh gpu-dma` 冷启动，验证无需在线修补即可在首次报告得到面板 GL A12、MCA 路由通过、无绕过。失败先查实际登录环境与 ICD 校验，勿再次直接在主桌面开启 XFWM4 GLX。后续在隔离 Xorg 中采集合成退出原因，比较 Firefox 呈现前后属性 0 状态。内放仍缺 J210 时钟与复位证据、MAX98728 驱动和校准反馈保护，不能靠重启出声。

复核 `node tools/check.mjs`、`git diff --check`、`sh tools/launch/test.sh`、`/usr/bin/python3 -B tools/full/test_full.py`（13 项）、`/usr/bin/python3 -B tools/full/test_integration.py`（12 项）。本机另跑 MAX98728 离线审计和 full 测试包校验，通过。

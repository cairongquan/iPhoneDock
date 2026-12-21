# 第 230 轮 · gpu-dma 冷启动与 XPresent 实屏合成

2026-12-21 · Codex · J210 / iPad11,1，原生 Debian ARM64，7.3.0-rc1-orchard-apple-16k，项目 v0.3.8。机主按[上一轮](J210-GPU-DMA-229.md)用 Mac 和辅助板引导一次，USB SSH 已复连。末次温度约 28.5、31.4、30.9 °C。未改动启动项、电源保护、分区或固件。结论为部分通过。

## 先验证冷启动

- 本次 GFX 与启动记录、运行时间及 j210.gpu_apps=1 一致。首次 boot 直接获得 XFCE panel GL A12，四个 XFCE 进程继承 Zink 和 Fcitx，未再补路径。内屏 Vulkan、窗口读回和 GLES 四组各 120 帧通过。嵌套 XFCE 中 Firefox 重绑页 150 帧，不代表普通网页。
- 机主触发的原始报告保存在忽略目录 diagnostics/j210-install/230-boot/。25/30，退出码 3。未过项为内放、H264 和 HEVC 硬解、Firefox 默认 WebGL 与属性 0。该报告在修改合成前生成，不能用它验收合成。
- MCA tx1a、SIO 44 和配置记录仍匹配，NCO1 速率及启用计数为零，DMA 44 空闲且 0 字节，I²C2 禁用。启动时无保护绕过参数、声卡模块未加载。确认无声卡节点后默认加载模块，参数 unsafe_speakers=N。无 ALSA 声卡。未操作复位、校准或试音。MAX98728 驱动、反馈限幅和实测时钟仍缺。

## 隔离对照与实屏调整

- Debian xfwm4 4.20.0-1，源码 4.20.0（GPL-2.0 系列，归档 SHA256 a58b63e49397aa0d8d1dcf0636be93c8bb5926779aef5165e0852890190dcf06）。临时 Xvfb、xtrace 1.4.0-1+b1（GPL-2）、strace 6.13+ds-1（LGPL-2.1+ 等）来自已校验的 Debian 包，仅在独立授权显示和 D-Bus 上诊断，未提交第三方内容。设备临时文件已清理。
- 隔离 XFWM4 使用 A12 GLX 时退出 1。缩小分辨率、禁用 MIT-SHM、强制同步、禁用 Kopper 均未通过。软件对照可持有合成器。单靠 xtrace 中的 ResetFence 和系统调用跟踪未定因。隔离进程最后的扩展请求为 DRI3 3，随后 XCB 连接错误 2。对应 [BufferFromPixmap](https://xcb.freedesktop.org/manual/dri3_8h_source.html) 和[不支持扩展](https://xcb.freedesktop.org/manual/xcb_8h_source.html)。实屏 Xorg 也只公布 DRI2 和 Present，未直接跟踪主会话。不要直接切回 GLX。
- XFWM4 的 settings.c 只在启动时采纳 vblank_mode。首次在实屏动态改值后启用合成，旧进程退出，自动接替的窗口管理器读取 xpresent，恢复脚本先关闭合成。第二次对该新进程启用合成，持续持有选择权。保留当前用户全局 XFWM4 设置 vblank_mode=xpresent、use_compositing=true，影响该用户其他 XFCE 启动项。旧值 auto、false。回退先用 xfconf-query -c xfwm4 -p /general/use_compositing -s false，再将 /general/vblank_mode 设为 auto，下一次登录生效。无需改动 DTB。
- 实屏合成前后窗口管理器在第二次试验中保持同一进程。面板环境启动的 320×240 glxgears 映射修复的 A12 驱动，持有 renderD128，6 次窗口回读均不同。另一个受控窗口中心与合成层四种颜色 4/4 一致。窗口管理器本身未见 Asahi 库映射。XPresent 只说明展示路径，不能宣称全局 GPU 合成或原生 KMS。
- 代码 6e69aec 将颜色对照接入 full/online 的 login_overlay 单独字段，不改变 30 项统计。首次移植遇登录界面 X_GetImage BadMatch，已加入前台检查，实机 greeter 返回 not-foreground。最终脚本的颜色函数在隔离 Xvfb 4/4 通过，实屏 4/4 来自前述独立测试。未解锁，最终脚本待下一次真实前台验证。

## 下一步

下次按现有引导流程执行 `./iphonedock_test.sh gpu-dma`，确认首次登录 XPresent 自动恢复、面板 A12、login_overlay 四次匹配，无窗口管理器重启或触摸回归。若保持本次会话，解锁后用 `./iphonedock_test.sh online` 可查前台，无需重新安装。下一步排查无 DRI3 时的图像共享、Firefox 属性 0 状态及功放保护。复核 `node tools/check.mjs`、`git diff --check`、`sh tools/launch/test.sh`、`/usr/bin/python3 -B tools/full/test_full.py`、`/usr/bin/python3 -B tools/full/test_integration.py`。本轮两组各 13 项，启动脚本、测试包、MAX98728 离线审计均通过。

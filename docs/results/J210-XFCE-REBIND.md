# J210 可见画布与 XFCE 会话继承 · 2026-12-20

Codex 经 USB SSH 测试已登录的 J210AP，Debian ARM64，7.3.0-rc1-orchard-apple-16k，20G81，Mesa 26.1.6，Firefox 153.9.0esr。沿用[前台基线](J210-PANEL-WEBGL.md)固件、温度门限、AGX 上限 4 和供电状态。主机运行 `./iphonedock_test.sh online`。没有重启、修改登录设置或安装系统包。结果部分通过，整机退出码 3，不改变项目验收标准。

## Firefox

使用临时配置、相同着色器和每帧像素校验。默认画布第 3 帧预期 RGBA 约为 (18,64,153,255)，实际为 (0,0,0,0)，GL 错误码为 0。另测红色清屏后只剩红色。保留绘图缓冲推迟到第 4 帧读到旧值。单独测试同步、关闭异步呈现、禁用 DMA-BUF、重传顶点数据、重选程序、开关属性数组均未解决。强制禁用 X11 EGL 连首帧也未通过。

只在绘制前重申相同的 `vertexAttribPointer`，不重传缓冲，直接可见画布就能刷新。这是本页可复现的规避方式，尚未确定状态在 Firefox、Mesa 还是 Vulkan 驱动中失效。保留原始失败用例，未向普通网页注入代码。

两轮 Xvfb 独立进程通过帧数，列内为软件 / A12。成功组均有 6 次不同的窗口采样。两种复制路径均额外逐帧核对 2D 结果。帧数取窗口标题最近的十帧整数，非 FPS。

| 路径 | 第一轮 | 第二轮 |
|---|---|---|
| 原始可见画布 | 130 / 2 | 150 / 2 |
| OffscreenCanvas 复制 | 140 / 140 | 130 / 130 |
| 未挂载 HTML 画布复制 | 130 / 130 | 140 / 130 |
| 可见画布重绑 | 120 / 130 | 130 / 120 |

## 内屏与桌面

两轮 2048×1536 Vulkan 各 24 帧，末帧 3145728 像素匹配，六进程并发，性能簇结束约 58.6、58.4 °C，未检出新增 AGX 挂起。Weston 和内嵌 Xwayland 应用两轮均 6/6。未测触摸延迟及面板扫描。

新探针在内屏创建独立 Xephyr 840×644 窗口，随机标题和独立授权，禁用 TCP，临时 HOME 和 D-Bus。只在会话入口调用一次已校验的 GPU 启动器。检查 xfwm4 的合成器选择权与窗口管理器一致、进程打开 renderD128 并映射 Asahi ICD、glxgears 输出 A12。早期 Xvfb 试验提示已有合成器，故增加所有权检查。Xephyr 外窗用 xwd 两次超时，改用 XGetImage 对本次窗口内部取样，两轮 6/6。另一次单测和第二轮整机均由该会话直接启动 Firefox 重绑页，各 170 帧、浏览器窗口 6/6。未验证每次合成操作都由 GPU 执行。没有替换 :0 的 xfwm4，登录会话默认 glxinfo 仍为 llvmpipe，未测整个 XFCE 面板及应用菜单。

临时依赖来自 Debian trixie arm64，按实机 APT 元数据在 [run.py](../../tools/full/run.py) 固定 SHA-256。主机忽略目录 build/full 中 xephyr.deb 对应 [xserver-xephyr 2:21.1.16-1.3+deb13u4](https://deb.debian.org/debian/pool/main/x/xorg-server/xserver-xephyr_21.1.16-1.3+deb13u4_arm64.deb)，xv.deb 对应 [libxcb-xv0 1.17.0-2+b1](https://deb.debian.org/debian/pool/main/libx/libxcb/libxcb-xv0_1.17.0-2+b1_arm64.deb)。遵循各包 copyright 中 X.Org、MIT 类及各文件条款。仅解包到设备临时内存目录，退出清理。缺包时嵌套项不能通过。第三方包和原始结果均不提交。

## 媒体与交接

- 实机 apple-avd 匹配 T8015，apple-avd2 含 T8027 等，均无 T8020。无 AVD DART 对应地址节点、解码节点或匹配固件。H.264、HEVC 都返回 no_video_device。与[板级分析](J210-SESSION-MEDIA.md)交叉检查，J210 ADT 的 AVD clock-gates 与三项 power-gates 一致，clock-ids 为 342。未证明子窗口、固件兼容或电压时序。
- MCA、SIO 已绑定，缺 tx1a DMA 与配置，I²C2 有引脚映射但禁用，运行树缺 0x39、0x3a，缺 MAX98728 别名，ALSA 卡数 0。离线校验发现左节点包含配对配置、TDM、保护和校准字段，复位引用指向 GPIO 207。只验证字段尺寸与引用，未解释校准值、操作 GPIO 或发声。
- 下一位 Agent 先运行 `./iphonedock_test.sh online`，再以相同顶点布局做原生 GLES 多帧切换 VAO 的最小复现，对比重绑前后，保留默认网页。修复需默认页连续两轮各 ≥120 帧、6 次窗口采样 ≥5 不同、AGX 健康。将嵌套会话扩展到 XFCE 菜单启动的应用，核实继承和退出恢复。默认登录会话仍需独立验收。
- 继续查证 T8020 固件来源、五组寄存器和上电顺序，再查功放驱动、TDM 与保护。不得强绑其他型号。真实解码每种需硬件设备与 150 帧，内放需保护就绪后的双声道实播。离线复核用 `/usr/bin/python3 -B tools/perf/avd-lab.py` 及 `/usr/bin/python3 -B tools/peripherals/j210-media-lab.py`。
- 仓库复核用 `node tools/check.mjs`、`/usr/bin/python3 -B tools/full/test_integration.py`、`/usr/bin/python3 -B tools/full/test_full.py`、`/usr/bin/python3 -B tools/perf/test_perf.py`、`sh tools/launch/test.sh` 和 `git diff --check`。本机证据在 diagnostics/j210-install 下的 213-first.json、213-second.json、full-result.json 和 213-second.log，常规复测会覆盖 full-result.json。

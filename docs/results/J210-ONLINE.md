# J210 在线整合 · 2026-12-20

Codex 与机主。沿用[上轮用户级驱动](J210-SESSION-MEDIA.md)与 J210AP Debian 7.3.0-rc1-orchard-apple-16k 的 20G81 会话，经 USB SSH 在线验证。未重启、解锁或更改默认登录环境。本轮新增工作区仅临时运行，尚未持久新增菜单。

## 使用与复核

- 已启动时运行 `./iphonedock_test.sh online`。新引导仍用 `./iphonedock_test.sh full`，随后执行同一批检查。退出 3 代表整机未通过。详见本机 diagnostics/j210-install/full-result.json 和 full-result.log。两项测试共用互斥锁，已实测拦截重复请求。
- 已登录的前台 XFCE 可运行 `./iphonedock_test.sh workspace`，通过 USB 前台启动独立 Weston + Xwayland 工作区，关闭窗口结束。本次登录界面下验证拒绝启动。完整窗口及终端在私有 Xvfb 中验证，未在内屏测试。保留原有 GPU 菜单和 wifi-power 恢复方式。遇到 AGX 故障停止提交。
- 实机需要原有本地缓存及已安装的 GPU 启动器。附加测试使用 Debian arm64 xvfb 21.1.16-1.3+deb13u4（X.Org 许可，见 Debian 包版权），与实机 APT SHA-256 比对，摘要固定在 tools/full/run.py。仅在临时内存目录解包，使用 xauth，关闭 TCP。Firefox ESR 使用离线独立配置和自制 WebGL 页面。依赖和原始输出均不入库。
- 基础复核为 `node tools/check.mjs`、`sh tools/launch/test.sh`、`/usr/bin/python3 -B tools/full/test_integration.py`、`/usr/bin/python3 -B tools/full/test_full.py`、`/usr/bin/python3 -B tools/perf/test_perf.py` 及 `git diff --check`。

## 证据与边界

锁屏时旧 XFCE 窗口采样为全零，弃用这组数据。新增 seat0 前台、类型、锁定状态和显示号检查，后台改为私有 Xvfb，内屏结果明确未测。直接 Wayland EGL 仍静帧，软件客户端对照刷新。改用 Xwayland 后，Weston 合成器和 glxgears 客户端均报告 Zink Apple A12 并实际打开 renderD128。两次含浏览器的集成测试各采样 6 次外层私有窗口中央区域，均有 6 个不同摘要。无面板帧率推论。

两次 A12 Vulkan 1536×2048 各 24 帧离屏像素检查通过，六进程覆盖测试。末次 CPU 双簇短测达峰，电池 21.8 °C，性能簇 47.265 °C，能效簇 37.015 °C。BlueZ 上电及 A2DP 双向注册通过。未见 AGX wedged 或 TA 超时。

Firefox 初次标题读取受字符集影响，改用 C.UTF-8。仅清屏及像素读取可以持续运行。实际三角形着色器逐帧更新偏移，软件对照两轮采样时已通过 140、130 帧，AGX 进程使用固定 ICD 并打开渲染节点，两轮均第 3 帧失败。单独观察到全零像素且 GL 无错，显式清屏对照只留下清屏色。调整同步、缓冲重传和 Xwayland 均未解决。下一步对比原生 GLES 与 WebGL 同一着色器的逐帧结果，避免把进程打开设备等同于正确绘制。

H.264、HEVC 仍缺 video 节点，无 T8020 别名和适配固件。MCA 和 SIO 已绑定，仍缺 tx1a、I²C 2 与双功放支持，无声卡。未上电或写功放。沿用上轮 AVD 与音频调查，未提高验收状态。

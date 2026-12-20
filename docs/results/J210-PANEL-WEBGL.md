# J210 前台工作区与 Firefox 画布对照 · 2026-12-20

机主登录 XFCE 后由 Codex 经 USB SSH 实测。J210AP，Debian ARM64，7.3.0-rc1-orchard-apple-16k，20G81，AGX 上限 4，沿用[在线整合](J210-ONLINE.md)记录的依赖与私有缓存。本轮无重启、无持久设备安装，不改变验收矩阵。

## 实测结论

- 前台 seat0、X11 :0、2048×1536 横屏、DPMS On。单独一次和两轮 online 均启动新的 840×644 Weston 窗口。排除既有窗口，仅在新窗口中央取样。合成器和 Xwayland 内的 glxgears 同时报 Zink Apple A12，并各自打开 renderD128。每轮 6 个窗口摘要都不同。另测私有 Xvfb，独立列项。结果只覆盖窗口刷新，不包括物理面板逐帧扫描、触摸延迟或整个 XFCE 的硬件合成。
- 两轮 Vulkan 均校验 24 个 2048×1536 帧，末帧窗口 3,145,728 像素匹配。六个 CPU 进程覆盖测试。末轮 Vulkan 子进程用时 928.17 ms，含同步和校验。结束时电池 27.3 °C、性能簇 59.875 °C、能效簇 46.390 °C。无新 AGX 超时，临时测试进程退出。
- 原生 GLES 直接读取 tools/full/webgl.html 的顶点与片段着色器，用相同三角形、640×384 目标和 (16,128) 像素。两种 EGL 目标分别测 120 帧，软件和 A12 均通过。另在 A12 纹理组加入每帧 1/60 秒等待也通过。仅验证指定像素，未测实际交换链。
- Firefox ESR 在私有 Xvfb 中使用临时配置。默认画布在两轮中均只通过前两帧。新增 #compose 模式以 OffscreenCanvas 运行同一着色器，drawImage 复制到可见 2D 画布，逐帧核对 GL 与 2D 对应像素，窗口中部另取 6 次摘要。只适用于该测试页，不代表普通网站已获得全局修复。

| 末轮 Firefox | 软件对照 | A12 进程打开 AGX 且加载 Orchard ICD |
|---|---|---|
| 默认画布 | 130 帧，6 种摘要 | 第 3 帧失败 |
| 离屏绘制再合成 | 140 帧，6 种摘要 | 140 帧，6 种摘要 |

帧数按页面每十帧更新一次的计数记录。设备文件和库映射是进程级证据，不直接证明每个浏览器命令由 GPU 执行。独立实验中同一回调内连画 120 次通过像素检查，窗口仅 1 种摘要。直接在 Firefox 绑定纹理 FBO 的实验第 4 帧失败。重新绑定程序、flush、切换顶点属性和裁剪状态均未解决。首批临时首选项格式错误，排除后用正确格式重测，软件合成偏好等仍未解决。不能据此确定故障根因。

硬解和音频均未通过。H.264、HEVC 返回 no_video_device，ALSA 无卡，蓝牙仅确认 A2DP 服务。AVD 与音频离线合并校验已复跑，未部署实验树或写功放。整机退出码 3。日志和 JSON 均在本地 diagnostics/j210-install/full-result.*。

## 下一位 Agent 的任务

1. 首先运行 `./iphonedock_test.sh online` 保留基线。只在 tools/full/webgl.html 增加第三种对照，使用未挂载到 DOM 的普通 HTMLCanvasElement 代替 OffscreenCanvas，保留同一 drawImage、着色器、同步和读回。同步 browser_probe.py、run.py、report.py 与 test_integration.py。若差异仍在，再单独比较呈现时机。默认路径、对照路径分别判定。建议每组复跑两次，每次至少 120 个连续像素检查和 6 个窗口样本中至少 5 种变化，保留 AGX 证据，复核内核健康。禁止用离屏结果覆盖默认失败。
2. 对照[板级记录](J210-SESSION-MEDIA.md)追踪 T8020 AVD 固件和寄存器证据。缺证据时保留禁用状态。内放查 MAX98728 驱动、双声道时隙及保护参数。用 `/usr/bin/python3 -B tools/perf/avd-lab.py` 与 `/usr/bin/python3 -B tools/peripherals/j210-media-lab.py` 复核，真实验收仍要求硬件解码帧与安全实际出声。
3. 保留 XFCE 和 wifi-power。关闭工作区窗口即可退出，GPU 超时则停止提交。第三个持久菜单未获单独确认，未安装。基础检查见下方。

```sh
node tools/check.mjs
sh tools/launch/test.sh
/usr/bin/python3 -B tools/full/test_integration.py
/usr/bin/python3 -B tools/full/test_full.py
/usr/bin/python3 -B tools/perf/test_perf.py
git diff --check
```

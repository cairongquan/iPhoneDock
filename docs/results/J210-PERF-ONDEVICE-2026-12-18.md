# J210 真机性能对照 · 2026-12-18

机主用 `./iphonedock_test.sh` 启动到 Debian XFCE 后，经 USB 网络 SSH 执行 [离线准备](J210-PERFORMANCE.md) 中的真机顺序，并按 P0 / P1 清单核对。未改默认启动项，未热解绑 GPU。原始 JSON 仅留本机 `diagnostics/perf/`。GPU 启动配方工具见 `tools/gpu/`。

## 环境

| 项 | 值 |
|---|---|
| 设备 | iPad mini 5 Wi-Fi · J210 · A12 |
| 内核 | `7.3.0-rc1-orchard-apple-16k` · 包 `linux-orchard-dev-apple-16k` 20261216.1159-1 · 发行 0.1.4 |
| 页大小 | 16 KiB · 在线核 `0-5` |
| 桌面 | LightDM + XFCE · `DISPLAY=:0` · 分辨率 2048×1536 |
| 显示 | `/dev/dri/card0` = `simple-framebuffer` |
| iBoot / m1n1 | iBoot-11881.140.96 · m1n1 897b61d · os-fw 15.6 |
| 调频 | policy0/policy1 = `schedutil` |

## P0 — CPU 与软件路径

| 问题 | 结论 |
|---|---|
| A12 六个核心是否全部在线 | **是** · `online`/`present` = `0-5` |
| 两性能核 + 四能效核 | **是** · capacity：cpu0/5 = 1024（P），cpu1–4 = 330（E）；policy0 管 0,5，policy1 管 1–4 |
| CPU 是否被限制在低频 | **否** · P 核 744–2376 MHz，E 核 792–1572 MHz；空闲会回落到低档，负载可到标称上限 |
| XFCE 实际渲染器 | **llvmpipe**（Mesa 25.0.7）· `glxinfo`：`Accelerated: no` |
| 软件渲染 FPS | 离屏着色器 1280×720 / 5 s：强制软件 **15.87 fps**，继承环境 **15.67 fps**（中位约 63 ms） |
| 能否流畅软解 1080p60 | **吞吐足够** · 已装 ffmpeg；H.264 323 fps（5.39×）、HEVC 306 fps（5.1×）、VP9 373 fps（6.21×）。这是解码吞吐，不是 Firefox 实播掉帧 |
| 明显温度降频 | 本轮短测未见 · 六核满载约 20 s 时中段 P 核均值仍 2376 MHz，pcpu 峰值约 77 °C；更长稳态另测 |

## 清单与 GPU 运行时（P1.1–1.3）

`python3 tools/perf/bench.py` → `inventory.json`

| 检查 | 结果 |
|---|---|
| `gpu@206400000` compatible | `apple,t8020-agx` |
| GPU / mbox 状态 | 均为 **disabled** |
| `apple,segment-ranges` | **unavailable** |
| 已加载模块 | 无 `agx` / `avd` |
| 磁盘模块 | `agx.ko`、`apple-avd*.ko` 存在 |
| DRI 用户态 | 仅 `swrast` / `kms_swrast` · **无 asahi** |
| render / video / media | 均空 |
| Orchard `boot.json` | J210 仅 `loaded_by_iboot: [SIO]` · **无 GFX** |
| 同芯片对照 | N841 / J171a / J172a / D331 均加载同一 GFX 摘要 `91e17c9165ac…`（20G81 `armfw_g11p.im4p`） |
| 上游 DT 注释 | iBoot 收到 GFX 后，m1n1 才会保留段并启用 gpu/mbox；仅改 DTB status 不够 |

## CPU / EGL 对照

```sh
DISPLAY=:0 python3 tools/perf/bench.py --cpu --gpu --seconds 5 --size 1280x720
```

| 测试 | 结果 |
|---|---|
| SHA-256 单进程 | 1537.89 MiB/s |
| SHA-256 六进程 | 5142.83 MiB/s |
| `egl_software` / `egl` | 均为 llvmpipe · 无 `agx_candidate` · `opened_render=[]` |

## 视频软解（已补）

已安装 `ffmpeg` 与 `mesa-utils`，并拷入 1080p60 样片。`--clips` 对缺失的 30 fps 文件报错，但三路 **1080p60 软解全部完成**。无 `video*`/`media*`，硬解未测。

## P1 — GPU 硬件加速进度（GFX 启动后）

| 步骤 | 状态 |
|---|---|
| 1 运行时 GPU 设备树 | **okay** · 含 `apple,segment-ranges`（2 条） |
| 2 GPU 固件交接 | **通过** · dmesg：`GPU firmware 20g81`，`firmware up` |
| 3 AGX 驱动与 Mesa | 内核 `agx` + `renderD128`；backports Mesa 26.1.6 含 asahi；GBM 离屏见 G11P |
| 4 独立 GPU 测试启动 | **已用** · `./iphonedock_test.sh gpu` |
| 5 `/dev/dri/renderD128` | **存在** · driver=`agx` |
| 6 AGX vs llvmpipe | 离屏：软件 15.86 fps；AGX 打开 render 且 CPU 占用大降，但读回黑、标称 fps 不可采信 |
| 7 XFCE / Firefox / WebGL | XFCE/GLX 仍为 **llvmpipe**；Firefox/WebGL 未测 |

详见 [J210-GPU.md](J210-GPU.md)。

## 结论

**P0 通过。P1 内核与离屏 AGX 候选通过；桌面加速与可靠读回未通过。** 不得把 XFCE 写成已 GPU 加速。

## 下次行动

1. Orchard/修复版 Mesa：解决 G11P `glReadPixels` 黑屏，再报正式帧时间。
2. 合成器路径：Wayland 或 GPU→simpledrm，才能验收 XFCE/Firefox。
3. 继续用 `./iphonedock_test.sh gpu` 做 GPU 相关复测；正式默认项先不动。

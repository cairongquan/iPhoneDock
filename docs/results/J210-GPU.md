# J210 GPU 适配 · 2026-12-18

对照 [真机性能](J210-PERF-ONDEVICE-2026-12-18.md)、[离线审计](J210-PERFORMANCE.md)。

## 启动命令

```sh
# Mac 上（需 DFU + 引导板，机主确认后）
./iphonedock_test.sh gpu
```

带 GFX 固件进系统。日常桌面仍是 **XFCE**（与改 GPU 之前相同）。

若会话被实验桌面弄乱（只剩终端 / labwc）：

```sh
sh tools/gpu/install-desktop.sh
```

## 本轮结论

| 层 | 状态 |
|---|---|
| iBoot GFX 交接 | **通过** · `./iphonedock_test.sh gpu` → 20g81 / `renderD128` / `agx` |
| 默认桌面 | **XFCE + lightdm** · 面板/壁纸/窗口管理器；`agx-desktop` 已禁用 |
| Mesa | **部分** · Debian 26.1.6 asahi；Arch Orchard Mesa 需 GLIBC 2.43，不可用 |
| XFCE/X11 GL | **llvmpipe** · simpledrm 无 DRI2，与改前一致 |
| AGX 离屏 / WebGL（Wayland 试验） | **可用** · GBM/`renderD128`；读回仍黑；GLES 整屏合成会黑屏故不默认 |

## 工具

| 路径 | 作用 |
|---|---|
| `./iphonedock_test.sh gpu` | GFX 启动入口 |
| `tools/gpu/prepare-data.sh` | 生成带 GFX 的 ORCHARD_DATA |
| `tools/gpu/restore-xfce-desktop.sh` | 设备上恢复 XFCE |
| `tools/gpu/install-desktop.sh` | 从 Mac SSH 执行恢复 |
| `tools/gpu/harden-agx-desktop.sh` | 仅试验用 labwc（勿作日常默认） |

## 下次

1. GLES→simpledrm 呈现 / 读回（上游 Mesa；自建 Debian 包另试）。
2. 正式 AGX 帧时间；`playback.html` / AVD。

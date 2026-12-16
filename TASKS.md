# J210 任务清单

在仓库根目录运行 `node tools/check.mjs`。唯一实机为 iPad mini 5 Wi-Fi 64 GB。按[设备计划](docs/J210.md)记录各阶段证据。

## 已有基线

- [x] T01-J210 [v0.3.0 J210 审计](docs/audits/v0.3.0/README.md)，覆盖设备树、原生引导与恢复 SSH 声明。
- [x] [T02 实机识别](docs/results/T02-J210.md)。iPad11,1、J210AP、64 GB、26.0.1（23A355）。机主确认已备份。
- [x] T03-J210 独立 DTB 构建与反查，详见[复现与告警](docs/audits/v0.3.0/PROCESS.md)。
- [x] T03-J210 [ARM64 构建实验](docs/results/T03-J210-LAB.md)，两次独立打包一致，虚拟机内公钥认证与重连通过。
- [x] T03-J210 完整源码 fsck、16 KiB 最终配置与 Kbuild DTB 反查通过。
- [x] T03-J210 Image.gz、150 个模块及版本、架构与校验表通过。
- [x] T03-J210 [恢复环境与依赖诊断](docs/results/T04-J210.md)。候选镜像可重复打包，机型不符会拒绝启动。
- [x] [Debian 13.8 ARM64 虚拟机](docs/results/v0.3.4/README.md)完成 XFCE 输入和软件渲染测试。

## 下一步 · 启动与恢复

- [ ] 对照 [Orchard 发布记录与设备目录](research/UPSTREAM.md)，追溯 mini 5 启动原始日志，核对板号、内核和用户空间。
- [ ] T03 补齐模块内建索引、符号表及恢复材料，复核[离线候选](docs/results/PRE-J210.md)的依赖告警。
- [ ] T04 核实 23A355 的适用条件、外部设备依赖和恢复路径。当前受阻，[iPadOS 登录](docs/results/T04-J210-DOPAMINE.md)不能证明已进入 Linux。
- [ ] T07 完成恢复审查并获得对应授权后，记录 J210 原生启动与控制台结果。未满足条件时不写入设备。

## 两个独立里程碑

- [ ] M1 从 Mac 经 USB 网络登录 J210 上的原生 Linux，记录机型、内核、用户空间、断开与重连结果。单独记录拔插后是否恢复。
- [ ] M2 在 iPad 内屏运行 Debian 13 ARM64 + XFCE，验证命令输入和窗口刷新，记录分辨率、渲染器和输入来源。软件渲染可用于此项。

## 后续专项

- [ ] T08 按[图形复核](docs/results/J210-GRAPHICS-FEASIBILITY.md)和[总计划](iPhoneDock.md)对比 CPU 与 GPU。分别测内屏、桌面合成、应用、内存、持续负载及温控。
- [ ] T08 在安全条件下独立验证供电、存储和冷启动。写入或更改分区另行确认。
- [ ] T09 区分独立外屏、镜像与远程显示。能独立显示后再推进 T05 内屏键盘和触摸板，T06 底座与打印暂缓。
- [ ] T10 分批核验外设、网络、音频、休眠、编解码、前后摄像头及连续办公。

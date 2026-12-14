# T04 · J210 越狱 SSH 与免板引导核对

2026-12-14 · macOS arm64 · [引导审查](T04-J210.md) · [真机识别](T02-J210.md) · [任务](../../TASKS.md)

**越狱环境已实测。免板原生 Linux 引导仍未成立。** 本轮经 USB 登录当前 iPadOS，只读核对 Dopamine 环境，未进入 DFU，未重启，未安装软件，未改分区。

## 越狱与 SSH

| 核查项 | 结果 |
|---|---|
| 机型与系统 | iPad11,1，Darwin 内核标识 T8020 / iPad11,1，iPadOS 26.0.1（23A355） |
| 越狱工具 | Dopamine，basebin 版本 3.0.13，无根布局 `/var/jb` |
| 包管理器 | Sileo 2.5.1，Zebra 1.1.37 |
| USB SSH | 端口 22 与 2222 返回 `OpenSSH_9.7`；端口 44 拒绝连接 |
| 软件包 | openssh-server 9.7p1-1 |
| 登录 | `mobile` 密码登录成功，断开后再次登录成功。`root` 使用同一密码被拒绝 |
| 权限 | 登录用户为 mobile。`sudo` 可用同一密码提升到 uid 0 |
| 当前内核 | Darwin Kernel 25.0.0，xnu-12377.2.9~1，不是 Linux |

主机缺少 `iproxy`，改用本机回环转发连接 usbmux。原始输出留在忽略目录。记录排除设备序列号、主机名、密码和信任缓存内容。

这次登录的是越狱后的 iPadOS SSH，不能记为 M1。

## 免板引导

| 路径 | 本轮观察 | 判定 |
|---|---|---|
| Dopamine 系统内环境 | 已确认越狱、OpenSSH、libjailbreak 与 libkrw。软件包列表和常见路径中未见 kexec、kloader、kDFU、m1n1 或 Pongo | 越狱成功不能交接 Linux |
| 固定 Orchard 入口 | J210 仍为 `custom-dfu-recovery`，entries 为 `usbliter8` | 所选启动链仍依赖外部板 |
| 当前公开资料 | 上游 J210 页面仍列 usbliter8，设备页标记 should install, untested | 不能把安装声明写成已启动 |
| 冷启动 | Dopamine 为半不完美越狱，重启后需重新激活。本次未做断电试验 | 免电脑、免引导板冷启动未通过 |

系统内权限可用于后续只读审计。把 Linux 文件写入存储、改分区或进入 DFU，都不能在缺少加载器交接时变成免板启动。下一步若继续系统内研究，仍只做只读代码与恢复条件核对。任何 DFU、刷写或持久修改都需要单独授权。

## 进入系统后的再核对

2026-12-14 再次以 `mobile` 登录，系统仍为 26.0.1（23A355），Dopamine 仍为 3.0.13。常见路径和软件源缓存中仍无 kexec、kloader、kDFU、m1n1 或 Pongo。`auto-boot` 为 true，`boot-args` 为空。根文件系统保持只读密封。preboot 中按名称检索到的是终端描述文件，不是 Linux 加载器。未进入 DFU，未重启，未安装软件。

进入越狱系统解决的是当前会话里的权限和文件访问。它不能代替 A12 启动链里的引导板入口。对照资料如下。

| 路径 | 公开证据 | 对本机的含义 |
|---|---|---|
| 从越狱 iOS 用 kloader 进入 kDFU | Orchard 把这条路用于 iPhone 5 等 32 位设备。Cascadia 在 iPad mini 1 上可用主屏幕应用启动 Linux | 代际不同，不能套到 J210 |
| A12 已报告的 Linux 启动 | Cascadia 的 XR / iPad 8、badapple 的 XS Max / XR 都从 DFU 经 usbliter8 进入 | 同芯片参考仍依赖引导板 |
| 电脑单独完成 A12 入口 | usbliter8 说明普通电脑 USB 栈发不出所需的底层包序，因此用 RP2350 | 仅用这台 Mac 直连，不能代替该入口 |
| germin8 | 可在无电脑时由 RP2350 引导部分 A12 手机 | 仍需要引导板，且公开目标不是 mini 5 |
| Cascadia 对 mini 5 的说明 | 列为后续机型，并写明启动需要额外硬件 | 与本机免板目标不符 |
| Dopamine 的 kexec 原语 | 用于在当前 iOS 内核里执行代码 | 不能把它当成切换到 Linux 内核 |

因此，“已经进去”仍不能直接引导原生 Linux。若以后研究系统内交接，需要单独的加载器设计和授权，不能靠现有越狱工具自动完成。

## 结论

- 越狱工具、SSH 账号和登录条件已核实，见上表。
- 免板引导：当前没有可执行且已验证的方案。进入越狱系统后再次核对，结论不变。
- M1、M2 和独立冷启动保持待验收。

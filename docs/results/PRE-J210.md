# v0.3.3 · J210 到板前检查

2026-12-15 · Apple Silicon Mac · 未连接或写入设备。仍需实测板型、USB 接线、原生内核、USB 网卡与 Linux SSH。禁止将 VM 结果计入 M1。此前的[恢复审计](T04-J210.md)保留原版记录，串口权限和候选摘要以本文为准。

## PRE-01 · 普通开发板编译检查

参考板为 Pico 2，第三方板的 LED、Flash 和 USB 走线未确认。已编译 Cortex-M33 目标文件，并链接 LED 与 USB CDC 两个普通示例。picotool 从两个 UF2 文件中读到 RP2350，串口样例包含 USB 标准输入输出。未烧录，尚未实测。

Mac 使用 Ninja 1.13.2、picotool 2.3.0、arm-none-eabi-gcc 16.2.0。Homebrew 下载超时后通过校验过的缓存完成安装，依赖 xz 和 zstd 随之升级。GCC 缺少 libc，采用 [Alpine Newlib](https://dl-cdn.alpinelinux.org/alpine/edge/community/aarch64/newlib-arm-none-eabi-4.6.0.20260123-r0.apk) 的目标库。两镜像摘要一致，放入 build/pre/newlib.apk 后从仓库根运行 sh tools/preflight/newlib.sh 校验并提取。首次覆盖 CMake 标志导致架构宏丢失，恢复 SDK 的 M33 标志后编译通过。样例位于 build/pre/examples，仅留本机。

- [Pico SDK 2.2.0](https://github.com/raspberrypi/pico-sdk/tree/2.2.0) 位于忽略目录 build/pre/pico-sdk-2.2.0。可用 PICO_SDK_PATH 覆盖。
- [TinyUSB](https://github.com/hathach/tinyusb/tree/86ad6e56c1700e85f1c5678607a762cfe3aa2f47) 按 SDK 子模块版本放入 lib/tinyusb。Git 拉取超时后使用源码归档。
- 本次下载的 SDK 与 TinyUSB 压缩包 SHA-256 分别为 dbd8db79015aced4ef35cbaa88051b0d451775010d20202e1c7d2bee69c25b35 和 9f43fd2a745e2543a42ac79b99774c24155e6ef1e0d2ae3cb16ed4ffacf5c517。

## PRE-02、03、06 · USB 与离线报告

在仓库根目录运行。第一条只读观察一分钟，第二条复用本机已有构建缓存和 VM 启动器。两条都不会登录目标设备、修改路由或启动常驻服务。单元测试不依赖硬件。

```sh
/usr/bin/python3 tools/preflight/report.py --seconds 60
/usr/bin/python3 tools/preflight/report.py --verify
/usr/bin/python3 tools/preflight/test.py
sh tools/preflight/board.sh
```

报告保存在 build/pre/reports，按时间分文件，仅记录工具状态、结果与设备计数变化。Raspberry Pi 厂商计数不等于板型确认。WAIT_USB_IDENTITY 表示尚未唯一识别目标。BLOCK_ROUTE 和 BLOCK_ADDRESS 表示网卡归属或地址不符。USB_ROUTE_ONLY 仅说明 IORegistry 中目标设备下的唯一网卡、到目标的路由和本机地址一致。设备描述可仿冒，真实身份仍需独立校验。每秒采样可能漏掉短暂断连和同计数替换。

## PRE-04、05 · 恢复环境与回归

从根目录执行 sh tools/preflight/regress.sh，需 [ARM64 实验环境](T03-J210-LAB.md) 的本地离线缓存。脚本生成临时客户端密钥，分别构建带公钥和无公钥的候选，结束时清理测试密钥。构建脚本已修正子目录下的审计路径。

默认不提供串口命令行，未指定公钥时禁用 SSH。可选 J210_PUBLIC_KEY 仅接受绝对路径指向的单条 Ed25519 公钥，过滤注释并拒绝多行、选项和错误类型。带密钥验证时应使用同一环境变量。私钥不得进入构建目录。默认包 1450083 字节，SHA-256 为 ebf5094c6a7e9e4836512557314373162b50e13accfd2ce75962c4f7f42346cf。

两种候选均通过内容核对及错误机型拒绝。独立 Alpine ARM64 无外网回环实验验证错误密钥被拒、正确登录、服务停止后连接被拒、重启后再次登录。内核及 150 个模块、设备树、21 项证据和候选 ELF 16 KiB 偏移校验通过。未执行真实 J210 USB 分支，尚未证明串口输出、硬件通信或原生登录。

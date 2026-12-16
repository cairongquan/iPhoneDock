# J210 桌面准备复核 · 2026-12-16

Mac 上运行两套隔离实验。没有操作 iPad 或开发板，M1 和 M2 仍未验收。

| 实验 | 结果 | 范围 |
|---|---|---|
| ARM64 SSH 回环 | 错误公钥被拒，首次登录和服务重启后再次登录成功 | 仅虚拟机本地回环，没有经过 USB |
| Debian 13.8 + XFCE 4.20.1 | 两次启动均可输入，OpenGL 两帧内容不同 | 1280×800 Xvfb，Mesa llvmpipe，无 GPU 渲染节点 |
| ELF 静态检查 | 第二次启动检查 1120 个 ARM64 文件，0 项告警 | 虚拟机为 4 KiB 页，目标内核配置为 16 KiB，未进行 16 KiB 运行测试 |

仅扫描 /usr/bin、/usr/lib/aarch64-linux-gnu、/usr/libexec 中非符号链接的 ARM64 ELF 可执行文件和动态对象。逐个检查非空 PT_LOAD 段的文件偏移与虚拟地址模 16384 是否相同、声明对齐是否至少 16384。低对齐只提示复核。不能据此认定所有依赖、内存映射或图形驱动兼容。日志有无障碍总线和终端会话管理器警告，输入和画面测试仍通过。

## 复现

预先准备[虚拟机缓存](v0.3.4/README.md)。桌面测试需要来宾机 Python 3。运行结果位于本地 build/v034/trial/console.log 与 desktop.png，下一次运行会覆盖。检查输出 LAB_ELF_16K 和 LAB_ELF_REVIEW，告警不会阻止后续图形测试。

~~~sh
/usr/bin/python3 tools/desktop/test_elf_pages.py
(cd build/v031 && /usr/bin/python3 ../../tools/arm64-lab/run.py lab)
bash tools/desktop/run.sh
~~~

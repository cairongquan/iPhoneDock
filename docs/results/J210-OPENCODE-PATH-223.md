# J210 OpenCode 命令入口 · 2026-12-21

- 日期、负责人、任务和驱动编号：2026-12-21。机主报告 OpenCode 打不开，提示未找到命令。不对应新的驱动验收编号。
- 设备代号、系统版本、测试平台和上游提交：J210 / iPad11,1。实机 Debian，内核 `7.3.0-rc1-orchard-apple-16k`。项目 v0.3.8。
- 变更变量、构建配置、产物校验值：不重新下载 OpenCode。只补桌面终端的命令入口。
- 前置条件、供电、温度、恢复路径：USB SSH 可用。不进 DFU，不改扬声器。
- 复现步骤及对照组：对照登录 shell 和桌面终端 PATH。安装后登录 shell 能找到命令，桌面终端不能。
- 预期与实际、重复次数、失败点：预期桌面输入 `opencode` 能启动。修复前桌面终端 PATH 不含用户目录。修复后同一 PATH 能找到命令并报出 `v2.6.6`。
- 脱敏证据、恢复结果及遗留问题：原始摘录在忽略目录 `diagnostics/j210-install/223-opencode-path.log`。`.bashrc` 备份在设备 `~/.local/state/iphonedock/before-opencode-path-223`。
- 结论（未测 / 部分通过 / 通过 / 失败）、下次行动：命令入口通过。OpenCode 账户登录和实际编程会话仍未测。扬声器 P0 仍优先。

## 原因

第 221 轮把 OpenCode 装到用户目录 `~/.local/bin`。登录 shell 会读 `~/.profile`，所以 SSH 检查能找到命令。iPad 桌面上的 XFCE 终端是交互式非登录 shell，只读 `~/.bashrc`，当时 PATH 只有系统目录。因此机主在桌面终端输入 `opencode` 会提示未找到命令。程序本身还在。

## 本轮变更

在 `~/.bashrc` 中加入 `~/.local/bin`。同时把 `/usr/local/bin/opencode` 链接到已安装的程序，这样已经打开的桌面终端也能直接找到命令。

## 实测

用桌面终端当前 PATH 执行 `opencode --version`，得到 `v2.6.6`。新开的交互 shell 也能找到命令。随后在内屏打开了标题为 OpenCode 的窗口。账户登录未测。

## 用法

在桌面终端直接输入 `opencode`。如果旧终端仍提示未找到，再输入一次即可。

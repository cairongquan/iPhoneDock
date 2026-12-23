# 第 278–279 轮 · 写入独立 USB Host 启动项

2026-12-23 · Cursor · J210 实机 Wi-Fi SSH · 第 12 项不提升。机主先确认写入独立启动项，随后说明 iPad 与本机已在同一网络并要求重试。未进 DFU，未启动测试树，未改角色切换，未启用配件供电或 Tristar。未保存地址、主机密钥、分区标识或凭据。

## 第 278 轮 · 确认后首次只读核对

USB 未见 Debian 网卡。本机记录的 Wi-Fi 地址可 ping，但 SSH 主机密钥与本地记录不一致。按只读原则停止，未改 `known_hosts`，未写入 `/boot`。该轮在交接前中断。

## 第 279 轮 · 同一网络下重试并安装

Wi-Fi SSH 恢复。机型 `apple,j210`，内核 `7.3.0-rc1-orchard-apple-16k`，主机密钥与本机记录一致。USB 网卡仍不可用。`/boot` 需管理员权限读取。

安装前：

- 默认项仍是 `debian-22a31a18-*`
- 日常树 `/boot/j210-gpu-dma/t8020-j210.dtb` 哈希为 `b1dd31b5895b9987287918848c047ddaacc849dad07fb25b9324ad4234b94191`
- 尚无 `j210-usb-host-dtb` 目录或启动项
- 当前运行树仍是本次开机状态，运行期主机模块已加载。这不代表新启动项已引导

本地重建专用 DTB 后，先把文件放到用户目录。第一次 `--check` 因 `sudo cd` 失败，未改 `/boot`。改为管理员 shell 后，`--check` 和 `--install` 通过。用户目录临时文件已删除。

安装后回读：

| 项 | 结果 |
|---|---|
| 新树 `/boot/j210-usb-host-dtb/t8020-j210.dtb` | 62946 字节，`93966525a7df2337b3504f74d1f11c457ebbe8a7fdc5717638c918e25013f15a` |
| 新树节点 | EHCI/OHCI `okay`，`usbdev` `disabled`，PCIe `okay` |
| 新启动项 | 只改标题和设备树路径，内核、initrd、参数与 `j210-gpu-dma` 相同 |
| 日常树与原启动项 | 哈希不变 |
| 默认项 | 不变 |
| 当前会话 | 仍在线，未重启 |

`./iphonedock_test.sh usb-host-dtb` 仍只做离线核对，不启动。内存启动要另获 DFU 确认。测试树会禁用 `usbdev`，起来后 USB SSH 不可用，观察走 Wi-Fi SSH。回退入口仍是 `j210-gpu-dma`。

## 结论分层

- **启动项写入通过**：独立项已安装并回读。
- **实机引导未做**：根 Hub 未验证。
- 第 278 轮主机密钥不一致已在第 279 轮消失，原因未另查。

## 复核

```sh
node tools/check.mjs
git diff --check
sh tools/peripherals/build-j210-usb-host-dtb.sh
```

# 第 288 轮 · 准备 client 选择内核

2026-12-23 · Cursor · J210 实机与本机构建 · 第 12 项不提升。机主要求连续做到必须用新内核启动命令重启为止。本轮准备独立内核和延迟主机树，并写入独立启动项。未进 DFU，未启动新内核。未保存地址、序列号或凭据。原始日志留在本机忽略目录 `diagnostics/288/`。

当前会话仍是第 280 轮测试树。路由、供电和握手保持第 287 轮状态。G903 仍未枚举。

## 授权与边界

独立启动项会改 `/boot`，但不改默认项和日常内核。恢复路径：DFU 后改用 `j210-gpu-dma`。测试树禁用 `usbdev`，起来后 USB SSH 不可用，观察走 Wi-Fi SSH。未绕过电池和温度保护。

## 产物

固定内核没有 T8020 client 选择接口。本轮在设备上按运行源码树加入受控入口：默认仍为 1，只接受 1 或 4，不写 3。主机控制器已绑定则拒绝改 client。补丁见 [j210-usbcomplex-client.patch](../../tools/peripherals/patches/j210-usbcomplex-client.patch)。内核在设备上用 gcc 14.2 重编，版本串保持 `7.3.0-rc1-orchard-apple-16k`。

延迟主机树由日常 `j210-gpu-dma` 覆盖生成，只禁用 `usbdev`，不发布 EHCI/OHCI。

| 项 | 字节 | SHA-256 |
|---|---|---|
| 新内核 `/boot/j210-usb-client/linux` | 8222580 | `356fd4169614681e83d69b039fdaa676a5e9065e3c3e26aab9382ab39c801795` |
| 新树 `/boot/j210-usb-client/t8020-j210.dtb` | 62328 | `58d13155768c81e3bc1c1de40675535dfc02b49bcda3faa76541a41a71974a4d` |
| 启动项 `j210-usb-client.conf` | | `29171bf5211170135926cbd743849307a3737acd5b488062dc4c2ca5d2724ce8` |
| 默认 `loader.conf` | | `83aae1b1c238ebf999125b533ef169d396a20ffbc8da5e4e28522549f8065b87` |
| 日常内核 | | `2638a4b529081ac36dd94c3a38679e05ef580ce803e1848f73f7f6c043685c07` |
| 日常树 | | `b1dd31b5895b9987287918848c047ddaacc849dad07fb25b9324ad4234b94191` |

默认项仍是 `debian-22a31a18-*`。`j210-gpu-dma` 和 `j210-usb-host-dtb` 未改。

重启后要用的模块已按新内核树重编，版本魔术匹配：

| 模块 | SHA-256 |
|---|---|
| `j210-acc-pwr.ko` | `0b58bb93c0fc09da77737a3d5ebdfa314dc1e242ff2bf4ec715d8965a80a5e18` |
| `j210-i2c3-enable.ko` | `303e29bf48759b2ab31bc63028c68b5f7549696b866f39ab73f3fb3b7e42c086` |
| `j210-usb-host-nodes.ko` | 第 288 轮为 `8c8742ba3b2571fb3135dcb50a2a271258d71ea82247d2fcef6c78a1e75b6025`。第 289 轮改正 client 路径后重编，见该轮报告 |

主机节点模块现在要求 client 已是 4，否则拒绝加载。该模块本轮未加载。

## 失败尝试

- 第一次写入启动项时，远端引号把脚本拆坏，留下空的 `j210-usb-client.conf`。确认文件长度为 0 后删除，再按脚本重写并回读。
- 重编节点模块时误在暂存目录执行 `make clean`，删掉了暂存的 `.ko` 和 DTB。已从 `/boot` 恢复 DTB，并在独立目录重编三个模块。`/boot` 产物哈希未变。

## 本轮未做

- 未进 DFU，未启动新内核。
- 未改 client，未发布 EHCI/OHCI。
- 未提升第 12 项。

## 结论分层

- **独立启动项写入通过**：新内核和延迟主机树已回读。默认项和日常树未变。
- **新内核启动未测**。根 Hub 和下游枚举都未验证。第 12 项不提升。
- 下一步需机主进入 DFU，再用 `./iphonedock_test.sh usb-client` 内存启动。

## 复核

```sh
node tools/check.mjs
git diff --check
sh tools/launch/test.sh
sh tools/peripherals/build-j210-usb-client-dtb.sh
```

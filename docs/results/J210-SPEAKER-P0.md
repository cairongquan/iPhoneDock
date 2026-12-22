# J210 内置扬声器 P0 · 2026-12-20

离线核对固定 J210 ADT 和本机忽略目录中的 22G100 kernelcache，并经 Wi-Fi SSH 只读复查已启动的 Debian。沿用[上轮](J210-SPEAKER-FRAMES.md)边界：不启用 I²C2，不切换复位，不扫描总线，不写校准，不播放。内放未通过。

## 驱动与寄存器

公开渠道没有 MAX98728 数据手册。Analog Devices 产品页拒绝访问。OrchardLinux/linux 固定对照提交的编解码器构建列表仍只有 MAX98721 和 MAX9877，没有 MAX98728。MAX98721、MAX98723 和 iPad 8 MAX98357 的寄存器宽度、记录长度和时隙都不能套到 J210。

22G100 `kernelcache.release.ipad11` 是未加密 IM4P，SHA256 `9fc86d0adf764582c3e798ff0a3ff9c3b78c9194934e13e73ef17810bda35b37`。本机 LZFSE 解开后可见 fileset 项 `com.apple.driver.AppleMAX98728Amp`。压缩包和载荷都不入库。该 kext 读取 `tdm-config`、`path-config`、`bde-config`、`speaker-config`、`speaker-calib`，并支持可选的 `adc-config`、`dout-config` 和 `enable-glitch-filter`。`speaker-config` 按每功放 20 字节检查长度。I²C 在功放启用时使用 16 位寄存器地址和 8 位数据，并出现 `0x500`、`0x501`、`0x600` 这类超过 8 位的地址。这与 MAX98721 的 8 位映射和 MAX98723 的 MAX98927 映射都不同。中断日志读取三枚状态寄存器。本文不给出上电、开增益或取消静音的写入顺序。

## TDM 与时钟

左节点 `tdm-config` 为 12 字节，首字节和第九字节都是 4。无 `dout-config` 时，kext 取每条 20 字节 `speaker-config` 的第 18 字节做 `1 << slot`，写入同一选择寄存器。J210 左记录该字节为 0，右记录为 1，因此离线候选是左槽 0、右槽 1。`audio-data` 记录里相邻字段为 3 和 15，可分别读成槽数减一和位宽减一，但仍只是候选。MCA1 使用 NCO 通道 1，路由 aud2 到 pin1，SIO 发送端点 44。ADT 没有给出 BCLK 比率。iPad 8 的 8×16 时隙和 128 倍 bit clock、iPhone XR 的 250 倍，都不能当作 J210 时钟。

## 复位、校准、限幅和反馈

功放复位 GPIO 207，标志 `0x10001`，与触摸复位 GPIO 27 相同。本仓库触摸叠加层把同类标志写成 `GPIO_ACTIVE_LOW`。耳机 codec 复位标志是 `1`，不能拿来推断功放极性。实机没有 gpio debugfs，GPIO 207 电平未测。校准 29 字节，EQ 指向 `syscfg/SpEQ`，本文不记录校准值。`speaker-protection` 为 1。`bde-config` 为两段相同的 32 字节记录，kext 按功放写入限幅相关寄存器。`path-config` 16 字节。维修目录称 MAX98728B 带电压电流检测，但 Linux 没有对应反馈、限幅或 Apple 保护实现。[t8020-speakers](https://github.com/OrchardLinux/linux/blob/189dc4e4c75b911aa3a927b86d360fd8c15bf166/sound/soc/apple/t8020-speakers.c) 在缺少保护时拒绝绑定，除非设置 `unsafe_speakers`。本轮不设置该参数。

## 设备树、驱动和实机

[禁用拓扑](../../tools/peripherals/j210-speaker-lab.dtso)仍无 compatible、增益、复位写入或 codec 配置。新增[离线审计](../../tools/peripherals/j210-max98728-audit.py)。因保护、公开寄存器定义和 Linux 反馈路径都未满足，本轮不增加可绑定的 J210 声卡或 MAX98728 驱动。

实机 `apple,j210`，内核 `7.3.0-rc1-orchard-apple-16k`。ALSA 无声卡，I²C2 为 disabled，I²C 设备列表空，无 MAX98728 模块别名。MCA 与 SIO 已加载。空闲温度约为电池 26.0 °C、性能核 30.1 °C、能效核 28.5 °C。未播放，因此没有发热或失真结论。证据在忽略目录 `diagnostics/j210-install/218-speaker.log`。

复核：`sh tools/peripherals/test-max98728.sh`、`/usr/bin/python3 -B tools/full/test_full.py`、`node tools/check.mjs`、`git diff --check`。下一步先把 16 位寄存器语义、BCLK、复位实测和 Linux 侧限幅及电压电流保护做成可验证条件，再考虑绑定和低音量左右声道出声。

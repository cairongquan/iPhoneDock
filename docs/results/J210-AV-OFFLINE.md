# J210 音量与 GPU 离线复核 · 2026-12-18

机主反馈音量键按下有提示，播放视频无声。此次只查已有源码、Apple 22G100 设备树、Wi-Fi 供电测试 DTB 及过往测量。未接机、未播放测试音、未修改系统。以下沿用[音频报告](J210-AV.md)与[图形报告](J210-GRAPHICS-FEASIBILITY.md)的测试边界。

## 声音

tools/desktop/tablet/j210-keys 在 pactl 没有返回非 auto_null 输出时显示提示，连不上声音服务也可能进入该分支。上次实测 ALSA 无卡且只有 auto_null，优先查内核声卡和输出路由。再次接机时先比对 /proc/asound/cards、aplay -l、pactl info、pactl list short sinks 和默认输出。真实输出出现后再检查程序流、静音和音量。桌面音量脚本仅判断任意非空输出，未验证默认输出一定可用。

| 线索 | 内置扬声器 | 有线耳机候选 |
|---|---|---|
| 控制 | I²C 2，MAX98728，左 0x3a、右 0x39 | I²C 3，CS42L83，0x48 |
| 复位及中断 | 左节点 GPIO 207、209 | GPIO 133、73 |
| 数据 | MCA1a，SIO 发送候选 0x2c | MCA4a，SIO 发送候选 0x38 |

用 tools/peripherals/j210-board.py 的 load 读取固定 Apple 树。两个控制器的 interrupt-parent 均为 gpio。左节点 speaker1 指向右节点。复核 mca1/mca1a 与 mca4/mca4a 的 dma-parent 均指向 sio/iop-sio-nub/sio-dma，dma-channels 各有四个 32 字节记录。发送方向按 T8020 参考树推定，未测极性与时隙。J210 的 0x2c、0x21 记录中两项为 0xc0、0x60，与 iPad 8 的 0x180、0xcc 不同。不可直接复制。

用 fdtget 检查 build/touch/j210-wifi-power.dtb 的 __symbols__ 对应节点。i2c2、i2c3、sio 均 disabled，mca 缺 dmas。当前内核配置有 CS42L83、MCA、SIO DMA、MAX98721，未确认 MAX98728 驱动。优先评估耳机单独出声以验证共享音频链，再独立验证双功放的保护、时钟与时隙。未写功放或校准。参考 [CS42L83 驱动](https://github.com/torvalds/linux/blob/master/sound/soc/codecs/cs42l83-i2c.c)。

## 图形

同一静态 DTB 中 gfx_asc 和 gfx_asc_mbox 均 disabled，内核配置 DRM_AGX=m。缓存的 Orchard J210 boot.json 没有 GFX 项，N841 和 J171a 有。当前 AGX 驱动识别 20G81 与 21B91 的固件接口，不能根据压缩包存在同名文件推断兼容。运行时设备树可能经过修改，需查实时节点、固件识别日志、/dev/dri/renderD* 和实际桌面 GL 渲染器。视频硬解单独核验。未把虚拟机 llvmpipe 测量当成真机结果。

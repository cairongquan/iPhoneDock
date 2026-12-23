// SPDX-License-Identifier: GPL-2.0
/* Read-only J210 dock VBUS voltage key. Does not write SMC keys. */
#include <linux/module.h>
#include <linux/of.h>
#include <linux/of_platform.h>
#include <linux/platform_device.h>
#include <linux/mfd/macsmc.h>

static int __init j210_smc_vbus_init(void)
{
	struct device_node *np;
	struct platform_device *pdev;
	struct apple_smc *smc;
	struct apple_smc_key_info info = {};
	u8 buf[8] = {};
	int ret, n;

	if (!of_machine_is_compatible("apple,j210"))
		return -ENODEV;
	np = of_find_node_by_path("/soc/smc@23e400000");
	if (!np)
		return -ENODEV;
	pdev = of_find_device_by_node(np);
	of_node_put(np);
	if (!pdev)
		return -ENODEV;
	smc = platform_get_drvdata(pdev);
	if (!smc) {
		put_device(&pdev->dev);
		return -ENODEV;
	}

	ret = apple_smc_get_key_info(smc, SMC_KEY(VQ0u), &info);
	pr_info("j210_smc_vbus: VQ0u info=%d type=%p4ch size=%u flags=0x%x\n",
		ret, &info.type_code, info.size, info.flags);
	if (!ret && info.size) {
		n = info.size > sizeof(buf) ? sizeof(buf) : info.size;
		ret = apple_smc_read(smc, SMC_KEY(VQ0u), buf, n);
		pr_info("j210_smc_vbus: VQ0u read=%d %02x %02x %02x %02x %02x %02x %02x %02x\n",
			ret, buf[0], buf[1], buf[2], buf[3], buf[4], buf[5], buf[6], buf[7]);
	}

	ret = apple_smc_get_key_info(smc, SMC_KEY(aDVB), &info);
	pr_info("j210_smc_vbus: aDVB info=%d type=%p4ch size=%u flags=0x%x\n",
		ret, &info.type_code, info.size, info.flags);
	if (!ret && info.size) {
		n = info.size > sizeof(buf) ? sizeof(buf) : info.size;
		ret = apple_smc_read(smc, SMC_KEY(aDVB), buf, n);
		pr_info("j210_smc_vbus: aDVB read=%d b0=%02x b1=%02x b2=%02x b3=%02x\n",
			ret, buf[0], buf[1], buf[2], buf[3]);
	}

	put_device(&pdev->dev);
	return 0;
}

static void __exit j210_smc_vbus_exit(void)
{
}

module_init(j210_smc_vbus_init);
module_exit(j210_smc_vbus_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("J210 read-only VBUS SMC probe");

// SPDX-License-Identifier: GPL-2.0
/*
 * J210 accessory power via SMC rLD6 function codes from the dock ADT.
 * Load does not change power. Write "on" or "off" to /sys/kernel/j210_acc_pwr/control.
 * Unload turns accessory power off.
 */
#include <linux/kobject.h>
#include <linux/module.h>
#include <linux/mutex.h>
#include <linux/of.h>
#include <linux/of_platform.h>
#include <linux/platform_device.h>
#include <linux/mfd/macsmc.h>
#include <linux/sysfs.h>

#define SMC_PATH "/soc/smc@23e400000"

#define ACC_PWR_ON		0x00000001
#define ACC_PWR_OFF		0x00000000
#define ACC_SW_ON		0x05000001
#define ACC_SW_OFF		0x05000000
#define ACC_SLEEP_ON		0x05020001
#define ACC_SLEEP_OFF		0x05020000
#define ACC_BM3_ON		0x05010001
#define ACC_BM3_OFF		0x05010000

static DEFINE_MUTEX(acc_lock);
static struct apple_smc *acc_smc;
static struct platform_device *acc_pdev;
static struct kobject *acc_kobj;
static bool acc_on;
static int last_pwr = -ENODEV;
static int last_sw = -ENODEV;
static int last_sleep = -ENODEV;
static int last_bm3 = -ENODEV;
static bool bm3_on;
static u32 last_cmd;

static int write_rld6(u32 val)
{
	last_cmd = val;
	return apple_smc_write(acc_smc, SMC_KEY(rLD6), &val, sizeof(val));
}

static int acc_power_off_locked(void)
{
	int ret_sleep, ret_sw, ret_pwr;

	last_bm3 = write_rld6(ACC_BM3_OFF);
	ret_sleep = write_rld6(ACC_SLEEP_OFF);
	ret_sw = write_rld6(ACC_SW_OFF);
	ret_pwr = write_rld6(ACC_PWR_OFF);
	last_sleep = ret_sleep;
	last_sw = ret_sw;
	last_pwr = ret_pwr;
	if (!last_bm3)
		bm3_on = false;
	if (!ret_sleep && !ret_sw && !ret_pwr)
		acc_on = false;
	if (last_bm3)
		return last_bm3;
	if (ret_sleep)
		return ret_sleep;
	if (ret_sw)
		return ret_sw;
	return ret_pwr;
}

static int acc_power_on_locked(void)
{
	int ret;

	ret = write_rld6(ACC_PWR_ON);
	last_pwr = ret;
	if (ret)
		return ret;
	ret = write_rld6(ACC_SW_ON);
	last_sw = ret;
	if (ret) {
		write_rld6(ACC_PWR_OFF);
		return ret;
	}
	ret = write_rld6(ACC_SLEEP_ON);
	last_sleep = ret;
	if (ret) {
		write_rld6(ACC_SW_OFF);
		write_rld6(ACC_PWR_OFF);
		return ret;
	}
	acc_on = true;
	return 0;
}

static ssize_t control_show(struct kobject *kobj, struct kobj_attribute *attr, char *buf)
{
	return sysfs_emit(buf, "on=%d bm3=%d pwr=%d sw=%d sleep=%d bm3ret=%d last=0x%08x\n",
			  acc_on, bm3_on, last_pwr, last_sw, last_sleep, last_bm3, last_cmd);
}

static ssize_t control_store(struct kobject *kobj, struct kobj_attribute *attr,
			     const char *buf, size_t count)
{
	int ret = 0;

	mutex_lock(&acc_lock);
	if (sysfs_streq(buf, "on"))
		ret = acc_power_on_locked();
	else if (sysfs_streq(buf, "off"))
		ret = acc_power_off_locked();
	else if (sysfs_streq(buf, "bm3")) {
		last_bm3 = write_rld6(ACC_BM3_ON);
		ret = last_bm3;
		if (!ret)
			bm3_on = true;
	} else if (sysfs_streq(buf, "bm3off")) {
		last_bm3 = write_rld6(ACC_BM3_OFF);
		ret = last_bm3;
		if (!ret)
			bm3_on = false;
	} else
		ret = -EINVAL;
	mutex_unlock(&acc_lock);
	return ret ? ret : count;
}

static struct kobj_attribute control_attr = __ATTR(control, 0644, control_show, control_store);

static ssize_t status_show(struct kobject *kobj, struct kobj_attribute *attr, char *buf)
{
	struct apple_smc_key_info info = {};
	int ret;

	ret = apple_smc_get_key_info(acc_smc, SMC_KEY(rLD6), &info);
	return sysfs_emit(buf,
			  "key=rLD6 info=%d type=%c%c%c%c size=%u flags=0x%x function=%d writable=%d on=%d\n",
			  ret,
			  (info.type_code >> 24) & 0xff, (info.type_code >> 16) & 0xff,
			  (info.type_code >> 8) & 0xff, info.type_code & 0xff,
			  info.size, info.flags,
			  !!(info.flags & APPLE_SMC_FUNCTION),
			  !!(info.flags & APPLE_SMC_WRITABLE),
			  acc_on);
}

static struct kobj_attribute status_attr = __ATTR_RO(status);

static struct attribute *acc_attrs[] = {
	&control_attr.attr,
	&status_attr.attr,
	NULL,
};

static struct attribute_group acc_group = {
	.attrs = acc_attrs,
};

static int __init j210_acc_pwr_init(void)
{
	struct device_node *np;
	int ret;

	if (!of_machine_is_compatible("apple,j210"))
		return -ENODEV;
	np = of_find_node_by_path(SMC_PATH);
	if (!np)
		return -ENODEV;
	acc_pdev = of_find_device_by_node(np);
	of_node_put(np);
	if (!acc_pdev)
		return -ENODEV;
	acc_smc = platform_get_drvdata(acc_pdev);
	if (!acc_smc) {
		put_device(&acc_pdev->dev);
		acc_pdev = NULL;
		return -ENODEV;
	}

	acc_kobj = kobject_create_and_add("j210_acc_pwr", kernel_kobj);
	if (!acc_kobj) {
		put_device(&acc_pdev->dev);
		acc_pdev = NULL;
		return -ENOMEM;
	}
	ret = sysfs_create_group(acc_kobj, &acc_group);
	if (ret) {
		kobject_put(acc_kobj);
		acc_kobj = NULL;
		put_device(&acc_pdev->dev);
		acc_pdev = NULL;
		return ret;
	}
	pr_info("j210_acc_pwr: ready, power unchanged\n");
	return 0;
}

static void __exit j210_acc_pwr_exit(void)
{
	mutex_lock(&acc_lock);
	if (acc_smc)
		acc_power_off_locked();
	mutex_unlock(&acc_lock);
	if (acc_kobj) {
		sysfs_remove_group(acc_kobj, &acc_group);
		kobject_put(acc_kobj);
	}
	if (acc_pdev)
		put_device(&acc_pdev->dev);
}

module_init(j210_acc_pwr_init);
module_exit(j210_acc_pwr_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("J210 runtime accessory power via SMC rLD6");

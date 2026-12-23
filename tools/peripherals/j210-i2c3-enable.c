// SPDX-License-Identifier: GPL-2.0
/*
 * Enable J210 i2c3 at runtime so userspace can read Tristar.
 * Does not instantiate Tristar, write mux registers, or touch SMC rLD6.
 */
#include <linux/delay.h>
#include <linux/kobject.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/of_platform.h>
#include <linux/platform_device.h>

#define I2C3_PATH "/soc/i2c@23501c000"

static struct of_changeset changeset;
static bool changeset_ready;
static struct platform_device *i2c3_pdev;
static struct kobject *i2c3_kobj;

static int enable_i2c3(void)
{
	struct device_node *np, *parent;
	struct platform_device *bus;
	int ret, tries;

	np = of_find_node_by_path(I2C3_PATH);
	if (!np)
		return -ENODEV;
	parent = of_get_parent(np);
	if (!parent) {
		of_node_put(np);
		return -ENODEV;
	}
	bus = of_find_device_by_node(parent);
	of_node_put(parent);
	if (!bus) {
		of_node_put(np);
		return -ENODEV;
	}

	of_changeset_init(&changeset);
	changeset_ready = true;
	ret = of_changeset_update_prop_string(&changeset, np, "status", "okay");
	if (ret)
		goto fail;
	ret = of_changeset_apply(&changeset);
	if (ret)
		goto fail;

	i2c3_pdev = of_find_device_by_node(np);
	if (!i2c3_pdev)
		i2c3_pdev = of_platform_device_create(np, NULL, &bus->dev);
	if (!i2c3_pdev) {
		ret = -ENODEV;
		goto fail_applied;
	}

	for (tries = 0; tries < 50 && !i2c3_pdev->dev.driver; tries++)
		msleep(20);
	if (!i2c3_pdev->dev.driver) {
		pr_err("j210_i2c3: controller did not bind\n");
		ret = -ENODEV;
		goto fail_applied;
	}
	pr_info("j210_i2c3: bound %s\n", dev_name(&i2c3_pdev->dev));
	of_node_put(np);
	put_device(&bus->dev);
	return 0;

fail_applied:
	if (i2c3_pdev) {
		of_platform_device_destroy(&i2c3_pdev->dev, NULL);
		i2c3_pdev = NULL;
	}
	of_changeset_revert(&changeset);
fail:
	if (changeset_ready) {
		of_changeset_destroy(&changeset);
		changeset_ready = false;
	}
	put_device(&bus->dev);
	of_node_put(np);
	return ret;
}

static void disable_i2c3(void)
{
	if (i2c3_pdev) {
		of_platform_device_destroy(&i2c3_pdev->dev, NULL);
		i2c3_pdev = NULL;
	}
	if (changeset_ready) {
		of_changeset_revert(&changeset);
		of_changeset_destroy(&changeset);
		changeset_ready = false;
	}
}

static ssize_t status_show(struct kobject *kobj, struct kobj_attribute *attr,
			   char *buf)
{
	return sysfs_emit(buf, "i2c3=%s driver=%s\n",
			  i2c3_pdev ? "enabled" : "disabled",
			  (i2c3_pdev && i2c3_pdev->dev.driver) ?
			  i2c3_pdev->dev.driver->name : "none");
}

static struct kobj_attribute status_attr = __ATTR_RO(status);

static int __init j210_i2c3_init(void)
{
	int ret;

	if (!of_machine_is_compatible("apple,j210"))
		return -ENODEV;
	ret = enable_i2c3();
	if (ret)
		return ret;
	i2c3_kobj = kobject_create_and_add("j210_i2c3", kernel_kobj);
	if (!i2c3_kobj) {
		disable_i2c3();
		return -ENOMEM;
	}
	ret = sysfs_create_file(i2c3_kobj, &status_attr.attr);
	if (ret) {
		kobject_put(i2c3_kobj);
		disable_i2c3();
		return ret;
	}
	return 0;
}

static void __exit j210_i2c3_exit(void)
{
	kobject_put(i2c3_kobj);
	disable_i2c3();
}

module_init(j210_i2c3_init);
module_exit(j210_i2c3_exit);
MODULE_DESCRIPTION("J210 runtime i2c3 enable for Tristar read");
MODULE_LICENSE("GPL");

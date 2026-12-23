// SPDX-License-Identifier: GPL-2.0
/*
 * Runtime-add J210 uart7 (dock iAP UART). Does not send bytes, write SMC,
 * or change USB role. Unload removes the node.
 */
#include <linux/delay.h>
#include <linux/kobject.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/of_platform.h>
#include <linux/platform_device.h>

#define SOC_PATH "/soc"
#define UART7_NAME "serial@23521c000"

static struct of_changeset changeset;
static bool changeset_ready;
static struct platform_device *uart7_pdev;
static struct kobject *uart7_kobj;

static u32 of_phandle_of(const char *path)
{
	struct device_node *np = of_find_node_by_path(path);
	u32 handle = 0;

	if (!np)
		return 0;
	handle = np->phandle;
	of_node_put(np);
	return handle;
}

static int add_uart7(void)
{
	struct device_node *soc, *np;
	struct platform_device *bus;
	u32 clk, pd;
	u32 reg[4] = { 2, 0x3521c000, 0, 0x4000 };
	u32 irq[3] = { 0, 393, 4 };
	u32 clocks[2];
	int ret, tries;

	clk = of_phandle_of("/soc/clock-controller") ?
	      of_phandle_of("/soc/clock-controller") :
	      0;
	/* Live serial0 clocks phandle is resolved below if the alias path misses. */
	{
		struct device_node *serial0 = of_find_node_by_path("/soc/serial@235200000");

		if (serial0) {
			const __be32 *prop = of_get_property(serial0, "clocks", NULL);

			if (prop)
				clk = be32_to_cpup(prop);
			of_node_put(serial0);
		}
	}
	pd = of_phandle_of("/soc/power-management@23b000000/power-controller@80218");
	if (!clk || !pd)
		return -ENODEV;

	soc = of_find_node_by_path(SOC_PATH);
	if (!soc)
		return -ENODEV;
	bus = of_find_device_by_node(soc);
	if (!bus) {
		of_node_put(soc);
		return -ENODEV;
	}

	of_changeset_init(&changeset);
	changeset_ready = true;
	np = of_changeset_create_node(&changeset, soc, UART7_NAME);
	if (!np) {
		ret = -ENOMEM;
		goto fail;
	}
	clocks[0] = clk;
	clocks[1] = clk;

	ret = of_changeset_add_prop_string(&changeset, np, "name", "serial");
	if (ret)
		goto fail;
	ret = of_changeset_add_prop_string(&changeset, np, "compatible",
					   "apple,s5l-uart");
	if (ret)
		goto fail;
	ret = of_changeset_add_prop_u32_array(&changeset, np, "reg", reg, 4);
	if (ret)
		goto fail;
	ret = of_changeset_add_prop_u32(&changeset, np, "reg-io-width", 4);
	if (ret)
		goto fail;
	ret = of_changeset_add_prop_u32(&changeset, np, "interrupt-parent", 1);
	if (ret)
		goto fail;
	ret = of_changeset_add_prop_u32_array(&changeset, np, "interrupts", irq, 3);
	if (ret)
		goto fail;
	ret = of_changeset_add_prop_u32_array(&changeset, np, "clocks", clocks, 2);
	if (ret)
		goto fail;
	ret = of_changeset_add_prop_string_array(&changeset, np, "clock-names",
						 (const char *[]){ "uart", "clk_uart_baud0" },
						 2);
	if (ret)
		goto fail;
	ret = of_changeset_add_prop_u32(&changeset, np, "power-domains", pd);
	if (ret)
		goto fail;
	ret = of_changeset_add_prop_string(&changeset, np, "status", "okay");
	if (ret)
		goto fail;
	ret = of_changeset_apply(&changeset);
	if (ret)
		goto fail;

	uart7_pdev = of_find_device_by_node(np);
	if (!uart7_pdev)
		uart7_pdev = of_platform_device_create(np, NULL, &bus->dev);
	if (!uart7_pdev) {
		ret = -ENODEV;
		goto fail_applied;
	}
	for (tries = 0; tries < 50 && !uart7_pdev->dev.driver; tries++)
		msleep(20);
	if (!uart7_pdev->dev.driver) {
		pr_err("j210_uart7: controller did not bind\n");
		ret = -ENODEV;
		goto fail_applied;
	}
	pr_info("j210_uart7: bound %s\n", dev_name(&uart7_pdev->dev));
	put_device(&bus->dev);
	of_node_put(soc);
	return 0;

fail_applied:
	if (uart7_pdev) {
		of_platform_device_destroy(&uart7_pdev->dev, NULL);
		uart7_pdev = NULL;
	}
	of_changeset_revert(&changeset);
fail:
	if (changeset_ready) {
		of_changeset_destroy(&changeset);
		changeset_ready = false;
	}
	put_device(&bus->dev);
	of_node_put(soc);
	return ret;
}

static void remove_uart7(void)
{
	if (uart7_pdev) {
		of_platform_device_destroy(&uart7_pdev->dev, NULL);
		uart7_pdev = NULL;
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
	return sysfs_emit(buf, "uart7=%s driver=%s\n",
			  uart7_pdev ? "enabled" : "disabled",
			  (uart7_pdev && uart7_pdev->dev.driver) ?
			  uart7_pdev->dev.driver->name : "none");
}

static struct kobj_attribute status_attr = __ATTR_RO(status);

static int __init j210_uart7_init(void)
{
	int ret;

	if (!of_machine_is_compatible("apple,j210"))
		return -ENODEV;
	ret = add_uart7();
	if (ret)
		return ret;
	uart7_kobj = kobject_create_and_add("j210_uart7", kernel_kobj);
	if (!uart7_kobj) {
		remove_uart7();
		return -ENOMEM;
	}
	ret = sysfs_create_file(uart7_kobj, &status_attr.attr);
	if (ret) {
		kobject_put(uart7_kobj);
		remove_uart7();
		return ret;
	}
	return 0;
}

static void __exit j210_uart7_exit(void)
{
	kobject_put(uart7_kobj);
	remove_uart7();
}

module_init(j210_uart7_init);
module_exit(j210_uart7_exit);
MODULE_DESCRIPTION("J210 runtime uart7 enable for dock iAP");
MODULE_LICENSE("GPL");

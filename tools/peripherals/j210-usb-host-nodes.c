// SPDX-License-Identifier: GPL-2.0
/*
 * Publish J210 EHCI/OHCI nodes after the usb-complex client is already 4.
 * Does not change client, PHY, Tristar or accessory power.
 */
#include <linux/delay.h>
#include <linux/fs.h>
#include <linux/kobject.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/of_platform.h>
#include <linux/platform_device.h>
#include <dt-bindings/phy/phy.h>

#define COMPLEX_PATH "/soc/bus@239000000"
#define PHY_PATH "/soc/bus@239000000/phy@239000060"
#define CLIENT_PATH "/sys/devices/platform/soc/239000000.bus/client"
#define CLIENT_PATH_FLAT "/sys/devices/platform/239000000.bus/client"

struct host_node {
	const char *name;
	const char *nodename;
	const char *compatible;
	u32 reg[4];
	u32 irq[3];
	u32 sid;
};

static const struct host_node host_nodes[] = {
	{
		.name = "ehci@239200000",
		.nodename = "ehci",
		.compatible = "generic-ehci",
		.reg = { 2, 0x39200000, 0, 0x10000 },
		.irq = { 0, 446, 4 },
		.sid = 1,
	},
	{
		.name = "ohci@239300000",
		.nodename = "ohci",
		.compatible = "generic-ohci",
		.reg = { 2, 0x39300000, 0, 0x10000 },
		.irq = { 0, 447, 4 },
		.sid = 2,
	},
};

static struct of_changeset changeset;
static bool changeset_ready;
static struct platform_device *host_pdev[ARRAY_SIZE(host_nodes)];
static struct kobject *nodes_kobj;
static bool published;

static bool client_is_host(void)
{
	struct file *file;
	char buf[8] = { 0 };
	loff_t pos = 0;
	ssize_t n;

	file = filp_open(CLIENT_PATH, O_RDONLY, 0);
	if (IS_ERR(file))
		file = filp_open(CLIENT_PATH_FLAT, O_RDONLY, 0);
	if (IS_ERR(file))
		return false;
	n = kernel_read(file, buf, sizeof(buf) - 1, &pos);
	filp_close(file, NULL);
	if (n <= 0)
		return false;
	return buf[0] == '4' && (buf[1] == '\n' || buf[1] == '\0');
}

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

static int add_host_node(struct device_node *parent, const struct host_node *spec,
			 u32 phy, u32 dart, u32 pd)
{
	struct device_node *np;
	u32 phys[2] = { phy, PHY_TYPE_USB2 };
	u32 iommus[2] = { dart, spec->sid };
	int ret;

	np = of_changeset_create_node(&changeset, parent, spec->name);
	if (!np)
		return -ENOMEM;
	ret = of_changeset_add_prop_string(&changeset, np, "name", spec->nodename);
	if (ret)
		return ret;
	ret = of_changeset_add_prop_string(&changeset, np, "compatible",
					   spec->compatible);
	if (ret)
		return ret;
	ret = of_changeset_add_prop_u32_array(&changeset, np, "reg", spec->reg, 4);
	if (ret)
		return ret;
	ret = of_changeset_add_prop_u32(&changeset, np, "interrupt-parent", 1);
	if (ret)
		return ret;
	ret = of_changeset_add_prop_u32_array(&changeset, np, "interrupts",
					      spec->irq, 3);
	if (ret)
		return ret;
	ret = of_changeset_add_prop_u32(&changeset, np, "power-domains", pd);
	if (ret)
		return ret;
	ret = of_changeset_add_prop_u32_array(&changeset, np, "phys", phys, 2);
	if (ret)
		return ret;
	ret = of_changeset_add_prop_string(&changeset, np, "phy-names", "usb2-phy");
	if (ret)
		return ret;
	ret = of_changeset_add_prop_u32_array(&changeset, np, "iommus", iommus, 2);
	if (ret)
		return ret;
	return of_changeset_add_prop_string(&changeset, np, "status", "okay");
}

static void destroy_hosts(void)
{
	int i;

	for (i = ARRAY_SIZE(host_nodes) - 1; i >= 0; i--) {
		if (!host_pdev[i])
			continue;
		of_platform_device_destroy(&host_pdev[i]->dev, NULL);
		host_pdev[i] = NULL;
	}
}

static int publish_hosts(void)
{
	struct device_node *complex, *child;
	struct platform_device *bus;
	u32 phy, dart, pd;
	int ret, i;

	phy = of_phandle_of(PHY_PATH);
	dart = of_phandle_of("/soc/iommu@239900000");
	pd = of_phandle_of("/soc/power-management@23b000000/power-controller@802b8");
	if (!phy || !dart || !pd)
		return -ENODEV;

	complex = of_find_node_by_path(COMPLEX_PATH);
	if (!complex)
		return -ENODEV;
	bus = of_find_device_by_node(complex);
	if (!bus) {
		of_node_put(complex);
		return -ENODEV;
	}

	of_changeset_init(&changeset);
	changeset_ready = true;
	for (i = 0; i < ARRAY_SIZE(host_nodes); i++) {
		ret = add_host_node(complex, &host_nodes[i], phy, dart, pd);
		if (ret)
			goto fail;
	}
	ret = of_changeset_apply(&changeset);
	if (ret)
		goto fail;

	for (i = 0; i < ARRAY_SIZE(host_nodes); i++) {
		int tries;

		child = of_get_child_by_name(complex, host_nodes[i].name);
		if (!child)
			child = of_get_child_by_name(complex, host_nodes[i].nodename);
		if (!child) {
			ret = -ENODEV;
			goto fail_bound;
		}
		host_pdev[i] = of_find_device_by_node(child);
		if (!host_pdev[i])
			host_pdev[i] = of_platform_device_create(child, NULL, &bus->dev);
		of_node_put(child);
		if (!host_pdev[i]) {
			ret = -ENODEV;
			goto fail_bound;
		}
		for (tries = 0; tries < 50 && !host_pdev[i]->dev.driver; tries++)
			msleep(20);
		if (!host_pdev[i]->dev.driver) {
			ret = -ENODEV;
			goto fail_bound;
		}
	}

	published = true;
	put_device(&bus->dev);
	of_node_put(complex);
	return 0;

fail_bound:
	destroy_hosts();
	of_changeset_revert(&changeset);
fail:
	if (changeset_ready) {
		of_changeset_destroy(&changeset);
		changeset_ready = false;
	}
	put_device(&bus->dev);
	of_node_put(complex);
	return ret;
}

static void unpublish_hosts(void)
{
	destroy_hosts();
	if (changeset_ready) {
		of_changeset_revert(&changeset);
		of_changeset_destroy(&changeset);
		changeset_ready = false;
	}
	published = false;
}

static ssize_t status_show(struct kobject *kobj, struct kobj_attribute *attr,
			   char *buf)
{
	return sysfs_emit(buf, "published=%d hosts=%d%d\n", published,
			  host_pdev[0] && host_pdev[0]->dev.driver ? 1 : 0,
			  host_pdev[1] && host_pdev[1]->dev.driver ? 1 : 0);
}

static struct kobj_attribute status_attr = __ATTR_RO(status);

static int __init j210_usb_host_nodes_init(void)
{
	int ret;

	if (!of_machine_is_compatible("apple,j210"))
		return -ENODEV;
	if (!client_is_host())
		return -EPERM;
	ret = publish_hosts();
	if (ret)
		return ret;
	nodes_kobj = kobject_create_and_add("j210_usb_host_nodes", kernel_kobj);
	if (!nodes_kobj) {
		unpublish_hosts();
		return -ENOMEM;
	}
	ret = sysfs_create_file(nodes_kobj, &status_attr.attr);
	if (ret) {
		kobject_put(nodes_kobj);
		unpublish_hosts();
		return ret;
	}
	return 0;
}

static void __exit j210_usb_host_nodes_exit(void)
{
	kobject_put(nodes_kobj);
	unpublish_hosts();
}

module_init(j210_usb_host_nodes_init);
module_exit(j210_usb_host_nodes_exit);
MODULE_DESCRIPTION("J210 publish EHCI/OHCI after client select");
MODULE_LICENSE("GPL");

// SPDX-License-Identifier: GPL-2.0
/*
 * J210 runtime USB host bring-up.
 *
 * Load leaves the port in the existing device role. Writing "host" to
 * /sys/kernel/j210_usb_host/role adds the T8020 EHCI/OHCI nodes and binds
 * them. Writing "device" reverses that. Accessory power (SMC rLD6) is not
 * touched.
 */
#include <linux/bitops.h>
#include <linux/io.h>
#include <linux/kobject.h>
#include <linux/module.h>
#include <linux/mutex.h>
#include <linux/of.h>
#include <linux/of_address.h>
#include <linux/of_platform.h>
#include <linux/phy/phy.h>
#include <linux/platform_device.h>
#include <linux/delay.h>
#include <linux/slab.h>
#include <linux/string.h>
#include <dt-bindings/phy/phy.h>

#define AUSB_SIG 0x04
#define AUSB_CFG0 0x08
#define AUSB_CFG1 0x0c
#define AUSB_SIG_VBUSDET_FORCE_EN BIT(1)
#define AUSB_SIG_DEVICE_BITS (BIT(4) | BIT(5))

#define COMPLEX_PATH "/soc/bus@239000000"
#define PHY_PATH "/soc/bus@239000000/phy@239000060"
#define USBDEV_PATH "/soc/bus@239000000/usbdev@239100000"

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

static DEFINE_MUTEX(role_lock);
static struct kobject *host_kobj;
static struct of_changeset changeset;
static bool changeset_ready;
static bool host_active;
static struct platform_device *host_pdev[ARRAY_SIZE(host_nodes)];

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

static int dwc2_is_bound(void)
{
	struct device_node *np = of_find_node_by_path(USBDEV_PATH);
	struct platform_device *pdev;
	int bound;

	if (!np)
		return -ENODEV;
	pdev = of_find_device_by_node(np);
	of_node_put(np);
	if (!pdev)
		return -ENODEV;
	bound = pdev->dev.driver != NULL;
	put_device(&pdev->dev);
	return bound;
}

static void __iomem *map_phy(void)
{
	struct device_node *np = of_find_node_by_path(PHY_PATH);
	void __iomem *base;

	if (!np)
		return NULL;
	base = of_iomap(np, 0);
	of_node_put(np);
	return base;
}

static void log_phy(const char *when)
{
	void __iomem *base = map_phy();

	if (!base) {
		pr_err("j210_usb_host: cannot map AUSB PHY\n");
		return;
	}
	pr_info("j210_usb_host: %s SIG=%#x CFG0=%#x CFG1=%#x\n", when,
		readl(base + AUSB_SIG), readl(base + AUSB_CFG0),
		readl(base + AUSB_CFG1));
	iounmap(base);
}

static void phy_sig_host(void)
{
	void __iomem *base = map_phy();

	if (!base)
		return;
	/* iOS clears device-mode force bits when leaving device role. */
	writel(readl(base + AUSB_SIG) & ~(AUSB_SIG_DEVICE_BITS |
					  AUSB_SIG_VBUSDET_FORCE_EN),
	       base + AUSB_SIG);
	iounmap(base);
}

static void phy_sig_device(void)
{
	void __iomem *base = map_phy();

	if (!base)
		return;
	writel(readl(base + AUSB_SIG) | AUSB_SIG_VBUSDET_FORCE_EN,
	       base + AUSB_SIG);
	iounmap(base);
}

static int phy_force_device(void)
{
	struct device_node *np = of_find_node_by_path(USBDEV_PATH);
	struct phy *phy;
	int ret;

	if (!np)
		return -ENODEV;
	phy = of_phy_get(np, "usb2-phy");
	of_node_put(np);
	if (IS_ERR(phy))
		return PTR_ERR(phy);
	ret = phy_set_mode(phy, PHY_MODE_USB_DEVICE);
	of_phy_put(phy);
	phy_sig_device();
	return ret;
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

static int enter_host(void)
{
	struct device_node *complex, *child;
	struct platform_device *bus;
	u32 phy, dart, pd;
	int ret, i, bound;

	bound = dwc2_is_bound();
	if (bound < 0)
		return bound;
	if (bound)
		return -EBUSY;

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

	log_phy("before-host-bind");
	for (i = 0; i < ARRAY_SIZE(host_nodes); i++) {
		int tries;

		child = of_get_child_by_name(complex, host_nodes[i].nodename);
		if (!child) {
			pr_err("j210_usb_host: missing node %s\n", host_nodes[i].name);
			ret = -ENODEV;
			goto fail_bound;
		}
		/* Changeset apply may already have created and bound the device. */
		host_pdev[i] = of_find_device_by_node(child);
		if (!host_pdev[i])
			host_pdev[i] = of_platform_device_create(child, NULL, &bus->dev);
		of_node_put(child);
		if (!host_pdev[i]) {
			pr_err("j210_usb_host: cannot create %s\n", host_nodes[i].name);
			ret = -ENODEV;
			goto fail_bound;
		}
		for (tries = 0; tries < 50 && !host_pdev[i]->dev.driver; tries++)
			msleep(20);
		if (!host_pdev[i]->dev.driver) {
			pr_err("j210_usb_host: %s did not bind\n", host_nodes[i].name);
			ret = -ENODEV;
			goto fail_bound;
		}
		pr_info("j210_usb_host: bound %s\n", host_nodes[i].name);
	}

	phy_sig_host();
	log_phy("after-host-bind");
	host_active = true;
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

static int leave_host(void)
{
	int ret = 0;

	destroy_hosts();
	if (changeset_ready) {
		of_changeset_revert(&changeset);
		of_changeset_destroy(&changeset);
		changeset_ready = false;
	}
	host_active = false;
	ret = phy_force_device();
	log_phy("after-device-restore");
	return ret;
}

static ssize_t role_show(struct kobject *kobj, struct kobj_attribute *attr,
			 char *buf)
{
	return sysfs_emit(buf, "%s\n", host_active ? "host" : "device");
}

static ssize_t role_store(struct kobject *kobj, struct kobj_attribute *attr,
			  const char *buf, size_t count)
{
	char role[16];
	int ret = 0;

	if (count >= sizeof(role))
		return -EINVAL;
	memcpy(role, buf, count);
	role[count] = '\0';
	strim(role);

	mutex_lock(&role_lock);
	if (!strcmp(role, "host")) {
		if (!host_active)
			ret = enter_host();
	} else if (!strcmp(role, "device")) {
		if (host_active)
			ret = leave_host();
	} else {
		ret = -EINVAL;
	}
	mutex_unlock(&role_lock);
	return ret ? ret : count;
}

static ssize_t status_show(struct kobject *kobj, struct kobj_attribute *attr,
			   char *buf)
{
	void __iomem *base = map_phy();
	u32 sig = 0, cfg0 = 0, cfg1 = 0;
	int bound = dwc2_is_bound();

	if (base) {
		sig = readl(base + AUSB_SIG);
		cfg0 = readl(base + AUSB_CFG0);
		cfg1 = readl(base + AUSB_CFG1);
		iounmap(base);
	}
	return sysfs_emit(buf,
			  "role=%s dwc2_bound=%d hosts=%d%d sig=%#x cfg0=%#x cfg1=%#x\n",
			  host_active ? "host" : "device", bound,
			  host_pdev[0] && host_pdev[0]->dev.driver ? 1 : 0,
			  host_pdev[1] && host_pdev[1]->dev.driver ? 1 : 0,
			  sig, cfg0, cfg1);
}

static struct kobj_attribute role_attr = __ATTR(role, 0644, role_show, role_store);
static struct kobj_attribute status_attr = __ATTR_RO(status);

static int __init j210_usb_host_init(void)
{
	int ret;

	if (!of_machine_is_compatible("apple,j210"))
		return -ENODEV;

	host_kobj = kobject_create_and_add("j210_usb_host", kernel_kobj);
	if (!host_kobj)
		return -ENOMEM;
	ret = sysfs_create_file(host_kobj, &role_attr.attr);
	if (ret)
		goto err;
	ret = sysfs_create_file(host_kobj, &status_attr.attr);
	if (ret)
		goto err;
	log_phy("module-load-device-role");
	pr_info("j210_usb_host: loaded, role remains device\n");
	return 0;
err:
	kobject_put(host_kobj);
	host_kobj = NULL;
	return ret;
}

static void __exit j210_usb_host_exit(void)
{
	mutex_lock(&role_lock);
	if (host_active)
		leave_host();
	mutex_unlock(&role_lock);
	kobject_put(host_kobj);
}

module_init(j210_usb_host_init);
module_exit(j210_usb_host_exit);
MODULE_DESCRIPTION("J210 runtime USB host bring-up");
MODULE_LICENSE("GPL");

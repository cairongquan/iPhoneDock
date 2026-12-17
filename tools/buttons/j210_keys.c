// SPDX-License-Identifier: GPL-2.0
// Additional short-click events for J210 only. Never consume the SMC chain.
#include <linux/input.h>
#include <linux/jiffies.h>
#include <linux/mfd/macsmc.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/platform_device.h>

static struct device *parent;
static struct apple_smc *smc;
static struct input_dev *keys;
static unsigned int home_id, count_1, count_6;
module_param(home_id, uint, 0600);
module_param(count_1, uint, 0444);
module_param(count_6, uint, 0444);
MODULE_PARM_DESC(home_id, "0 observe only, 1 or 6 after a verified J210 button test");

struct press {
    bool down;
    unsigned long at;
};
static struct press button1, button6;

static int j210_event(struct notifier_block *nb, unsigned long event, void *data)
{
    unsigned int id = (event >> 8) & 0xff;
    unsigned int home = READ_ONCE(home_id);
    unsigned int code;
    struct press *p;

    if ((event >> 16) != 0x7201 || (id != 1 && id != 6))
        return NOTIFY_DONE;
    p = id == 1 ? &button1 : &button6;
    if (event & 0xff) {
        if (!p->down) {
            p->down = true;
            p->at = jiffies;
            if (id == 1)
                count_1++;
            else
                count_6++;
        }
        return NOTIFY_DONE;
    }
    if (!p->down)
        return NOTIFY_DONE;
    p->down = false;
    if ((home != 1 && home != 6) ||
        time_after_eq(jiffies, p->at + msecs_to_jiffies(850)))
        return NOTIFY_DONE;
    code = id == home ? KEY_F14 : KEY_F15;
    input_report_key(keys, code, 1);
    input_sync(keys);
    input_report_key(keys, code, 0);
    input_sync(keys);
    return NOTIFY_DONE;
}

static struct notifier_block listener = {
    .notifier_call = j210_event,
    .priority = -1,
};

static int __init j210_init(void)
{
    int err = -ENODEV;
    if (!of_machine_is_compatible("apple,j210") || home_id)
        return -ENODEV;
    parent = bus_find_device_by_name(&platform_bus_type, NULL, "23e400000.smc");
    if (!parent)
        return -ENODEV;
    smc = dev_get_drvdata(parent);
    if (!smc || smc->dev != parent)
        goto put;
    keys = input_allocate_device();
    if (!keys) {
        err = -ENOMEM;
        goto put;
    }
    keys->name = "J210 short buttons";
    keys->id.bustype = BUS_HOST;
    keys->dev.parent = parent;
    input_set_capability(keys, EV_KEY, KEY_F14);
    input_set_capability(keys, EV_KEY, KEY_F15);
    err = input_register_device(keys);
    if (err) {
        input_free_device(keys);
        goto put;
    }
    err = blocking_notifier_chain_register(&smc->event_handlers, &listener);
    if (!err)
        return 0;
    input_unregister_device(keys);
put:
    put_device(parent);
    return err;
}

static void __exit j210_exit(void)
{
    blocking_notifier_chain_unregister(&smc->event_handlers, &listener);
    input_unregister_device(keys);
    put_device(parent);
}
module_init(j210_init);
module_exit(j210_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("J210 short-button observer, opt-in after hardware verification");

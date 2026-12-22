"""Test the pinned PHY patch with emulated registers. No kernel/device access."""
from hashlib import sha256
from pathlib import Path
import resource
import subprocess as sp
import tempfile

PIN='fb433a0eb826eada7ec713f214fd0b6b0401d72bdc50055ff0dcd5094d4623e6'
SOURCE=Path('build/240/drivers-phy-apple-ausb.c')


def block(text,name):
    start=text.index(name)
    opening=text.index('{',start)
    depth=1
    end=opening+1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}')
        end+=1
    return text[start:end]


HARNESS=r'''
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#define BIT(n) (1U<<(n))
#define EINVAL 22
#define guard(type) (void)
#define AUSB_CTL 0
#define AUSB_SIG 4
#define AUSB_TRIM 28
#define AUSB_CTL_RESET BIT(0)
#define AUSB_CTL_PWRDOWN BIT(2)
#define AUSB_CTL_SIDDQ BIT(3)
#define AUSB_SIG_DEVICE_T8011 (BIT(4)|BIT(5))
#define AUSB_SIG_VBUSDET_FORCE_EN BIT(1)
enum phy_mode {PHY_MODE_USB_HOST,PHY_MODE_USB_HOST_LS,PHY_MODE_USB_HOST_FS,
 PHY_MODE_USB_HOST_HS,PHY_MODE_USB_HOST_SS,PHY_MODE_USB_DEVICE,PHY_MODE_USB_DEVICE_LS,
 PHY_MODE_USB_DEVICE_FS,PHY_MODE_USB_DEVICE_HS,PHY_MODE_USB_DEVICE_SS};
struct ausb_usbphy_hw {bool sig_device_bits;void (*errata)(void *);};
struct ausb_usbphy {int lock;bool host,powered,host_active,want_host;void *base,*ctl,*dev;
 const struct ausb_usbphy_hw *hw;};
struct phy {struct ausb_usbphy *data;};
static unsigned pulses,tunables;
static void set32(void *p,uint32_t v){*(uint32_t *)p|=v;if(v==AUSB_CTL_RESET)pulses++;}
static void clear32(void *p,uint32_t v){*(uint32_t *)p&=~v;}
static void writel(uint32_t v,void *p){*(uint32_t *)p=v;}
#define usleep_range(a,b) ((void)0)
#define udelay(a) ((void)0)
#define dev_err(...) ((void)0)
#define dev_dbg(...) ((void)0)
static struct ausb_usbphy *phy_get_drvdata(struct phy *p){return p->data;}
static void ausb_phy_write_tunables(struct ausb_usbphy *p){(void)p;tunables++;}
static void ausb_phy_port_to_dwc2(struct ausb_usbphy *p){(void)p;}
static void ausb_phy_errata_t8020(void *p){(void)p;}
'''
TEST=r'''
int main(void){
 uint32_t registers[16]={0};
 struct ausb_usbphy a={.base=registers,.hw=&ausb_usbphy_t8020};
 struct phy p={&a};
 registers[1]=AUSB_SIG_DEVICE_T8011;
 if(ausb_phy_usb2_power_on(&p)) return 1;
 if(registers[1]!=(AUSB_SIG_DEVICE_T8011|AUSB_SIG_VBUSDET_FORCE_EN))return 2;
 if(ausb_phy_usb2_set_mode(&p,PHY_MODE_USB_HOST,0))return 3;
 if(registers[1]&(AUSB_SIG_DEVICE_T8011|AUSB_SIG_VBUSDET_FORCE_EN))return 4;
 unsigned saved=pulses;
 if(ausb_phy_usb2_set_mode(&p,PHY_MODE_USB_HOST,0) || pulses!=saved)return 5;
 if(ausb_phy_usb2_set_mode(&p,PHY_MODE_USB_DEVICE,0))return 6;
 if(registers[1]!=(AUSB_SIG_DEVICE_T8011|AUSB_SIG_VBUSDET_FORCE_EN))return 7;
 a.host=false;a.powered=false;registers[1]=AUSB_SIG_DEVICE_T8011|AUSB_SIG_VBUSDET_FORCE_EN;
 saved=pulses;
 if(ausb_phy_usb2_set_mode(&p,PHY_MODE_USB_HOST,0) || pulses!=saved)return 8;
 if(ausb_phy_usb2_power_on(&p))return 9;
 if(registers[1]&(AUSB_SIG_DEVICE_T8011|AUSB_SIG_VBUSDET_FORCE_EN))return 10;
 if(ausb_phy_usb2_set_mode(&p,(enum phy_mode)99,0)!=-EINVAL)return 11;
 puts("PASS warm host/device, repeated host, cold host and invalid mode");return 0;
}
'''


def run(source,folder,label):
    code=HARNESS+'\n'+block(source,'static int ausb_phy_usb2_set_mode')+'\n'
    code+=block(source,'static int ausb_phy_usb2_power_on')+'\n'
    code+=block(source,'static const struct ausb_usbphy_hw ausb_usbphy_t8020')+';\n'+TEST
    file=folder/(label+'.c')
    file.write_text(code)
    exe=folder/label
    sp.run(['cc','-Wall','-Werror','-O2',str(file),'-o',str(exe)],check=True)
    return sp.run([str(exe)],capture_output=True,text=True)


def main():
    original=SOURCE.read_bytes()
    if sha256(original).hexdigest()!=PIN:raise SystemExit('expected pinned PHY source')
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    with tempfile.TemporaryDirectory() as name:
        root=Path(name);file=root/'drivers/phy/apple/ausb.c';file.parent.mkdir(parents=True)
        file.write_bytes(original)
        patch=Path('tools/peripherals/patches/t8020-host-sig.patch').resolve()
        sp.run(['patch','-s','-d',name,'-p1','-i',str(patch)],check=True)
        before=run(original.decode(),root,'baseline')
        after=run(file.read_text(),root,'candidate')
        if before.returncode not in (4,10) or after.returncode:
            raise SystemExit(f'unexpected model results {before.returncode}/{after.returncode}')
        print('Expected baseline failure',before.returncode)
        print(after.stdout.strip())
        print('Emulated registers only. Not a kernel build or hardware test.')


if __name__=='__main__':main()

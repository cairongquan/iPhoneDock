"""Check J210 build evidence. No attached device is used."""
from pathlib import Path
import hashlib
import json
import subprocess
import tarfile

lab = Path('build/v031/exchange')
tree = subprocess.check_output(['build/t03/bin/dtc','-q','-I','dtb','-O','dts',lab/'kbuild.dtb'],text=True)
cfg = (lab/'kernel.config').read_text().splitlines()
def require(value, reason):
    if not value:
        raise ValueError(reason)
def node(name):
    return tree.split(name+' {',1)[1].split('};',1)[0]
def digest(data):
    return hashlib.sha256(data).hexdigest()

require('apple,j210' in tree, 'Not J210')
for key in ('DRM_AGX=m','DRM_APPLE_H11P=y','DRM_SIMPLEDRM=y','FRAMEBUFFER_CONSOLE=y','ARM64_16K_PAGES=y'):
    require('CONFIG_'+key in cfg,key)
gpu=node('gpu@206400000')
fb=node('framebuffer@0')
pipe=node('display-pipe@230000000')
require('apple,t8020-agx' in gpu and 'status = "disabled"' in gpu, 'Review GPU node')
require('status = "disabled"' in fb and 'reg = <0x00 0x00 0x00 0x00>' in fb, 'Review FB')
require('apple,t8020-display-pipe' in pipe and 'hilo' in pipe, 'Review display domains')
with tarfile.open(lab/'modules.tar') as archive:
    mod=archive.extractfile('out/drivers/gpu/drm/agx/agx.ko').read()
require(b'apple,t8020-agx' in mod, 'No AGX OF match')
base='6f022a996b9d5a4696cd5aa183085788641af508'
nextrev='3a428a61ff75714f06f3106294b65f74b3dd91d4'
result={'kernel':base,'comparison':nextrev,'module':digest(mod),'dtb':digest((lab/'kbuild.dtb').read_bytes()),'files':{}}
for path in ['drivers/gpu/drm/agx/agx_drv.c','drivers/gpu/drm/tiny/apple-h11p.c']+[
        'arch/arm64/boot/dts/apple/'+n for n in ('t8020.dtsi','t8020-common.dtsi','t8020-ipad.dtsi','t8020-j210.dts')]:
    old = subprocess.check_output(['git','--git-dir=build/v031/offline.git','show',base+':'+path])
    new = (Path('build/v034')/Path(path).name).read_bytes()
    require(len(new)>250 and b'<html' not in new, 'Bad source input')
    result['files'][path]={'baseline':digest(old),'comparison':digest(new),'changed':old!=new}
print(json.dumps(result,indent=2))

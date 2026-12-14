// Offline audit. Upstream scripts are inspected as text only.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import {mkdirSync,mkdtempSync,readFileSync,renameSync,rmSync,writeFileSync} from 'node:fs'
import {dirname,join} from 'node:path'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const hash = b => createHash('sha256').update(b).digest('hex')
const manifest = JSON.parse(readFileSync('docs/audits/v0.3.0/sources.json'))
const files = new Map()
for (const {repo,path,sha256} of manifest.files) {
  const name = repo+'/'+path
  assert(/^[ko]\/[\w./-]+$/.test(name) && !name.includes('..') && !files.has(name))
  const data = readFileSync('upstream/j210/'+name)
  assert.equal(hash(data),sha256,'Changed input '+name)
  files.set(name,data)
}
const read = name => files.get(name).toString()
const apple = 'k/arch/arm64/boot/dts/apple/'
const recovery = 'o/boot/initramfs/recovery/'
const has = (name,...parts) => {
  for (const part of parts) assert(read(name).includes(part),name+' missing '+part)
}
has('o/kernel/upstream.lock','commit='+manifest.repos.k.commit)
has('o/devices/j210/device.toml','"iPad11,1"','"A2133"','"t8020-j210"','"apple-16k"','usb_network = "untested"','usb_serial = "untested"')
const boot = JSON.parse(read('o/devices/j210/boot.json'))
assert.equal(boot.device,'iPad11,1')
assert.equal(boot.firmware[0].ipsw.build,'22G100')
has('o/platforms/apple-16k.toml','orchard_apple16k_defconfig','Image.gz','m1n1')
has(apple+'Makefile','dtb-$(CONFIG_ARCH_APPLE) += t8020-j210.dtb')
const config = read('k/arch/arm64/configs/orchard_apple16k_defconfig').split('\n')
for (const key of ['ARCH_APPLE','ARM64_16K_PAGES','NET','INET','USB','USB_GADGET','USB_DWC2','PHY_APPLE_AUSB','USB_CONFIGFS','USB_CONFIGFS_NCM','USB_CONFIGFS_ACM'])
  assert(config.includes('CONFIG_'+key+'=y'),key)
has('k/drivers/usb/dwc2/params.c','"apple,dwc2"')
has('k/drivers/usb/dwc2/Kconfig','default USB_DWC2_DUAL_ROLE if (USB && USB_GADGET)')
for (const f of ['ACM','NCM']) {
  has('k/drivers/usb/gadget/Kconfig','select USB_F_'+f)
  has('k/drivers/usb/gadget/function/Makefile','CONFIG_USB_F_'+f)
  has(recovery+'usb-gadget','functions/'+f.toLowerCase()+'.usb0')
}
has(recovery+'init','/sbin/recovery-usb','172.16.42.1/30 dev usb0','ttyGS0','udhcpd')
has(recovery+'udhcpd.conf','172.16.42.2','interface usb0')
has(recovery+'authorize-key','ssh-ed25519','authorized_keys')
has(recovery+'start-ssh','authorized_keys','exit 1','/usr/sbin/dropbear',' -s -g ','172.16.42.1:22')
console.log('OK',files.size,'hashes, J210 platform, USB and recovery SSH declarations')
const env = {...process.env,LC_ALL:'C'}
delete env.CPATH
delete env.C_INCLUDE_PATH
const run = (cmd,...args) => execFileSync(cmd,args,{env,encoding:'utf8',stdio:['ignore','pipe','inherit']}).trim()
const dtc = 'build/t03/bin/dtc'
function verify(file) {
  const get = (node,prop) => run('build/t03/bin/fdtget','-t','s',file,node,prop)
  assert.equal(get('/','compatible'),'apple,j210 apple,t8020 apple,arm-platform')
  assert.equal(get('/','model'),'Apple iPad mini 5 (Wi-Fi)')
  assert.equal(get('/','chassis-type'),'tablet')
  const cpus = run('build/t03/bin/fdtget','-l',file,'/cpus').split('\n').filter(n=>n.startsWith('cpu@'))
  assert.equal(cpus.length,6)
  const usb = get('/__symbols__','usbdev')
  assert.equal(get(usb,'compatible'),'apple,t8020-dwc2 apple,dwc2')
  assert.equal(get(usb,'dr_mode'),'peripheral')
  for (const n of ['/chosen/framebuffer@0','/soc/dsi@230400000','/soc/backlight@230400000'])
    assert.equal(get(n,'status'),'disabled')
  return hash(readFileSync(file))
}
function compile(dir) {
  for (const [name,bytes] of files) {
    if (!name.startsWith('k/include/') && !(name.startsWith(apple) && /\.dtsi?$/.test(name))) continue
    // Materialize the kernel's input header alias without following cache symlinks.
    const out = join(dir,name.replace('uapi/linux/input-event-codes.h','dt-bindings/input/linux-event-codes.h'))
    mkdirSync(dirname(out),{recursive:true})
    writeFileSync(out,bytes)
  }
  const src = join(dir,'board.dts'), out = join(dir,'board.dtb')
  run('clang','-E','-P','-x','assembler-with-cpp','-nostdinc','-undef','-D__DTS__','-I',join(dir,'k/include'),join(dir,apple,'t8020-j210.dts'),'-o',src)
  run(dtc,'-@','-I','dts','-O','dtb','-o',out,src)
  return out
}
const [mode,file,...extra] = process.argv.slice(2)
if (mode==='--verify' && file && !extra.length) console.log(verify(file))
else if (mode==='--build' && !file) {
  const version = run(dtc,'-v')
  assert.equal(version,'Version: DTC 1.7.2')
  mkdirSync('build/j210',{recursive:true})
  const tmp = mkdtempSync('build/j210/dtb-')
  try {
    const a = compile(join(tmp,'a')), b = compile(join(tmp,'b'))
    const sha256 = verify(a)
    assert.equal(verify(b),sha256)
    assert(readFileSync(a).equals(readFileSync(b)))
    const result = {kernel:manifest.repos.k.commit,version,clang:run('clang','--version').split('\n')[0],bytes:readFileSync(a).length,sha256,identicalBuilds:2}
    renameSync(a,'build/j210/t8020-j210.dtb')
    writeFileSync('build/j210/report.json',JSON.stringify(result,null,2)+'\n')
    console.log(result)
  } finally { rmSync(tmp,{recursive:true,force:true}) }
} else assert(!mode,'Use no arguments, --build or --verify <file>')

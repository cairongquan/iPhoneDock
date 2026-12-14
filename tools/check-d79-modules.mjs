// Read pinned configuration and Kbuild declarations. No module is loaded.
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const read = file => readFileSync(file,'utf8')
const audit = JSON.parse(read('docs/audits/v0.1/sources.json'))
const extra = JSON.parse(read('docs/results/d79-build-inputs.json'))
assert.equal(extra.commit,audit.repos.k.commit)
const files = new Map()
for (const {repo,path,sha256} of [...audit.files,...extra.files]) {
  if (repo!=='k') continue
  const data = readFileSync('upstream/k/'+path)
  assert.equal(createHash('sha256').update(data).digest('hex'),sha256,path)
  files.set(path,data.toString())
}
const config = files.get('arch/arm64/configs/orchard_apple16k_defconfig').split('\n')
const modules = [
  ['TOUCHSCREEN_APPLE_Z2','input/touchscreen','apple_z2'],
  ['NVME_APPLE','nvme/host','nvme-apple'],
  ['BRCMFMAC','net/wireless/broadcom/brcm80211/brcmfmac','brcmfmac'],
  ['BT_HCIBCM4377','bluetooth','hci_bcm4377'],
  ['DRM_AGX','gpu/drm/agx','agx']
]
for (const [key,dir,name] of modules) {
  const option = 'CONFIG_'+key
  assert(config.includes(option+'=m'),option)
  const rules = files.get('drivers/'+dir+'/Makefile').split('\n').map(s=>s.replace(/\s+/g,''))
  assert(rules.includes('obj-$('+option+')+='+name+'.o'),name)
  console.log(option+'=m → '+name+'.ko (expected only)')
}
const path = 'drivers/gpu/drm/agx/'
assert.match(files.get(path+'Kconfig'),/Compute-only DRM driver .*Apple A12/)
const compatible = [...files.get(path+'agx_drv.c').matchAll(/\.compatible\s*=\s*"([^"]+)"/g)].map(m=>m[1])
assert.deepEqual(compatible,['apple,t8020-agx'])
console.log('AGX scope: A12 compute only. No A13 match in this driver.')

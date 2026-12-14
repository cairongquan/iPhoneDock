// Read pinned evidence only. Do not execute upstream scripts.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const read=p=>readFileSync(p)
const manifest=JSON.parse(read('docs/audits/v0.3.2/sources.json'))
const hash=b=>createHash('sha256').update(b).digest('hex')
for(const f of manifest.files){
  assert(manifest.repos[f.repo])
  assert(!f.localPath.includes('..')&&!f.localPath.startsWith('/'))
  assert.equal(hash(read('upstream/v032/'+f.localPath)),f.sha256,f.localPath)
}
const text=p=>read('upstream/v032/'+p).toString()
assert(text('methods.toml').includes('entries = ["usbliter8"]'))
assert(text('chips/t8020.toml').includes('other boards on this chip are untested'))
assert(text('cascadia/devices/a13/README.md').includes('usbliter8 RP2350 board'))
assert(text('routes.toml').includes('[access.dopamine]'))
assert(text('external/Dopamine.md').includes('26.0 - 26.0.1'))
assert(text('runtime/recovery/storage-fence').includes('!= nvme0n1'))
for(const f of ['authorize-key','start-ssh']){
 const old=JSON.parse(read('docs/audits/v0.3.0/sources.json')).files.find(x=>x.path==='boot/initramfs/recovery/'+f)
 assert.equal(hash(read('upstream/j210/o/'+old.path)),old.sha256)
}
console.log('Pinned boot and recovery evidence verified:',manifest.files.length)
console.log('J210/23A355 hardware boot remains unverified')

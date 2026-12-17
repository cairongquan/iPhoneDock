import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import vm from 'node:vm'
const html=readFileSync(new URL('panel.html',import.meta.url),'utf8')
const scripts=[...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)]
assert.equal(scripts.length,2)
for(const [,src] of scripts) new vm.Script(src)
const m=vm.runInNewContext(scripts[0][1]+';measure()')
for(const kind of ['mouse','pen']) {
  m.event('pointerdown',0,kind,1)
  m.event('pointerup',0,kind,1)
}
assert.equal(m.report().peak,0)
for (let i=0;i<2;i++)m.event('pointerdown',i,'touch',i)
m.event('pointermove',0,'touch',1)
m.event('pointerup',0,'touch',1)
m.event('pointercancel',1,'touch',1)
m.event('lostpointercapture',1,'touch',1)
assert.equal(m.report().targets.length,0)
for(let i=0;i<10;i++){
  m.event('pointerdown',1,'touch',i%9)
  m.event('pointerup',1,'touch',i%9)
}
assert.deepEqual(JSON.parse(JSON.stringify(m.report())),{
  targets:[0,1,2,3,4,5,6,7,8],active:0,peak:2,moves:1,released:11,cancelled:1
})
console.log('OK nine targets, deduplication, two contacts, drag, cancel and pointer filtering')

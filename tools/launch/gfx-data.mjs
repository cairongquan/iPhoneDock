// Stage only the J210 manifest in a fresh directory. Never modify the Orchard cache.
import {cpSync, readFileSync, writeFileSync, lstatSync, existsSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {join} from 'node:path'
import {homedir} from 'node:os'
import assert from 'node:assert/strict'

const cache = join(homedir(), 'Library/Caches/orchard')
const src = join(cache, 'data/current')
const dest = process.argv[2]
assert(dest && !existsSync(dest), "需要全新暂存目录")
const manifest = 'devices/j210/boot.json'
const gfx = '91e17c9165ac861d032ca911694fbea7840e09fb53bb9ef31fe6cee3bd1bfe7f'
function verified(file, expected) {
  const bytes = readFileSync(file)
  assert.equal(createHash('sha256').update(bytes).digest('hex'), expected, 'GFX 测试输入校验失败')
  return bytes
}
verified(join(cache, 'files/sha256-'+gfx), gfx)
const candidate = verified(join('diagnostics/orchard-data-gpu', manifest),
  'ee98683310322d1130710f5d080c17e24b910ff5da7c25b056a0c902ef2695fa')
cpSync(src, dest, {recursive:true, force:false, errorOnExist:true, filter(file) {
  assert(!lstatSync(file).isSymbolicLink(), '缓存中存在链接，停止准备')
  return true
}})
const target = join(dest, manifest)
const base = JSON.parse(verified(target, '1847560d867da64a274fb18f8a04102f7ff7385ba4ab54242105cb020db3ee7d'))
const test = JSON.parse(candidate)
assert.equal(base.device, 'iPad11,1')
assert.deepEqual(base.firmware[0].loaded_by_iboot, ['SIO'])
assert.equal(test.firmware[0].inputs.GFX.sha256, gfx)
base.firmware[0].inputs.GFX = test.firmware[0].inputs.GFX
base.firmware[0].loaded_by_iboot.push('GFX')
assert.deepEqual(test, base, '非 GFX 字段发生变化')
writeFileSync(target, candidate)
console.log('J210 · GFX 20G81 校验通过。仅本次启动使用独立数据目录。')

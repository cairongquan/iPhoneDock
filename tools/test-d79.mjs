import {execFileSync,spawnSync} from 'node:child_process'
import {mkdtempSync,rmSync,readFileSync,writeFileSync,cpSync} from 'node:fs'
import {join,resolve} from 'node:path'
import assert from 'node:assert/strict'

const node = process.execPath
const run = (cmd,...args) => execFileSync(cmd,args,{stdio:'pipe',encoding:'utf8'})
const tool = 'tools/build-d79.mjs'
run(node,'tools/audit-v0.1.mjs')
run(node,tool)
const dtb = 'build/t03/t8030-d79.dtb'
const expected = 'dc17f8692815445eb577fafbcb370ceab657f86155e9ad6fab58ffeda44a510d'
assert.equal(JSON.parse(readFileSync('build/t03/report.json')).sha256,expected)
run(node,tool,'--verify',dtb)
const test = mkdtempSync('build/t03/test-')
function fail(args,match) {
  const result=spawnSync(node,args,{encoding:'utf8'})
  assert(result.status>0 && match.test(result.stderr),result.stderr)
}
try {
  const other = join(test,'n104.dts')
  run('clang','-E','-P','-x','assembler-with-cpp','-nostdinc','-undef','-D__DTS__',
    '-I','upstream/k/include','upstream/k/arch/arm64/boot/dts/apple/t8030-n104.dts','-o',other)
  run('build/t03/bin/dtc','-@','-I','dts','-O','dtb','-o',other+'b',other)
  fail([tool,'--verify',other+'b'],/apple,n104/)
  const changed=readFileSync(dtb)
  const pos=changed.indexOf('apple,fiti')
  assert(pos>=0)
  changed.write('apple,xxxx',pos)
  writeFileSync(join(test,'wrong-radio.dtb'),changed)
  fail([tool,'--verify',join(test,'wrong-radio.dtb')],/apple,xxxx/)
  for (const f of [tool,'docs/audits/v0.1/sources.json','docs/results/d79-build-inputs.json','build/t03/bin']) {
    cpSync(f,join(test,f),{recursive:true})
  }
  const restore=resolve('tools/restore-audit-v0.1.mjs')
  execFileSync(node,[restore,'--dtb','--from',resolve('upstream')],{cwd:test})
  run(node,join(test,tool))
  assert(readFileSync(join(test,dtb)).equals(readFileSync(dtb)))
  writeFileSync(join(test,'upstream/k/include/dt-bindings/phy/phy.h'),'changed')
  fail([join(test,tool)],/Unexpected source: include\/dt-bindings\/phy/)
  console.log('OK · repeat build, isolated restore, N104 rejection, radio mismatch, changed header')
} finally {
  rmSync(test,{recursive:true,force:true})
}

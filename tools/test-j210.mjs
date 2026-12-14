// Rebuild from a clean, offline evidence directory and reject altered inputs.
import assert from 'node:assert/strict'
import {spawnSync} from 'node:child_process'
import {copyFileSync,mkdirSync,mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs'
import {join,dirname,resolve} from 'node:path'
const root = mkdtempSync('build/j210-test-')
const run = (expected,...args) => {
  const r = spawnSync(process.execPath,args,{cwd:root,encoding:'utf8'})
  assert.equal(r.status,expected,r.stderr)
  return r.stderr
}
try {
  for (const f of ['tools/restore-audit-v0.1.mjs','tools/j210.mjs','docs/audits/v0.3.0/sources.json','build/t03/bin/dtc','build/t03/bin/fdtget']) {
    mkdirSync(dirname(join(root,f)),{recursive:true})
    copyFileSync(f,join(root,f))
  }
  const restore = ['tools/restore-audit-v0.1.mjs','--j210','--from',resolve('upstream/j210')]
  run(0,...restore)
  assert.match(run(0,'tools/j210.mjs','--build'),/unique_unit_address/)
  const path = 'build/j210/t8020-j210.dtb'
  const data = readFileSync(join(root,path))
  assert(data.equals(readFileSync(path)))
  assert.equal(JSON.parse(readFileSync(join(root,'build/j210/report.json'))).sha256,
    '14f30ac4ba45dd8e6a4c45789f5d52076c1ddb4800a9d7dd03e204d04816823f')
  for (const [a,b] of [['apple,j210','apple,j211'],['peripheral','host']]) {
    const bytes = Buffer.from(data), at = bytes.indexOf(a+'\0')
    assert(at>=0)
    bytes.write(b+'\0',at)
    writeFileSync(join(root,'wrong.dtb'),bytes)
    assert.match(run(1,'tools/j210.mjs','--verify','wrong.dtb'),/AssertionError/)
  }
  const ssh = join(root,'upstream/j210/o/boot/initramfs/recovery/start-ssh')
  writeFileSync(ssh,'changed')
  assert.match(run(1,'tools/j210.mjs'),/Changed input/)
  assert.match(run(1,...restore),/Existing evidence differs/)
  assert.equal(readFileSync(ssh,'utf8'),'changed')
  console.log('OK isolated J210 rebuild, wrong board/USB rejected, changed SSH input preserved and rejected')
} finally { rmSync(root,{force:true,recursive:true}) }

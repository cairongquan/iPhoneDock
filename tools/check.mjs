import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {dirname,resolve} from 'node:path'
import assert from 'node:assert/strict'
const read = path => readFileSync(path,'utf8')
const data = path => JSON.parse(read(path))
const files = new Set(execFileSync('git',['ls-files','--cached','--others','--exclude-standard','-z'],{encoding:'utf8'}).split('\0').filter(Boolean).map(p=>resolve(p)))
for (const file of files) {
  if (!file.endsWith('.md')) continue
  for (const [,target] of read(file).matchAll(/\]\(([^)\s]+)\)/g)) {
    if (/^(https?:|mailto:|#)/.test(target)) continue
    assert(files.has(resolve(dirname(file),target.split('#')[0])),file+' → '+target)
  }
}
const rows = read('iPhoneDock.md').split('\n').filter(line=>/^\| \d\d \| P/.test(line))
const drivers = data('compatibility/drivers.json')
assert.equal(rows.length,30)
assert.equal(drivers.length,30)
drivers.forEach(({id,priority,module,acceptance,status,evidence},i)=>{
  assert.equal(id,String(i+1).padStart(2,'0'))
  assert.deepEqual([id,priority,module,acceptance],rows[i].split('|').slice(1,-1).map(s=>s.trim()))
  assert(status && Array.isArray(evidence))
  if (status==='已验证') assert(evidence.length>0,id)
})
assert.match(drivers[0].acceptance,/^J210 /)
assert(drivers.every(row=>!/D79|SE2|A13/.test(row.acceptance)))
const repos=data('research/upstream.json').repositories
assert.equal(new Set(repos.map(r=>r.url)).size,3)
for (const repo of repos) assert.match(repo.commit,/^[0-9a-f]{40}$/)
const version = read('CHANGELOG.md').match(/^## (v\d+\.\d+(?:\.\d+)?) ·/m)?.[1]
assert(version, 'Missing project version')
for (const path of ['README.md','HANDOFF.md','STATUS.md','ROADMAP.md']) {
  assert(read(path).includes(version), path + ' missing ' + version)
}
const audit = data('docs/audits/v0.1/sources.json')
assert.equal(audit.files.length,30)
assert.equal(new Set(audit.files.map(f=>f.repo+'/'+f.path)).size,30)
for (const {repo,path,sha256} of audit.files) {
  assert.match(audit.repos[repo].commit,/^[0-9a-f]{40}$/)
  assert.match(sha256,/^[0-9a-f]{64}$/)
  assert(path && !path.startsWith('/') && !path.split('/').includes('..'))
}
console.log('OK ·',version,'交接文档、本地链接、30 项验收标准和 30 份审计文件元数据')
const t03 = data('docs/results/d79-build-inputs.json')
assert.equal(t03.commit,audit.repos.k.commit)
assert.equal(t03.files.length,15)
assert.equal(new Set(t03.files.map(f=>f.path)).size,15)
for (const f of t03.files) {
  assert.equal(f.repo,'k')
  assert.match(f.path,/^(include\/dt-bindings|drivers)\/[\w./-]+$/)
  assert(!f.path.includes('..'))
  assert.match(f.sha256,/^[a-f0-9]{64}$/)
}
console.log('OK · T03 kernel pin and supplemental hashes')
const j210 = data('docs/audits/v0.3.0/sources.json')
const hw = data('compatibility/hardware.json')
assert.equal(hw.primaryTarget,'J210')
assert.deepEqual(hw.activeTargets,['J210'])
assert.equal(hw.expected.board,hw.primaryTarget)
assert.equal(hw.expected.productType,'iPad11,1')
assert.equal(hw.expected.soc,'A12 T8020')
assert.deepEqual(hw.expected,{model:hw.j210.reported.model,...hw.j210.expected})
for (const field of ['reported','measurements','verified']) assert.deepEqual(hw[field],hw.j210[field])
assert.equal(hw.measurements.hardwareModel,'J210AP')
assert.equal(hw.measurements.productType,hw.expected.productType)
assert.equal(hw.measurements.storageGB,64)
assert.equal(hw.historicalTargets.D79.expected.board,'D79')
for (const file of ['README.md','iPhoneDock.md','HANDOFF.md','TASKS.md','STATUS.md','ROADMAP.md']) {
  const doc=read(file)
  for (const term of ['J210','M1','M2','XFCE']) assert(doc.includes(term),file+' missing '+term)
}
assert.equal(hw.j210.expected.dtb,'t8020-j210.dtb')
assert.equal(j210.repos.k.commit,t03.commit)
assert.equal(j210.files.length,37)
assert.equal(new Set(j210.files.map(f=>f.repo+'/'+f.path)).size,37)
for (const {repo,path,sha256} of j210.files) {
  assert(/^[ok]$/.test(repo) && /^[\w./-]+$/.test(path) && !path.includes('..'))
  assert.match(j210.repos[repo].commit,/^[0-9a-f]{40}$/)
  assert.match(sha256,/^[0-9a-f]{64}$/)
}
console.log('OK · J210 target and 37 audit entries')
const bootAudit=data('docs/audits/v0.3.2/sources.json')
assert.equal(bootAudit.files.length,21)
assert.equal(new Set(bootAudit.files.map(f=>f.localPath)).size,21)
for(const f of bootAudit.files){
  assert.match(bootAudit.repos[f.repo].commit,/^[a-f0-9]{40}$/)
  assert.match(f.sha256,/^[a-f0-9]{64}$/)
  for(const p of [f.path,f.localPath]) assert(/^[\w./-]+$/.test(p)&&!p.includes('..')&&!p.startsWith('/'))
}
console.log('OK · boot and recovery audit metadata')

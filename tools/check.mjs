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
assert.equal(data('compatibility/hardware.json').expected.board,'D79')
const repos=data('research/upstream.json').repositories
assert.equal(new Set(repos.map(r=>r.url)).size,3)
for (const repo of repos) assert.match(repo.commit,/^[0-9a-f]{40}$/)
console.log('OK · Markdown 本地链接、30 项验收标准、D79 型号和上游提交格式')

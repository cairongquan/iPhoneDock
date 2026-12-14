import {execFileSync} from 'node:child_process'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'

const destinations = ['https://github.com/cairongquan/iPhoneDock.git','git@github.com:cairongquan/iPhoneDock.git']
const main = 'refs/heads/main'
const run = (cmd,...args) => execFileSync(cmd,args,{
  encoding:'utf8',stdio:['ignore','pipe','pipe'],maxBuffer:32*1024*1024,
  env:{...process.env,GIT_TERMINAL_PROMPT:'0'}
}).trimEnd()
const git = (...args) => run('git',...args)
const version = rev => git('show',rev+':CHANGELOG.md').match(/^## (v\d+\.\d+(?:\.\d+)?) ·/m)?.[1]
const restricted = /(^|\/)(\.journal|\.env[^/]*|upstream|backups|firmware|diagnostics|build|out|node_modules)(\/|$)|\.(pem|p12|key|ipsw|img|dmg|bin|log|plist|db|sqlite)(\.|$)/i
const credential = /-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----|(?:github_pat_|gh[pousr]_|sk-)[\w-]{20,}|https?:\/\/[^/\s]+:[^/\s]+@/i

function inspect(commit) {
  git('diff-tree','--root','-m','--check',commit)
  const paths = git('diff-tree','--root','-m','--no-commit-id','--name-only','--diff-filter=ACMRT','--no-renames','-r','-z',commit)
  for (const file of paths.split('\0').filter(Boolean)) {
    assert(!restricted.test(file),'禁止推送隐私目录、密钥或构建产物')
  }
  const patch = git('show','--format=%B','--no-ext-diff','--no-textconv','-m','-U0',commit)
  assert(!credential.test(patch),'疑似凭据，请在本地复查待推送提交')
}

export function publish(args, allowed=destinations) {
  const write = args[0]==='--push'
  const tags = args.slice(write ? 1 : 0)
  assert(tags.every(t=>/^(?:[a-z][a-z0-9-]*-)?v\d+\.\d+(?:\.\d+)?$/.test(t)) &&
    tags.length===new Set(tags).size,'参数格式为 [--push] [vX.Y.Z ...]')
  assert.equal(git('branch','--show-current'),'main','仅支持 main')
  assert(!git('status','--porcelain','--untracked-files=all'),'工作区不干净，请先检查改动')
  const destination = git('remote','get-url','--push','--all','origin')
  assert(allowed.includes(destination) && git('remote','get-url','--all','origin')===destination,'origin 地址不匹配或存在多个地址')
  const head = git('rev-parse','HEAD')
  const current = version(head)
  assert(current,'CHANGELOG 缺版本')
  console.log(run(process.execPath,'tools/check.mjs'))
  const refs = tags.map(t=>'refs/tags/'+t)
  const remote = () => new Map(git('ls-remote','origin',main,'refs/tags/*')
    .split('\n').map(line=>line.split('\t').reverse()))
  const before = remote()
  const base = before.get(main)
  assert(base,'找不到远端 main')
  try { git('merge-base','--is-ancestor',base,head) }
  catch { throw Error('远端提交未知、领先或分叉，请先 fetch 并审查历史') }
  const previous = version(base)
  if (previous!==current) {
    assert(tags.includes(current),'版本变动必须同时推送当前版本标签')
    const number = s => s.slice(1).split('.').map(Number)
    const [a,b,c=0]=number(previous), [x,y,z=0]=number(current)
    assert(x>a || x===a && (y>b || y===b && z>c),'项目版本必须递增')
  }
  const objects = refs.map((ref,i)=>{
    if (tags[i].startsWith('v') && /^v\d/.test(tags[i])) assert.equal(tags[i],current,'项目标签与 CHANGELOG 不一致')
    assert.equal(git('cat-file','-t',ref),'tag','必须使用带说明的标签')
    assert.equal(git('rev-parse',ref+'^{}'),head,'标签目标不是本次提交')
    const id = git('rev-parse',ref)
    assert(!credential.test(git('cat-file','tag',id)),'标签说明含疑似凭据')
    assert(!before.has(ref) || before.get(ref)===id,'远端同名标签冲突，禁止移动')
    return id
  })
  const commits = git('rev-list',base+'..'+head).split('\n').filter(Boolean)
  for (const id of commits) inspect(id)
  console.log('main',base,'→',head,'commits',commits.length,'tags',tags.join(',')||'none')
  if (!write) return
  const specs = [head+':'+main,...objects.map((id,i)=>id+':'+refs[i])]
  if (base!==head || refs.some(r=>!before.has(r))) {
    git('-c','push.followTags=false','push','--no-follow-tags','--atomic','origin',...specs)
  }
  const after = remote()
  assert.equal(after.get(main),head,'远端 main 待核验')
  refs.forEach((ref,i)=>{
    assert.equal(after.get(ref),objects[i],'远端标签对象不一致')
    assert.equal(after.get(ref+'^{}'),head,'远端标签目标不一致')
  })
  for (const ref of new Set([...before.keys(),...after.keys()])) {
    if (ref!==main && !refs.includes(ref.replace(/\^\{\}$/,''))) {
      assert(before.get(ref)===after.get(ref),'其他远端标签发生变化，请核对并发推送或本机同步工具')
    }
  }
  console.log('已核验远端 main 和全部指定标签',head)
}

if (process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  try { publish(process.argv.slice(2)) }
  catch (err) {
    console.error(err.stderr!==undefined ? 'Git 或检查命令失败，先核验远端状态、认证和本地检查输出' : err.message)
    process.exitCode=1
  }
}

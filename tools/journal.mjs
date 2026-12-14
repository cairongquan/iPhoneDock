import {appendFileSync, mkdirSync, readFileSync, existsSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'

process.chdir(fileURLToPath(new URL('../', import.meta.url)))
const git = (...args) => execFileSync('git',args,{encoding:'utf8'}).trimEnd()
const file = '.journal/events.jsonl'
const hash = s => createHash('sha256').update(s).digest('hex')
const clean = s => s.replace(/\/Users\/[^/\s)]+/g,'/Users/[local]')
  .replace(/(?:gh[pousr]_|github_pat_|sk-)[\w-]{12,}/g,'[redacted]')
  .replace(/(bearer\s+|(?:password|token|api[_-]?key|密码|密钥)\s*[:=：]\s*)\S+/gi,'$1[redacted]')
  .replace(/-----BEGIN [^-]*PRIVATE KEY-----[\s\S]*?-----END [^-]*PRIVATE KEY-----/g,'[redacted]')
const read = () => existsSync(file) ? readFileSync(file,'utf8').trim().split('\n').filter(Boolean).map(s=>JSON.parse(s)) : []
const save = event => {
  mkdirSync('.journal',{recursive:true,mode:0o700})
  appendFileSync(file,JSON.stringify({recordedAt:new Date().toISOString(),...event})+'\n',{mode:0o600})
}
function message(role,text,meta={}) {
  if (!text?.trim()) return
  save({...meta,role,text:clean(text)})
}
function change(reason,session) {
  const status = git('status','--porcelain','-uall')
  const head = git('rev-parse','HEAD')
  const tracked = execFileSync('git',['diff','--no-ext-diff','--no-textconv','HEAD'],{maxBuffer:32*1024*1024})
  const digest = hash(head+'\n'+status+'\n'+hash(tracked))
  if (reason==='PostToolUse' && read().findLast(x=>x.role==='change')?.digest===digest) return
  save({role:'change',session,reason,head,status:clean(status),digest})
}
const mode = process.argv[2]
if (mode==='hook') {
  const e = JSON.parse(readFileSync(0,'utf8'))
  const session = hash(String(e.session_id)).slice(0,16)
  const event = e.hook_event_name
  if (event==='UserPromptSubmit') message('user',e.prompt,{session})
  if (event==='Stop') message('assistant',e.last_assistant_message,{session})
  if (['UserPromptSubmit','Stop','PostToolUse'].includes(event)) change(event,session)
} else if (mode==='import') {
  const known = new Set(read().map(x=>x.id))
  for (const turn of JSON.parse(readFileSync(0,'utf8'))) {
    for (const [i,event] of turn.events.entries()) {
      const id = turn.at+'-'+i
      if (!known.has(id)) message(event.role,event.text,{id,turn:turn.turn,turnStartedAt:turn.at})
    }
  }
} else if (mode==='commits') {
  const known = new Set(read().filter(x=>x.role==='commit').map(x=>x.head))
  for (const head of git('rev-list','--reverse','HEAD').split('\n')) {
    if (!known.has(head)) save({role:'commit',head,at:git('show','-s','--format=%cI',head),
      files:clean(git('diff-tree','-m','--first-parent','--root','--no-commit-id','--name-status','-r',head))})
  }
} else if (mode==='status') {
  const totals = {}
  for (const {role} of read()) totals[role]=(totals[role]??0)+1
  console.log(JSON.stringify(totals))
} else if (mode==='change') {
  change('manual')
} else {
  assert(['user','progress','assistant','decision','correction'].includes(mode),'Use user, progress, assistant, decision, correction, change, commits or status')
  const text = readFileSync(0,'utf8')
  assert(text.trim(),'Expected message on stdin')
  message(mode,text)
}

// T03 standalone DTB build. Only verified files enter the preprocessor's input tree.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import {mkdirSync,mkdtempSync,readFileSync,renameSync,rmSync,writeFileSync} from 'node:fs'
import {dirname,join} from 'node:path'
import {fileURLToPath} from 'node:url'

process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const hash = b => createHash('sha256').update(b).digest('hex')
const json = p => JSON.parse(readFileSync(p,'utf8'))
const audit = json('docs/audits/v0.1/sources.json')
const headers = json('docs/results/d79-build-inputs.json')
assert.equal(headers.commit,audit.repos.k.commit)
const bindings = headers.files.filter(f=>f.path.startsWith('include/dt-bindings/'))
assert.equal(bindings.length,6)
const root = 'build/t03'
const dtc = join(root,'bin/dtc')
const fdtget = join(root,'bin/fdtget')
const env = {...process.env,LC_ALL:'C'}
delete env.CPATH
delete env.C_INCLUDE_PATH
const run = (cmd,...args) => execFileSync(cmd,args,{env,encoding:'utf8',stdio:['ignore','pipe','inherit']}).trim()
const apple = 'arch/arm64/boot/dts/apple/'
const get = (file,node,prop,type='s') => run(fdtget,'-t',type,file,node,prop)

function verify(file) {
  const model = get(file,'/','model')
  assert.equal(get(file,'/','compatible'),'apple,d79 apple,t8030 apple,arm-platform')
  assert.equal(model,'Apple iPhone SE (2nd generation)')
  const cpus = run(fdtget,'-l',file,'/cpus').split('\n').filter(s=>s.startsWith('cpu@'))
  assert.equal(cpus.length,6)
  const alias = name => get(file,'/aliases',name)
  const touch = alias('touchscreen0')
  assert.equal(get(file,touch,'compatible'),'apple,d79-touchscreen')
  assert.equal(get(file,touch,'firmware-name'),'apple/dfrmtfw-d79-c1f5d-5.bin')
  assert.equal(get(file,touch,'touchscreen-size-x','u'),'750')
  assert.equal(get(file,touch,'touchscreen-size-y','u'),'1334')
  for (const radio of ['wifi0','bluetooth0']) assert.equal(get(file,alias(radio),'brcm,board-type'),'apple,fiti')
  const usb = get(file,'/__symbols__','usb_drd')
  assert.equal(get(file,usb,'dr_mode'),'peripheral')
  assert.equal(get(file,usb,'maximum-speed'),'high-speed')
  assert.equal(get(file,'/chosen/framebuffer@0','status'),'disabled')
  const data = readFileSync(file)
  return {model,cpuNodes:cpus.length,bytes:data.length,sha256:hash(data)}
}

function compile(work) {
  const inputs = audit.files.filter(f=>f.repo==='k' && f.path.startsWith(apple) &&
    /^t8030(?:-d79\.dts|(?:-common|-iphone|-pmgr)?\.dtsi)$/.test(f.path.slice(apple.length)))
  assert.equal(inputs.length,5)
  for (const {repo,path,sha256} of [...inputs,...bindings]) {
    assert(repo==='k' && !path.includes('..') && !path.startsWith('/'))
    const bytes = readFileSync(join('upstream/k',path))
    assert.equal(hash(bytes),sha256,'Unexpected source: '+path)
    const out = join(work,path)
    mkdirSync(dirname(out),{recursive:true})
    writeFileSync(out,bytes)
  }
  const source = join(work,'d79.dts')
  const dtb = join(work,'t8030-d79.dtb')
  run('clang','-E','-P','-x','assembler-with-cpp','-nostdinc','-undef','-D__DTS__',
    '-I',join(work,'include'),join(work,apple,'t8030-d79.dts'),'-o',source)
  run(dtc,'-@','-I','dts','-O','dtb','-o',dtb,source)
  return dtb
}

const args = process.argv.slice(2)
if (args.length) {
  assert(args.length===2 && args[0]==='--verify','Use --verify <DTB path relative to repository root>')
  console.log(verify(args[1]))
} else {
  const version = run(dtc,'-v')
  assert.equal(version,'Version: DTC 1.7.2')
  const work = mkdtempSync(join(root,'dtb-'))
  try {
    const first = compile(join(work,'first'))
    const second = compile(join(work,'second'))
    const result = verify(first)
    assert.deepEqual(verify(second),result)
    assert(readFileSync(first).equals(readFileSync(second)),'DTB bytes differ')
    const report = {commit:headers.commit,dtc:version,clang:run('clang','--version').split('\n')[0],
      identicalBuilds:2,...result}
    renameSync(first,join(root,'t8030-d79.dtb'))
    writeFileSync(join(root,'report.json'),JSON.stringify(report,null,2)+'\n')
    console.log(report)
  } finally {
    rmSync(work,{recursive:true,force:true})
  }
}

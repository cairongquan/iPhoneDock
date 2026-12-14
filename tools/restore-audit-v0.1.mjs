// Restore only the pinned public evidence. Never execute or replace a source file.
import {createHash} from 'node:crypto'
import {mkdir, readFile, writeFile} from 'node:fs/promises'
import {dirname, join} from 'node:path'
import assert from 'node:assert/strict'

const args = process.argv.slice(2)
const j210 = args[0] === '--j210'
if (j210) args.shift()
const dtb = !j210 && args[0] === '--dtb'
if (dtb) args.shift()
const local = args[0] === '--from' && args.length === 2
assert(local || (args.length === 1 && args[0] === '--download'),
  'Use [--dtb|--j210] --download or [--dtb] --from <existing evidence directory>')
const manifest = JSON.parse(await readFile(j210 ? 'docs/audits/v0.3.0/sources.json' : 'docs/audits/v0.1/sources.json', 'utf8'))
if (dtb) {
  const extras = JSON.parse(await readFile('docs/results/d79-build-inputs.json', 'utf8'))
  assert.equal(extras.commit, manifest.repos.k.commit)
  manifest.files.push(...extras.files)
}
const hash = bytes => createHash('sha256').update(bytes).digest('hex')

async function download({url, commit}, path, expected) {
  const repo = url.match(/^https:\/\/github\.com\/([\w.-]+\/[\w.-]+)$/)?.[1]
  assert(repo && /^[a-f0-9]{40}$/.test(commit))
  const errors = []
  const endpoints = [
    'https://raw.githubusercontent.com/' + repo + '/' + commit + '/' + path,
    'https://api.github.com/repos/' + repo + '/contents/' + path + '?ref=' + commit
  ]
  const token = process.env.GITHUB_TOKEN
  if (token) endpoints.reverse()
  for (const endpoint of endpoints) {
    try {
      const headers = {Accept: 'application/vnd.github.raw+json'}
      if (token && new URL(endpoint).origin === 'https://api.github.com') {
        headers.Authorization = 'Bearer ' + token
      }
      const response = await fetch(endpoint, {
        headers, redirect: 'error',
        signal: AbortSignal.timeout(15000)
      })
      if (!response.ok) throw Error('HTTP ' + response.status)
      const bytes = Buffer.from(await response.arrayBuffer())
      if (hash(bytes) !== expected) throw Error('SHA-256 mismatch')
      return bytes
    } catch (err) {
      errors.push(err.message)
    }
  }
  throw Error(errors.join(' / '))
}

async function restore({repo, path, sha256}) {
  assert(/^[ockh]$/.test(repo) && path.split('/').every(s => /^[\w.-]+$/.test(s) && s !== '..'))
  const target = join(j210 ? 'upstream/j210' : 'upstream', repo, path)
  try {
    const existing = await readFile(target)
    assert.equal(hash(existing), sha256, 'Existing evidence differs, kept intact')
    return
  } catch (err) {
    if (err.code !== 'ENOENT') throw err
  }
  const data = local ? await readFile(join(args[1], repo, path))
    : await download(manifest.repos[repo], path, sha256)
  assert.equal(hash(data), sha256, 'Source SHA-256 mismatch')
  await mkdir(dirname(target), {recursive:true})
  await writeFile(target, data, {flag:'wx'})
}

const queue = manifest.files.values()
let failed = 0
async function worker() {
  for (const file of queue) {
    try {
      await restore(file)
    } catch (err) {
      failed++
      console.error(file.repo + '/' + file.path, err.message)
    }
  }
}
await Promise.all(Array.from({length:4}, worker))
console.log('Evidence verified:', manifest.files.length - failed, '/', manifest.files.length)
if (failed) process.exitCode = 1

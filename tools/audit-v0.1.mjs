import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {join} from 'node:path'
import assert from 'node:assert/strict'

const manifest = JSON.parse(readFileSync('docs/audits/v0.1/sources.json', 'utf8'))
const sources = new Map()
for (const {repo, path, sha256} of manifest.files) {
  const key = join(repo, path)
  const bytes = readFileSync(join(process.argv[2] ?? 'upstream', key))
  assert.equal(createHash('sha256').update(bytes).digest('hex'), sha256, key)
  sources.set(key, bytes.toString())
}
const dts = 'k/arch/arm64/boot/dts/apple/'
const config = sources.get('k/arch/arm64/configs/orchard_apple16k_defconfig')
assert(sources.get('o/kernel/upstream.lock').includes('commit=' + manifest.repos.k.commit))
for (const [board, module, driver, option] of [
  ['d79', 'fiti', 'apple_z2', 'Z2'],
  ['n104', 'moana', 'apple_hidspi_ts', 'HIDSPI']
]) {
  const profile = sources.get('o/devices/' + board + '/device.toml')
  const name = 't8030-' + board
  assert(profile.includes('platform = "apple-16k"') && profile.includes('dtb = "' + name + '"'))
  assert(sources.get(dts + 'Makefile').includes('dtb-$(CONFIG_ARCH_APPLE) += ' + name + '.dtb'))
  const tree = sources.get(dts + name + '.dts')
  assert(tree.includes('"apple,' + module + '"'))
  const match = '"apple,' + board + '-touchscreen"'
  assert(tree.includes(match) && sources.get('k/drivers/input/touchscreen/' + driver + '.c').includes(match))
  assert(config.includes('CONFIG_TOUCHSCREEN_APPLE_' + option + '=m'))
}
const firmware = sources.get(dts + 't8030-d79.dts').match(/firmware-name = "([^"]+)"/)[1]
assert(sources.get('o/devices/d79/firmware.json').includes('lib/firmware/' + firmware))
assert(sources.get(dts + 't8030-common.dtsi').includes('dr_mode = "peripheral"'))
assert(config.includes('CONFIG_DRM_AGX=m'))
assert(sources.get('o/devices/d79/device.toml').includes('gpu_desktop = "missing"'))
console.log('OK · ' + sources.size + ' source hashes, kernel pin, board targets, touch, radio, USB and GPU declarations')

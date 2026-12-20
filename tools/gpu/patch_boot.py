"""Insert the shared A12 GFX input into a J210 boot.json. No firmware bytes."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PIN = '91e17c9165ac861d032ca911694fbea7840e09fb53bb9ef31fe6cee3bd1bfe7f'


def require(cond: bool, msg: str) -> None:
    if not cond:
        raise SystemExit(msg)


def patch(boot: dict, gfx: dict) -> dict:
    require(boot.get('device') in ('iPad11,1', 'iPad11,2'), 'expected J210/J211 product')
    require(boot.get('schema') == 1, 'unexpected schema')
    require(isinstance(boot.get('firmware'), list) and boot['firmware'], 'missing firmware')
    entry = boot['firmware'][0]
    inputs = entry.setdefault('inputs', {})
    require('SIO' in inputs, 'missing SIO')
    require(gfx.get('sha256') == PIN, 'GFX digest mismatch')
    existing = inputs.get('GFX')
    require(existing is None or existing.get('sha256') == PIN, 'conflicting GFX already present')
    inputs['GFX'] = gfx
    loaded = entry.setdefault('loaded_by_iboot', [])
    require(isinstance(loaded, list), 'loaded_by_iboot type')
    if 'GFX' not in loaded:
        require(loaded in ([], ['SIO']), f'unexpected loaded_by_iboot before patch: {loaded}')
        if 'SIO' not in loaded:
            loaded.append('SIO')
        loaded.append('GFX')
    require(loaded == ['SIO', 'GFX'], f'unexpected loaded_by_iboot {loaded}')
    return boot


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('boot_json', type=Path)
    ap.add_argument('--gfx', type=Path, default=HERE / 'gfx-fragment.json')
    ap.add_argument('-o', '--output', type=Path)
    ap.add_argument('--check', action='store_true', help='validate only')
    args = ap.parse_args(argv)
    boot = json.loads(args.boot_json.read_text())
    gfx = json.loads(args.gfx.read_text())
    out = patch(boot, gfx)
    text = json.dumps(out, indent=2) + '\n'
    if args.check:
        print('OK', out['firmware'][0]['loaded_by_iboot'], out['firmware'][0]['inputs']['GFX']['sha256'][:16])
        return 0
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

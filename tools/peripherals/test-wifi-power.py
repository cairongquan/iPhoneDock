"""Offline checks for J210 AMFM routing and board-specific radio candidates."""
from pathlib import Path
from runpy import run_path
from copy import deepcopy
import hashlib
import json

here = Path(__file__).resolve().parent
board = run_path(str(here / 'j210-board.py'))
adt = board['load'](Path.home() / 'Library/Caches/orchard/files' / ('sha256-' + board['PIN']))
probe = board['wireless']
assert probe(adt)['reg_on_smc_gpio'] == 19
for node, key in [('@amfm','function-reg_on'), ('@amfm','function-pcie_port_control'),
                  ('wlan','amfm-managed-port-control'), ('apcie/pci-bridge2','AAPL,phandle'),
                  ('smc/iop-smc-nub/smc-pmu','AAPL,phandle')]:
    bad = deepcopy(adt)
    if node == 'wlan':
        del bad[node][key]
    else:
        bad[node][key] = bytes(len(bad[node][key]))
    try:
        probe(bad)
    except ValueError:
        continue
    raise AssertionError(key)
fw = here.parents[1] / 'build/tablet/radio-candidates'
files = [v for v in json.loads((here / 'meekoa.json').read_text()).values() if v[0].startswith('brcmfmac')]
assert len(files) == 5
for name, pin in files:
    assert hashlib.sha256((fw / name).read_bytes()).hexdigest() == pin
print('PASS J210 SMC, PCIe port, five negative checks and five WLAN hashes')

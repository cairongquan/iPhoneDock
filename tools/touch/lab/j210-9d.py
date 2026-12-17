"""Produce an isolated J210 experiment from the audited apple_z2 source."""
import hashlib
from pathlib import Path
base = Path(__file__).resolve().parents[3]/'build/j210-protocol'
src = (base/'apple_z2.c').read_bytes()
if hashlib.sha256(src).hexdigest() != '32e19cc835a1db4b044a7aa7defa014fba989856a5c4ad3e82bfe7fff8b6c6a5':
    raise SystemExit('unexpected Z2 source')
old = 'if (apple_z2_is_j71b(z2) && status == 2 && !len)'
new = '''if (status == 2 && !len &&
	    (apple_z2_is_j71b(z2) ||
	     (apple_z2_is_j171a(z2) &&
	      of_device_is_compatible(z2->spidev->dev.of_node,
				      "apple,j210-touchscreen"))))'''
text = src.decode()
if text.count(old)!=1 or '0x9d, &status, &len' not in text.split(old)[0][-400:]:
    raise SystemExit('unexpected 9d path')
(base/'candidate.c').write_text(text.replace(old,new))

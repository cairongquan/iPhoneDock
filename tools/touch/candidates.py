"""Generate review-only driver diffs under ignored build/. No deployment."""
from pathlib import Path
import hashlib, difflib

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / 'build'
SMC = 'drivers/mfd/macsmc.c'
Z2 = 'drivers/input/touchscreen/apple_z2.c'
pins = {
    'audit': ('89260172b1aa8208cdb120eca04064b9f4a16b55fddf28f8b1e87315fb6c9148',
              '32e19cc835a1db4b044a7aa7defa014fba989856a5c4ad3e82bfe7fff8b6c6a5'),
    'lab': ('833d4ba400bad827089b97592ca91e585a9ae4aac62d508485ab093046cdcf12',
            '40e0fffce9f7303ecb889801e55dfd1dc1981a98994cec9c42f104e1c93567e4')
}

def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(old)
    return s.replace(old,new)

def smc(s):
    keys = ['rLD5','rLDn','CHIS','CH0R','NTAP','#KEY','CHCE','CHCC','BSFC','CHSC','B0AV','B0RM']
    cases = ''.join(f'\tcase 0x{k.encode().hex()}: return "{k}";\n' for k in keys)
    marker = 'static int apple_smc_cmd_locked('
    s = once(s, marker, '''static const char *j210_diag_key(u64 cmd, u64 arg)
{
	if (cmd == SMC_MSG_GET_KEY_BY_INDEX)
		return "index";
	switch (arg) {
''' + cases + '''	default: return "other";
	}
}

''' + marker)
    for phase, old, error in [('send',r'"Failed to send command\n"', 'ret'),
                               ('reply','"Command timed out (%llx)", msg','-ETIMEDOUT')]:
        label = 'Failed to send command' if phase=='send' else 'Command timed out'
        new = f'''dev_err_ratelimited(smc->dev,
				    "{label} phase={phase} rc=%d op=%02x key=%s id=%u\\n",
				    {error}, (unsigned int)cmd, j210_diag_key(cmd, arg),
				    (unsigned int)smc->msg_id);'''
        s = once(s, 'dev_err(smc->dev, '+old+');', new)
    return s

def touch(s):
    if 'j210-touchscreen' in s:
        raise ValueError('already supported')
    for tag in ['.compatible = "apple,j171a-touchscreen"', '.name = "j171a-touchscreen"']:
        line, = [l for l in s.splitlines() if tag in l]
        s = once(s,line,line.replace('j171a-touchscreen','j210-touchscreen')+'\n'+line)
    return s

for name, hashes in pins.items():
    for file, sha, transform in zip((SMC,Z2), hashes, (smc,touch)):
        src = BUILD/'smc'/Path(file).name if name=='audit' else BUILD/'v035'/file
        if hashlib.sha256(src.read_bytes()).hexdigest()!=sha:
            raise ValueError(f'unverified {src}')
        old = src.read_text()
        new = transform(old)
        out = BUILD/'v035'/name/Path(file).name
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(new)
        out.with_suffix('.patch').write_text(''.join(difflib.unified_diff(
            old.splitlines(True),new.splitlines(True),'a/'+file,'b/'+file)))
        print(name,file,'OK')

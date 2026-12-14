"""Fetch the locked kernel from GitHub. Resume an existing partial tree in batches."""
import concurrent.futures
import os
from pathlib import Path
import subprocess

PIN = '6f022a996b9d5a4696cd5aa183085788641af508'
TREE = 'ee2bfcb53a30d8bb356c0345be35c4ef0fd486ee'
URL = 'https://github.com/OrchardLinux/linux.git'
ROOT = Path(__file__).resolve().parents[2] / 'build/v031'
ROOT.mkdir(parents=True, exist_ok=True)
# A cache recovered from an interrupted archive can be referenced via a local
# alternate. The verifier has no promisor remote and cannot fetch implicitly.
repo = ROOT / ('offline.git' if (ROOT / 'offline.git').is_dir() else 'linux.git')
env = dict(os.environ, GIT_TERMINAL_PROMPT='0')

def git(*args, **kwargs):
    return subprocess.check_output(['git', '-C', str(repo), *args], env=env, **kwargs)

def missing():
    if git('rev-parse', '--verify', PIN+'^{tree}').decode().strip() != TREE:
        raise SystemExit('Wrong root tree')
    objects = git('rev-list', '--objects', '--missing=print', PIN).splitlines()
    return [x[1:] for x in objects if x.startswith(b'?')]

def fetch(batch):
    git('-c', 'fetch.negotiationAlgorithm=noop', '-c', 'http.version=HTTP/1.1',
        '-c', 'http.lowSpeedLimit=500', '-c', 'http.lowSpeedTime=90',
        'fetch', '--no-tags', '--no-auto-gc', '--no-write-fetch-head', '--stdin',
        URL, input=b'\n'.join(batch)+b'\n', timeout=360)
    print('Received batch of', len(batch), flush=True)

if __name__ == '__main__':
    if not repo.exists():
        subprocess.run(['git', 'init', '--bare', str(repo)], check=True)
    if subprocess.run(['git', '-C', str(repo), 'cat-file', '-e', PIN+'^{commit}'],
                      stderr=subprocess.DEVNULL).returncode:
        git('-c', 'http.version=HTTP/1.1', 'fetch', '--no-tags', '--depth=1',
            '--filter=blob:none', URL, PIN, timeout=360)
    todo = missing()
    print('Missing before fetch:', len(todo), flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        jobs = [pool.submit(fetch, todo[i:i+96]) for i in range(0,len(todo),96)]
        for job in jobs:
            job.result()
    left = missing()
    if left:
        raise SystemExit(f'{len(left)} objects remain')
    print('Verified commit, root tree and local object availability')

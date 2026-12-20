"""Run on the Mac after separate approval for user files and the socket service."""
import base64
from pathlib import Path
import shlex
import subprocess
import sys

folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parent/'full'))
import run


def desktop(game):
    name='星轨试飞 · A12' if game else 'A12 性能面板'
    icon='applications-games' if game else 'utilities-system-monitor'
    category='Game;ArcadeGame;' if game else 'System;Monitor;'
    share='/home/tablet/.local/share/'
    args=(share+'j210-gpu/gpu-session.py run /usr/bin/python3 -B '+share+'j210-meter/orbit.py'
          if game else share+'j210-meter/panel.py')
    return (f'[Desktop Entry]\nType=Application\nName={name}\nIcon={icon}\n'
            f'Exec=/usr/bin/python3 -B {args}\nTerminal=false\nCategories={category}\n')


def install():
    ssh=run.connect('online')
    password=(run.install/'password').read_bytes().splitlines()[0]+b'\n'
    user='/home/tablet/.local/share/'
    system='/etc/systemd/system/'
    lib='/usr/local/lib/j210-meter/'
    paths={lib+'collector.py':(folder/'collector.py').read_bytes()}
    for name in ['j210-meter.socket','j210-meter@.service']:
        paths[system+name]=(folder/name).read_bytes()
    apps={user+'j210-meter/'+f:(folder/f).read_bytes() for f in ['panel.py','orbit.py']}
    for game in (True,False):
        apps[user+'applications/j210-'+('orbit' if game else 'meter')+'.desktop']=desktop(game).encode()
    def execute(script,root=False):
        cmd=("sudo -S -p '' " if root else '')+'/usr/bin/python3 -IB -c '+shlex.quote(script)
        subprocess.run(ssh+[cmd],input=password if root else b'',check=True,timeout=30)
    def create(files,dest,finish):
        encoded={k:base64.b64encode(v).decode() for k,v in files.items()}
        return f"""
import base64,subprocess,os
from pathlib import Path
dest=Path({dest!r})
created=[]
dest.mkdir(mode=0o755 if os.geteuid()==0 else 0o700)
try:
    for name,blob in {encoded!r}.items():
        path=Path(name)
        data=base64.b64decode(blob)
        with path.open('xb') as stream:
            created.append(path)
            stream.write(data)
        if path.read_bytes()!=data:
            raise ValueError('readback')
        if name.endswith('.desktop'):
            subprocess.run(['desktop-file-validate',name],check=True)
    {finish}
except BaseException:
    for path in created:
        path.unlink(missing_ok=True)
    dest.rmdir()
    raise
"""
    execute("""from pathlib import Path
import os
if Path.home()!=Path('/home/tablet') or not Path.home().joinpath('.local/share/j210-gpu/gpu-session.py').is_file():
    raise SystemExit('requires J210 GPU launcher')
""" + f"""for p in {list(paths)+list(apps)+[lib.rstrip('/'),user+'j210-meter','/run/j210-meter.sock']!r}:
    if os.path.lexists(p):
        raise SystemExit('already exists '+p)
""")
    execute(create(paths,lib,"subprocess.run(['systemd-analyze','verify','j210-meter.socket','j210-meter@.service'],check=True)"),True)
    try:
        execute("""import subprocess
subprocess.run(['systemctl','daemon-reload'],check=True)
subprocess.run(['systemctl','enable','--now','j210-meter.socket'],check=True)
""",True)
        execute(create(apps,user+'j210-meter','print("validated app files and both .desktop entries")'))
    except BaseException:
        execute(f"""from pathlib import Path
import subprocess
subprocess.run(['systemctl','disable','--now','j210-meter.socket'])
for name in {list(paths)!r}:
    Path(name).unlink(missing_ok=True)
Path({lib!r}).rmdir()
subprocess.run(['systemctl','daemon-reload'])
""",True)
        raise


if __name__=='__main__':
    install()

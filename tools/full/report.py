"""Summarize only evidence from the current run. No implicit hardware passes."""
import json
from pathlib import Path
import os


def workspace_ok(result):
    return (result.get('display')=='Xvfb' and result.get('compositor') is True
            and result.get('application') is True and result.get('samples')==6
            and 5<=result.get('distinct',0)<=6)


def browser_ok(result,agx):
    return (result.get('display')=='Xvfb' and result.get('agx_open') is agx
            and not result.get('error') and result.get('verified',0)>=60
            and result.get('samples')==6 and 5<=result.get('changing',0)<=6)


def decoder_ok(result):
    return (result.get('path')=='avd_candidate' and result.get('frames')==150
            and bool(result.get('device')) and not result.get('error'))


def active(properties):
    fields=dict(s.split('=',1) for s in properties.splitlines() if '=' in s)
    required={'Display':':0','Type':'x11','Active':'yes','LockedHint':'no','Class':'user'}
    return all(fields.get(k)==v for k,v in required.items())


def summary(r):
    checks={}
    def add(name,ok,detail):
        checks[name]={'ok':ok,'detail':detail}

    add('CPU 双簇',r.get('cpu',False),'六线程短测')
    add('蓝牙服务',r.get('bluetooth',False),'上电与 A2DP 双向注册，未配对实播')
    for codec in ('h264','hevc'):
        result=r.get(codec,{})
        add(codec.upper()+' 硬解',decoder_ok(result),result.get('error') or result.get('path','未测'))
    m=r.get('media',{})
    blockers=[]
    if not m.get('tx1a_44'): blockers.append('缺 tx1a DMA')
    if m.get('i2c2')=='disabled': blockers.append('I²C 2 关闭')
    if not m.get('max98728_alias'): blockers.append('未检出 MAX98728 别名')
    add('内置扬声器',False,'，'.join(blockers+['未验证实播']))
    agx=r.get('agx',False)
    add('Vulkan 硬件绘制',agx,r.get('surface','未测'))
    add('CPU 与 GPU 并发',agx and r.get('joint',False),'六进程覆盖绘制区间')
    add('内屏窗口回读',agx and r.get('foreground',False),
        'X11 末帧' if r.get('foreground') else '未测或会话不在前台')
    w=r.get('workspace',{})
    add('GPU 工作区',workspace_ok(w),w.get('error') or
        f"隔离显示，外层窗口变化采样 {w.get('distinct',0)}/{w.get('samples',0)}")
    for key,name in [('cpu','Firefox 软件对照'),('agx','Firefox WebGL 加速')]:
        b=r.get('browser_'+key,{})
        add(name,browser_ok(b,key=='agx'),str(b.get('error','隔离显示' if b else '未测'))+
            '，通过像素检查的帧数 '+str(b.get('verified',0)))
    return checks


def save(path,r):
    checks=summary(r)
    code=0 if all(c['ok'] for c in checks.values()) else 3
    data=dict(r,checks=checks,exit_code=code)
    path=Path(path)
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    os.replace(tmp,path)
    print('\nJ210 本轮结果')
    for name,c in checks.items():
        print('通过' if c['ok'] else '未通过或未测',name,'·',c['detail'])
    print('整机退出码',code,'·',path)
    return code

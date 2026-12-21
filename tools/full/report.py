"""Summarize only evidence from the current run. No implicit hardware passes."""
import json
from pathlib import Path
import os


def workspace_ok(result,display='Xvfb'):
    return (display in ('Xvfb','X11') and result.get('display')==display and not result.get('error') and result.get('compositor') is True
            and result.get('application') is True and result.get('samples')==6
            and 5<=result.get('distinct',0)<=6)


def browser_ok(result,agx,display='Xvfb'):
    return (display in ('Xvfb','Xephyr') and result.get('display')==display and result.get('agx_open') is agx
            and not result.get('error') and result.get('verified',0)>=120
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
    if m.get('unsafe_module')=='on' or m.get('unsafe_cmdline'):
        blockers.append('检测到扬声器保护绕过，禁止试音')
    elif m.get('unsafe_module')!='off':
        blockers.append('未确认功放模块保护开关')
    if 'sio44' in m: blockers.append('SIO 44 状态 '+m['sio44'])
    if not m.get('tx1a_44'): blockers.append('缺 tx1a DMA')
    if m.get('shim44') is False: blockers.append('缺 J210 SIO 44 配置')
    if m.get('speaker_nodes')==0: blockers.append('无 T8020 声卡节点')
    if 'amp_bound' in m: blockers.append(f"功放绑定 {m['amp_bound']}/2")
    if 'max98728_bound' in m:
        blockers.append(f"MAX98728 驱动名匹配 {m['max98728_bound']}/2")
    if m.get('speaker_nodes') and not m.get('protection_requested'):
        blockers.append('未确认声卡请求保护')
    if m.get('i2c2')=='disabled': blockers.append('I²C 2 关闭')
    if not m.get('max98728_alias'): blockers.append('未检出 MAX98728 别名')
    add('内置扬声器',False,'，'.join(blockers+['未验证反馈限幅与实播']))
    add('MCA 发送路径配置',bool(m.get('mca')=='apple-mca' and m.get('sio')=='apple-sio-rtkit'
        and m.get('tx1a_44') and m.get('shim44') and m.get('sio44') in ('idle','busy')),
        '仅核对 tx1a → SIO 44 和配置记录，不代表播放')
    add('XFCE 面板环境 GL',r.get('foreground') is True and r.get('login_gl')=='A12',
        str(r.get('login_gl','未测'))+'，只验证面板环境下的 GLX')
    agx=r.get('agx',False)
    add('Vulkan 硬件绘制',agx,r.get('surface','未测'))
    add('CPU 与 GPU 并发',agx and r.get('joint',False),'六进程覆盖绘制区间')
    add('内屏窗口回读',agx and r.get('foreground',False),
        'X11 末帧' if r.get('foreground') else '未测或会话不在前台')
    panel=r.get('panel_workspace',{})
    add('内屏 GPU 工作区',workspace_ok(panel,'X11'),panel.get('error') or
        (f"X11 窗口不同采样 {panel.get('distinct',0)}/{panel.get('samples',0)}" if panel else '未测'))
    xfce=r.get('xfce',{})
    add('内屏嵌套 XFCE',workspace_ok(xfce,'X11'),xfce.get('error') or
        (f"xfwm4 与应用，变化采样 {xfce.get('distinct',0)}/6" if xfce else '未测'))
    browser=xfce.get('browser',{})
    add('嵌套 XFCE 继承 GPU 的 Firefox',workspace_ok(xfce,'X11') and browser_ok(browser,True,'Xephyr'),
        '可见画布重绑，校验帧数 '+str(browser.get('verified',0)) if browser else '未测')
    w=r.get('workspace',{})
    add('GPU 工作区',workspace_ok(w),w.get('error') or
        f"隔离显示，外层窗口变化采样 {w.get('distinct',0)}/{w.get('samples',0)}")
    for target in ('texture','pbuffer','vao','vao_rebind'):
        pair=[r.get('gles_'+target+'_'+b,{}) for b in ('cpu','agx')]
        ok=all(v.get('verified')==120 and v.get('target')==target and not v.get('error') for v in pair)
        ok=ok and 'llvmpipe' in pair[0].get('renderer','') and 'Apple A12' in pair[1].get('renderer','')
        add('GLES '+target,ok,'软件 / A12 校验帧数 '+ ' / '.join(str(v.get('verified',0)) for v in pair))
    for suffix,label in [('', '默认画布'),('_compose','离屏合成'),('_detached','未挂载合成'),('_rebind','可见画布重绑'),
                         ('_slot0','属性位置 0'),('_slot1','属性位置 1')]:
        for key,name in [('cpu','软件对照'),('agx','A12')]:
            b=r.get('browser_'+key+suffix,{})
            add('Firefox '+label+' '+name,browser_ok(b,key=='agx'),
                str(b.get('error','隔离显示' if b else '未测'))+'，通过像素检查的帧数 '+str(b.get('verified',0)))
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

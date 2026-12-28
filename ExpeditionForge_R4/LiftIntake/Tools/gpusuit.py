from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *

"""Local DX12 driver isolation. Only touch the disposable H/Build/Sim working copy."""
sys.path[:0]=[str(B/'UE'),str(B/'RigLab/B4')]
def trial(d):
    assert SITE=='simulation' and ROOT==(H/'Build/Sim').resolve()
    import ps_lift as pl,b4_passenger as sh
    b=asset(pl.TRAVELLER)
    p={};pl.columns(p)
    meta={}
    sh.install(b,pl.TRAVELLER,meta)
    opt=ARGS.split(',')
    props={}
    for n in (sh.BODY07,sh.SLEEVE07):
        c=sh.sub(b,n,u.SkeletalMeshComponent,sh.BODY07 if n==sh.SLEEVE07 else '')
        if 'cache'in opt:sh.props(c,skin_cache_usage=[u.SkinCacheUsage.ENABLED])
        if 'noblur'in opt:sh.props(c,per_bone_motion_blur=False)
        props[n]={}
        for k in 'skin_cache_usage per_bone_motion_blur'.split():
            try:props[n][k]=str(get(c,k))
            except Exception:pass
    methods=pl.methods(True)+sh.functions(meta)
    s=pl.form(methods)
    if 'prime'in opt:
        marker=pl.user('SetTickableWhenPaused',True)
        assert marker in s
        s=s.replace(marker,pl.user('SH07Pressure')+'\n'+marker,1)
    if 'late'in opt:
        k=pl.user('SH07Pressure');assert k in s
        s=s.replace(k,pl.iff(pl.gt(pl.me('B4Time'),.25),k))
    if 'nomorph'in opt:
        k=pl.user('SH07Pressure');assert k in s
        s=s.replace(k,'')
    if 'nomin'in opt:
        assert '0.00033'in s
        s=s.replace('0.00033','0.0')
    if 'agile'in opt:
        assert '0.00033'in s
        s=s.replace('0.00033','0.002')
    if 'nosuit'in opt:
        k=pl.user('SH07Pose')
        assert k in s
        s=s.replace(k,'')
    pl.defvars(b,p)
    pl.functions(b,[k.split(chr(96))[1]for k in methods if k.startswith('(fn ')])
    pl.build(b)
    r=pl.tool(False,'Write',b.get_path_name(),s,'')
    odd=[str(w)for w in r.warnings if 'was kept (writes upsert)'not in str(w)]
    assert r.revision and not odd,odd[:4]
    pl.build(b)
    pl.defaults(b,p)
    pl.save(b)
    d['props']=props;d['opt']=opt;d['content']=pl.TRAVELLER;d['compile']=str(get(b,'status'))
    stamp(str((d['compile'],props)))
run(trial)


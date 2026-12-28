"""Snapshot the approved guide and controls changes. No access to player slots is required."""
from flight import *
from deliverflight import TARGET,validate_build
from gamebuild import job
PREV='BatteryFlight10'
EDITION='R4FlightC'
FILES={'Config/DefaultGame.ini','Content/Polar/B4/Gameplay/LFT/BP_LFT_CabinHUD.uasset'}
FILES.update('Content/Polar/Logic/'+n+'.uasset' for n in ('BP_PS_Visor','BP_PS_Pilot','T_PS_Console','T_PS_Folio','T_PS_Instrument'))
PY=set('gallery sector glass_director glass_flight glass_kit glass_orbit glass_watch ps_glass ps_hud ps_liftpanel wayfinding storyhud'.split())
SUPPORT_FILES=set('visor.py visor_live.py Afterlight/folio.py Afterlight/etch.py Art/Visor/T_PS_Console.png'.split())
def snapshots():
    dirs=[LIVE/'Saved/SaveGames',TARGET/'PolarShift/Saved/SaveGames']
    return {f.relative_to(W).as_posix():digest(f) for p in dirs for f in p.rglob('*') if f.is_file()}
def expect(what,expected):
    if set(what)!=set(expected):
        raise RuntimeError(('Unexpected delta',sorted(set(what)^set(expected))))
def freeze(tag):
    assert tag.startswith('BatteryRoute') and not key(tag).exists()
    root=key(tag)
    prev=read(key(PREV)/'freeze.json')
    checks={}
    for phase in ['player-AfterlightB4','glass-wayfinding','liftpanel-glass','hud-bscode']:
        result=QB/'Checks'/(phase+'.json')
        assert read(result)['status']=='ok',phase
        log=(QB/'Logs'/(phase+'.log')).read_text('utf8',errors='replace')
        assert 'Success - 0 error(s)' in log and 'Compiled with errors' not in log,phase
        checks[phase]=digest(result)
    assert signature(LIVE)==prev['inputs']
    updated=signature(QE)
    changes=delta(prev['inputs'],updated)
    expect(changes,(LIVE.name+'/'+f for f in FILES))
    scripts={p.relative_to(SUPPORT).as_posix():digest(p)for p in (QB/'UE').glob('*.py') if p.stem not in HELPERS}
    mods=[k for k,h in scripts.items()if prev['scripts'].get(k)!=h]
    expect(mods,(B.name+'/UE/'+n+'.py'for n in PY))
    original=read(key(PREV)/'freeze.json')
    assert all(digest(W/f)==h for f,h in original['scripts'].items())
    extra=set(sidecars())|{B.name+'/'+n for n in SUPPORT_FILES}
    side={B.name+'/Data/Logic/'+n+'.'+z+'.txt'for n in ['BP_PS_Pilot','BP_PS_Visor','BP_LFT_CabinHUD']for z in ['graph','source']}
    side.update(B.name+'/Art/Flight/'+n for n in ['engraved.json','T_PS_Folio.png','T_PS_Instrument.png'])
    side.update(B.name+'/'+n for n in SUPPORT_FILES)
    expect(extra,side)
    older={k:publish.hashed(W/k) for k in sorted(extra)}
    for k in extra:
        if k in original.get('sidecars',{}):assert older[k]==original['sidecars'][k],k
    revision(tag,LIVE)
    data=read(root/'freeze.json')
    assert data['inputs']==prev['inputs'] and data['scripts']==prev['scripts']
    for k in sorted(set(changes)|set(mods)|extra):
        assert (root/k).resolve().is_relative_to(root)
        copy_verified(SUPPORT/k,root/k)
    data['inputs']=updated
    data['scripts'].update({k:scripts[k]for k in mods})
    data['sidecars']={k:digest(root/k)for k in sorted(extra)}
    data['wayfinding']=dict(base=PREV,campaign_only=True,checks=checks,at=publish.stamp(),prior=older,
                            assets=sorted(changes),source=sorted(mods))
    assert signature(root/LIVE.name)==updated
    assert all(digest(root/k)==h for k,h in data['scripts'].items())
    write(root/'freeze.json',data)
    print('Sealed',tag,len(updated),len(changes),'inputs changed',len(mods),'source deltas',len(extra),'authoring files')
if __name__=='__main__':freeze(sys.argv[1])

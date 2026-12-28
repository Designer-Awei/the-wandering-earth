from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *

"""Blueprint compiler + cooked map manifest check for disposable QA copies only.
No save or other package writes. The commandlet log is an independent check
for Kismet warnings, graph type errors and package loading failures.
"""
import re,hashlib
def allbp(d):
    assert SITE=='simulation' and ROOT.resolve().parent==(H/'Build').resolve()
    registry(d)
    graph=d.pop('refs');files=ROOT/'Content'
    src=W/'PolarShift_R4'
    maps=re.findall(r'\+MapsToCook=\(FilePath="([^"]+)"\)',(ROOT/'Config/DefaultGame.ini').read_text('utf-8-sig'))
    d['maps']=maps
    assert maps[:7]==['/Game/Polar/Maps/L_'+e if e!='LFT'else DEST for e in 'Road Breach LFT Orbit Descent Return Core'.split()]
    assert len(set(maps))==len(maps)==14 and all(x in graph and (files/(x[6:]+'.umap')).exists() for x in maps)
    def reach(path):
        found=set();pending=[path]
        while pending:
            v=pending.pop()
            if v in found:continue
            found.add(v)
            pending.extend(graph.get(v,[]))
        return found
    d['deps']={x:len(reach(x)) for x in maps}
    allassets=set().union(*(reach(x)for x in maps))
    d['unresolved']=sorted(allassets-set(graph))
    d['missingAll']={q:[x for x in v if x not in graph]for q,v in graph.items()if any(x not in graph for x in v)}
    d['strict']=len(allassets)
    stamp(str((len(graph),len(allassets),d['unresolved'][:5])))
    assert not d['unresolved']
    objects=REG.get_assets_by_path('/Game/Polar',recursive=True,include_only_on_disk_assets=True)
    d['redirectors']=[str(v.package_name) for v in objects if str(v.asset_class_path.asset_name)=='ObjectRedirector']
    assert not d['redirectors']
    data=d['compiled']={}
    blue=[str(v.package_name)for v in objects if str(v.asset_class_path.asset_name)in('Blueprint','AnimBlueprint','WidgetBlueprint')]
    def order(package):
        return (next((k for k,i in enumerate(('Itinerary','Session','/ABP_','/BP_PS_','Traveller','Mode'))if i in package),9),package)
    def sha(f):
        return hashlib.sha256(f.read_bytes()).hexdigest()
    classes={}
    for x in sorted(set(blue),key=order):
        fn=Path('Content')/(x[6:]+'.uasset')
        h=sha(ROOT/fn)
        assert h==sha(src/fn)
        bp=asset(x)
        BL.compile_blueprint(bp)
        cls=bp.generated_class()
        assert cls and u.get_default_object(cls),x
        res={'object':path(cls),'inMaps':x in allassets,'sha256':h}
        try:res['status']=str(get(bp,'status'))
        except Exception:res['status']='see compiler log'
        assert res['status'].lower().find('error')==-1,x
        data[x]=res
        classes[x.split('/')[-1]]=cls
        assert sha(ROOT/fn)==h
        stamp('COMPILED '+x+' '+res['status'])
    assert all(k in classes for k in 'BP_PS_Mode BP_PS_Session BP_PS_Itinerary BP_PS_Visor BP_PS_Pilot ABP_PS_Pilot ABP_SH07A BP_LFT_Mode BP_LFT_CabinHUD BP_LFT_Traveller'.split())
    d['modes']={k:{field:path(get(u.get_default_object(classes[k]),field)) for field in ('default_pawn_class','player_controller_class','hud_class')}for k in ('BP_PS_Mode','BP_LFT_Mode')}
    assert d['modes']['BP_PS_Mode']['player_controller_class']==d['modes']['BP_LFT_Mode']['player_controller_class']
    stamp('TOTAL %d map closures, %d unique game packages, %d BPs'%(len(maps),len(allassets),len(data)))
run(allbp)


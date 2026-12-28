"""Tie exposed thermal bus ends into the service housings on both sides of the bypass."""
from ps_western import *
def run():
    assert E==(B/'QA/Studio/PolarShift').resolve()
    level=BASE+'/Maps/L_Breach'
    assert LEVEL.load_level(level)
    actors={a.get_actor_label():a for a in ACTORS.get_all_level_actors()}
    w=EDITOR.get_editor_world()
    assert w.get_path_name().startswith(level+'.')
    spine=actors['PS07_Bus']
    p,q=spine.get_actor_bounds(False)
    assert abs(p.x+1588.)<1. and abs(q.x-544.)<1.,(p,q)
    records={}
    for n,multi in [('District',-1),('DistrictBack',1)]:
        stats=addasset(n,False,ARG=='again')
        spot=(p.x+q.x*multi,-303.,339.)
        obj=actors.get('PS07_'+n)
        if not obj:
            obj=art(n,spot,0. if multi<0 else 180.)
            light('PanelCatch'+n,(spot[0]+134.*multi,-211.,301.),(spot[0],-309.,342.),(.56,.76,1.),42.,103.,68.,225.)
        c=comp(obj);c.set_cast_shadow(False)
        records[n]=dict(center=xyz(obj.get_actor_location()),stats=stats)
    assert u.EditorLoadingAndSavingUtils.save_map(w,level)
    assert LEVEL.load_level(level)
    new={a.get_actor_label():a for a in ACTORS.get_all_level_actors()}
    assert all(('PS07_'+n)in new for n in records)
    return records

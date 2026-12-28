from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *

def census(d):
    assert SITE=='game'
    m='/Game/Polar/Maps/L_Orbit'
    if not path(EDITOR.get_editor_world()).startswith(m+'.'):assert LEVEL.load_level(m)
    old={'PS07_Lift07_OrbitalCabin','PS07_Tether_A','PS07_Tether_Guys','PS07_Ribbon','PS07_LiftHull','PS07_Clamp'}
    group={k:{} for k in ['retired','geometry','collision','fill','other']}
    d.update(group)
    allactors=ACT.get_all_level_actors()
    for a in allactors:
        tags=[str(x)for x in a.tags]
        was=a.get_actor_label()in old
        if not was and 'PS_B4_MOORING' not in tags:continue
        rec=dict(name=a.get_actor_label(),type=cl0(a),tags=tags,collision=bool(a.get_actor_enable_collision()),hidden=bool(get(a,'hidden')))
        if isinstance(a,u.StaticMeshActor):
            mc=a.static_mesh_component
            rec.update(profile=str(mc.get_collision_profile_name()),visible=get(mc,'visible'),mesh=path(mc.static_mesh),contributes=bool(get(mc,'cast_shadow')))
        kind='retired'if was else'fill'if isinstance(a,u.RectLight)else'geometry' if rec.get('visible')and not rec['hidden']else'collision'if rec['collision'] else'other'
        group[kind][a.get_name()]=rec
    d['counts']={k:len(v)for k,v in group.items()}
    stamp(str(d['counts']))
    dump(OUT,d)
    assert all(v['hidden']and not v['collision']and not v['visible']for v in group['retired'].values())
    assert len(group['fill'])==2 and len(group['retired'])==12
    assert len(group['geometry'])==86 and len(group['collision'])==19
    assert all(v['profile']!='NoCollision' for v in group['collision'].values())
    assert all(not v['collision'] or v['profile']=='NoCollision' for v in group['geometry'].values())
    assert not group['other']
run(census)


"""Read-only audit of visible shadow casters in the four Polar review copies."""
from core import *
from locations import dest,NAMES,POINTS
from collections import Counter
def run():
    rows={}
    for world in NAMES:
        assert LEVEL.load_level(dest(world));a=[];ls=[]
        for actor in ACTORS.get_all_level_actors():
            for c in actor.get_components_by_class(u.StaticMeshComponent):
                s=c.static_mesh
                if not s:continue
                p,b=actor.get_actor_bounds(False)
                settings=propertyset(c,'cast_shadow cast_dynamic_shadow disallow_nanite hidden_in_game visible cast_hidden_shadow')
                enabled=get(get(s,'nanite_settings'),'enabled')
                item=dict(asset=s.get_name(),label=actor.get_actor_label(),a=xyz(p),size=xyz(b),nanite=bool(enabled),settings=settings,materials=[c.get_material(i).get_name()if c.get_material(i)else ''for i in range(c.get_num_materials())])
                if settings['cast_shadow']=='True' and settings['cast_dynamic_shadow']=='True'and settings['hidden_in_game']=='False'and settings['visible']=='True':
                    item['screen']=[round(max(xyz(b))/max(1.,math.dist(xyz(p),v[:3])),3)for v in POINTS[world]]
                a.append(item)
            for c in actor.get_components_by_class(u.LightComponent):
                s=propertyset(c,'cast_shadows visible intensity')
                ls.append([actor.get_class().get_name(),actor.get_actor_label(),s])
        log((world,len(a),sum(1 for e in a if 'screen'in e),sum(1 for e in a if 'screen'in e and not e['nanite']),len(ls)))
        rows[world]=dict(meshes=a,lights=ls)
    return rows
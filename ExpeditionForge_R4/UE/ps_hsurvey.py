from core import *
def run():
    maps={}
    for level in ['Road','Breach']:
        assert LEVEL.load_level('/Game/Polar/Maps/L_'+level)
        values=[]
        for a in ACTORS.get_all_level_actors():
            x,y,z=xyz(a.get_actor_location())
            if level=='Road' and x<6500. and not abs(x)<2: continue
            if level=='Breach' and not any(n in str(a.get_class().get_name()) for n in ['BP_PS','Light']): continue
            c,w=a.get_actor_bounds(False)
            sm=a.get_component_by_class(u.StaticMeshComponent)
            obj=get(sm,'static_mesh') if sm else None
            values.append(dict(who=a.get_actor_label(),kind=a.get_class().get_name(),at=[x,y,z],box=[xyz(c),xyz(w)],asset=obj.get_path_name() if obj else None))
        maps[level]=values
    return maps

"""Read-only level and collision inventory from the staged environment snapshot."""
from core import *
def loadscene(k):
    ref='/Game/TWE/Maps/Levels/L_'+k
    assert LEVEL.load_level(ref)
    w=EDITOR.get_editor_world()
    assert w.get_path_name().startswith(ref+'.')
    return w
def survey(k):
    w=loadscene(k)
    inventory=[]
    for a in ACTORS.get_all_level_actors():
        n=a.get_actor_label()
        r=a.get_actor_rotation()
        e=dict(label=n,cls=a.get_class().get_name(),pos=xyz(a.get_actor_location()),rot=[r.roll,r.pitch,r.yaw],tags=[str(x)for x in a.tags])
        if isinstance(a,u.StaticMeshActor):
            c=a.static_mesh_component
            if c.static_mesh:
                e.update(mesh=c.static_mesh.get_path_name().split('.')[-1],mode=str(c.get_collision_profile_name()),collides=a.get_actor_enable_collision(),
                        bounds=[xyz(t) for t in a.get_actor_bounds(False)])
        if isinstance(a,u.PostProcessVolume):
            p=get(a,'settings');e.update(exposure=get(p,'auto_exposure_bias'))
        inventory.append(e)
    dump(B/'Data'/('Location_'+k+'.json'),inventory)
    return dict(count=len(inventory),mode=str(w.get_world_settings().default_game_mode),start=[r for r in inventory if r['cls']=='PlayerStart'])
def run():
    if ARG and ARG!='all':return survey(ARG)
    return {k:survey(k)for k in ('ICE','LFT','ORB','COR')}
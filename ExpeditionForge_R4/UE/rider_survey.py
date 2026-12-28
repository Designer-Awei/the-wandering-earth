"""Read-only geometry, collision and accessible lane scan, including supplied environment modules."""
from core import *
def f3(x):return [round(v,4)for v in xyz(x)]
def scan():
    data={}
    for name in ['Orbit','Descent','Return']:
        path=BASE+'/Maps/L_'+name
        assert LEVEL.load_level(path)
        world=EDITOR.get_editor_world()
        actors=ACTORS.get_all_level_actors()
        rows=[]
        for a in actors:
            label=a.get_actor_label();kind=a.get_class().get_name()
            if isinstance(a,u.Light):continue
            q=a.get_actor_rotation()
            node=dict(n=label,t=kind,p=f3(a.get_actor_location()),r=[q.pitch,q.yaw,q.roll],s=f3(a.get_actor_scale3d()),bounds=[f3(p)for p in a.get_actor_bounds(False)])
            if isinstance(a,u.StaticMeshActor):
                c=a.static_mesh_component
                node.update(profile=str(c.get_collision_profile_name()),mesh=c.static_mesh.get_name()if c.static_mesh else '',visible=c.is_visible())
            if isinstance(a,u.PlayerStart)or kind.startswith('BP_')or isinstance(a,u.StaticMeshActor):rows.append(node)
        log('Surveyed '+name+' '+str(len(rows)))
        data[name]=rows
    return data


"""Read back the actual loaded levels, including component visibility, collision and local bounds."""
from sector import *
def v3(v):return [round(i,5) for i in xyz(v)]
def run():
    info={}
    for j in (2,3,4,5):
        assert LEVEL.load_level(storyworld(j))
        w=EDITOR.get_editor_world()
        atlas={};rows=[];bound=[]
        for a in ACTORS.get_all_level_actors():
            n=a.get_actor_label();t=a.get_class().get_name()
            if isinstance(a,u.LevelSequenceActor):
                bound.extend(str(k.get_name()) for k in a.get_sequence().get_bindings() if not k.get_parent().is_valid())
            if not (isinstance(a,(u.StaticMeshActor,u.PlayerStart,u.TriggerBox)) or t.startswith('BP_')):continue
            rel=a.get_attach_parent_actor()
            q=a.get_actor_rotation()
            rec=dict(n=n,id=a.get_name(),k=t,tags=list(map(str,a.tags)),parent=rel.get_actor_label() if rel else '',
                t=v3(a.get_actor_location()),r=[round(i,5)for i in(q.roll,q.pitch,q.yaw)],s=v3(a.get_actor_scale3d()),
                hidden=bool(get(a,'hidden')),active=bool(a.get_actor_enable_collision()),box=[v3(x) for x in a.get_actor_bounds(False)])
            if isinstance(a,u.StaticMeshActor):
                c=a.static_mesh_component;m=c.static_mesh
                if not m:continue
                k=m.get_path_name()
                if k not in atlas:
                    b=m.get_bounding_box()
                    z=dict(lo=v3(b.min),hi=v3(b.max))
                    bs=get(m,'body_setup')
                    if bs:
                        g=get(bs,'agg_geom')
                        z.update(trace=str(get(bs,'collision_trace_flag')),convex=len(get(g,'convex_elems')),boxes=len(get(g,'box_elems')))
                    atlas[k]=z
                rec.update(key=k,visible=bool(c.is_visible()),ingame=not bool(get(c,'hidden_in_game')),profile=str(c.get_collision_profile_name()),
                           enabled=str(c.get_collision_enabled()),mats=[u0.get_path_name() if u0 else ''for u0 in c.get_materials()])
            rows.append(rec)
        name=MAIN[j];p=B/'Checks'/('Dock_'+ARG+'_'+name+'.json')
        dump(p,dict(name=storyworld(j),items=rows,bound=bound,atlas=atlas))
        info[name]=[len(rows),len(atlas),len(bound)]
    return info

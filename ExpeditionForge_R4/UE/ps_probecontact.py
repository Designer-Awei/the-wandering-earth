"""QA only. Verify collision flags and a known blocking ray in a loaded map."""
from ps_hull import *
def run():
    assert LEVEL.load_level(storyworld(4))
    w=EDITOR.get_editor_world()
    asset=u.get_editor_subsystem(u.StaticMeshEditorSubsystem) or u.get_default_object(u.StaticMeshEditorSubsystem)
    data={};tests={}
    for a in ACTORS.get_all_level_actors():
        if MARK not in list(map(str,a.tags)):continue
        c=comp(a);m=c.static_mesh;key=m.get_name()
        if key in data:continue
        n=m.get_num_sections(0)
        info=[asset.is_section_collision_enabled(m,0,i)for i in range(n)]
        x=a.get_actor_label()
        data[key]=dict(label=x,sections=n,on=sum(info),type=str(c.get_collision_object_type()),visible=str(c.get_collision_response_to_channel(u.CollisionChannel.ECC_VISIBILITY)),pawn=str(c.get_collision_response_to_channel(u.CollisionChannel.ECC_PAWN)))
    for complex in [False,True]:
        for p in [(7572.,3027.,-635.),(7695.,3027.,-635.),(0.,0.,170.)]:
            end=(p[0],p[1],p[2]-790.)
            k=str((p,complex))
            hit=u.SystemLibrary.capsule_trace_single(w,vector3(p),vector3(end),14.,15.,u.TraceTypeQuery.TRACE_TYPE_QUERY1,complex,[],u.DrawDebugTrace.NONE,True)
            tests[k]=None if hit is None else [i.get_actor_label() if isinstance(i,u.Actor)else str(i)for i in hit.to_tuple()]
    return dict(details=data,tests=tests)

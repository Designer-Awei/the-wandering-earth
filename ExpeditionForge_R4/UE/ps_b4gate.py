"""A single editable control volume inside the B5 pressure passage.
Query it in local space every active frame. It never enables a collision
response, stores an external pawn, or races an initial overlap.
"""
from b4_contract import *
from ps_b4_config import BERTH,HALF,BRIDGE
def run():
    assert E==W/'PolarShift_R4'
    assert LEVEL.load_level(ASCENT)
    world=EDITOR.get_editor_world()
    items=ACTORS.get_all_level_actors()
    def tag(t):return [a for a in items if t in map(str,a.tags)]
    for k in BRIDGE:
        assert len(tag(k))==1,k
    needle=tag('ENV_Ascent')[0]
    assert len([a for a in items if isinstance(a,u.LevelSequenceActor)])==1
    assert needle.get_sequence().get_path_name().startswith(RACK+'/Environment/LFT/LS_LFT_Ascent.')
    assert len(tag('B5_PortTransfer'))<=1
    a=tag('B5_PortTransfer')[0]if tag('B5_PortTransfer')else ACTORS.spawn_actor_from_class(u.TriggerBox,vector3(BERTH))
    assert isinstance(a,u.TriggerBox)
    a.set_actor_label('B5_Transfer_to_ORB')
    a.set_folder_path('B5 | Campaign')
    props(a,tags=[u.Name('B5_PortTransfer')])
    a.set_actor_rotation(R(),False)
    a.set_actor_location(vector3(BERTH),False,True)
    a.set_actor_scale3d(V(1.,1.,1.))
    c=a.get_component_by_class(u.BoxComponent)
    c.set_box_extent(vector3(HALF),False)
    c.set_collision_profile_name('NoCollision')
    c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    props(c,can_ever_affect_navigation=False,generate_overlap_events=False,hidden_in_game=True)
    obj=dict(label=a.get_actor_label(),position=xyz(a.get_actor_location()),extent=xyz(c.get_unscaled_box_extent()),id=a.get_path_name(),world=world.get_path_name())
    assert LEVEL.save_current_level()
    return obj

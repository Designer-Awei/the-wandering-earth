"""Single-node first-person contact clips. The three contact anchors are authored in handholds.py."""
from sector import *
from ps_clips import animpath
TCP=read(B/'Data/Touchpoints.json')
def gloves(bp,n,p,rot0=(0.,0.,0.),full=False):
    part=sub(bp,n,u.SkeletalMeshComponent)
    part.set_mobility(u.ComponentMobility.MOVABLE)
    part.set_skeletal_mesh_asset(load(BASE+'/Character/SK_PS_Arctic'+('' if full else '_FP')))
    part.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE)
    nocollide(part)
    props(part,relative_location=V(*p),relative_rotation=R(pitch=rot0[0],yaw=rot0[1],roll=rot0[2]),
        visibility_based_anim_tick_option=u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES,
        use_attach_parent_bound=False,bounds_scale=2.12 if full else 8.,never_distance_cull=True,
        component_use_fixed_skel_bounds=not full,include_component_location_into_bounds=True,
        enable_update_rate_optimizations=False,cast_dynamic_shadow=True,
        cast_hidden_shadow=False,hidden_in_game=True)
    return part
def armstart(n,k):
    return [call('ActorComponent.AddTickPrerequisiteActor',me(n),call('ActorComponent.GetOwner',me(n))),
        call('SkeletalMeshComponent.PlayAnimation',me(n),ref(animpath(k)),False),
        call('SkeletalMeshComponent.SetPlayRate',me(n),0.),visible(n,False)]
def armupdate(n,show,age):
    return [visible(n,show),iff(show,call('SkeletalMeshComponent.SetPosition',me(n),age,False))]
def solid(b,name,pos,extent):
    c=sub(b,name,u.BoxComponent);c.set_box_extent(V(*extent),False)
    c.set_collision_profile_name('BlockAllDynamic');c.set_mobility(u.ComponentMobility.MOVABLE)
    props(c,can_ever_affect_navigation=False,hidden_in_game=True,generate_overlap_events=False,relative_location=V(*pos))
    return c

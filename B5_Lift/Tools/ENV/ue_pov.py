"""Editor assembly for three manually selected, sequence-synchronised cameras."""
from ue_levels import view_actor,u
from sky_path import VIEWS,mount,pose,close_lens
from ue_nodes import GS

def cameras():
    for key,fov,track in VIEWS:
        p,aim,bank=mount(track,0.)
        a=view_actor(key,p,aim,fov,bank)
        a.root_component.set_mobility(u.ComponentMobility.MOVABLE)
        a.set_folder_path('00_Handoff/Transit/ManualViews')
        if key=='Underslung':
            component=a.camera_component
            pp=component.get_editor_property('post_process_settings')
            for field,v in [('depth_of_field_focal_distance',278.),('depth_of_field_fstop',1.724),('depth_of_field_sensor_width',43.)]:
                pp.set_editor_property('override_'+field,True)
                pp.set_editor_property(field,v)
            component.set_editor_property('post_process_settings',pp)
            component.set_editor_property('post_process_blend_weight',0.)

def animate(seq):
    for key,_,track in VIEWS:
        seq.movement('View_'+key,lambda t,p,r:pose(track,t),2,.047)

    from ue_flight import frames,FPS
    binding=seq.bind(seq.actors['View_Underslung'].camera_component)
    for j,property_name in enumerate(('FieldOfView','PostProcessBlendWeight')):
        tr=binding.add_track(u.MovieSceneFloatTrack)
        tr.set_property_name_and_path(property_name,property_name)
        section=seq.section(tr)
        seq.keys_for(section.get_all_channels()[0],[(f,close_lens(f/FPS)[j]) for f in frames(3)],.004)

def change(g,portrait=False):
    # The local controller always possesses the original character. Resolve
    # the tap exactly once, and cut on that tap to avoid flying through steel.
    can=g.either(g.eq(g.get('RideStage'),4),g.eq(g.get('RideStage'),5))
    current=g.get('LensIndex')
    g.guard(g.either(can,g.no(g.eq(current,0))))
    # Latch the edge ourselves. An input device can deliver repeated press
    # events on every frame until the physical control is released.
    down=g.either(g.down('C'),g.down('Gamepad_RightShoulder'))
    g.put('CycleTap',g.both(down,g.no(g.get('CycleHeld'))))
    g.put('CycleHeld',down)
    step=g.get('CycleTap')
    next_one=g.choose(g.eq(current,3),0,g.op('Add_IntInt',current,1))
    requested=g.choose(step,next_one,current)
    for i,key in enumerate(('One','Two','Three'),1):
        requested=g.choose(g.down(key,True),i,requested)
    reset=g.either(g.down('V',True),g.down('Gamepad_FaceButton_Top',True))
    requested=g.choose(g.both(can,g.no(reset)),requested,0)
    g.guard(g.no(g.eq(current,requested)))
    g.put('LensIndex',requested)
    # Invalidate velocity, TSR and occlusion history for this tap alone.
    # The two transforms are unrelated, even when following the same car.
    g.do('PlayerCameraManager.SetGameCameraCutThisFrame',self=g.node(GS+'GetPlayerCameraManager'))
    if portrait:
        # A full helmet would clip the eye from inside. Expose the upper suit
        # in the selected exterior camera on precisely the view-change tick.
        for part in ('PressureCoat','Helmet07A'):
            g.do('Actor.SetActorHiddenInGame',self=g.get(part),bNewHidden=g.eq(g.get('LensIndex'),0))
    for i,(key,_,_) in enumerate(VIEWS,1):
        more=g.guard(g.eq(g.get('LensIndex'),i))
        g.do('PlayerController.SetViewTargetWithBlend',self=g.pc(),NewViewTarget=g.get('View'+key),BlendTime=0.)
        g.flow=more
    g.do('PlayerController.SetViewTargetWithBlend',self=g.pc(),NewViewTarget=g.node(GS+'GetPlayerPawn'),BlendTime=0.)

def bind(variables,rig,funcs,flow):
    variables['int']+=' LensIndex'
    variables['bool']+=' CycleHeld CycleTap'
    for key,_,_ in VIEWS:rig['View'+key]=key
    portrait='SuitFlightSuit' in rig
    if portrait:rig.update(PressureCoat='PressureCoat',Helmet07A='Helmet07A')
    funcs.update(ManualCamera=lambda g:change(g,portrait))
    # After equalisation, E can start the release. Restore the passenger
    # on that same tick, before the first movement away from the chair.
    flow.append('ManualCamera')

from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *
"""A disposable, non-shipping camera unit. Never run in the campaign, reference or migration build."""
def curve(k,samples,index):
    p='/Game/Offline/'+k
    if A.does_asset_exist(p):cur=asset(p)
    else:cur=TOOLS.create_asset(k,'/Game/Offline',u.CurveVector,u.CurveVectorFactory())
    cur.modify()
    def channel(j):
        c=u.RichCurve()
        keys=[]
        for r in samples:
            a=u.RichCurveKey()
            for key,value in [('time',float(r[0])),('value',float(r[index][j])),('interp_mode',u.RichCurveInterpMode.RCIM_LINEAR)]:
                a.set_editor_property(key,value)
            keys.append(a)
        c.set_keys(keys);return c
    cur.set_editor_property('float_curves',[channel(i)for i in range(3)])
    assert A.save_loaded_asset(cur,only_if_is_dirty=False)
def build(d):
    assert (SITE,ROOT) in [('film',H/'Build/Film'),('matte',H/'Build/Depth')] and W.name=='B5_Local'
    samples=read(B/'FilmB5/Director.json')
    for i,s in enumerate(['Travel','Orientation','Ramp'],1):
        curve(s,samples,i)
    b=asset(TR)
    # The two event overrides below are solely in Build/Film. The original flight is driven
    # by the actual sequence, including its material collections, steam, debris and illumination.
    fixture=(L/'DonorNative_BP_LFT_Traveller.dsl').read_text('utf8').splitlines()
    src='\n'.join(fixture[0:6]+[fixture[39].replace('"Trailing"','"B5Cine"'),fixture[40]])+r"""
  (@CharacterMovementComponent.DisableMovement@ (@self.CharacterMovement@))
  (@self.SetActorEnableCollision@ false)
  (set @self.Prompt@ 1179)
  (@PlayerController.SetViewTargetWithBlend@ (@GameplayStatics.GetPlayerController@ 0) (@self.ViewTrailing@) 0.0 "VTBlend_Linear" 0.0 false))
(event @self.ReceiveTick@
  (params (DeltaSeconds :type "Float (single-precision)"))
  (bind f (set @self.Prompt@ (+ (@self.Prompt@) 1)))
  (bind place (@CurveVector.GetVectorValue@ "/Game/Offline/Travel.Travel" f))
  (bind r (@CurveVector.GetVectorValue@ "/Game/Offline/Orientation.Orientation" f))
  (bind pace (@CurveVector.GetVectorValue@ "/Game/Offline/Ramp.Ramp" f))
  (@self.K2_SetActorLocation@ (@self.ViewTrailing@) place false false)
  (@self.K2_SetActorRotation@ (@self.ViewTrailing@) (@KismetMathLibrary.MakeRotator@ (.x r) (.y r) (.z r)) false)
  (bind lens (cast @CameraComponent@ (@Actor.GetComponentByClass@ (@self.ViewTrailing@) "/Script/Engine.CameraComponent")))
  (@CameraComponent.SetFieldOfView@ lens (.z pace))
  (@MovieSceneSequencePlayer.SetPlayRate@ (@self.TripPlayer@) (.x pace))
  (if (== f 1239) (@MovieSceneSequencePlayer.Play@ (@self.TripPlayer@)))
  (set @self.FlightTime@ (@KismetMaterialLibrary.GetScalarParameterValue@ "/Game/TWE/Environment/Materials/MPC_LFT_Altitude.MPC_LFT_Altitude" "Seconds")))
""".replace('@',chr(96))
    if 'raster' in ARGS:
        # Bitmap output in this offline world only. The production player is untouched.
        mode="""
  (if (and (>= f 1299) (<= f 2038))
    (@KismetSystemLibrary.ExecuteConsoleCommand@ (@KismetStringLibrary.BuildString_Int@ "Shot filename=R" "" f ".bmp -nosuffix") (@GameplayStatics.GetPlayerController@ 0))))
""".replace('@',chr(96))
        src=src.rstrip()[:-1]+mode
    api=u.get_default_object(u.load_class(None,'/Script/BlueprintToolsets.BlueprintDslToolset'))
    result=api.call_method('Write',(path(b),src,''))
    d['notes']=[str(k)[:185]for k in result.warnings if 'was kept' not in str(k)]
    assert result.revision and not d['notes'],d['notes']
    assert BL.compile_blueprint(b) and b.status==u.BlueprintStatus.BS_UP_TO_DATE
    assert A.save_loaded_asset(b,only_if_is_dirty=False)
    exposes(b,d)
    gm=asset('/Game/TWE/Gameplay/LFT/BP_LFT_Mode')
    gm.modify()
    u.get_default_object(gm.generated_class()).set_editor_property('hud_class',None)
    assert A.save_loaded_asset(gm,only_if_is_dirty=False)
    assert LEVEL.load_level(LFT)
    # Keep neighbouring freight vehicles out of this single-car shot. Do not delete or alter a binding.
    for other in ACT.get_all_level_actors():
        if other.get_actor_label() in ('CounterCar','Hauler','TransferCable','HighClamps','Suspension','Tending'):
            other.modify()
            other.set_actor_hidden_in_game(True)
            if isinstance(other,u.StaticMeshActor):
                other.static_mesh_component.modify()
                other.static_mesh_component.set_visibility(False,True)
    a=next((q for q in ACT.get_all_level_actors() if q.get_actor_label()=='Film5'),None)
    if not a:a=ACT.spawn_actor_from_class(u.CameraActor,V(*samples[0][1]))
    a.set_actor_label('Film5')
    a.set_editor_property('tags',[u.Name('B5Cine')])
    c=a.camera_component
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_editor_property('constrain_aspect_ratio',False)
    c.set_field_of_view(62.0)
    c.set_editor_property('aspect_ratio',64./27.)
    assert LEVEL.save_current_level()
    d.update(start=1179,end=samples[-1][0],camera=path(a))
run(build)

from core import *
def run():
    b=temp('Pilot',u.Character);build(b);a=cdo(b);mc=a.character_movement
    hud=temp('Visor',u.HUD);build(hud)
    abp=new(BASE+'/_Probe/ABP_New',u.AnimBlueprint,props(u.AnimBlueprintFactory(),target_skeleton=load(SKEL),preview_skeletal_mesh=load(MESH),parent_class=u.AnimInstance));build(abp)
    r=dict(actor=propertyset(a,'use_controller_rotation_yaw use_controller_rotation_pitch mesh character_movement capsule_component base_eye_height crouched_eye_height is_crouched auto_possess_player'),
        movement=propertyset(mc,'max_walk_speed crouched_half_height can_crouch nav_agent_props orient_rotation_to_movement jump_z_velocity gravity_scale'),mesh=propertyset(a.mesh,'visibility_based_anim_tick_option anim_class relative_location skeletal_mesh_asset'),
        library=[k for k in dir(BL)if not k.startswith('_')],mesh_api=[k for k in dir(u.SkeletalMeshComponent)if 'anim'in k or 'pose'in k])
    actor=create(u.SkeletalMeshActor,transient=True);c=actor.skeletal_mesh_component;c.set_skeletal_mesh_asset(load(MESH));c.override_animation_data(load(IDLE),False,False,0.,1.)
    c.set_position(0.,False)
    c.set_leader_pose_component(None,True,False)
    r['bones']={}
    for k in ['root','head','pelvis','hand_r','hand_l','foot_l','foot_r','spine_03']:
        t=c.get_socket_transform(k,u.RelativeTransformSpace.RTS_COMPONENT);q=t.rotation
        r['bones'][k]=[xyz(t.translation),[q.x,q.y,q.z,q.w]]
    ACTORS.destroy_actor(actor)
    dump(B/'Data/probe.json',r)
    for t,label,names,ani in [(b,'BP','self.Mesh self.ReceiveTick Pawn.AddMovementInput Pawn.AddControllerYawInput self.Jump self.Crouch CharacterMovementComponent.MaxWalkSpeed PlayerController.GetInputMouseDelta PlayerController.IsInputKeyDown PlayerController.GetInputAnalogKeyState KismetSystemLibrary.LineTraceSingle GameplayStatics.BreakHitResult PlayerController.GetHitResultAtScreenPosition GameplayStatics.GetPlayerController GameplayStatics.GetPlayerCameraManager SpringArmComponent.TargetArmLength KismetMathLibrary.MakeRotator SceneComponent.K2_SetRelativeLocationAndRotation Actor.K2_SetActorLocationAndRotation CameraComponent.SetFieldOfView SkeletalMeshComponent.GetAnimInstance MeshComponent.SetVectorParameterValueOnMaterials GameplayStatics.PlaySound2D GameplayStatics.SpawnEmitterAtLocation KismetSystemLibrary.DrawDebugLine Actor.GetVelocity Actor.K2_GetActorLocation',False),
        (hud,'HUD','self.ReceiveDrawHUD self.DrawText self.DrawLine self.DrawRect self.DrawTexture self.GetOwningPawn self.DrawTextureSimple self.DrawMaterialSimple',False),
        (abp,'Anim','SequenceEvaluator TwoWayBlend LayeredBoneBlend BlendListByInt BlendListByBool TransformBone ConvertLocalToComponentSpace ConvertComponentToLocalSpace',True)]:
        res={}
        for n in names.split():
            try:res[n]=str(tool(ani,'Schema',t.get_path_name(),n))
            except Exception as e:res[n]='? '+str(e)
        dump(B/'Data'/(label+'Schema.json'),res)
    return r

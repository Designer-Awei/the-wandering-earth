from core import *
def run():
    r={}
    for n in ['SpringArmComponent','CameraComponent','StaticMeshComponent','SkeletalMeshComponent','Character','CharacterMovementComponent','PlayerCameraManager','SphereComponent','CharacterMovementComponent']:
        o=u.get_default_object(getattr(u,n))
        r[n]=[p for p in dir(o) if any(x in p for x in ['first_person','collision','visibility_based','skeletal_mesh','lag_speed','probe','arm_length','motion_blur','anim_instance','controller','yaw','crouch','step_height'])]
        if n in ('StaticMeshComponent','CameraComponent'):r[n+'props']=propertyset(o,'first_person_primitive_type enable_first_person_scale first_person_scale cast_shadow cast_hidden_shadow')
    for n in ['FirstPersonPrimitiveType','VisibilityBasedAnimTickOption','CollisionEnabled','SpringArmComponent']:
        if hasattr(u,n):r['enum_'+n]=[p for p in dir(getattr(u,n)) if p[0].isupper()]
    b=temp('Pilot2',u.Character);build(b)
    for n in """KismetMathLibrary.FMin KismetMathLibrary.FMax KismetMathLibrary.NormalizedDeltaRotator KismetMathLibrary.BreakVector KismetMathLibrary.BreakRotator KismetMathLibrary.Dot_VectorVector KismetMathLibrary.VSizeXY KismetMathLibrary.VSize2D KismetMathLibrary.Sin KismetMathLibrary.Cos KismetMathLibrary.RandomFloatInRange KismetMathLibrary.GetUpVector KismetMathLibrary.Conv_IntToDouble KismetMathLibrary.Conv_FloatToDouble KismetMathLibrary.NormalizeAxis KismetMathLibrary.Conv_DoubleToFloat KismetMathLibrary.SelectVector GameplayStatics.GetTimeSeconds KismetMathLibrary.Min KismetMathLibrary.Multiply_VectorFloat KismetMathLibrary.Add_VectorVector SceneComponent.K2_GetComponentToWorld SceneComponent.SetWorldScale3D SceneComponent.SetHiddenInGame SceneComponent.SetRelativeScale3D SceneComponent.SetVisibility MeshComponent.SetVectorParameterValueOnMaterials Actor.SetActorHiddenInGame Pawn.AddMovementInput Actor.K2_GetActorLocation Actor.K2_TeleportTo PlayerController.WasInputKeyJustPressed PlayerController.SetViewTargetWithBlend""".split():
        try:r[n]=str(tool(False,'Schema',b.get_path_name(),n))
        except Exception as x:r[n]='? '+str(x)[:120]
    dump(B/'Data/FieldsSchema.json',r)
    return list(r)

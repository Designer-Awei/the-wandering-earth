"""Check engine node signatures, authored parenting and contact materials on the team's scene."""
from journeyset import *
def run():
    b=load(HERO)
    calls='Actor.K2_SetActorRelativeRotation Actor.K2_SetActorRotation Actor.K2_SetActorRelativeLocation Actor.K2_GetRootComponent Actor.AddTickPrerequisiteActor Actor.GetComponentByClass StaticMeshActor.StaticMeshComponent SceneCapture2D.CaptureComponent2D SceneCaptureComponent2D.CaptureScene SceneComponent.K2_SetRelativeRotation MeshComponent.SetScalarParameterValueOnMaterials InstancedStaticMeshComponent.AddInstance InstancedStaticMeshComponent.UpdateInstanceTransform InstancedStaticMeshComponent.ClearInstances KismetMathLibrary.MakeTransform KismetMathLibrary.Greater_IntInt KismetMathLibrary.FInterpTo KismetMathLibrary.DegTan KismetMathLibrary.DegAtan KismetMathLibrary.VInterpTo KismetMathLibrary.RotateAngleAxis KismetMathLibrary.TransformLocation KismetSystemLibrary.ParseParam KismetSystemLibrary.GetCommandLine KismetSystemLibrary.IsPackagedForDistribution GameplayStatics.GetCurrentLevelName GameplayStatics.CreateSaveGameObject KismetRenderingLibrary.DrawMaterialToRenderTarget KismetSystemLibrary.ExecuteConsoleCommand'.split()
    shapes={}
    for name in calls:
        try:shapes[name]=str(tool(False,'Schema',b.get_path_name(),name))
        except Exception as e:shapes[name]='? '+str(e)
    dump(B/'Data/TruckNodes.json',shapes)
    w=loadscene('ICE')
    parents={}
    for a in ACTORS.get_all_level_actors():
        k=a.get_actor_label();c=a.root_component
        if k not in ('Backbone','Rime','Mist_01_L','ICE_RearMonitor','Steer_01_R','Roll_01_R','Wiper_L','Wiper_R','HeadGlass','Power','CabFrame','Console','RearDisplay','ICE_TrackHistory','Yoke','Racks','Outfit','Pier_2','Cabin','Head_1','Stop_1','Dash','Closed','Aft'):continue
        detail=[a.get_class().get_name(),str(get(c,'mobility')),a.get_attach_parent_actor().get_actor_label()if a.get_attach_parent_actor()else '',xyz(get(c,'relative_location')),str(get(c,'relative_rotation'))]
        if isinstance(a,u.StaticMeshActor):detail+=[[x.get_name()if x else None for x in c.get_materials()]]
        parents[k]=detail
    return dict(attach=parents,source=fingerprint())


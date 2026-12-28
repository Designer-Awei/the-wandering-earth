"""UE runtime path and screen APIs used by the optional orbital photograph."""
from core import *
def run():
    bp=load(HERO)
    result={}
    for k in ('PrimitiveComponent.CreateDynamicMaterialInstance MaterialInstanceDynamic.SetTextureParameterValue KismetSystemLibrary.ExecuteConsoleCommand KismetGuidLibrary.Conv_GuidToString KismetGuidLibrary.NewGuid BlueprintPathsLibrary.ScreenShotDir BlueprintPathsLibrary.FileExists KismetRenderingLibrary.ImportFileAsTexture2D KismetStringLibrary.Concat_StrStr KismetStringLibrary.BuildString_Int MeshComponent.SetTextureParameterValueOnMaterials Texture2D.Blueprint_GetSizeX Texture2D.Blueprint_GetSizeY PlayerCameraManager.GetCameraRotation PlayerCameraManager.GetCameraLocation SceneComponent.K2_GetComponentRotation').split():
        try:result[k]=str(tool(False,'Schema',bp.get_path_name(),k))
        except Exception as e:result[k]='? '+str(e)
    for n in ('string','str','String'):
        try:result[n]=str(BL.get_basic_type_by_name(n))
        except Exception as e:result[n]='?'+str(e)
    return result

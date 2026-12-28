from core import *
def run():
    b=load(BASE+'/B4/Gameplay/LFT/BP_LFT_Traveller')
    obj=load(GAME+'/BP_PS_Session')
    keys="""AssetRegistryHelpers.GetAssetRegistry AssetRegistryHelpers.IsValid AssetRegistry.GetAssetByObjectPath AssetRegistry.K2_GetAssetByObjectPath AssetRegistry.GetAssetsByPackageName
    KismetSystemLibrary.LoadAsset_Blocking KismetSystemLibrary.MakeSoftObjectPath KismetSystemLibrary.Conv_SoftObjPathToSoftObjRef
    Actor.SetTickableWhenPaused AActor.SetTickableWhenPaused self.SetTickableWhenPaused self.SetActorTickEnabled
    GameplayStatics.SetGamePaused GameplayStatics.IsGamePaused GameplayStatics.SpawnSound2D GameplayStatics.PlaySound2D 
    GameplayStatics.GetAllActorsWithTag GameplayStatics.GetActorOfClass KismetArrayLibrary.Array_Length KismetMathLibrary.EqualEqual_ObjectObject KismetSystemLibrary.IsValid
    GameplayStatics.GetPlayerCameraManager PlayerCameraManager.StartCameraFade PlayerCameraManager.SetManualCameraFade PlayerCameraManager.StopCameraFade
    self.GetVelocity KismetMathLibrary.RotateAngleAxis KismetMathLibrary.CreateVectorFromYawPitch KismetSystemLibrary.GetConsoleVariableFloatValue
    GameplayStatics.GetGameInstance self.GetController GameInstance.HandleTravelError Actor.ReceiveEndPlay InputSettings.GetInputSettings
    LevelSequenceActor.GetSequence LevelSequenceActor.GetSequencePlayer MovieSceneSequencePlayer.IsPlaying
    AudioComponent.SetPaused PlayerController.WasInputKeyJustPressed KismetMaterialLibrary.SetScalarParameterValue""".split()
    out={}
    for k in keys:
        try:
            q=tool(False,'Schema',b.get_path_name(),k)
            out[k]=str(q)
        except Exception as e:out[k]='?'+str(e)
    for k in ['self.HandleTravelError','self.ReceiveShutdown']:
        try:out[k]=str(tool(False,'Schema',obj.get_path_name(),k))
        except Exception as e:out[k]='?'+str(e)
    return out

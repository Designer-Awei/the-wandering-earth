"""A transient, per-process picture policy. Deliberately not stored in the campaign save."""
from sector import *
DISPLAY=GAME+'/BP_PS_Session'
def run():
    assert E==(B/'QA/Studio/PolarShift').resolve()
    bp=setupbp(DISPLAY,u.GameInstance,{'GraphicsChoice':(INT,0,'Player preferences')})
    save(bp)
    p=load(HERO)
    schemas={}
    for k in ['KismetStringLibrary.Contains','PlayerController.GetViewportSize','GameplayStatics.GetGameInstance','KismetStringLibrary.BuildString_Int','KismetMathLibrary.Sqrt','KismetMathLibrary.FTrunc','KismetSystemLibrary.GetConsoleVariableFloatValue']:
        try:schemas[k]=str(tool(False,'Schema',p.get_path_name(),k))
        except Exception as e:schemas[k]=str(e)[:118]
    return schemas

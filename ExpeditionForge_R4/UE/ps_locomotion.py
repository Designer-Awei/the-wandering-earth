from core import *
def run():
    doc={}
    for mode,names,path in [(True,'LocalToComponentSpace ComponentToLocalSpace TwoBoneIK ModifyBone FootPlacement OrientationWarping LegIK',ABP),(False,'KismetMathLibrary.VInterpTo KismetMathLibrary.ClampVectorSize KismetMathLibrary.InverseTransformLocation KismetMathLibrary.InverseTransformDirection KismetMathLibrary.VLerp KismetMathLibrary.FindClosestPointOnLine SceneComponent.GetSocketTransform Character.GetDefaultHalfHeight',HERO)]:
        ob=load(path)
        for n in names.split():
            try:doc[n]=str(tool(mode,'Schema',ob.get_path_name(),n))
            except Exception as err:doc[n]='? '+str(err)
    dump(B/'Data/StrideSchema.json',doc)
    return {k:len(v)for k,v in doc.items()}
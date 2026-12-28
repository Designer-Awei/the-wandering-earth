from core import *
def run():
    info={}
    for k in ['CurveVector','RichCurve','RichCurveKey','CurveFactory','CurveVectorFactory','CurveEditorLibrary','MaterialUsage','MaterialEditingLibrary']:
        kind=getattr(u,k,None)
        if not kind:
            info[k]=None
            continue
        info[k]=[n for n in dir(kind) if not n.startswith('_') and n not in dir(u.Object)][:75]
    for cls,keys in [('CurveFactory','curve_class curve_asset_type'),('CurveVector','float_curves'),('RichCurve','keys'),('RichCurveKey','interp_mode time value')]:
        try:
            k=getattr(u,cls)()
            info[cls+'Props']=propertyset(k,keys)
        except Exception as e:info[cls+'Error']=str(e)
    return info

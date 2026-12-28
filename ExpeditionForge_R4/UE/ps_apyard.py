"""Import only the relief carrier. Validate 3 UV layers, slots and real scale."""
from core import *
import ps_models
def run():
    assert E==B/'Apogee/Stage/PolarShift_R4'
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    ps_models.F=B/'Apogee/Shipyard'
    n='SM_PS_RVDaybreak'
    info=read(ps_models.F/'Models.json')[n]
    result=ps_models.static(n,info,True)
    src=load(result['asset'])
    result['channels']=src.get_num_tex_coords(0)
    assert result['channels']==3 and info['triangles']<40000,result
    result.update(triangles=info['triangles'],bounds=info['bounds_cm'])
    return result

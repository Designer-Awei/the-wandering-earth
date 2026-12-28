from pathlib import Path
import bpy,numpy as np
B=Path(__file__).resolve().parents[1]
for n,path in [
        ('TruckRim','Vehicles/ICE/SM_ICE_02_Yoke'),
        ('DashTWE','Vehicles/ICE/SM_ICE_02_Console'),
        ('CabWindow','Vehicles/ICE/SM_ICE_02_Windows'),
        ('Bulk','Vehicles/ICE/SM_ICE_02_CabFrame')]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    src=B/'ENV/TWE_Scenes/Exports'/(path+'.fbx')
    if not src.exists():continue
    bpy.ops.wm.fbx_import(filepath=str(src))
    obj=next(m for m in bpy.context.scene.objects if m.type=='MESH')
    obj.data.calc_loop_triangles()
    pts=np.array([obj.matrix_world@v.co for v in obj.data.vertices])
    tri=np.array([tuple(v.vertices)for v in obj.data.loop_triangles])
    np.savez(B/'Data'/('Reference'+n+'.npz'),v=pts,t=tri)
    print(n,len(tri),pts.min(0),pts.max(0))
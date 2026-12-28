"""Observe the skinned hero in metres, record cross-sections in the axes of the gameplay mesh."""
import bpy,sys,numpy as np
from pathlib import Path
from mathutils import Vector
B=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(B/'Source/PolarShift_Pilot.blend'),load_ui=False)
bpy.context.scene.frame_set(1);bpy.context.view_layer.update()
for name in ['A_Helmet','A_Spacesuit','A_Glass']:
    ob=bpy.context.scene.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get())
    vs=np.array([tuple(ob.matrix_world@v.co)for v in ob.data.vertices])
    vs=vs[:,[1,0,2]]*[-100.,-100.,100.]
    print(name,len(vs),vs.min(0).round(2),vs.max(0).round(2))
    for z in list(range(93,152,4))+list(range(152,179,2)):
        w=vs[(abs(vs[:,2]-z)<1.4)&(abs(vs[:,1])<18.)];w=w[w[:,0]<24.]
        if len(w):print(z,'section',w.min(0).round(2),w.max(0).round(2))

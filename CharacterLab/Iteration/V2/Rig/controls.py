"""Explicit-time steering and pressure lookup clips. Scrub to input, no blend between extremes."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from segments import *
import numpy as np
def grip(p,h):
    suffix='_'+h
    d=p.info
    # Columns are respectively glove forward, thumb axis and palm-in. All vectors are UE unit vectors.
    return dict(wrist_cm=ue(d['wrist'+suffix]),centre_cm=ue(d['grip'+suffix]),axes=[(np.array(ue(col))/100).round(7).tolist() for col in np.array(d['basis'+suffix]).T])
def export(zone):
    bpy.ops.wm.open_mainfile(filepath=str(root/'Tests'/(zone+'_pose.blend')),load_ui=False)
    arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    bp=m.posespec()
    if zone=='ICE':
        name='AN_ICE_06_Angle'
        seq=[m.ice(m.Pose(*bp),1,manual=deg)for deg in np.linspace(-34.,34.,137)]
        rule='seconds = (clamp(angle_degrees, -34, 34) + 34) / 15. Positive as seen clockwise by the driver.'
    else:
        name='AN_COR_05_Pressure'
        seq=[m.cor(m.Pose(*bp),1,cancel=(j*.01,0))for j in range(101)]
        rule='seconds = clamp(load, 0, 1) * (100 / 30). Use Abort_000..100 at matching load on release.'
    action,series=ba.animate(arm,zone,(name,seq))
    file=root/'Exports/Animations'/zone/'Controls'/(name+'.fbx')
    ba.fbx(arm,[],file,action)
    rows=[]
    for j,p in enumerate(series):
        row=dict(key=j,seconds=round(j/30,9),left=grip(p,'l'),right=grip(p,'r'))
        if zone=='ICE':row.update(degrees=round(p.info['wheel_degrees'],2),top_marker_cm=ue(m.WHEEL_C+np.array(p.info['wheel'])@m.Z*m.WHEEL_R))
        else:row.update(handle(p.info))
        rows.append(row)
    ba.writejson(root/'Exports/Controls'/zone/(name+'.json'),dict(clip=name,rate=30,keys=len(series),sha256=hashlib.sha256(file.read_bytes()).hexdigest(),rule=rule,curves=rows))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'Tests'/(zone+'_control.blend')))
if __name__=='__main__':
    for z in ('ICE','COR'):export(z)


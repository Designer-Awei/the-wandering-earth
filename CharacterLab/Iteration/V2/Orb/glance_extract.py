"""Read the original user-facing first-person Blender geometry without editing it."""
import bpy,sys,json
import numpy as np
from pathlib import Path
H=Path(__file__).resolve().parent
P=H.parent
bpy.ops.wm.open_mainfile(filepath=str(P/'Tests'/'ORB_pose.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
f=sc.objects['FP_Object_106']
s=sc.objects['Object_106']
def pts(m):
 v=np.empty(len(m.data.vertices)*3,np.float32)
 m.data.vertices.foreach_get('co',v)
 return v.reshape(-1,3)
fv=pts(f)
sv=pts(s)
assert len(fv)==4830
tags=[f.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name for v in f.data.vertices]
hand=np.array([g.startswith('L_') and any(x in g for x in ('Wrist','thumb','index','middle','ring','pinky'))for g in tags])
fmap={tuple(q):i for i,q in enumerate(fv)}
retained=np.array([tuple(q) in fmap for q in sv])
cut=set()
for e in s.data.edges:
 a,b=e.vertices
 if retained[a]!=retained[b]:
  cut.add(fmap[tuple(sv[a if retained[a]else b])])
cut=np.array(sorted(cut))
print('cut #',len(cut),'bbox',fv[cut].min(axis=0),fv[cut].max(axis=0),'source x',np.abs(fv[cut,0]).min(),np.abs(fv[cut,0]).max(),flush=True)
all_v=[]
dg=bpy.context.evaluated_depsgraph_get()
for t in range(1,152):
 sc.frame_set(t)
 all_v.append(pts(f.evaluated_get(dg)))
a=np.array(all_v)
print('motion fp',a.shape,np.max(np.abs(a[0]-a[-1])),flush=True)
cutset=set(cut.tolist())
cedges=np.array([tuple(e.vertices)for e in f.data.edges if all(i in cutset for i in e.vertices)])
print('seam edges',len(cedges))
np.savez(H/'glance_data.npz',pts=a,cut=cut,hand=hand,tag=np.array(tags),base=fv,edges=cedges)


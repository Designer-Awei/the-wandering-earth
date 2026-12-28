"""Reapply V2 to the original five mesh objects and export only its action."""
import bpy,sys,json,hashlib,runpy,math
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
P=D.parent;V=P.parent
sys.path[:0]=[str(D),str(V.parent/'Tools')]
from riglib import fbx,v3,writejson
import orbit
from inspect_v1 import read
source=V/'Tests/ORB_pose.blend'
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene
r=sc.objects['Armature']
me=[o for o in sc.objects if o.type=='MESH'and not o.name.startswith('FP_')]
fp=sc.objects['FP_Object_106']
dg=bpy.context.evaluated_depsgraph_get()
def thing(m):
 return {'mesh':m.name,'vertices':len(m.data.vertices),'faces':len(m.data.polygons),'materials':list(m.data.materials.keys())}
def profile():
 return [thing(o) for o in me+[fp]]
assert len(r.data.bones)==91 and len(fp.data.vertices)==4830 and len(me)==4
print(profile(),flush=True)
sc.frame_set(1)
start=np.array([b.head[:]for b in r.pose.bones])
for b in r.pose.bones:b.matrix_basis=orbit.I
act=orbit.animate(r,me)
assert act.name=='AN_ORB_05_Egress',act.name
print('max frame one delta mm',np.max(abs(np.array([b.head[:]for b in r.pose.bones])-start))*1000,flush=True)
if 'fbx' in sys.argv:
 fbx(r,[],P/'Exports/Animations/ORB'/(act.name+'.fbx'),act)
m0=[]
for f in range(1,152):
 sc.frame_set(f)
 m0.append({'frame':f,'pose':{k:v3(v)for k,v in orbit.pose_info(r).items()}})
writejson(P/'QA/ORB_bake.json',m0)
sc.frame_set(110)
bpy.ops.wm.save_as_mainfile(filepath=str(P/'Tests/ORB_pose.blend'))
read(P/'Tests/ORB_pose.blend','v2')
runpy.run_path(str(D/'glance_extract.py'),run_name='__main__')


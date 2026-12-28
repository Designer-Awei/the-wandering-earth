"""Narrow diagnostics using the existing deformed shell, joints and backpack."""
import bpy,sys,json
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter
D=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(D))
import orbit
bpy.ops.wm.open_mainfile(filepath=str(D.parents[1]/'Tests/ORB_pose.blend'),use_scripts=False,load_ui=False)
sc=bpy.context.scene
rig=sc.objects['Armature']
fp=sc.objects['FP_Object_106']
for b in rig.pose.bones:b.matrix_basis=orbit.I
orbit.animate(rig,[fp])
dg=bpy.context.evaluated_depsgraph_get()
def coords(o):
 out=np.empty(len(o.data.vertices)*3,np.float32)
 o.data.vertices.foreach_get('co',out)
 return out.reshape(-1,3).astype(float)
def tris(o):
 fs=np.array([tuple(t.vertices)for t in o.data.polygons],int)
 return fs
def tags(o):
 return np.array([o.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name for v in o.data.vertices])
base=coords(fp)
fs=tris(fp)
arm=fs[(abs(base[fs,0])>.337).all(axis=1)]
et=np.array([tuple(e.vertices) for e in fp.data.edges])
tag=tags(fp)
gear=[]
for n in ('Object_99','Object_100'):
 o=sc.objects[n];gg=tags(o);faces=tris(o)
 sub=faces[np.isin(gg[faces],['L_bagPackHandle','R_bagPackHandle','bagPack']).any(axis=1)]
 ix,tri=np.unique(sub,return_inverse=True)
 if len(sub):gear.append((o,ix,tri.reshape(-1,3).tolist()))
def bvh(v,f):return BVHTree.FromPolygons(v.tolist(),f,all_triangles=True)
stats=[]
for k in range(28,123):
 sc.frame_set(k//4,subframe=k%4/4.)
 v=coords(fp.evaluated_get(dg))
 ga=[]
 d=v[et[:,1],:2]-v[et[:,0],:2]
 l=np.einsum('ij,ij->i',d,d)+1.e-15
 for s in [1,-1]:
  x=v[et[:,0],:2]-[s*.555,-.43]
  q=x-d*np.clip(np.einsum('ij,ij->i',x,d)/l,-1,0)[:,None]
  dis=np.linalg.norm(q,axis=-1)*1000-21.
  i=dis.argmin();ga.append((round(dis[i],4),str(tag[et[i,0]])))
 hits=Counter()
 if 56<=k<=120 and k%2==0:
  a=bvh(v,arm.tolist())
  for o,ix,tri in gear:
   b=bvh(coords(o.evaluated_get(dg))[ix],tri)
   pairs=a.overlap(b)
   for i,j in pairs:hits[str(tag[arm[i,0]])]+=1
 stats.append([k/4,ga,dict(hits)])
 if min(g[0] for g in ga)<1.19 or k%4==0 and k<100 or hits:print(k/4,ga,dict(hits))
print('minimum gaps',[min((row[1][s][0],row[0],row[1][s][1])for row in stats)for s in [0,1]])
print('hits',[(t,sum(h.values()))for t,g,h in stats if h])
(D/'quick.json').write_text(json.dumps(stats))


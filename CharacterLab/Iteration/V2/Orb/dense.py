"""Final offline 120 Hz BVH and marker validation from the saved V2 Blender file."""
import sys,json,bpy,hashlib,time
from pathlib import Path
from mathutils.bvhtree import BVHTree
from itertools import combinations
import numpy as np
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
P=D.parent
def coords(o):
 a=np.empty(len(o.data.vertices)*3,np.float32)
 o.data.vertices.foreach_get('co',a)
 return a.reshape(-1,3)
def get_mesh(o):
 m=o.data
 a=coords(o)
 tri=np.array([tuple(t.vertices)for t in m.polygons],np.int32)
 uv=np.empty(len(m.loops)*2,np.float32)
 m.uv_layers.active.data.foreach_get('uv',uv)
 names=[g.name for g in o.vertex_groups]
 wg=np.array([(v.index,g.group,g.weight)for v in m.vertices for g in v.groups],'<f8')
 return {'mesh':o.name,'materials':list(m.materials.keys()),'uv':m.uv_layers.active.name,'vertices':len(a),'triangles':len(tri),'signature':hashlib.sha256(a.tobytes()+tri.tobytes()+uv.tobytes()+str(names).encode()+wg.tobytes()).hexdigest()}
def get_rig(R):
 rows=[(b.name,b.parent.name if b.parent else None,np.array(b.matrix_local).tolist())for b in R.data.bones]
 return dict(armature=R.name,skeleton=R.data.name,bones=len(rows),signature=hashlib.sha256(json.dumps(rows).encode()).hexdigest())
def open_scene(path):
 bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False,load_ui=False)
 sc=bpy.context.scene
 R=sc.objects['Armature']
 sc.frame_set(1)
 data={'meshes':{m.name:get_mesh(m)for m in sc.objects if m.type=='MESH'},'rig':get_rig(R)}
 firstpose=np.array([np.array(b.matrix)for b in R.pose.bones])
 return sc,R,data,firstpose
t0=time.monotonic()
_,_,base,p1=open_scene(P.parent/'Tests/ORB_pose.blend')
sc,R,meta,p2=open_scene(P/'Tests/ORB_pose.blend')
print('identical geometry',base==meta,'initial max diff',np.max(abs(p2-p1)),flush=True)
report={'identical_original_mesh_uv_weights_skeleton':base==meta,'mesh_signatures':meta,'initial_matrix_max_abs':float(np.max(abs(p1-p2))),'initial_joint_max_mm':float(np.max(np.linalg.norm(p1[:,:3,3]-p2[:,:3,3],axis=1))*1000),'sampling_hz':120}
assert base==meta
def tris(o):return np.array([tuple(p.vertices)for p in o.data.polygons],np.int32)
def tags(o):return np.array([o.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name for v in o.data.vertices])
def parts(t):
 i,r=np.unique(t,return_inverse=True)
 return i,r.reshape(-1,3).tolist()
def tree(v,p):
 i,tr=p
 return BVHTree.FromPolygons(v[i].tolist(),tr,all_triangles=True)
fp=sc.objects['FP_Object_106'];suit=sc.objects['Object_106']
fv=coords(fp);sv=coords(suit)
ft=tris(fp);st=tris(suit)
fg=tags(fp);sg=tags(suit)
surf={v.tobytes():i for i,v in enumerate(sv)}
match=np.array([surf[x.tobytes()]for x in fv])
fpids=set(match.tolist())
triA=parts(ft[(np.abs(fv[ft,0])>.337).all(axis=1)])
core=parts(st[(np.abs(sv[st,0])<.220).all(axis=1)])
leg=parts(st[(sv[st,2]<.96).all(axis=1)])
glove=parts(ft[(np.abs(fv[ft,0])>.815).all(axis=1)])
calf=[parts(st[((sv[st,2]<.94)&(sign*sv[st,0]>0.)).all(axis=1)])for sign in (-1,1)]
sleeve=[parts(ft[(sign*fv[ft,0]>.28).all(axis=1)]) for sign in (-1,1)]
gear=[sc.objects[k] for k in ('Object_99','Object_100')]
gear_groups=[]
for o in gear:
 tags_=tags(o)
 sel=tris(o)
 # Keep all rigid gear faces. No coarse proxies.
 gear_groups.append(parts(sel))
dg=bpy.context.evaluated_depsgraph_get()
fingers={}
for s in ['L','R']:
 fingers[s]=[]
 for k in ['thumb','index','middle','ring','pinky']:
  mask=np.array([n.startswith(s+'_'+k+'_') and not n.endswith('_1') for n in fg])
  fingers[s].append((k,parts(ft[mask[ft].any(axis=1)])))
edge=np.array([tuple(e.vertices)for e in fp.data.edges],np.int32)
slices=[];overlap={};peak=0.;arm_shell=[];t0=time.monotonic()
def hit(label,a,b):
 pairs=a.overlap(b)
 if pairs:overlap.setdefault(label,[]).append([t,len(pairs)])
for k in range(4,605):
 t=k/4.
 sc.frame_set(k//4,subframe=(k%4)/4.)
 v=coords(fp.evaluated_get(dg));w=coords(suit.evaluated_get(dg))
 peak=max(peak,float(np.max(np.linalg.norm(v-w[match],axis=1))*1000.))
 for s in ('L','R'):
  f=[(x,tree(v,j))for x,j in fingers[s]]
  for (n,a),(m,b)in combinations(f,2):
   hit(s+'_'+n+'_'+m,a,b)
 arm=tree(v,triA)
 hit('arms_vs_torso_inner22cm',arm,tree(w,core))
 hit('arms_vs_legs_below96cm',arm,tree(w,leg))
 hit('left_leg_vs_right_leg_below94cm',tree(w,calf[0]),tree(w,calf[1]))
 hit('left_sleeve_vs_right_sleeve',tree(v,sleeve[0]),tree(v,sleeve[1]))
 for i,o in enumerate(gear):
  gv=coords(o.evaluated_get(dg))
  hit('sleeve_vs_'+o.name,arm,tree(gv,gear_groups[i]))
 # Whole-shell positions for independent distance evaluation and FP re-projection.
 arm_shell.append(v)
 if k%80==0:print('through',t,round(time.monotonic()-t0,2),peak,{n:len(x)for n,x in overlap.items()},flush=True)
report.update({'frames':601,'max_fp_to_fullmesh_mm':peak,'intersections':overlap,'pairs':'All mid/distal opposed digits individually, left vs right sleeves, forearm/mid-upper sleeve against rigid gear, interior body (rest |X|<22cm) and legs below .96m, left leg versus right below .94m. Adjacent shoulder, cuff and crotch seams intentionally omitted.'})
np.savez(D/'shell_dense.npz',verts=arm_shell,triangles=ft)
(D/'dense_bvh.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('done',time.monotonic()-t0,{n:len(x)for n,x in overlap.items()},flush=True)


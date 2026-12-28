"""Check the inherited SH glove tangent frames without changing pose or source UVs."""
from pathlib import Path
import sys,bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from palette import *
import numpy as np
from collections import Counter
from mathutils.bvhtree import BVHTree
from mathutils import Vector
assert bpy.app.background
pin()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=.01
def get(key):
    file=OUT/('SM_PS_'+key+'.fbx')
    ok=bpy.ops.import_scene.fbx(filepath=str(file),use_custom_normals=True,use_image_search=False,use_anim=False,global_scale=1.)
    assert 'FINISHED'in ok
    o=next(o for o in sc.objects if o.type=='MESH'and o.name.endswith(key))
    me=o.data
    x=np.empty((len(me.vertices),3),'f')
    me.vertices.foreach_get('co',x.ravel())
    r=np.asarray(o.matrix_world);pos=(x@r[:3,:3].T+r[:3,3])*np.array([1.,-1.,1.])
    ids=np.empty(len(me.loops),'i')
    me.loops.foreach_get('vertex_index',ids)
    tree=BVHTree.FromPolygons(pos.tolist(),ids.reshape(-1,3).tolist(),all_triangles=True)
    return me,pos,ids,tree
me,x,i,g=get('BGGloves');_,y,j,c=get('BGHandles')
me.calc_tangents(uvmap='Details')
arr=np.empty((len(me.loops),3),'f');me.loops.foreach_get('bitangent',arr.ravel())
bad=np.linalg.norm(arr,axis=1)<.995
r=me.uv_layers[0];uv=np.empty((len(me.loops),2),'f');r.data.foreach_get('uv',uv.ravel())
a,b,z=uv.reshape(-1,3,2).transpose(1,0,2)
d,e=(b-a),(z-a)
flat=np.abs(d[:,0]*e[:,1]-d[:,1]*e[:,0])<1e-15
count=Counter()
for k in np.flatnonzero(bad):
    q=int(k//3)
    count[me.materials[me.polygons[q].material_index].name]+=1
badf=np.unique(np.flatnonzero(bad)//3);h=x[i.reshape(-1,3)[badf]]
area=np.linalg.norm(np.cross(h[:,1]-h[:,0],h[:,2]-h[:,0]),axis=1)*.5
sights=0
for center in h.mean(axis=1):
    d=center-ref.EYE;l=float(np.linalg.norm(d))
    if d[0]<=0. or abs(d[1])>d[0]or abs(d[2])>.5625*d[0]:continue
    a0=g.ray_cast(Vector(ref.EYE),Vector(d/l),l-.001)
    b0=c.ray_cast(Vector(ref.EYE),Vector(d/l),l-.001)
    if a0[2]is None and b0[2]is None:sights+=1
report={'corners':len(i),'short_bitangents':int(sum(bad)),'slots':dict(count),'faces':len(badf),'constant_uv':int(sum(flat[badf])),
        'sum_area_cm2':float(area.sum()),'centres_visible_at_eye':sights,'intersections':len(g.overlap(c))}
print(report)
save(LOG/'GloveBasis.json',report)

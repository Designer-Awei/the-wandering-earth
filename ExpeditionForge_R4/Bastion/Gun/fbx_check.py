"""Factory-startup Blender FBX readback. World-centimetre bounds, material and UV checks."""
from pathlib import Path
import sys,bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from palette import *
import numpy as np
assert bpy.app.background
pin()
result={}
rows=read(OUT/'Manifest.json')
for key,meta in rows.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=.01
    file=OUT/meta['file'];assert sha(file)==meta['sha256']
    ok=bpy.ops.import_scene.fbx(filepath=str(file),use_custom_normals=True,use_image_search=False,use_anim=False,global_scale=1.)
    assert 'FINISHED' in ok
    objects=[x for x in sc.objects if x.type=='MESH']
    assert len(objects)==1,key
    o=objects[0];me=o.data
    x=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',x.ravel())
    r=np.asarray(o.matrix_world);pos=(x@r[:3,:3].T+r[:3,3])*np.array([1.,-1.,1.])
    bounds=[pos.min(0),pos.max(0)]
    diff=np.max(np.abs(np.array(bounds)-np.array(meta['bounds_cm'])))*10
    print(key,'Δ mm',diff,'vertices',len(me.vertices),'faces',len(me.polygons),'UV',[u.name for u in me.uv_layers],flush=True)
    assert len(me.vertices)==meta['vertices'] and len(me.polygons)==meta['triangles']
    assert sorted(m.name for m in me.materials)==sorted(meta['slots'])
    assert [u.name for u in me.uv_layers]==meta['uv']
    assert diff<.025
    for uv in me.uv_layers:
        arr=np.empty((len(me.loops),2),'f')
        uv.data.foreach_get('uv',arr.ravel())
        assert np.all(np.isfinite(arr))
    me.calc_tangents(uvmap=meta['uv'][0])
    ls=[]
    for k in ('normal','tangent','bitangent'):
        arr=np.empty((len(me.loops),3),'f');me.loops.foreach_get(k,arr.ravel())
        assert np.all(np.isfinite(arr))
        ls.append(float(np.linalg.norm(arr,axis=1).min()))
    result[key]=dict(sha256=sha(file),triangles=meta['triangles'],vertices=meta['vertices'],uv=meta['uv'],
          bounds_mm=float(diff),min_basis_lengths=ls,slots=[m.name for m in me.materials])
    print('basis',ls,flush=True)
save(LOG/'FBXReadback.json',result)

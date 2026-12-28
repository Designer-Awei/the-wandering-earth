"""Capture exact LOD0 vertices in centimeters of the UE analytic hardware."""
from pathlib import Path
import numpy as np
import bpy,sys,os,json,itertools
sys.dont_write_bytecode=True
Q=Path(__file__).resolve().parent;src=Q/'Geometry';f=src/'FBX';dest=src/'Parts';dest.mkdir(exist_ok=True)
ref=json.loads((src/'FBX.json').read_text('utf8'))
def take(o,attr,width,dtype='f'):
    x=np.empty((len(o),width),dtype=dtype);o.foreach_get(attr,x.ravel());return x
def mesh(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path=(f/(name+'.fbx')).resolve()
    assert path.is_relative_to(f)
    assert 'FINISHED'in bpy.ops.wm.fbx_import(filepath=str(path))
    things=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert len(things)==1,[o.name for o in things]
    obj=things[0];me=obj.data;mat=np.array(obj.matrix_world)
    v=(take(me.vertices,'co',3)@mat[:3,:3].T+mat[:3,3])*100
    me.calc_loop_triangles()
    t=take(me.loop_triangles,'vertices',3,'i')
    mi=take(me.loop_triangles,'material_index',1,'i').ravel()
    names=[m.name for m in me.materials]
    box=np.array([v.min(0),v.max(0)])
    target=np.array(ref[name]['box'])
    choices=[]
    for p in itertools.permutations(range(3)):
        for s in itertools.product([-1,1],repeat=3):
            swapped=box[:,p]*s;swapped.sort(0)
            choices.append([abs(swapped-target).max(),p,s])
    dif,per,signs=min(choices)
    print(name,'faces',len(t),ref[name]['triangles'],'error',round(dif,5),'axes',per,signs,'bounds',np.round(box,2).ravel(),flush=True)
    np.savez(dest/(name+'.npz'),v=v.astype('f'),t=t,mi=mi,slots=names)
    return [len(v),len(t),names,box.tolist(),per,signs,dif]
arg=sys.argv[sys.argv.index('--')+1:]
data={name:mesh(name)for name in (arg or sorted(ref))}
(dest/'Scan.json').write_text(json.dumps(data,indent=1,ensure_ascii=False),'utf8')


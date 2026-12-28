"""A static, sparse cloud of ice fragments. Physical unit is cm. No screen-aligned sprites."""
from pathlib import Path
import numpy as np
import bpy, json, hashlib
B=Path(__file__).resolve().parents[1]
F=B/'Art/Hardware'
def make():
    rng=np.random.default_rng(61543)
    def cloud(n,lo,hi):
        return rng.uniform(lo,hi,(n,3))
    # Avoid confetti at the airlock. Shape the populated area around the outside structures.
    xyz=np.vstack([cloud(11820,[-3712.,-4480.,-3416.],[8250.,4530.,4720.]),
        cloud(4260,[-1301.,-2556.,-1960.],[6330.,2922.,2388.]),
        cloud(1600,[215.,-1496.,-982.],[4253.,1730.,1633.])])
    xyz=xyz[(xyz[:,0]>133.)|(np.linalg.norm(xyz[:,1:]-[0.,170.],axis=1)>613.)]
    count=len(xyz)
    scale=.34+.53*rng.random(count)**1.44
    # Small number of larger irregular flakes.
    scale*=np.where(rng.random(count)<.112,1.72,1.)
    def unit(k):return k/np.maximum(1e-6,np.linalg.norm(k,axis=1,keepdims=True))
    x=unit(rng.normal(size=xyz.shape));z=unit(np.cross(x,rng.normal(size=xyz.shape)))
    y=np.cross(z,x)
    y*=rng.uniform(.251,.778,(count,1))
    z*=rng.uniform(.042,.262,(count,1))
    points=np.stack([x+.15*y,-.89*x+.57*y,-.39*x-y,-.24*x+.1*y+z],axis=1)
    points=points*scale[:,None,None]+xyz[:,None,:]
    shad=rng.uniform(.04,.98,(count,1))
    mips=np.c_[shad,rng.random((count,1))]
    points=points.reshape(-1,3).astype('f')
    faces=np.array([[1,0,2],[0,1,3],[2,0,3],[1,2,3]],dtype='i')+np.arange(count)[:,None,None]*4
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=.01
    name='SM_PS_Rime'
    me=bpy.data.meshes.new(name)
    me.from_pydata((points*[1.,-1.,1.]).tolist(),[],faces.reshape(-1,3).tolist());me.update()
    me.materials.append(bpy.data.materials.new('PS_Rime'))
    uv=me.uv_layers.new(name='Variation',do_init=False)
    # Provide valid tangent UVs. UV.x carries an id for exposure variation.
    tex=np.repeat(mips[:,None,:],12,axis=1)
    tex[:,1::3,0]+=.0131;tex[:,2::3,1]+=.017
    uv.data.foreach_set('uv',np.ascontiguousarray(tex,dtype='f').ravel())
    ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    f=F/(name+'.fbx')
    ans=bpy.ops.export_scene.fbx(filepath=str(f),use_selection=True,global_scale=1.,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',axis_forward='-Z',axis_up='Y',use_space_transform=True,bake_space_transform=False,object_types={'MESH'},use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,use_triangles=True,bake_anim=False,path_mode='STRIP')
    assert 'FINISHED'in ans
    meta=dict(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),bounds_cm=[points.min(0).tolist(),points.max(0).tolist()],flakes=count,triangles=len(me.polygons),slots=['PS_Rime'])
    (B/'Data/Geo/Rime.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
    print(meta)
if __name__=='__main__':make()
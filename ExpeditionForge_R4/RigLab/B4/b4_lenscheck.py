"""Independent Blender readback. Compare original and revised interior meshes, weights, UVs, topology and shape keys."""
import bpy,sys,os,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b4_space import *
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def arr(v,prop,n,dtype='f'):
    a=np.empty(len(v)*n,dtype=dtype);v.foreach_get(prop,a);return a.reshape(-1,n)
def load(p):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ans=bpy.ops.import_scene.fbx(filepath=str(p),use_image_search=False,use_anim=False)
    assert 'FINISHED'in ans
    meshes=[x for x in bpy.data.objects if x.type=='MESH']
    arm=[x for x in bpy.data.objects if x.type=='ARMATURE']
    assert len(arm)==len(meshes)==1
    obj=meshes[0];me=obj.data
    bones=[b.name for b in arm[0].data.bones]
    weights=hashlib.sha256()
    import struct
    for a in me.vertices:
        for x in a.groups:weights.update(struct.pack('<iHf',a.index,x.group,x.weight))
    meta={'bones':bones,'verts':len(me.vertices),'faces':len(me.polygons),'materials':[x.material.name for x in obj.material_slots],
        'face_materials':digest(arr(me.polygons,'material_index',1,'i')),'groups':[x.name for x in obj.vertex_groups],
        'weights':weights.hexdigest(),'loops':digest(arr(me.loops,'vertex_index',1,'i')),
        'uv':[digest(arr(x.data,'uv',2))for x in me.uv_layers],
        'keys':[k.name for k in me.shape_keys.key_blocks]}
    v=arr(me.vertices,'co',3)
    keys={k.name:arr(k.data,'co',3)-v for k in me.shape_keys.key_blocks}
    return meta,v,keys
def check():
    new=Q/'Corrections/Sleeve';old=Q/'Corrections/Before/Actions';name='FBX/SK_PS_Arctic07A_Lens.fbx'
    a,x,h=load(old/name);b,y,f=load(new/name)
    mismatch=[k for k in a if a[k]!=b[k]]
    print('different attributes',mismatch,'topology',a['verts'],a['faces'],'bones',len(a['bones']),'units',x.min(0),x.max(0),'keys',a['keys'],flush=True)
    assert not mismatch and len(a['bones'])==70 and len(a['materials'])==9 and len(a['keys'])==4
    dl=np.linalg.norm(y-x,axis=1);morph={k:float(np.linalg.norm(h[k]-f[k],axis=1).max())for k in h}
    out=dict(before=sha(old/name),revised=sha(new/name),invariant=a,max_change=float(dl.max()),nonzero=int((dl>.00001).sum()),morph_delta=morph)
    save(new/'Readback.json',out)
    print('distance',dl.max(),'changed',out['nonzero'],'morphs',morph)
if __name__=='__main__':check()

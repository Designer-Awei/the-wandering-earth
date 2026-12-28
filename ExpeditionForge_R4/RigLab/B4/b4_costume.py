"""Re-export the original SH Arctic mesh with local 07A-only foam response shapes.
The original TWE skeleton and global material instances are reused; no rest transforms are edited.
"""
from pathlib import Path
import bpy,bmesh,sys,os,time,inspect
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b4_space import *
sys.path.insert(0,str(W/'CharacterLab/Tools'))
import dress,riglib
from io_scene_fbx.encode_bin import FBXElem
assert bpy.app.background
FILES=SRC/'FBX';FILES.mkdir(exist_ok=True)
def scrub():
    orig_string=FBXElem.add_string;orig_unicode=FBXElem.add_string_unicode
    def compact(data):
        if len(data)>3 and data[1:3]in (b':/',b':\\'):return data.replace(b'\\',b'/').split(b'/')[-1]
        return data
    FBXElem.add_string=lambda ob,val:orig_string(ob,compact(val))
    FBXElem.add_string_unicode=lambda ob,val:orig_unicode(ob,compact(val.encode('utf8')).decode('utf8'))
def co(me):
    v=np.empty((len(me.vertices),3),'f')
    me.vertices.foreach_get('co',v.ravel());return v
def writekey(obj,name,pts):
    key=obj.shape_key_add(name=name,from_mix=False)
    key.data.foreach_set('co',np.ascontiguousarray(pts,dtype='f').ravel())
    key.value=0.;return key
def addshapes(obj,C):
    d=np.load(SRC/('Apron.npz' if 'cut'in sys.argv else 'Cushions.npz'))
    mat=np.asarray(C)[:3,:3].copy()
    v=co(obj.data);basis=d['v']@mat.T
    assert v.shape==basis.shape,(v.shape,basis.shape)
    err=np.linalg.norm(basis-v,axis=1)
    print('COAT vertices',len(v),'max cm',err.max(),'99',np.percentile(err,99),flush=True)
    assert err.max()<.002
    if 'offset'in d:
        v=v+d['offset']@mat.T;obj.data.vertices.foreach_set('co',np.ascontiguousarray(v,dtype='f').ravel())
    if 'fore'in d:
        weights=d['fore'];active=np.flatnonzero(abs(weights)>1.e-5)
        bm=bmesh.new();bm.from_mesh(obj.data);bm.verts.ensure_lookup_table()
        layer=bm.verts.layers.deform.active
        assert layer is not None
        bones={h:obj.vertex_groups['lowerarm_'+side].index for h,side in ((1,'l'),(-1,'r'))}
        for i in active:
            vtx=bm.verts[int(i)][layer];a=min(1.,float(abs(weights[i])));k=bones[1 if weights[i]>0 else -1]
            for j in list(vtx.keys()):
                if a>=.99999:del vtx[j]
                else:vtx[j]=vtx[j]*(1.-a)
            vtx[k]=vtx.get(k,0.)+a
        bm.to_mesh(obj.data);bm.free()
        print('Lens elbow weights',len(active),flush=True)
    obj.name='SK_PS_Arctic07A';obj.data.name='SH07A'
    obj.shape_key_add(name='Basis',from_mix=False)
    for name in ('CabinLap','CabinTilt','CabinBrace'):
        delta=d[name]@mat.T
        writekey(obj,name,v+delta)
        print('shape',name,np.round(np.linalg.norm(delta,axis=1).max(),3),flush=True)
    if 'cut' in sys.argv:
        # Lens-only projection with matching leg, sleeve and glove vertices. The master casts the full silhouette.
        obj.name='SK_PS_Arctic07A_Lens';obj.data.name='SH07A_Lens'
        pts=d['v']
        mask=d['mask']
        bm=bmesh.new();bm.from_mesh(obj.data);bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[bm.verts[i]for i in np.flatnonzero(mask)],context='VERTS')
        bm.to_mesh(obj.data);bm.free()
        print('LENS',len(obj.data.vertices),[len(q.data)for q in obj.data.shape_keys.key_blocks],flush=True)
    obj.data.update()
def body():
    bpy.ops.wm.open_mainfile(filepath=str(dress.WB/'Blender/Characters/SH/SH_01_Cabin.blend'),load_ui=False,use_scripts=False)
    sc=bpy.context.scene;r=next(o for o in sc.objects if o.type=='ARMATURE')
    assert len(r.data.bones)==70
    body,first=dress.fit(sc,r)
    bpy.ops.object.select_all(action='DESELECT');r.hide_set(False);r.hide_viewport=False
    # The branch exporter joins wrap and underlayer in centimetres. Add matching sparse deltas after the join.
    fn=inspect.getsource(riglib.fbx)
    marker='copies=[bpy.context.active_object]'
    assert fn.count(marker)==1 and fn.count('use_mesh_modifiers=True')==1
    fn=fn.replace(marker,marker+'\n            addshapes(copies[0],C)').replace('use_mesh_modifiers=True','use_mesh_modifiers=False')
    namespace=dict(vars(riglib),addshapes=addshapes)
    exec(compile(fn,'<07A pressure export>','exec'),namespace)
    suffix='_Lens' if 'cut'in sys.argv else ''
    p=FILES/('SK_PS_Arctic07A'+suffix+'.fbx')
    namespace['fbx'](r,body,p)
    x=p.read_bytes()
    assert all(q in x for q in (b'CabinLap',b'CabinTilt',b'CabinBrace')) and b'Users\\'not in x
    print('BODY',p.name,len(x),sha(p),flush=True)
def bib():
    p=A/'Hardware/SuitKit.blend'
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    ob=sc.objects['SM_PS_Yoke'];me=ob.data
    ob.location=(0.,0.,0.)
    d=np.load(SRC/'Foam.npz')
    v=co(me).astype(float)*.01;w=d['v'].astype(float)
    assert v.shape==w.shape
    a=v-v.mean(0);b=w-w.mean(0)
    U,_,V=np.linalg.svd(a.T@b);R=U@V
    err=np.linalg.norm(a@R-b,axis=1).max()
    print('BIB compare',len(v),'max mm',err*1e3,'det',np.linalg.det(R),flush=True)
    assert err<.00001 and np.linalg.det(R)>.9999
    v+=d['d']@R.T
    me.vertices.foreach_set('co',np.ascontiguousarray(v*100.,dtype='f').ravel())
    me.update()
    ob.name='SM_PS_Yoke07A';me.name=ob.name
    bpy.ops.object.select_all(action='DESELECT')
    ob.hide_set(False);bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    f=FILES/(ob.name+'.fbx')
    ans=bpy.ops.export_scene.fbx(filepath=str(f),use_selection=True,global_scale=1.,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',axis_forward='-Z',axis_up='Y',use_space_transform=True,bake_space_transform=False,object_types={'MESH'},use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,use_triangles=True,bake_anim=False,path_mode='STRIP')
    assert 'FINISHED'in ans
    print('BIB',f.name,f.stat().st_size,sha(f),flush=True)
if __name__=='__main__':
    scrub()
    if 'bib' in sys.argv:bib()
    if 'body'in sys.argv:body()


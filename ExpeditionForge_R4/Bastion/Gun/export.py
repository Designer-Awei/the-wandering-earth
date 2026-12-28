"""Origin-preserving component FBX. Geometry only, no local texture paths."""
from pathlib import Path
import sys,bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from palette import *
import numpy as np
from mathutils import Vector,Matrix
assert bpy.app.background
def load(key):
    raw=TMP/(key+'.npz');d=dict(np.load(raw))
    if key!='BGGloves':
        aopath=TMP/('AO_'+key+'.npz')
        r=read(LOG/'SurfaceBake.json')[key]
        assert sha(raw)==r['raw'] and r['bake']==sha(aopath),key
        d.update(dict(np.load(aopath)))
    return d
def one(key,write=True):
    d=load(key);name='SM_PS_'+key
    x=d['v']*100.;t=d['t'];n=d['n'];slots=[str(q) for q in d['slots']]
    # UE automatically rejects microscopic slivers in its static build. Cull
    # the same remnants here so MikkTSpace never sees the folded face.
    e=x[t];r=np.roll(e,-1,axis=1)-e
    ar=np.linalg.norm(np.cross(r[:,0],r[:,1]),axis=1)
    keep=(ar>=1.e-4)&(ar>=.00035*np.linalg.norm(r,axis=2).max(1))
    discarded=int(sum(~keep))
    if discarded:
        print(key,'sub-threshold fragments',discarded,flush=True)
        t=t[keep];n=n[keep]
        for k in ('uv','uc','wear','L'):
            if k in d:d[k]=d[k][keep]
    v0=np.unique(t)
    if len(v0)!=len(x):
        lut=np.full(len(x),-1,'i');lut[v0]=np.arange(len(v0))
        t=lut[t];x=x[v0]
    assert np.isfinite(n).all()and np.isfinite(x).all()
    assert set(np.unique(d['L']))==set(range(len(slots)))
    me=bpy.data.meshes.new(name)
    me.from_pydata(x.tolist(),[],t.tolist());me.update()
    for s in slots:
        mat=bpy.data.materials.get(s)or bpy.data.materials.new(s);me.materials.append(mat)
    assert len(me.polygons)==len(t)
    me.polygons.foreach_set('material_index',np.ascontiguousarray(d['L'],dtype='i'))
    me.polygons.foreach_set('use_smooth',np.ones(len(t),dtype=bool))
    me.normals_split_custom_set(n.reshape(-1,3).tolist())
    layers=[('Details',d['uv']),('Swatch',d['uc'])]
    if 'wear'in d:layers.append(('Wear',d['wear']))
    for title,v in layers:
        assert np.isfinite(v).all()and v.shape==(len(t),3,2),(key,title,v.shape)
        uv=me.uv_layers.new(name=title,do_init=False)
        uv.data.foreach_set('uv',np.ascontiguousarray(v,dtype='f').ravel())
    me.uv_layers.active_index=0;me.uv_layers[0].active_render=True
    obj=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(obj)
    if not write:return obj
    frame=None
    if key in ('BGSlide','BGNeedle','BGHandles','BGCockpit'):
        me.calc_tangents(uvmap='Details')
        def corners(key):
            a=np.empty((len(me.loops),3),'f')
            me.loops.foreach_get(key,a.ravel())
            assert np.isfinite(a).all()
            return a
        ns,ts,bs=[corners(s) for s in ('normal','tangent','bitangent')]
        err=max(float(abs(np.linalg.norm(x,axis=1)-1.).max()) for x in (ns,ts,bs))
        ortho=max(float(abs((a*b).sum(1)).max()) for a,b in [(ns,ts),(ts,bs),(bs,ns)])
        assert err<.0001 and ortho<.0001,(key,err,ortho)
        frame=dict(corners=len(me.loops),max_length_error=err,max_abs_dot=ortho)
        print(key,frame,flush=True)
        me.free_tangents()
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=obj;obj.select_set(True)
    f=OUT/(name+'.fbx')
    ans=bpy.ops.export_scene.fbx(filepath=str(f),use_selection=True,global_scale=1.,apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_NONE',axis_forward='-Z',axis_up='Y',use_space_transform=True,
        bake_space_transform=False,object_types={'MESH'},use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,
        use_triangles=True,bake_anim=False,path_mode='STRIP')
    assert 'FINISHED'in ans and b'Users\\'not in f.read_bytes()
    x=x*[1.,-1.,1.]
    vc=int(len(x));tc=int(len(t))
    print(key,vc,'verts',tc,'tri',','.join(slots),flush=True)
    return dict(file=f.name,sha256=sha(f),triangles=tc,vertices=vc,slots=slots,bounds_cm=[x.min(0).tolist(),x.max(0).tolist()],
        uv=[a[0]for a in layers],subparts=int(d['count']),microfaces_culled=discarded,tangent_frame=frame)
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=.01
    bpy.context.preferences.filepaths.save_version=0
    return sc
def batch(keys):
    setup()
    f=OUT/'Manifest.json';data=read(f)if f.exists()else {}
    data.update({key:one(key)for key in keys})
    save(f,data)
if __name__=='__main__':
    pin()
    batch(sys.argv[sys.argv.index('--')+1:]or list(ref.MESHES))

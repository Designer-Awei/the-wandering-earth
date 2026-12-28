"""End-to-end FBX and .blend audit. Runs in its own empty Blender process."""
from pathlib import Path
import sys,json,hashlib
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from action import *
from mathutils.kdtree import KDTree
def points(objects):
    deps=bpy.context.evaluated_depsgraph_get()
    result=[]
    for ob in objects:
        ev=ob.evaluated_get(deps)
        co=np.empty(len(ev.data.vertices)*3,np.float32)
        ev.data.vertices.foreach_get('co',co)
        m=np.asarray(ev.matrix_world,np.float64)
        result.append(co.reshape(-1,3)@m[:3,:3].T+m[:3,3])
    return np.concatenate(result)
def diffcloud(ref,test):
    ref=ref@np.asarray(Z(90).to_3x3(),np.float64).T
    tr=KDTree(len(test))
    for i,v in enumerate(test.tolist()):tr.insert(v,i)
    tr.balance()
    errors=np.array([tr.find(p)[2] for p in ref.tolist()])*1000.
    return dict(peak_mm=round(float(errors.max()),7),mean_mm=round(float(errors.mean()),7),count=len(ref))
def verify(path):
    source=path/(SK+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    images=[im for im in bpy.data.images if im.get('R01_texture')]
    packed={im.name:hashlib.sha256(bytes(im.packed_file.data)).hexdigest() for im in images if im.packed_file}
    assert len(packed)==13
    for im in images:
        assert hashlib.sha256((ROOT/im['R01_texture']).read_bytes()).hexdigest()==packed[im.name]
    bones=set(bpy.data.objects['Armature'].data.bones.keys())
    assert bones==set(json.loads((ROOT/'Cache'/'coats.json').read_text(encoding='utf8'))['bones'])
    src_objects=[o for o in sc.objects if o.type=='MESH']
    print('blend ok',len(images),len(bones),len(src_objects),bounds(src_objects),flush=True)
    bind=bounds(src_objects)
    src_bones=bpy.data.objects['Armature'].pose.bones
    reference={};boxes=[]
    checks={}
    for frm in range(1,152):
        sc.frame_set(frm);bpy.context.view_layer.update()
        checks[frm]={b.name:Z(90)@b.matrix.copy() for b in src_bones}
        cloud=points(src_objects)
        boxes.append(np.stack((cloud.min(0),cloud.max(0))))
        if frm in (1,34,63,92,116,151):reference[frm]=cloud
    boxes=np.asarray(boxes)
    low=boxes[:,0].min(0);high=boxes[:,1].max(0)
    envelope=dict(axes='Blender, metre, -Y forward',minimum_m=rounded(low),maximum_m=rounded(high),extent_m=rounded(high-low),
        frame_first=1,frame_last=151,per_frame=boxes.round(7).tolist())
    riglib.writejson(ROOT/'QA'/'swept_bounds.json',envelope)
    print('envelope',rounded(low),rounded(high),rounded(high-low),flush=True)
    print('captured source motion',flush=True)
    riglib.setup()
    sc=bpy.context.scene;sc.frame_end=151
    bpy.ops.import_scene.fbx(filepath=str(path/(SK+'.fbx')),use_anim=False,ignore_leaf_bones=False,use_image_search=False)
    objects=list(sc.objects)
    rig=next(o for o in objects if o.type=='ARMATURE')
    print('SK',rig.name,list(rig.matrix_world),len(rig.data.bones),'root',list(rig.pose.bones['root'].matrix.translation),flush=True)
    meshes=[o for o in objects if o.type=='MESH']
    assert len(meshes)==1
    o=meshes[0];me=o.data
    print('mesh',len(me.vertices),len(me.polygons),o.name,len(o.vertex_groups),'uv',[(m.name,len(m.uv)) for m in me.uv_layers],'slots',list(me.materials.keys()),flush=True)
    print('mesh transform',list(o.matrix_world),'verts',bounds(meshes),flush=True)
    print('SK end world',list((rig.matrix_world@rig.pose.bones['Flange'].matrix).translation),flush=True)
    before=set(sc.objects)
    bpy.ops.import_scene.fbx(filepath=str(path/(AN+'.fbx')),use_anim=True,ignore_leaf_bones=False,use_image_search=False,anim_offset=0.)
    ar=next(o for o in sc.objects if o not in before and o.type=='ARMATURE')
    action=ar.animation_data.action
    print('AN',ar.name,len(ar.data.bones),'frame range',tuple(action.frame_range),'fps',sc.render.fps,'root transform',list(ar.matrix_world),flush=True)
    samples=json.loads((ROOT/'QA'/'motion.json').read_text(encoding='utf-8'))['samples']
    assert set(ar.data.bones.keys())==set(rig.data.bones.keys())==bones
    riglib.switch(rig,action)
    assert tuple(action.frame_range)==(1.,151.) and sc.render.fps==30
    assert len(me.uv_layers)==1 and len(me.uv_layers[0].uv)==len(me.loops)
    assert set(me.materials.keys())=={'ArmWorks','ArmShell','ArmParts','ArmData'}
    assert len(o.vertex_groups)==len(bones)
    missing=sum(1 for v in me.vertices if not v.groups)
    max_groups=max(len(v.groups) for v in me.vertices)
    error=max(abs(sum(g.weight for g in v.groups)-1.) for v in me.vertices)
    assert missing==0 and error<1.e-4
    uv=np.empty(len(me.loops)*2,np.float32)
    me.uv_layers[0].uv.foreach_get('vector',uv)
    assert np.isfinite(uv).all() and uv.min()>=0. and uv.max()<=1.
    tr=uv.reshape(-1,3,2)
    determinants=np.linalg.det(tr[:,1:]-tr[:,:1])
    uv_degenerate=int((np.abs(determinants)<1.e-16).sum())
    count={};peak=0.;rot=0.;worst=None;cycle={};gap_error=0.;clamp=[]
    for i in range(1,152):
        sc.frame_set(i);bpy.context.view_layer.update()
        for pb in rig.pose.bones:
            k=pb.name;test=rig.matrix_world@pb.matrix;ref=checks[i][k]
            dev=(test.translation-ref.translation).length*1000.
            if dev>peak:peak=dev;worst=(k,i)
            qa=np.asarray(tuple(test.to_quaternion()),np.float64);qb=np.asarray(tuple(ref.to_quaternion()),np.float64)
            qa/=np.linalg.norm(qa);qb/=np.linalg.norm(qb)
            chord=min(np.linalg.norm(qa-qb),np.linalg.norm(qa+qb))
            rot=max(rot,degrees(4*math.asin(min(1.,.5*chord))))
            if i in (1,151):cycle.setdefault(k,[]).append(test)
        loc=[(rig.matrix_world@rig.pose.bones[k].matrix)@V((21.8,0,-4.6)) for k in JAWS]
        gap_error=max(gap_error,abs((loc[0]-loc[1]).length*1000-samples[i-1]['aperture_mm']))
        if 63<=i<=104:clamp.append(tuple((loc[0]+loc[1])*.5))
        if i in reference:
            test=points(meshes)
            count[str(i)]=diffcloud(reference[i],test)
            print('cloud',i,count[str(i)],flush=True)
    cycle_peak=max((a.translation-b.translation).length*1000 for a,b in cycle.values())
    result=dict(source=source.name,mesh=SK+'.fbx',animation=AN+'.fbx',version=bpy.app.version_string,action_envelope_m=[rounded(low),rounded(high)],
        size_m=bind[2],bounds_m=bind[:2],packed_sha256=packed,source_mesh_objects=len(src_objects),fbx_mesh_objects=len(meshes),frames=[1,151],
        fps=30,duration_seconds=5,root='root',bones=len(bones),mesh_vertices=len(me.vertices),triangles=len(me.polygons),slots=list(me.materials.keys()),
        uv_layers=[k.name for k in me.uv_layers],uv_corners=len(me.loops),uv_minmax=[float(uv.min()),float(uv.max())],degenerate_uv_triangles=uv_degenerate,
        missing_skin_weights=missing,max_weights_per_vertex=max_groups,weight_sum_peak_error=error,
        bone_axis_roundtrip_peak_mm=peak,worst_bone_frame=worst,rotation_peak_degrees=rot,closure_peak_mm=cycle_peak,jaw_gap_peak_error_mm=gap_error,
        hold_centre_stability_mm=float(np.ptp(np.array(clamp),axis=0).max()*1000.),sampled_mesh_cloud_error=count)
    print('peak position, axis, closure, aperture',peak,worst,rot,cycle_peak,gap_error,flush=True)
    riglib.writejson(ROOT/'QA'/'readback.json',result)
    assert uv_degenerate==0 and peak<.02 and rot<.02 and cycle_peak<.02 and gap_error<.02
    assert max(v['peak_mm'] for v in count.values())<.05
    print('ROUNDTRIP PASS',flush=True)
if __name__=='__main__':verify(ROOT/'QA' if 'trial' in ARGS else ROOT)


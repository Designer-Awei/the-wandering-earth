"""Synchronise exact absolute author poses into the normalised Blender rig and an arm-only view."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cabin import *
import motion_a as ga
from mathutils import Quaternion, Vector
def first_person(rig,meshes):
    ob=next(m for m in meshes if m.name=='A_Spacesuit')
    arm=ob.copy();arm.data=ob.data.copy()
    arm.name='A_Sleeves'
    arm.data.name='Geo_A_Sleeves'
    bpy.context.scene.collection.objects.link(arm)
    ids={i for i,g in enumerate(arm.vertex_groups) if any(v in g.name for v in ('arm','hand','thumb','index','middle','ring','pinky'))}
    # Each section ends in the upper sleeve behind the eye frustum. No synthetic hands.
    valid=[v.index for v in arm.data.vertices if abs(v.co.x)<.210 or sum(q.weight for q in v.groups if q.group in ids)<.50]
    bm=bmesh.new();bm.from_mesh(arm.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.verts[i] for i in valid],context='VERTS')
    bm.to_mesh(arm.data);bm.free()
    arm.data.update()
    assert all(v.groups for v in arm.data.vertices)
    return [arm]
def posed(r,p,at=None,previous=None):
    # pose = parent_pose @ parent_rest^-1 @ rest @ basis
    b=r.data.bones
    for pb in r.pose.bones:
        n=pb.name
        parent=p.parents[n]
        orientation=p.orient[n]
        rel=orientation
        if parent:rel=p.orient[parent].T@rel
        R=b[n].matrix_local.to_3x3()
        q=(R.transposed()@Matrix(rel)@R).to_quaternion().normalized()
        if previous is not None:
            if n in previous and previous[n].dot(q)<0:q.negate()
            previous[n]=q.copy()
        pb.rotation_mode='QUATERNION'
        pb.rotation_quaternion=q
        if at is not None:pb.keyframe_insert(data_path='rotation_quaternion',frame=at,group=n)
        if n in ('root','pelvis','knee_pt_l','knee_pt_r','foot_ik_l','foot_ik_r'):
            if parent:
                v=p.orient[parent].T@(p.pos[n]-p.pos[parent])-(p.b[n]-p.b[parent])
            else:v=p.pos[n]-p.b[n]
            pb.location=R.transposed()@Vector(v)
            if at is not None:pb.keyframe_insert(data_path='location',frame=at,group=n)
        else:pb.location=(0,0,0)
def neutral(r):
    switch(r,None)
    for pb in r.pose.bones:pb.matrix_basis=I
    bpy.context.view_layer.update()
name={'ICE':'AN_ICE_06_Steer','LFT':'AN_LFT_05_Capture','COR':'AN_COR_05_Operate'}
def animate(r,zone,manual=None):
    run=getattr(ga,zone.lower())
    neutral(r)
    sc=bpy.context.scene
    action=bpy.data.actions.new(name[zone] if manual is None else manual[0])
    action.use_fake_user=True
    switch(r,action)
    bp=ga.posespec()
    if manual is None:
        series=[run(ga.Pose(*bp),i) for i in range(1,152)]
    else:
        series=manual[1]
    sc.frame_start=1;sc.frame_end=len(series);sc.render.fps=30;sc.render.fps_base=1.
    prev={};log=[];jumps=[]
    for i,p in enumerate(series,1):
        old=prev.copy()
        posed(r,p,i,prev)
        if old:
            angles=[(math.degrees(old[n].rotation_difference(q).angle),n,i) for n,q in prev.items()]
            jumps.extend(angles)
        log.append(dict(frame=i,error=p.err,pose=p.info,bones={k:xyz(v) for k,v in p.pos.items() if k in ['head','root','pelvis','hand_l','hand_r','lowerarm_l','lowerarm_r','upperarm_l','upperarm_r','foot_l','foot_r']}))
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for key in curve.keyframe_points:key.interpolation='LINEAR'
                    curve.update()
    if manual is None:
        writejson(P/'QA'/(zone+'_bake.json'),log)
        writejson(P/'QA'/(zone+'_jumps.json'),sorted(jumps,reverse=True)[:35])
    print('BAKE',zone,len(series),'worst keys',sorted(jumps,reverse=True)[:3],flush=True)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    return action,series
def verify(r,meshes,series,zone):
    sc=bpy.context.scene
    obj=next(m for m in meshes if m.name=='A_Spacesuit')
    data=dict(np.load(P/'QA/A_rest.npz'))
    me=meshdata(obj)
    assert np.max(abs(me-data['verts']))<.00001
    report={}
    for i in (1,43,76,85,109,151):
        p=series[i-1]
        sc.frame_set(i)
        deps=bpy.context.evaluated_depsgraph_get()
        m=obj.evaluated_get(deps)
        v=meshdata(m)
        theo=ga.deform(p,data)
        dif=np.linalg.norm(v-theo,axis=1)
        dp=np.array([np.linalg.norm(p.pos[b.name]-b.head[:]) for b in r.pose.bones])
        report[i]={'max_bone_mm':round(float(dp.max())*1000,5),'max_skin_mm':round(float(dif.max())*1000,5)}
        print('VERIFY',i,report[i],flush=True)
    writejson(P/'QA'/(zone+'_pose_vs_blender.json'),report)
def load():
    bpy.ops.wm.open_mainfile(filepath=str(P/'Tests/ready_A.blend'),load_ui=False)
    sc=bpy.context.scene
    r=next(o for o in sc.objects if o.type=='ARMATURE')
    meshes=[o for o in sc.objects if o.type=='MESH']
    bpy.context.preferences.filepaths.save_version=0
    return r,meshes
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    z=args[0]
    r,meshes=load()
    fp=first_person(r,meshes)
    print('FPS',len(fp[0].data.polygons),flush=True)
    if 'fp' in args:fbx(r,fp,P/'Exports/Characters/SH/SK_SH_01_Cabin_FP.fbx')
    for o in fp:
        o.hide_render=True
        o.hide_set(True)
    a,seq=animate(r,z)
    verify(r,meshes,seq,z)
    if 'exp' in args:
        fbx(r,[],P/'Exports/Animations'/z/(a.name+'.fbx'),a)
    bpy.context.scene.frame_set(32)
    bpy.ops.wm.save_as_mainfile(filepath=str(P/'Tests'/(z+'_pose.blend')))


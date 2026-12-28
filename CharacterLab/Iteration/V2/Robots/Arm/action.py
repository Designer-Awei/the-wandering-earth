"""Authoring skeleton and 30 fps service loop. No mesh, CAD or texture is transformed destructively."""
import sys, bpy, json, numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from foundry import *
import dress
SK='SK_RBT_ARM_01'
AN='AN_RBT_ARM_01_Service'
TRAVEL={
    'Turntable':('Z',-170,170,110),'Shoulder':('Y',-65,85,110),'Elbow':('Y',-180,70,110),
    'Roll':('X',-300,300,190),'Bend':('Y',-130,130,150),'Flange':('X',-360,360,210)}
def armature():
    ad=bpy.data.armatures.new(SK)
    rig=bpy.data.objects.new('Armature',ad)
    bpy.context.scene.collection.objects.link(rig)
    riglib.select([rig])
    rig.show_in_front=False;ad.display_type='STICK'
    groups={group:ad.collections.new(group) for group in ['Base','Servos','Linkage','Workhold','Harness']}
    bpy.ops.object.mode_set(mode='EDIT')
    for name,ancestor in PARENTS.items():
        mat=world(BINDPOSE[name])
        bone=ad.edit_bones.new(name)
        if ancestor:bone.parent=ad.edit_bones[ancestor]
        bone.use_connect=False;bone.use_deform=True
        size=.17 if name in JOINT_NAMES else .053
        if name=='root':size=.33
        bone.head=mat.translation
        bone.tail=bone.head+mat.to_3x3()@V((0,size,0))
        bone.align_roll(mat.to_3x3()@V((0,0,1)))
    bpy.ops.object.mode_set(mode='OBJECT')
    for index,(name,ancestor) in enumerate(PARENTS.items()):
        bone=ad.bones[name]
        grp=('Base' if name=='root' else 'Servos' if name in TRAVEL else 'Linkage' if name in JOINT_NAMES else 'Workhold' if name in JAWS else 'Harness')
        groups[grp].assign(bone)
        bone.color.palette={'Servos':'THEME04','Harness':'THEME13','Linkage':'THEME09','Workhold':'THEME03','Base':'THEME02'}[grp]
        pb=rig.pose.bones[name]
        pb.rotation_mode='QUATERNION'
        pb.lock_scale=(True,True,True)
        pb.lock_location=(name!='Slide' and name not in JAWS and not name.startswith('Flex_'),)*3
        if name in TRAVEL:
            axis,lower,upper,maxspeed=TRAVEL[name]
            pb['axis']=axis
            pb['datum_degrees']=BIND[index-1]
            pb['travel_degrees']=[lower,upper]
        if name in JAWS:pb['stroke_axis']='Z'
    rig['design']='RBT ARM 01    •    6-axis service carrier / parallel inspection vice'
    rig['source']='Derived from ROS-Industrial abb_irb6700_support v1.5.0 • Apache-2.0 • changes documented in THIRD_PARTY.md'
    rig['units']='metre; root at foot plane; tool forward -Y; +Z up'
    rig['motion']='151 keys, 30 Hz; f1=f151. End pose duplicates the first.'
    return rig
def rounded(v):return [round(float(x),7) for x in v]
def bake(rig):
    scene=bpy.context.scene
    scene.frame_start=1;scene.frame_end=151
    for label,f in [('Park',1),('Align',49),('Seat',63),('Close',74),('Index',93),('Release',104),('Withdraw',122),('Park',151)]:
        scene.timeline_markers.new(label,frame=f)
    act=bpy.data.actions.new(AN);act.use_fake_user=True
    riglib.switch(rig,act)
    reference={k:b.matrix_local.copy() for k,b in rig.data.bones.items()}
    local={k:((reference[p].inverted()@reference[k]) if p else reference[k]) for k,p in PARENTS.items()}
    quats={};traj=[];pinerr=[];maxdev=0.;maxang=0.;loomdist=defaultdict(list)
    last_world={};angular_step=defaultdict(float);max_step_frame={}
    for frame in range(1,152):
        pose=dress.update(sample(frame))
        rot,gap=motion(frame)
        mats={name:world(m) for name,m in pose.items()}
        for key,p in PARENTS.items():
            pb=rig.pose.bones[key]
            relative=mats[p].inverted()@mats[key] if p else mats[key]
            value=local[key].inverted()@relative
            pos=value.to_translation()
            if pb.lock_location[0] or frame in (1,151):pos=V((0,0,0))
            quat=value.to_quaternion()
            if frame in (1,151):quat=I.to_quaternion()
            if key in quats and quat.dot(quats[key])<0:quat.negate()
            quats[key]=quat
            pb.location=pos;pb.rotation_quaternion=quat
            pb.keyframe_insert(data_path='location',frame=frame,group=key)
            pb.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=key)
        # Validate the actual evaluated pose, including parent inheritance.
        scene.frame_set(frame);bpy.context.view_layer.update()
        for k,pb in rig.pose.bones.items():
            maxdev=max(maxdev,(pb.matrix.translation-mats[k].translation).length*1e3)
            q0=np.asarray(tuple(pb.matrix.to_quaternion()),np.float64);q1=np.asarray(tuple(mats[k].to_quaternion()),np.float64)
            q0/=np.linalg.norm(q0);q1/=np.linalg.norm(q1)
            chord=min(np.linalg.norm(q0-q1),np.linalg.norm(q0+q1))
            maxang=max(maxang,degrees(4*math.asin(.5*chord)))
            if k in last_world:
                chord=min(np.linalg.norm(q0-last_world[k]),np.linalg.norm(q0+last_world[k]))
                delta=degrees(4*math.asin(.5*chord))
                if delta>angular_step[k]:
                    angular_step[k]=delta;max_step_frame[k]=frame
            last_world[k]=q0
        alpha=.20897;eye=V((471*cos(alpha)-669,-194,471*sin(alpha)-142))*.001
        rod=rig.pose.bones['Slide'].matrix@V((0,.471,0));ear=rig.pose.bones['Shoulder'].matrix@eye
        pinerr.append((rod-ear).length*1000.)
        for loom in dress.LOOMS:
            chain=[pose[n].translation for n in loom.names]
            loomdist[loom.label].append(dress.arc(chain)[-1])
        site=rig.pose.bones['Flange'].matrix@V((.439,0,0))
        jaw0=rig.pose.bones['Jaw_L'].matrix@V((.218,0,-.046))
        jaw1=rig.pose.bones['Jaw_R'].matrix@V((.218,0,-.046))
        traj.append(dict(frame=frame,angles=rounded(rot),tool=rounded(site),aperture_mm=round((jaw1-jaw0).length*1000.,6),
                        pivots={name:rounded(b.matrix.translation) for name,b in rig.pose.bones.items() if name in JOINT_NAMES+JAWS}))
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for key in curve.keyframe_points:key.interpolation='LINEAR'
    scene.frame_set(1);bpy.context.view_layer.update()
    drift=float(np.ptp(np.array([r['tool'] for r in traj[62:104]]),axis=0).max()*1000)
    angles=np.array([r['angles'] for r in traj])
    peak=np.max(np.abs(np.diff(angles,axis=0)),axis=0)*30.
    anglesummary={}
    for j,(name,(axis,lo,hi,limit)) in enumerate(TRAVEL.items()):
        assert angles[:,j].min()>=lo and angles[:,j].max()<=hi and peak[j]<=limit,(name,peak[j])
        anglesummary[name]=dict(range=rounded([angles[:,j].min(),angles[:,j].max()]),peak_deg_s=round(float(peak[j]),3),visual_model_limit_deg_s=limit)
    report=dict(peak_pose_position_error_mm=maxdev,peak_quaternion_roundoff_deg=maxang,peak_pin_drift_mm=max(pinerr),
        peak_centre_drift_while_held_mm=drift,links=anglesummary,
        peak_frame_to_frame_deg={k:[round(v,6),max_step_frame.get(k)] for k,v in angular_step.items()},
        hose_chord_length_mm={k:rounded([min(v),max(v)]) for k,v in loomdist.items()},
        gripping_clearance_mm=rounded([min(r['aperture_mm'] for r in traj),max(r['aperture_mm'] for r in traj)]),
        samples=traj)
    print('motion solved','position mm',round(maxdev,5),'pin mm',round(max(pinerr),5),'centre drift mm',round(drift,5),'peak degrees/s',rounded(peak),flush=True)
    assert maxdev<.015 and max(pinerr)<.015 and drift<.015
    riglib.writejson(ROOT/'QA'/'motion.json',report)
    return act
def bounds(meshes):
    g=bpy.context.evaluated_depsgraph_get()
    xyz=[]
    for ob in meshes:
        p=ob.evaluated_get(g)
        a=np.empty(len(p.data.vertices)*3,dtype='f')
        p.data.vertices.foreach_get('co',a)
        xyz.append(a.reshape(-1,3))
    v=np.concatenate(xyz)
    lo=v.min(0);hi=v.max(0)
    return rounded(lo),rounded(hi),rounded(hi-lo)
def stage(objects,mode='proto'):
    take=lamp.setup(samples=5)
    scene=bpy.context.scene
    for frm in (1,29,49,63,76,93,112,133,151):
        if str(frm) not in ARGS:continue
        scene.frame_set(frm);bpy.context.view_layer.update()
        lo,hi,sz=bounds(objects)
        print('shot',frm,lo,hi,sz,flush=True)
        c=WORLD.to_3x3().inverted()@V(tuple((a+b)*500 for a,b in zip(lo,hi)))
        for label,dir in (('face',(.25,-1,.23)),('back',(.32,1,.31)),('side',(0,-1,0)),('rear',(-1,.23,.18))):
            if label in ARGS:take(f'{mode}_{label}{frm:03}',c,3300,dir,770,710)
def clearances(groups):
    import mathutils
    scans=range(1,152)
    trees={}
    for g in groups:
        k=g['bone']
        if k.startswith('Flex') or g['name'].startswith('Loom'):continue
        pts=np.array(g['xyz'])
        trees[g['name']]=(k,BVHTree.FromPolygons(pts.tolist(),g['poly']),pts.min(0),pts.max(0))
    worst={};sleeves={}
    terminals={
        'Pedestal':('06_Mains','08_Junctions'),
        'Riser':('08_Junctions','15_Transfer'),
        'Crown':('15_Transfer','26_Cable_rack'),
        'Bridge':('26_Cable_rack','34_Axial_race'),
        'Wrist':('34_Axial_race','45_Feeds')}
    for frm in scans:
        pose=sample(frm)
        trans={k:(BINDPOSE[k]@pose[k].inverted()) for k in pose}
        for loom in dress.LOOMS:
            points=loom.at(pose,detail=3)
            for dx,dy,r,mat in loom.lines:
                for i,f in enumerate(points):
                    if i<2 or len(points)-i<=2:continue
                    p=f@V((dx,dy,0))
                    pos={k:tr@p for k,tr in trans.items()}
                    for g,(key,tree,lo,hi) in trees.items():
                        q=pos[key]
                        if any(q[j]<lo[j]-r or q[j]>hi[j]+r for j in range(3)):continue
                        hit,n,idx,d=tree.find_nearest(q,r)
                        if hit is None:continue
                        tag=loom.label+' / '+g
                        value=r-d
                        along=loom.length*i/(len(points)-1)
                        is_sleeve=(g==terminals[loom.label][0] and along<=84.) or (g==terminals[loom.label][1] and loom.length-along<=84.)
                        into=sleeves if is_sleeve else worst
                        if tag not in into or into[tag][0]<value:into[tag]=(round(value,2),frm,i,len(points)-1,dx,[round(v) for v in q])
    print('Extra hose contacts: mm penetration / frame / span / n / offset',worst,flush=True)
    riglib.writejson(ROOT/'QA'/'clearance_checks.json',dict(frames=len(scans),method='Nearest-surface screen of three swept centre lines per flexible run at their tube radii. End fittings and cuffs are expected interfaces. Not a rigid-body simulation.',external_obstacle_candidates=worst,terminal_intersections=sleeves))
if __name__=='__main__':
    sc=riglib.setup();sc.frame_end=151
    prep();groups=combine()
    if 'check' in ARGS:clearances(groups)
    if 'rig' in ARGS:
        rig=armature()
        objects=instantiate(groups,rig=rig)
        anim=bake(rig)
        if 'test' in ARGS:
            riglib.fbx(rig,objects,ROOT/'QA'/'SK_test.fbx')
            riglib.fbx(rig,[],ROOT/'QA'/'AN_test.fbx',anim,1,151)
        if 'stage' in ARGS:stage(objects)


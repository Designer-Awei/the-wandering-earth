"""Add the 38 SH free-hand clips without rewriting existing locomotion or its attachment cache."""
from ps_clips import *
def quat(a):
    p=(a.x,a.y,a.z,a.w)
    n=math.hypot(*p)
    assert .997<n<1.003
    return tuple(x/n for x in p)
def relative(a,b):
    x,y,z,w=a;u,v,t,s=b
    return (s*x-w*u-y*t+z*v,s*y-w*v-z*u+x*t,s*z-w*t-x*v+y*u,w*s+x*u+y*v+z*t)
def error(a,b):
    scale=1./math.hypot(*b)
    dot=abs(sum(x*y for x,y in zip(a,b)))*scale
    return math.degrees(2.*math.acos(max(0.,min(1.,dot))))
def validate(o,mesh,index,rec,mode):
    opts=props(u.AnimPoseEvaluationOptions(),optional_skeletal_mesh=mesh,extract_root_motion=False,incorporate_root_motion_into_pose=True,evaluation_type=getattr(u.AnimDataEvalType,mode),should_retarget=True)
    names=index['names'];digits=set(index['joints'])
    high={'position_mm':[0.,'',0],'rotation_deg':[0.,'',0],'hands_mm':[0.,'',0],'digits_deg':[0.,'',0]}
    space=u.AnimPoseSpaces.WORLD
    ref=None
    for i,data in enumerate(rec['data']):
        pose=u.AnimPoseExtensions.get_anim_pose_at_time(o,i/30.,opts)
        if ref is None:ref=[quat(pose.get_ref_bone_pose(k,space).rotation)for k in names]
        for k,want,delta,q0 in zip(names,data['bones'],data['delta'],ref):
            v=pose.get_bone_pose(k,space)
            e=math.dist(xyz(v.translation),want)*10.
            d=error(relative(quat(v.rotation),q0),delta)
            if e>high['position_mm'][0]:high['position_mm']=[e,k,i+1]
            if d>high['rotation_deg'][0]:high['rotation_deg']=[d,k,i+1]
            if (k in digits or k.startswith('hand_')) and e>high['hands_mm'][0]:high['hands_mm']=[e,k,i+1]
            if k in digits and d>high['digits_deg'][0]:high['digits_deg']=[d,k,i+1]
    return high
def clips():
    assert ARG in ('free','freecheck','freeforce')
    index=read(B/'RigLab/R4/Free.json')
    items=index['clips'];assert len(items)==38 and index['fps']==30 and len(index['names'])==70
    assert len(set(index['names']))==70 and len(index['joints'])==30
    ref=read(B/'Data/Actions.json')
    for k,r in items.items():
        assert k=='Free'+r['reference'] and k[4:]in ref and r['file']=='AN_PS_'+k+'.fbx'
        assert r['frames']==len(r['data'])==ref[k[4:]]['frames']
        assert abs(r['seconds']-ref[k[4:]]['seconds'])<1e-5
        path=B/'Art/Animation'/r['file']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256'],k
    sk=load(SKEL);mesh=load(BASE+'/Character/SK_PS_Arctic')
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    out={}
    for k,r in items.items():
        path=B/'Art/Animation'/r['file'];dest=animpath(k)
        exists=AS.does_asset_exist(dest)
        assert exists or ARG!='freecheck',dest
        if exists and ARG!='freeforce':o=load(dest,u.AnimSequence)
        else:o=importclip(path,sk,exists)
        assert o.get_skeleton()==sk
        n=u.AnimationLibrary.get_num_keys(o)
        assert n==r['frames'] and abs(o.get_play_length()-r['seconds'])<.0001,(k,n)
        tracks={str(t).lower()for t in u.AnimationLibrary.get_animation_track_names(o)}
        names={s.lower()for s in index['names']}
        assert tracks==names,(k,tracks^names)
        out[k]=dict(asset=dest,frames=n,duration_s=o.get_play_length(),sha256=r['sha256'],imported=not exists or ARG=='freeforce')
        for mode in ('RAW','COMPRESSED'):
            out[k][mode]=validate(o,mesh,index,r,mode)
        if len(out)%6==0:log('Free hand clips evaluated '+str(len(out)))
    peak={}
    for mode in ('RAW','COMPRESSED'):
        peak[mode]={k:max((v[mode][k][0],n,*v[mode][k][1:])for n,v in out.items())for k in out['FreeReady'][mode]}
        log('Free '+mode+' maxima '+str(peak[mode]))
    dump(B/'Checks/FreeHandsMetrics.json',dict(peaks=peak,clips=out))
    for mode,tol_mm,tol_deg in [('RAW',.05,.025),('COMPRESSED',.9,.5)]:
        p=peak[mode]
        assert p['position_mm'][0]<tol_mm and p['rotation_deg'][0]<tol_deg,(mode,p)
    return dict(frames=sum(s['frames']for s in out.values()),clips=len(out),peaks=peak,detail=out)

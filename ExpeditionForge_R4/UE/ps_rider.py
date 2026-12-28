"""Isolated exports for the rescued duty officer. The player skeleton and original clips stay intact."""
from core import *
from ps_clips import importclip,animpath
DIR=B/'RigLab/Rider'
def curvepath(leg,k):
    return BASE+'/Motion/Clips/CV_PS_Rider'+leg+'_'+k
def curves(leg,rows,write):
    def channel(axis,rows):
        y=u.RichCurve()
        y.set_keys([props(u.RichCurveKey(),time=float(r['t']),value=float(r[axis[0]][axis[1]]),interp_mode=u.RichCurveInterpMode.RCIM_LINEAR)for r in rows])
        return y
    out={}
    for k,what in [('Anchor','pos'),('Aim','rot')]:
        dest=curvepath(leg,k)
        if write:
            o=new(dest,u.CurveVector,u.CurveVectorFactory())
            props(o,float_curves=[channel((what,j),rows)for j in range(3)])
            save(o)
        else:o=load(dest,u.CurveVector)
        peak=max(max(abs(x-y)for x,y in zip(xyz(o.get_vector_value(r['t'])),r[what]))for r in rows)
        assert peak<.0035,(leg,k,peak)
        out[k]=dict(keys=len(rows),max_error=peak)
    return out
def clips(write=False,legs=('Drift','Seat','Exit','Guide')):
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    skeleton=load(SKEL)
    body=load(BASE+'/Character/SK_PS_Arctic')
    opts=props(u.AnimPoseEvaluationOptions(),optional_skeletal_mesh=body,extract_root_motion=False,incorporate_root_motion_into_pose=True)
    out={}
    for leg in legs:
        name='Rider'+leg
        rec=read(DIR/('Rider_'+leg+'.json'))
        f=DIR/rec['file']
        assert hashlib.sha256(f.read_bytes()).hexdigest()==rec['sha256']
        path=animpath(name);exists=AS.does_asset_exist(path)
        if write and (not exists or ARG in ('rebake','cabbake')):o=importclip(f,skeleton,exists)
        else:o=load(path,u.AnimSequence)
        assert o.get_skeleton()==skeleton
        count=u.AnimationLibrary.get_num_keys(o)
        assert count==rec['frames'] and abs(o.get_play_length()-rec['seconds'])<.0001,(leg,count,len(rec['data']))
        tracks=u.AnimationLibrary.get_animation_track_names(o)
        assert len(tracks)==70
        ref=load(animpath('Yoke'),u.AnimSequence) if leg=='Cab' else None
        if ref:assert u.AnimationLibrary.get_num_keys(ref)==count
        delta=(0.,0,'')
        peak=(0.,0,'');records=0
        for i,row in enumerate(rec['data']):
            pose=u.AnimPoseExtensions.get_anim_pose_at_time(o,i/30.,opts)
            if ref:
                hand=u.AnimPoseExtensions.get_anim_pose_at_time(ref,i/30.,opts)
                for n in rec['hands']:
                    left=hand.get_bone_pose(n,u.AnimPoseSpaces.WORLD)
                    right=pose.get_bone_pose(n,u.AnimPoseSpaces.WORLD)
                    delta=max(delta,(math.dist(xyz(left.translation),xyz(right.translation))*10.,i,n))
            for bone,pos in row['bones'].items():
                tr=pose.get_bone_pose(bone,u.AnimPoseSpaces.WORLD)
                peak=max(peak,(math.dist(xyz(tr.translation),pos)*10.,i,bone))
                records+=1
        log('Watchstander '+leg+' '+str((records,peak)))
        assert peak[0]<.45,(leg,peak)
        out[leg]=dict(file=path,n=count,poses=records,max_error_mm=peak,tracks=len(tracks),sha256=rec['sha256'])
        if ref:
            out[leg]['vs_first_person_mm']=delta
            assert delta[0]<.45,delta
        if leg in ('Guide','Exit'):out[leg]['locator']=curves(leg,rec['data'],write)
    if 'Drift' in legs:out['Flight']=curves('Flight',read(DIR/'Rider_Flight.json')['data'],write)
    return out
def run():
    if ARG in ('cab','cabcheck','cabbake'):return clips(ARG!='cabcheck',('Cab',))
    if ARG=='survey':
        import rider_survey
        return rider_survey.scan()
    if ARG in ('clips','rebake','verify'):return clips(ARG!='verify')
    if ARG in ('crew','place','install'):
        import rider_motion
        if ARG=='crew':return rider_motion.crew()
        if ARG=='place':return rider_motion.place()
        return dict(clips=clips(True),crew=rider_motion.crew(),place=rider_motion.place())
    raise ValueError(ARG)


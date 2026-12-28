"""Import three additive performances in the local project. Update only the render
driver of the foot crew; the rest of the existing BP is left in place."""
from ps_clips import *
import rg_pose,ps_warden
def run():
    assert W.name=='B5_Foundry' and E==W/'PolarShift_R4'
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    records=read(B/'Data/Settles.json')
    sk=load(SKEL);mesh=load(BASE+'/Character/SK_PS_Interdictor')
    opts=props(u.AnimPoseEvaluationOptions(),optional_skeletal_mesh=mesh,extract_root_motion=False,incorporate_root_motion_into_pose=True)
    result={}
    for k,rec in records.items():
        path=B/'Art/Animation'/rec['file'];assert hashlib.sha256(path.read_bytes()).hexdigest()==rec['sha256']
        want=animpath(k)
        clip=importclip(path,sk,AS.does_asset_exist(want)) if ARG=='refresh' or not AS.does_asset_exist(want) else load(want,u.AnimSequence)
        assert clip.get_skeleton()==sk and clip.get_path_name().startswith(want+'.')
        n=u.AnimationLibrary.get_num_keys(clip)
        assert n==rec['frames'] and abs(clip.get_play_length()-rec['seconds'])<.0001
        assert len(u.AnimationLibrary.get_animation_track_names(clip))==70
        peak=0.
        for i,frm in enumerate(rec['data']):
            track=u.AnimPoseExtensions.get_anim_pose_at_time(clip,i/30.,opts)
            for bone,location in frm['bones'].items():
                v=track.get_bone_pose(bone,u.AnimPoseSpaces.WORLD)
                peak=max(peak,10.*math.dist(xyz(v.translation),location))
        assert peak<1.,(k,peak)
        result[k]=dict(asset=want,samples=n,peak_mm=peak,duration=clip.get_play_length())
    out=rg_pose.run()
    b=load(ps_warden.FOE,u.Blueprint)
    from ps_lift import compile_part
    dsl=compile_part(b,[ps_warden.animate_suit()])
    for n in ['SuitPose','ReceiveBeginPlay','ReceiveTick','TacticalId',*rg_pose.TAKES]:assert n in dsl,n
    save(b)
    return dict(sequences=result,anim=out,source=ps_warden.FOE,takes=rg_pose.TAKES)

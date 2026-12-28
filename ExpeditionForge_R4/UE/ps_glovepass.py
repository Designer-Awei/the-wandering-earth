"""Read both hands from the real SH mesh under the exact evaluation modes used in UE 5.9.
The edited material is staged in a fresh private project. The two evaluated sequences
are the only game assets this module can save.
"""
from ps_clips import *
import re
FOLD=B/'Release/Glove'
CLIPS=('Exchange','SoloExchange')
def q(t):
    p=(t.x,t.y,t.z,t.w)
    m=math.sqrt(sum(a*a for a in p));assert .996<m<1.004,p
    return [float(x/m)for x in p]
def vector_pose(t):
    return [*xyz(t.translation),*q(t.rotation),*xyz(t.scale3d)]
def evaluate(anim,mesh,mode):
    props0=props(u.AnimPoseEvaluationOptions(),optional_skeletal_mesh=mesh,extract_root_motion=False,incorporate_root_motion_into_pose=True,evaluation_type=getattr(u.AnimDataEvalType,mode),should_retarget=True)
    tracks=list(map(str,u.AnimationLibrary.get_animation_track_names(anim)))
    n=u.AnimationLibrary.get_num_keys(anim)
    assert n==52 and len(tracks)==70 and abs(anim.get_play_length()-1.7)<.0001
    joints=dict(tracks=[s.lower()for s in tracks],world=[],local=[])
    for i in range(n):
        pose=u.AnimPoseExtensions.get_anim_pose_at_time(anim,i/30.,props0)
        for space in ('WORLD','LOCAL'):
            joints[space.lower()].append([vector_pose(pose.get_bone_pose(b,getattr(u.AnimPoseSpaces,space)))for b in tracks])
    return joints
def run():
    assert E==(B/'QA/Tempo/PolarShift').resolve()
    assert re.fullmatch('[a-zA-Z][a-zA-Z0-9_-]*',ARG)
    root=FOLD/ARG
    mesh=load(BASE+'/Character/SK_PS_Arctic',u.SkeletalMesh);sk=load(SKEL)
    apply=ARG.startswith('import')
    out={}
    if apply:
        u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
        ledger=read(root/'Inputs.json')
        assert sorted(ledger)==sorted(CLIPS)
    for k in CLIPS:
        if apply:
            path=root/('AN_PS_'+k+'.fbx')
            assert path.is_file()and hashlib.sha256(path.read_bytes()).hexdigest()==ledger[k],k
            anim=importclip(path,sk,True)
        else:anim=load(animpath(k),u.AnimSequence)
        assert anim.get_skeleton()==sk
        c=get(anim,'bone_compression_settings')
        a=dict(name=anim.get_name(),codec=c.get_path_name()if c else'',modes=[])
        for mode in ('RAW','COMPRESSED'):
            d=evaluate(anim,mesh,mode)
            a['modes'].append(mode)
            a['joints']=d['tracks']
            dump(root/(k+'_'+mode+'.json'),d)
        out[k]=a
    return out

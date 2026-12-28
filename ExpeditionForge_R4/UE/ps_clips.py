from core import *
def task(path,dest,kind,options,replace=False):
    assert path.is_file()
    t=props(u.AssetImportTask(),automated=True,filename=str(path),destination_path=dest,destination_name=path.stem,replace_existing=replace,replace_existing_settings=replace,save=False,options=options)
    TOOLS.import_asset_tasks([t])
    out=[o for o in t.get_objects()if isinstance(o,kind)]
    assert len(out)==1 and out[0].get_path_name().split('.')[0]==dest+'/'+path.stem,(str(path),str(out))
    save(out[0]);return out[0]
def animpath(k):return BASE+'/Motion/Clips/AN_PS_'+k
def importclip(path,sk,replace):
    kind=u.FBXImportType.FBXIT_ANIMATION
    opts=props(u.FbxImportUI(),automated_import_should_detect_type=False,original_import_type=kind,mesh_type_to_import=kind,import_as_skeletal=True,import_mesh=False,import_materials=False,import_textures=False,import_animations=True,create_physics_asset=False,skeleton=sk)
    props(get(opts,'anim_sequence_import_data'),use_default_sample_rate=True,convert_scene=True,convert_scene_unit=True)
    return task(path,BASE+'/Motion/Clips',u.AnimSequence,opts,replace)
def qxyzw(q):return [q.x,q.y,q.z,q.w]
def execute(cut=False):
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    records=read(B/('Data/Ride.json'if cut=='ride'else'Data/Interception.json'if cut else 'Data/Actions.json'))
    sk=load(SKEL);m=load(BASE+'/Character/SK_PS_Interdictor'if cut is True else MESH)
    opts=props(u.AnimPoseEvaluationOptions(),optional_skeletal_mesh=m,extract_root_motion=False,incorporate_root_motion_into_pose=True)
    result={};hands={}
    for k,rec in records.items():
        path=B/'Art/Animation'/rec['file'];assert hashlib.sha256(path.read_bytes()).hexdigest()==rec['sha256']
        want=animpath(k)
        if not AS.does_asset_exist(want) or ARG in ('all',k) or (ARG=='ion'and k.startswith(('Solo','Short'))):o=importclip(path,sk,AS.does_asset_exist(want))
        else:o=load(want,u.AnimSequence)
        assert o.get_skeleton()==sk
        n=u.AnimationLibrary.get_num_keys(o)
        assert n==rec['frames'] and abs(o.get_play_length()-rec['seconds'])<.0001,(k,n)
        assert len(u.AnimationLibrary.get_animation_track_names(o))==70,k
        peak={};hands[k]=[]
        for i,data in enumerate(rec['data']):
            track=u.AnimPoseExtensions.get_anim_pose_at_time(o,i/30.,opts)
            z={}
            for bone,location in data['bones'].items():
                v=track.get_bone_pose(bone,u.AnimPoseSpaces.WORLD)
                err=math.dist(xyz(v.translation),location)*10.
                peak[bone]=max(peak.get(bone,0),err)
                if bone.startswith('hand_'):z[bone]=[xyz(v.translation),qxyzw(v.rotation)]
            hands[k].append(z)
        result[k]=dict(asset=want,samples=n,peak_mm=peak,duration=o.get_play_length())
    dump(B/('Data/RideSamples.json'if cut=='ride'else'Data/InterdictorSamples.json'if cut else 'Data/AttachmentSamples.json'),hands)
    show=sorted([(max(t['peak_mm'].values()),k)for k,t in result.items()],reverse=True)
    log('Bone comparison mm '+str(show[:5]))
    assert show[0][0]<.9,show[:5]
    return result

def run():
    if ARG in ('free','freecheck','freeforce'):
        import rs_clips
        return rs_clips.clips()
    return execute(False)

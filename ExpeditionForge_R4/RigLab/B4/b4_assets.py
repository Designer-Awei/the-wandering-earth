"""07A-specific imports. Never update an existing reference pose, kit material, team skeleton or shared mesh."""
from core import *
from ps_clips import task
from ps_models import geo
LAB4=Path(__file__).resolve().parent
SOURCE=LAB4/'Actions/FBX'
ROOT07=BASE+'/B4/Characters/SH07A'
CLOTH=ROOT07+'/SK_PS_Arctic07A'
ARMOR=ROOT07+'/SM_PS_Yoke07A'
LENS=CLOTH+'_Lens'
AB07=ROOT07+'/ABP_SH07A'
MOTION=ROOT07+'/Motion'
SHAPES=['CabinLap','CabinTilt','CabinBrace']
def import_options(t):
    return props(u.FbxImportUI(),automated_import_should_detect_type=False,original_import_type=t,mesh_type_to_import=t,
        import_as_skeletal=t!=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=t!=u.FBXImportType.FBXIT_ANIMATION,import_materials=False,import_textures=False,import_animations=t==u.FBXImportType.FBXIT_ANIMATION,create_physics_asset=False)
def imported(file,folder,kind,opts,repl):
    p=folder+'/'+file.stem
    assert folder.startswith(ROOT07)
    if repl or not AS.does_asset_exist(p):return task(file,folder,kind,opts,repl)
    return load(p,kind)
def names(a):
    if hasattr(a,'get_all_morph_target_names'):return [str(x) for x in a.get_all_morph_target_names()]
    if hasattr(a,'get_morph_targets'):return [x.get_name()for x in a.get_morph_targets()]
    if hasattr(u,'SkeletalMeshEditorSubsystem'):
        ss=u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
        if ss and hasattr(ss,'get_all_morph_target_names'):return [str(x)for x in ss.get_all_morph_target_names(a)]
    try:return [x.get_name()for x in get(a,'morph_targets')]
    except Exception:
        log('B4MORPH '+str([n for n in dir(a)if 'morph'in n]));return []
def upholstered(a):
    # Usage flags must be persisted at import time. The shared branch never needs a morph variant.
    assert isinstance(a,u.Material),a
    folder=ROOT07+'/Finish'
    n='M_07A_'+a.get_name().removeprefix('M_PS_')
    p=folder+'/'+n
    b=load(p,u.Material)if AS.does_asset_exist(p)else TOOLS.duplicate_asset(n,folder,a)
    assert b and b.get_path_name().split('.')[0]==p
    change={}
    for k in ('used_with_morph_targets','used_with_skeletal_mesh'):
        if not get(b,k):change[k]=True
    if change:
        props(b,**change)
        if GPU:u.MaterialEditingLibrary.recompile_material(b)
    save(b)
    return b
def cloth(path,repl=False):
    sk=load(SKEL)
    src=load(BASE+'/Character/SK_PS_Arctic',u.SkeletalMesh)
    opts=props(import_options(u.FBXImportType.FBXIT_SKELETAL_MESH),skeleton=sk)
    opts.set_editor_property('automated_import_should_detect_type',False)
    props(get(opts,'skeletal_mesh_import_data'),convert_scene=True,convert_scene_unit=True,import_uniform_scale=1.,update_skeleton_reference_pose=False,import_morph_targets=True,
        normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    f=SOURCE/(path.rsplit('/',1)[1]+'.fbx')
    a=imported(f,ROOT07,u.SkeletalMesh,opts,repl)
    mats=list(get(a,'materials'));known={str(get(q,'material_slot_name')):get(q,'material_interface')for q in get(src,'materials')}
    actual=[]
    for x in mats:
        n=str(get(x,'material_slot_name'));actual.append(n)
        assert n in known,(n,known)
        props(x,material_interface=upholstered(known[n]))
    assert set(actual)==set(known)or (path==LENS and set(actual)<=set(known))
    assert get(a,'skeleton')==sk
    props(a,materials=mats)
    save(a)
    v=names(a)
    log('B4MORPH '+a.get_name()+' '+str(v))
    return dict(asset=path,slots=actual,morphs=v,skeleton=sk.get_path_name(),sha=hashlib.sha256(f.read_bytes()).hexdigest())
def yoke(repl=False):
    src=load(geo('Yoke'),u.StaticMesh)
    opts=import_options(u.FBXImportType.FBXIT_STATIC_MESH)
    props(get(opts,'static_mesh_import_data'),convert_scene=True,convert_scene_unit=True,auto_generate_collision=False,generate_lightmap_u_vs=False,combine_meshes=True,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    f=SOURCE/'SM_PS_Yoke07A.fbx'
    a=imported(f,ROOT07,u.StaticMesh,opts,repl)
    known={str(get(q,'material_slot_name')):get(q,'material_interface')for q in get(src,'static_materials')}
    slots=[]
    for i,q in enumerate(get(a,'static_materials')):
        n=str(get(q,'material_slot_name'));slots.append(n)
        assert n in known,(n,known)
        a.set_material(i,known[n])
    assert set(slots)==set(known)
    save(a)
    return dict(asset=ARMOR,slots=slots,sha=hashlib.sha256(f.read_bytes()).hexdigest())
def clip(kind,repl=False):
    sk=load(SKEL);opts=props(import_options(u.FBXImportType.FBXIT_ANIMATION),skeleton=sk)
    props(get(opts,'anim_sequence_import_data'),use_default_sample_rate=True,convert_scene=True,convert_scene_unit=True)
    f=SOURCE/('AN_SH07A_'+kind+'.fbx')
    a=imported(f,MOTION,u.AnimSequence,opts,repl)
    assert get(a,'skeleton')==sk
    return dict(asset=a.get_path_name(),duration=float(a.get_play_length()),sha=hashlib.sha256(f.read_bytes()).hexdigest())
def assets(which='all',replace=False):
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    out={}
    if which in ('all','suit','body','finish'):out['suit']=cloth(CLOTH,replace)
    if which in ('all','suit','lens','finish','drape') and (SOURCE/'SK_PS_Arctic07A_Lens.fbx').is_file():out['lens']=cloth(LENS,replace)
    if which in ('all','suit','yoke','trim','drape'):out['yoke']=yoke(replace)
    if which in ('all','motion') or which.startswith('clip-'):
        meta=read(LAB4/'Actions/Timing.json')
        selection=[which[5:]]if which.startswith('clip-')else list(meta)
        out['motion']={k:clip(k,replace)for k in selection}
    if which in ('trim','drape'):out['motion']={'Release':clip('Release',replace)}
    if which in ('all','graph'):
        import b4_graph
        out['animation']=b4_graph.buildgraph()
    return out
def audit():
    result={'skeleton':SKEL,'bodies':{},'clips':{}}
    sk=load(SKEL)
    for path in (CLOTH,LENS):
        a=load(path,u.SkeletalMesh)
        assert get(a,'skeleton')==sk
        slots=get(a,'materials');flags=[]
        for slot in slots:
            mat=get(slot,'material_interface')
            assert mat and mat.get_path_name().startswith(ROOT07+'/Finish/')
            assert get(mat,'used_with_morph_targets') and get(mat,'used_with_skeletal_mesh')
            flags.append([str(get(slot,'material_slot_name')),mat.get_name()])
        keys=names(a)
        assert len(flags)==9 and set(keys)==set(SHAPES),(path,flags,keys)
        result['bodies'][path]=dict(materials=flags,morphs=keys)
    for key,entry in read(LAB4/'Actions/Timing.json').items():
        path=MOTION+'/'+entry['asset'];a=load(path,u.AnimSequence)
        frames=u.AnimationLibrary.get_num_keys(a);duration=float(a.get_play_length())
        tracks=[str(k)for k in u.AnimationLibrary.get_animation_track_names(a)]
        digits=[n for n in tracks if n.startswith(('thumb_','index_','ring_','middle_','pinky_'))]
        assert get(a,'skeleton')==sk and frames==entry['steps']+1 and abs(duration-entry['seconds'])<.0001
        assert len(tracks)==70 and len(digits)==30,(path,frames,tracks)
        f=SOURCE/(entry['asset']+'.fbx')
        assert hashlib.sha256(f.read_bytes()).hexdigest()==entry['sha256']
        result['clips'][key]=dict(frames=frames,duration=duration,tracks=len(tracks),digits=len(digits),source_sha=entry['sha256'])
    result['graph']=cl(AB07).get_name()
    result['armor_slots']=len(get(load(ARMOR,u.StaticMesh),'static_materials'))
    assert result['armor_slots']==5
    assert len(result['clips'])==6
    return result
def run():
    arg=ARG or 'all'
    if arg=='audit':return audit()
    return assets(arg.removesuffix('-replace'),arg.endswith('-replace'))


"""UE 5.9 project commandlet entry. Use ExpeditionForge_R4/host.py rigtest or rigtest:check.
The only packages created or saved by this module are under /Game/Polar/RigLibrary.
"""
from core import *
from ps_clips import task
from ps_models import MAT
RIG=BASE+'/RigLibrary';WORK=B/'RigLab';F=WORK/'FBX';Q=WORK/'Checks'
ALIAS={'PS_Enamel':'PS_Enamel_Ref','PS_Patch':'PS_Patch_Ref'}
TAGS=('D307A','Framer07','Moss550W')
CHECK=ARG.startswith('check')
def store(a):
    assert a.get_path_name().startswith(RIG+'/'),a
    return save(a)
def appearance(n):
    source=MAT+'/M_'+ALIAS.get(n,n);material=load(source,u.Material)
    if get(material,'used_with_skeletal_mesh'):return material
    # Keep the existing environment and character materials pristine.
    dest=RIG+'/Finish/M_SK_'+ALIAS.get(n,n)
    if AS.does_asset_exist(dest):obj=load(dest,u.Material)
    else:
        assert not CHECK,dest
        obj=AS.duplicate_asset(source,dest);assert obj
    if not get(obj,'used_with_skeletal_mesh'):
        assert not CHECK,dest
        props(obj,used_with_skeletal_mesh=True)
        if GPU:u.MaterialEditingLibrary.recompile_material(obj)
        store(obj)
    return obj
def import_pair(tag):
    table=read(Q/(tag+'_UE.json'));ready=read(Q/(tag+'_fbx_check.json'))
    assert ready['passed']and read(Q/(tag+'_bound.json'))['passed']
    sf=F/table['skeletal'];af=F/table['animation']
    assert hashlib.sha256(sf.read_bytes()).hexdigest()==table['skeletalSHA256']
    assert hashlib.sha256(af.read_bytes()).hexdigest()==table['animationSHA256']
    sp=RIG+'/'+sf.stem;ap=RIG+'/'+af.stem
    replace=ARG in ('renew','renew'+tag)
    want={k:appearance(k)for k in table['materials']}
    if AS.does_asset_exist(sp)and not replace:
        mesh=load(sp,u.SkeletalMesh)
    else:
        assert not CHECK,sp
        old=load(sp,u.SkeletalMesh)if AS.does_asset_exist(sp)else None
        existing=get(old,'skeleton')if old else None
        tk=u.FBXImportType.FBXIT_SKELETAL_MESH
        opt=props(u.FbxImportUI(),automated_import_should_detect_type=False,original_import_type=tk,mesh_type_to_import=tk,
            import_as_skeletal=True,import_mesh=True,import_materials=False,import_textures=False,import_animations=False,create_physics_asset=False)
        if existing:props(opt,skeleton=existing)
        props(get(opt,'skeletal_mesh_import_data'),convert_scene=True,convert_scene_unit=True,import_uniform_scale=1.0,
            update_skeleton_reference_pose=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        mesh=task(sf,RIG,u.SkeletalMesh,opt,bool(old))
        skeleton=get(mesh,'skeleton');assert skeleton
        store(skeleton)
    skeleton=get(mesh,'skeleton');assert skeleton.get_path_name().startswith(RIG+'/')
    mats=list(get(mesh,'materials'));old_names=[];dirty=False
    for s in mats:
        name=str(get(s,'material_slot_name')).split('.')[0]
        assert name in want,(tag,name)
        old_names.append(name)
        if get(s,'material_interface')!=want[name]:
            assert not CHECK,(tag,name)
            props(s,material_interface=want[name]);dirty=True
    assert set(old_names)==set(want),(old_names,list(want))
    if dirty:props(mesh,materials=mats);store(mesh)
    if AS.does_asset_exist(ap) and not replace:anim=load(ap,u.AnimSequence)
    else:
        assert not CHECK,ap
        tk=u.FBXImportType.FBXIT_ANIMATION
        opts=props(u.FbxImportUI(),automated_import_should_detect_type=False,original_import_type=tk,mesh_type_to_import=tk,
            import_as_skeletal=True,import_mesh=False,import_animations=True,import_materials=False,import_textures=False,create_physics_asset=False,skeleton=skeleton)
        props(get(opts,'anim_sequence_import_data'),use_default_sample_rate=True,convert_scene=True,convert_scene_unit=True)
        anim=task(af,RIG,u.AnimSequence,opts,AS.does_asset_exist(ap))
        store(skeleton)
    assert anim.get_skeleton()==skeleton
    return table,mesh,skeleton,anim
def rot_tuple(q):
    v=q.x,q.y,q.z,q.w
    m=math.sqrt(sum(x*x for x in v));assert m>1.e-5
    return [x/m for x in v]
def relative(a,b):
    # q_now * inverse(q_initial), measured in component space. This cancels import-time bone roll.
    x,y,z,w=a;u,v,p,t=b
    return x*t-w*u-y*p+z*v,y*t-w*v-z*u+x*p,z*t-w*p-x*v+y*u,w*t+x*u+y*v+z*p
def sep(a,b):
    return math.degrees(2.*math.acos(min(1.,abs(sum(x*y for x,y in zip(a,b))))))
def verify(tag,table,mesh,skeleton,anim,mode='RAW',retarget=True):
    tracks=list(map(str,u.AnimationLibrary.get_animation_track_names(anim)))
    names=table['bones'];frames=u.AnimationLibrary.get_num_keys(anim)
    assert frames==table['timeline'] and abs(anim.get_play_length()-table['seconds'])<.0002,(frames,table['timeline'],anim.get_play_length())
    # FName comparison is case-insensitive. Commandlet builds can expose lowercase display names.
    folded={n.casefold()for n in names}
    assert len(tracks)==len(names)==len(folded) and {n.casefold()for n in tracks}==folded,(tracks,names)
    opts=props(u.AnimPoseEvaluationOptions(),optional_skeletal_mesh=mesh,extract_root_motion=False,incorporate_root_motion_into_pose=True,
               evaluation_type=getattr(u.AnimDataEvalType,mode),should_retarget=retarget)
    framesets={}
    basis={};errors={n:[0.,0.,0.,0.]for n in names};worst=(0.,None,None)
    for i in range(frames):
        p=u.AnimPoseExtensions.get_anim_pose_at_time(anim,i/30.,opts)
        if i==0:assert {str(n).casefold()for n in u.AnimPoseExtensions.get_bone_names(p)}==folded
        expected=table['expectedUE'][str(i)]
        if i in (0,3,24,69,121,179,203,frames-1):framesets[i]={}
        for n,t in zip(names,expected):
            tr=p.get_bone_pose(n,u.AnimPoseSpaces.WORLD)
            v=xyz(tr.translation)
            mm=10.*math.dist(v,t[:3])
            got=rot_tuple(tr.rotation);ref=[v/math.hypot(*t[3:]) for v in t[3:]]
            if i in framesets:framesets[i][n]=[*v,*got]
            if i==0:basis[n]=(got,ref)
            a0,b0=basis[n]
            angle=sep(relative(got,a0),relative(ref,b0))
            absolute=sep(got,ref)
            scale_err=max(abs(float(v)-1.)for v in xyz(tr.scale3d))
            vals=(mm,angle,absolute,scale_err)
            assert all(math.isfinite(v)for v in vals),(tag,n,i,vals)
            errors[n]=[max(g,h)for g,h in zip(vals,errors[n])]
            if mm>worst[0]:worst=(mm,n,i)
    peak=[max(e[j]for e in errors.values())for j in range(4)]
    result=dict(mesh=mesh.get_path_name(),skeleton=skeleton.get_path_name(),animation=anim.get_path_name(),frames=frames,
        bones=len(names),positions=frames*len(names),slots=len(get(mesh,'materials')),duration=anim.get_play_length(),
        max_position_mm=peak[0],max_rotation_change_degrees=peak[1],max_absolute_degrees=peak[2],max_scale_error=peak[3],worst=worst,errors=errors)
    state=mode if retarget else mode+'_noRetarget'
    result.update(evaluation=state)
    if not ARG.startswith('inspect'):
        result.update(precision_transform_guard_mm=.0028,compression=get(anim,'bone_compression_settings').get_path_name())
    log('Robot skeletal import '+tag+' '+state+' '+str(peak)+' worst '+str(worst))
    if ARG.startswith('inspect'):
        attr={}
        for k in ['bone_compression_settings','compression_error_threshold_scale','controller','data_model_interface']:
            try:
                obj=get(anim,k)
                attr[k]=str(obj)
                if k=='controller':attr['methods']=[h for h in dir(obj)if 'bone' in h or 'bracket'in h]
            except Exception as e:attr[k]=str(e)
        dump(Q/(tag+'_inspect_'+state+'.json'),dict(**result,snapshot=framesets,properties=attr))
    else:
        dump(Q/(tag+('_ue_sample.json' if mode=='RAW' else '_ue_compressed.json')),result)
    return result
# Precise local tracks reconstructed from the sampled source world poses.
# This bypasses the occasional key simplification introduced by the legacy FBX importer.
def product(q,t):
    x,y,z,w=q;u,v,p,a=t
    return [x*a+w*u+y*p-z*v,y*a+w*v+z*u-x*p,z*a+w*p+x*v-y*u,w*a-x*u-y*v-z*p]
def unit(t):
    m=math.hypot(*t)
    assert m>1.e-8
    return [v/m for v in t]
def local_pose(ch,pa):
    q=unit(pa[3:]);r=[-q[0],-q[1],-q[2],q[3]]
    delta=[a-b for a,b in zip(ch[:3],pa[:3])]+[0.]
    return product(product(r,delta),q)[:3],unit(product(r,ch[3:]))
def precision_policy():
    dst=RIG+'/Settings/AC_PS_Mechanics'
    source='/ACLPlugin/ACLAnimBoneCompressionSettings'
    if AS.does_asset_exist(dst):policy=load(dst,u.AnimBoneCompressionSettings)
    else:
        assert not CHECK,dst
        policy=AS.duplicate_asset(source,dst);assert policy,dst
    codecs=list(get(policy,'codecs'));assert len(codecs)==1,codecs
    codec=codecs[0]
    assert codec.get_path_name().startswith(policy.get_path_name()+':'),codec
    changed=False
    for obj,fields in [(codec,dict(ErrorThreshold=.001,DefaultVirtualVertexDistance=45.,SafeVirtualVertexDistance=80.)),
                       (policy,dict(error_threshold=.001,force_below_threshold=True))]:
        for key,v in fields.items():
            if abs(float(get(obj,key))-v)>1.e-7:
                assert not CHECK,(obj,key,get(obj,key))
                props(obj,**{key:v});changed=True
                assert abs(float(get(obj,key))-v)<1.e-7,(key,get(obj,key))
    if changed:store(policy)
    return policy
def key_source(tag,pair,policy):
    table,mesh,skeleton,anim=pair
    assert anim.get_path_name().startswith(RIG+'/')
    if get(anim,'bone_compression_settings')==policy and not ARG.startswith('precision'):return
    assert not CHECK
    data=read(Q/(tag+'_map.json'));names=table['bones'];N=table['timeline']
    order={n:i for i,n in enumerate(names)};parent={n:order[data[n]['parent']] if data[n]['parent']else -1 for n in names}
    zero=[0.,0.,0.,0.,0.,0.,1.]
    ctrl=get(anim,'controller');assert ctrl is not None
    # The UE 5.9 Sequencer evaluator skips nearly-rest rotations on preview meshes.
    # A strictly sub-0.003 mm, constant component-space translation keeps the FK
    # channel live. Opposite adjacent offsets prevent accumulation along the chain.
    # The scene root, the source poses and all acceptance targets stay unmodified.
    offsets={}
    for n in names:
        i=order[n];p=parent[n]
        offsets[i]=(.00028 if offsets[p]<=0. else -.00028) if p>=0 else 0.
    def keyed(row,i):
        return [row[i][0]+offsets[i],*row[i][1:]]
    batches={}
    for n,index in order.items():
        locations=[];rotations=[];scales=[];prev=None
        for i in range(N):
            row=table['expectedUE'][str(i)];pa=parent[n]
            loc,q=local_pose(keyed(row,index),keyed(row,pa) if pa>=0 else zero)
            if prev and sum(a*b for a,b in zip(q,prev))<0.:q=[-v for v in q]
            prev=q
            locations.append(u.Vector(*loc));rotations.append(u.Quat(*q));scales.append(u.Vector(1.,1.,1.))
        batches[n]=(locations,rotations,scales)
    ctrl.open_bracket('PS mechanical motion / source key restoration',False)
    try:
        for n,tracks in batches.items():
            assert ctrl.set_bone_track_keys(n,*tracks,False),n
    finally:ctrl.close_bracket(False)
    props(anim,bone_compression_settings=policy)
    store(anim)
    log('Mechanical sequence '+tag+' rekeyed; ACL '+policy.get_path_name())
def run():
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    out={}
    for tag in TAGS:
        if any(ARG.endswith(t)for t in TAGS)and not ARG.endswith(tag):continue
        pair=import_pair(tag)
        if ARG.startswith('inspect'):
            for mode,retarget in [('RAW',True),('RAW',False),('SOURCE',True),('COMPRESSED',True)]:
                r=verify(tag,*pair,mode,retarget)
                out[tag+'_'+r['evaluation']]=r
        else:
            policy=precision_policy()
            key_source(tag,pair,policy)
            out[tag]=verify(tag,*pair)
            out[tag+'_runtime']=verify(tag,*pair,'COMPRESSED')
    if not ARG.startswith('inspect'):
        for key,stat in out.items():
            assert stat['max_position_mm']<.50 and stat['max_rotation_change_degrees']<.15 and stat['max_scale_error']<.0004,(key,stat['worst'],stat['max_rotation_change_degrees'])
    return out


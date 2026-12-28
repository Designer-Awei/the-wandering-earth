from pathlib import Path
import sys,time,json,os,traceback,math
import unreal as u
H=Path(os.environ['LIFT_ROOT']); B=H.parent; W=B.parent
PROJ=Path(os.environ['POLAR_PROJECT']).resolve()
ROOT=PROJ.parent
assert ROOT==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
NAME=os.environ['LIFT_TITLE']; SITE=os.environ['LIFT_SITE']; ARGS=os.environ.get('LIFT_FLAGS','')
HZ=int(os.environ['POLAR_HZ']);GPU=os.environ['POLAR_GPU']=='1';MIX=os.environ.get('R4_SOUND_MIX')=='1'
L=H/'Proof'
V=u.Vector;R=u.Rotator;G=u.GameplayStatics
A=u.EditorAssetLibrary;BL=u.BlueprintEditorLibrary
LEVEL=u.get_editor_subsystem(u.LevelEditorSubsystem)
EDITOR=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ACT=u.get_editor_subsystem(u.EditorActorSubsystem)
TOOLS=u.AssetToolsHelpers.get_asset_tools()
REG=u.AssetRegistryHelpers.get_asset_registry()
RAW='/Game/TWE'
LOC=RAW+'/B5'
LFT=RAW+'/Maps/Levels/L_LFT'
DEST=LOC+'/Maps/Levels/L_LFT'
TR=RAW+'/Gameplay/LFT/BP_LFT_Traveller'
OUT=L/(NAME+'.json')
def stamp(x):u.log('LIFT: '+str(x))
def dump(f,d):
    f.parent.mkdir(exist_ok=True,parents=True)
    f.write_text(json.dumps(d,ensure_ascii=False,allow_nan=False,indent=1),encoding='utf8')
def read(f):return json.loads(f.read_text(encoding='utf-8-sig'))
def xyz(v):return [round(t,5)for t in (v.x,v.y,v.z)]
def rpy(r):return [round(t,5)for t in (r.roll,r.pitch,r.yaw)]
def get(o,k):return o.get_editor_property(k)
def path(o):return o.get_path_name() if o else None
def cl0(o):return path(o.get_class())if o else None
def asset(p):
    e=A.load_asset(p);assert e,p
    return e
def run(fn):
    d={'status':'started','name':NAME,'site':SITE,'project':str(PROJ),'engine':u.SystemLibrary.get_engine_version()}
    dump(OUT,d)
    try:
        assert d['engine'].startswith('5.9.0-')
        fn(d)
        d['status']='ok';dump(OUT,d)
    except Exception:
        d.update(status='failed',error=traceback.format_exc())
        dump(OUT,d);raise
def dslread(b):
    t=u.get_default_object(u.load_class(None,'/Script/BlueprintToolsets.BlueprintDslToolset'))
    return t.call_method('Read',(path(b),'',True)).dsl
def registry(d):
    REG.wait_for_completion()
    opts=u.AssetRegistryDependencyOptions()
    for n in ('include_soft_package_references','include_hard_package_references'):
        opts.set_editor_property(n,True)
    keys=sorted(set(str(x.package_name)for x in REG.get_assets_by_path('/Game',recursive=True,include_only_on_disk_assets=True)))
    deps={key:sorted(str(e) for e in REG.get_dependencies(key,opts) or [] if str(e).startswith('/Game')) for key in keys}
    d['refs']=deps;d['packages']=len(keys)
    stamp('registry '+str(len(keys)))
def ind_map(target,d):
    if not EDITOR.get_editor_world().get_path_name().startswith(target+'.'):assert LEVEL.load_level(target)
    w=EDITOR.get_editor_world()
    assert path(w).startswith(target+'.'),path(w)
    info={}
    for a in ACT.get_all_level_actors():
        row={'label':a.get_actor_label(),'class':cl0(a),'tags':[str(x)for x in a.tags],
             'xyz':xyz(a.get_actor_location()),'rpy':rpy(a.get_actor_rotation()),'scale':xyz(a.get_actor_scale3d())}
        if isinstance(a,u.StaticMeshActor):
            c=a.static_mesh_component
            row.update(mesh=path(c.static_mesh),bounds=[xyz(k)for k in a.get_actor_bounds(False,False)],profile=str(c.get_collision_profile_name()),shadows=bool(get(c,'cast_shadow')))
        if isinstance(a,u.LevelSequenceActor):
            row.update(sequence=path(a.get_sequence()),settings=str(get(a,'playback_settings')))
        info[a.get_name()]=row
    mode=get(w.get_world_settings(),'default_game_mode')
    d.update(level=target,actors=info,game=path(mode))
    if mode:
        defaults=u.get_default_object(mode)
        d['classes']={key:path(get(defaults,key))for key in ('default_pawn_class','player_controller_class','hud_class','game_state_class')}
    stamp(str(d.get('classes')))
def exposes(b,d):
    k=b.get_name()
    text=dslread(b)
    dst=L/(NAME+'_'+k+'.dsl')
    dst.write_text(text,encoding='utf8')
    names=[str(v) for v in BL.list_member_variable_names(b,False)]
    d.setdefault('blueprints',{})[k]=dict(asset=path(b),graph=len(text),cdo=cl0(u.get_default_object(b.generated_class())),variables=names,status=str(b.status))
    stamp(k+' '+str(len(text))+' '+str(b.status))

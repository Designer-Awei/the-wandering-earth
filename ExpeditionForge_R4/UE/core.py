import unreal as u
from pathlib import Path
import sys,json,math,traceback,os,time,hashlib
HERE=Path(__file__).resolve().parent
B=HERE.parent;W=B.parent;E=Path(os.environ['POLAR_PROJECT']).parent.resolve()
assert E in (W/'PolarShift_R4',B/'QA/Extract/PolarShift',B/'QA/Studio/PolarShift',B/'QA/Tempo/PolarShift',B/'LiftIntake/Build/Sim',B/'Bastion/Stage/PolarShift_R4',B/'Bastion/Tests/PolarShift_R4',B/'StationMix/Stage/PolarShift_R4',B/'Apogee/Stage/PolarShift_R4') and B.name=='ExpeditionForge_R4'
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==E
LAB=W/'CharacterLab/Iteration/V2'
TAG=os.environ['POLAR_TAG'];ACTION=os.environ['POLAR_ACTION'];ARG=os.environ['POLAR_ARG']
GPU=os.environ['POLAR_GPU']=='1';HZ=int(os.environ['POLAR_HZ'])
OUT=B/'Checks'/(TAG+'.json')
BASE='/Game/Polar';CH='/Game/TWE/Characters/SH'
GAME=BASE+'/Logic'
HERO=GAME+'/BP_PS_Pilot';HUD=GAME+'/BP_PS_Visor';MODE=GAME+'/BP_PS_Mode';TARGET=GAME+'/BP_PS_Gate'
MAP=BASE+'/Maps/'+os.environ.get('POLAR_MAP','L_Station07');ABP=BASE+'/Motion/ABP_PS_Pilot';GLOVE=BASE+'/Motion/ABP_PS_Gloves'
MESH=CH+'/SK_SH_01_Cabin';SKEL=CH+'/SKEL_SH_01_Cabin';IDLE=CH+'/Animations/FPS/AN_FPS_Idle'
AS=u.EditorAssetLibrary;TOOLS=u.AssetToolsHelpers.get_asset_tools();BL=u.BlueprintEditorLibrary
ACTORS=u.get_editor_subsystem(u.EditorActorSubsystem)
LEVEL=u.get_editor_subsystem(u.LevelEditorSubsystem)
EDITOR=u.get_editor_subsystem(u.UnrealEditorSubsystem)
V=u.Vector;R=u.Rotator
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def dump(p,v):
    p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(v,ensure_ascii=False,allow_nan=False,indent=1),encoding='utf8')
def log(s):u.log('POLAR '+str(s))
def xyz(v):return [v.x,v.y,v.z]
def get(o,k):return o.get_editor_property(k)
def props(o,**kw):
    for k,v in kw.items():o.set_editor_property(k,v)
    return o
def load(path,kind=None):
    a=u.load_object(None,path+'.'+path.split('/')[-1])if path.startswith('/Engine/')else AS.load_asset(path)
    assert a and (kind is None or isinstance(a,kind)),(str(path),str(a),str(kind))
    return a
def save(a):
    pkg=a.get_path_name().split('.')[0]
    # Both campaign adapters were absent before B5 and are now tracked in our local migration manifest.
    if pkg in ('/Game/TWE/Gameplay/LFT/BP_LFT_Traveller','/Game/TWE/Gameplay/LFT/BP_LFT_CabinHUD'):
        rel='PolarShift_R4/Content/'+pkg[6:]+'.uasset'
        if W.name=='B5_Foundry':
            # This work copy only adapts the HUD that was already local in 07.
            assert E==W/'PolarShift_R4' and pkg.endswith('/BP_LFT_CabinHUD')
            assert rel in read(W/'Audit/From07.json')['inputs']
            assert rel in read(W.parent/'B5_Local/Audit/Migration.json')['added']
        else:
            assert E==W/'PolarShift_R4' and W.name=='B5_Local'
            assert rel in read(W/'Audit/Migration.json')['added']
    else:assert pkg.startswith(BASE+'/'),a
    assert AS.save_loaded_asset(a,only_if_is_dirty=False),a
    return a
def new(ref,kind,factory):
    name=ref.rsplit('/',1)
    assert ref.startswith(BASE+'/')
    if AS.does_asset_exist(ref):return load(ref,kind)
    x=TOOLS.create_asset(name[1],name[0],kind,factory);assert isinstance(x,kind),ref
    return x
def cdo(bp):return u.get_default_object(bp.generated_class())
def build(bp):
    success=BL.compile_blueprint(bp)
    assert success and bp.status==u.BlueprintStatus.BS_UP_TO_DATE,(bp.get_name(),bp.status)
def tool(anim,entry,*args):
    mod='AnimBlueprintToolset.AnimBlueprintDslToolset'if anim else 'BlueprintToolsets.BlueprintDslToolset'
    return u.get_default_object(u.load_class(None,'/Script/'+mod)).call_method(entry,tuple(args))
def graph(bp,text,anim=False,strict=True):
    name=bp.get_name();base=B/'Data/Logic';base.mkdir(parents=True,exist_ok=True)
    (base/(name+'.source.txt')).write_text(text,encoding='utf8')
    status=tool(anim,'Write',bp.get_path_name(),text,'')
    warnings=[str(w) for w in status.warnings if not ('was kept (writes upsert)'in str(w)and any(n in str(w)for n in ('"self.ReceiveActorBeginOverlap"','"UserConstructionScript"','"self.ReceiveBeginPlay"','"self.ReceiveTick"')))]
    if warnings:log(str(warnings)[:360])
    assert status.revision and (not strict or not warnings),(name,warnings[:4])
    build(bp)
    result=tool(anim,'Read',bp.get_path_name(),'',True).dsl
    (base/(name+'.graph.txt')).write_text(result,encoding='utf8')
    log('Compiled '+name+' source '+str(len(text))+' graph '+str(len(result)))
    return result
def temp(name,cls):
    return new(BASE+'/_Probe/'+name,u.Blueprint,props(u.BlueprintFactory(),parent_class=cls))
def mkvar(bp,name,kind,cat='Polar Lab',helptext='',edit=False):
    p=BL.get_basic_type_by_name(kind)if isinstance(kind,str)else kind
    assert BL.add_member_variable(bp,name,p),name
    BL.set_blueprint_variable_category(bp,name,cat)
    BL.set_blueprint_variable_tooltip(bp,name,helptext or name)
    if edit:BL.set_blueprint_variable_instance_editable(bp,name,True)
def propertyset(o,keys):
    r={}
    for k in keys.split():
        try:r[k]=str(get(o,k))[:480]
        except Exception as e:r[k]='?'+str(e)[:200]
    return r
def vector3(v):return V(*[float(i)for i in v])
def scene(obj,loc,rot=(0.,0.,0.)):
    obj.set_actor_location_and_rotation(vector3(loc),R(roll=rot[0],pitch=rot[1],yaw=rot[2]),False,True)
    return obj
def create(cls,loc=(0.,0.,0.),rot=(0.,0.,0.),transient=False):
    out=ACTORS.spawn_actor_from_class(cls,vector3(loc),R(roll=rot[0],pitch=rot[1],yaw=rot[2]),transient)
    assert out,cls
    return out
def cl(path):return AS.load_blueprint_class(path)
def invoke(a,k,*args):return a.call_method(k,tuple(args))

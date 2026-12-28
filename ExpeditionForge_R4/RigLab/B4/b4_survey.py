"""Static transforms and serialized graph survey of the untouched private source map."""
import unreal as u,sys,json,os,re
from pathlib import Path
Q=Path(__file__).resolve().parent
LEVEL=u.get_editor_subsystem(u.LevelEditorSubsystem)
ACTORS=u.get_editor_subsystem(u.EditorActorSubsystem)
AS=u.EditorAssetLibrary;BL=u.BlueprintEditorLibrary
ROOT='/Game/TWE/Gameplay/LFT'
MAP='/Game/TWE/Maps/Levels/L_LFT'
HERO=ROOT+'/BP_LFT_Traveller'
def get(o,k):return o.get_editor_property(k)
def xyz(a):return [a.x,a.y,a.z]
def rot(a):return [a.pitch,a.yaw,a.roll]
def obj(o):return o.get_path_name()if o else None
def transform(t):return xyz(t.translation)+rot(t.rotation.rotator())+xyz(t.scale3d)
def comp(c):
    d=dict(name=c.get_name(),type=c.get_class().get_name())
    if isinstance(c,u.SceneComponent):
        d.update(rel=xyz(get(c,'relative_location'))+rot(get(c,'relative_rotation'))+xyz(get(c,'relative_scale3d')),
                 tf=transform(c.get_world_transform()),parent=c.get_attach_parent().get_name()if c.get_attach_parent()else'',
                 visible=bool(get(c,'visible')),hidden=bool(get(c,'hidden_in_game')))
        if isinstance(c,u.StaticMeshComponent):
            o=c.static_mesh
            d.update(mesh=obj(o))
            if o:
                b=o.get_bounding_box()
                d.update(box=[xyz(b.min),xyz(b.max)],materials=[obj(c.get_material(j))for j in range(c.get_num_materials())])
    return d
def actor(a):
    return dict(name=a.get_name(),label=a.get_actor_label(),kind=a.get_class().get_name(),tags=[str(k)for k in a.tags],
                tf=transform(a.get_actor_transform()),components=[comp(c)for c in a.get_components_by_class(u.SceneComponent)])
def run():
    assert LEVEL.load_level(MAP)
    actors=ACTORS.get_all_level_actors()
    out=[actor(a)for a in actors]
    (Q/'Geometry/RawLevel.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
    bp=AS.load_asset(HERO)
    sub=u.get_engine_subsystem(u.SubobjectDataSubsystem);library=u.SubobjectDataBlueprintFunctionLibrary
    templates=[]
    try:
        for h in sub.k2_gather_subobject_data_for_blueprint(bp):
            data=library.get_data(h)
            c=library.get_object_for_blueprint(data,bp)
            if c and isinstance(c,u.SceneComponent):templates.append(comp(c))
    except Exception as e:templates.append({'error':str(e)})
    tool=u.get_default_object(u.load_class(None,'/Script/BlueprintToolsets.BlueprintDslToolset'))
    status=tool.call_method('Read',(bp.get_path_name(),'',True))
    (Q/'Reports/Traveller.graph.txt').write_text(status.dsl,'utf8')
    names=[(a['label'],a['tags'],a['tf'])for a in out if re.search('07A|07B|Bar_|Traveller|Seat_|PlayerStart',a['label']+' '.join(a['tags']),re.I)]
    u.log('B4QA actors %d templates %d graph %d'%(len(out),len(templates),len(status.dsl)))
    return dict(count=len(out),names=names,templates=templates,length=len(status.dsl),warnings=[str(x)for x in getattr(status,'warnings',[])][:10],
                mesh_api=[k for k in dir(u.StaticMesh)if 'mesh_description'in k],
                mesh_desc=[k for k in dir(getattr(u,'MeshDescription',None))if not k.startswith('_')])

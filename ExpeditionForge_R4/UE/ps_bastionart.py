"""Import only Bastion originals and bind existing SH garment materials.
host.py bastionart     missing assets + material bindings
host.py bastionart:all forced refresh, or :BGSlide_BGGloves to refresh selected geometry
host.py bastionart:paint refresh just the texture/material set
host.py bastionart:check re-open and validate without asset writes
"""
from ps_models import *
import gunart_surface as surface
import gun_schema as gun
PRE='SM_PS_'
SRC=surface.SRC
def shape(key,meta,refresh,check):
    name=PRE+key
    path=gun.MESHES[key]
    assert path==MODELS+'/'+name and key.startswith('BG')
    source=SRC/meta['file']
    assert source.name==name+'.fbx'and source.resolve().parent==SRC.resolve()
    assert hashlib.sha256(source.read_bytes()).hexdigest()==meta['sha256'],key
    if not check and (refresh or not AS.does_asset_exist(path)):
        kind=u.FBXImportType.FBXIT_STATIC_MESH
        op=props(u.FbxImportUI(),automated_import_should_detect_type=False,original_import_type=kind,mesh_type_to_import=kind,import_as_skeletal=False,import_mesh=True,
            import_animations=False,import_materials=False,import_textures=False)
        props(get(op,'static_mesh_import_data'),convert_scene=True,convert_scene_unit=True,auto_generate_collision=False,generate_lightmap_u_vs=False,
            combine_meshes=True,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        a=task(source,MODELS,u.StaticMesh,op,refresh)
    else:a=load(path,u.StaticMesh)
    slots=get(a,'static_materials');found=[]
    for i,s in enumerate(slots):
        label=str(get(s,'material_slot_name'));found.append(label)
        assert label in meta['slots']and label.startswith(('PS_','BG_')),(key,found)
        material=load(MAT+'/M_'+label,u.Material)
        if a.get_material(i)!=material and not check:a.set_material(i,material)
        assert a.get_material(i)==material,(key,label)
    assert sorted(found)==sorted(meta['slots']),(key,found,meta['slots'])
    if not check:save(a)
    box=a.get_bounding_box();rr=[xyz(box.min),xyz(box.max)]
    err=max(math.dist(aa,bb)for aa,bb in zip(rr,meta['bounds_cm']))*10.
    assert err<.08,(key,err,rr,meta['bounds_cm'])
    tri=a.get_num_triangles(0)if hasattr(a,'get_num_triangles')else None
    count=a.get_num_vertices(0)
    if tri is not None:assert 0<=meta['triangles']-tri<=max(5,int(meta['triangles']*.004)),(key,tri,meta['triangles'])
    uv=None;ss=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)if GPU else None
    if hasattr(ss,'get_num_uv_channels'):uv=ss.get_num_uv_channels(a,0)
    elif hasattr(a,'get_num_uv_channels'):uv=a.get_num_uv_channels(0)
    if uv is not None:assert uv==len(meta['uv']),(key,uv,meta['uv'])
    return dict(mesh=path,slots=found,source_sha256=meta['sha256'],bounds_mm=err,render_triangles=tri,source_triangles=meta['triangles'],
        positions=count,uv_layers=uv,expected_uv_layers=len(meta['uv']))
def run():
    check=ARG=='check'
    items=read(SRC/'Manifest.json')
    assert set(items)==set(gun.MESHES),list(items)
    keys=ARG.split('_') if ARG not in ('','check','missing','all','paint','mesh')else []
    assert set(keys)<=set(items),keys
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    for file,info in read(SRC.parent/'Reports/Paint.json').items():
        assert file.startswith('T_BG_')and (SRC/file).resolve().parent==SRC.resolve()
        assert info['sha256']==hashlib.sha256((SRC/file).read_bytes()).hexdigest(),file
    edit=ARG in ('all','paint')
    textures=surface.textures(edit,check)
    shaders=[]
    for label in ('BG_Paint','BG_Imprint','BG_Optic','BG_Charge'):
        path=MAT+'/M_'+label
        if not check and (edit or not AS.does_asset_exist(path)):surface.make(label)
        m=load(path,u.Material)
        shaders.append(m.get_path_name())
    models={}
    if ARG!='paint':
        for key,info in items.items():
            if keys and key not in keys:continue
            models[key]=shape(key,info,ARG in ('all','mesh')or key in keys,check)
            log('Bastion '+key+' '+str(models[key]))
    return dict(textures=textures,materials=shaders,models=models,assembly=len(gun.PARTS),check_only=check)

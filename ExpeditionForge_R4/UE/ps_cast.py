"""Import only new artwork modules. Existing study material and team source are read-only."""
from ps_thread import *
from ps_enamel import enamel
def run():
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    custom={'PS_Enamel':'PS_Enamel_Ref','PS_Patch':'PS_Patch_Ref'}
    if not AS.does_asset_exist(MAT+'/M_PS_Enamel_Ref') or ARG=='paint':enamel('ref')
    if not AS.does_asset_exist(MAT+'/M_PS_Patch_Ref') or ARG=='paint':create('PS_Patch','_Ref')
    if ARG=='letter':
        return tex('T_PS_Reference',Q,'color',KIT,True).get_name()
    if ARG=='paint':return custom
    results={}
    data=read(B/'Data/Geo/Models.json')
    for name,meta in data.items():
        k=name[6:]
        if not k.startswith('Ref'):continue
        if ARG not in ('check','all','') and not k.startswith('Ref'+ARG.removeprefix('renew')):continue
        file=F/meta['file'];dst=MODELS+'/'+name
        assert hashlib.sha256(file.read_bytes()).hexdigest()==meta['sha256']
        renew=ARG.startswith('renew')
        if ARG=='check':assert AS.does_asset_exist(dst),name
        if not AS.does_asset_exist(dst) or renew:
            kind=u.FBXImportType.FBXIT_STATIC_MESH
            opt=props(u.FbxImportUI(),automated_import_should_detect_type=False,original_import_type=kind,mesh_type_to_import=kind,import_as_skeletal=False,import_mesh=True,import_animations=False,import_textures=False,import_materials=False)
            props(get(opt,'static_mesh_import_data'),convert_scene=True,convert_scene_unit=True,auto_generate_collision=False,generate_lightmap_u_vs=False,combine_meshes=True,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
            obj=task(file,MODELS,u.StaticMesh,opt,renew)
        else:obj=load(dst,u.StaticMesh)
        slots=list(get(obj,'static_materials'));materials=[];dirty=False
        for slot in slots:
            n=str(get(slot,'material_slot_name'))
            m=load(MAT+'/M_'+custom.get(n,n),u.Material)
            if m!=get(slot,'material_interface'):
                assert ARG!='check',(name,n)
                props(slot,material_interface=m);dirty=True
            materials.append(m.get_name())
        if dirty:props(obj,static_materials=slots);save(obj)
        assert sorted(materials)==sorted('M_'+custom.get(n,n)for n in meta['slots'])
        box=obj.get_bounding_box()
        e=10.*max(math.dist(a,b)for a,b in zip([xyz(box.min),xyz(box.max)],meta['bounds_cm']))
        assert e<.183,(e,k)
        results[k]=dict(extent_error_mm=e,triangles=meta['triangles'],materials=materials)
    return results
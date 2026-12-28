"""Import new Blender add-ons using only the teammate's existing finish library."""
from journeyset import *
from ps_clips import task
from ps_models import MODELS
def addasset(key,complex=False,override=False):
    if AS.does_asset_exist(geo(key)) and not override:
        mesh=load(geo(key))
    else:
        u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
        typ=u.FBXImportType.FBXIT_STATIC_MESH
        opt=props(u.FbxImportUI(),automated_import_should_detect_type=False,original_import_type=typ,mesh_type_to_import=typ,
            import_as_skeletal=False,import_mesh=True,import_animations=False,import_textures=False,import_materials=False)
        props(get(opt,'static_mesh_import_data'),convert_scene=True,convert_scene_unit=True,auto_generate_collision=False,generate_lightmap_u_vs=False,combine_meshes=True,
            normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        mesh=task(B/'Art/Hardware'/('SM_PS_'+key+'.fbx'),MODELS,u.StaticMesh,opt,True)
    mats=list(get(mesh,'static_materials'));slots=[]
    for m0 in mats:
        nm=str(get(m0,'material_slot_name')).removeprefix('MAT_')
        if nm=='Couloir':
            import rockbed
            mat=rockbed.couloir()
        else:mat=load('/Game/TWE/Environment/Materials/MI_'+nm)
        props(m0,material_interface=mat);slots.append(nm)
    props(mesh,static_materials=mats)
    if complex:props(get(mesh,'body_setup'),collision_trace_flag=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    save(mesh)
    bounds=mesh.get_bounding_box()
    return [slots,xyz(bounds.min),xyz(bounds.max)]
def run():
    out={}
    for name in ['GlacierRim','Reflectors']+[f.stem[6:]for f in sorted((B/'Art/Hardware').glob('SM_PS_Pass*.fbx'))]:
        out[name]=addasset(name,name=='GlacierRim',ARG in ('all',name))
    assert len(out)>=20 and set(out['GlacierRim'][0])=={'Runway','Couloir'},out['GlacierRim']
    out['source']=fingerprint()
    return out


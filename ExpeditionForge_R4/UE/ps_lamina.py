"""One close-range shot occupies this part of the frame. The shot and the game share it."""
from ps_models import *
from journeyset import fingerprint
def run():
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    sh=Shader('PS_MacroCorolla');node=sh.node
    props(sh.obj,two_sided=True,shading_model=u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    def tissue(part,profile,mode,y):
        t=tex('T_PS_Macro'+part,F,profile,renew=True)
        props(t,never_stream=True,address_x=u.TextureAddress.TA_CLAMP,address_y=u.TextureAddress.TA_CLAMP)
        if part=='Dermis':props(t,mip_gen_settings=u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
        save(t)
        return node('TextureSample',-1127,y,texture=t,sampler_type=mode)
    albedo=tissue('Pigment','color',S.SAMPLERTYPE_COLOR,-641)
    dermis=tissue('Dermis','mask',S.SAMPLERTYPE_MASKS,139)
    normal=tissue('Relief','normal',S.SAMPLERTYPE_NORMAL,691)
    sh.use(albedo,'BASE_COLOR','RGB')
    sh.use(dermis,'ROUGHNESS','G')
    sh.use(dermis,'AMBIENT_OCCLUSION','B')
    sh.use(normal,'NORMAL','RGB')
    sh.use(sh.mul(albedo,dermis,-558,-184,'RGB','R'),'SUBSURFACE_COLOR')
    sh.use(sh.mul(albedo,.045,-457,-391,'RGB'),'EMISSIVE_COLOR')
    sh.use(node('Constant',-539,459,r=.304),'SPECULAR')
    TES.layout_material_expressions(sh.obj)
    if GPU:TES.recompile_material(sh.obj)
    mat=sh.done()
    typ=u.FBXImportType.FBXIT_STATIC_MESH
    opt=props(u.FbxImportUI(),automated_import_should_detect_type=False,original_import_type=typ,mesh_type_to_import=typ,import_as_skeletal=False,import_mesh=True,import_animations=False,import_textures=False,import_materials=False)
    props(get(opt,'static_mesh_import_data'),convert_scene=True,convert_scene_unit=True,auto_generate_collision=False,generate_lightmap_u_vs=False,combine_meshes=True,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,remove_degenerates=False)
    mesh=task(F/'SM_PS_MacroPetal.fbx',MODELS,u.StaticMesh,opt,True)
    mats=list(get(mesh,'static_materials'));assert len(mats)==1
    props(mats[0],material_interface=mat);props(mesh,static_materials=mats);save(mesh)
    box=mesh.get_bounding_box()
    ss=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    n=ss.get_number_verts(mesh,0) if hasattr(ss,'get_number_verts')else None
    return dict(original=fingerprint(),material=mat.get_path_name(),min=xyz(box.min),max=xyz(box.max),vertices=n)


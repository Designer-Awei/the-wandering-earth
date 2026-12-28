"""Single demountable seat pocket, flower, and a separate drifting petal."""
from ps_models import *
from journeyset import fingerprint
def lamina(name):
    sh=Shader('PS_'+name);node=sh.node
    thin=name in ['Leaf','Corolla']
    props(sh.obj,two_sided=True)
    if thin:
        props(sh.obj,shading_model=u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    ab=node('TextureCoordinate',-1420,-218,coordinate_index=1)
    cr=node('TextureCoordinate',-1420,159,coordinate_index=2)
    def mask(chan,where):
        m=node('ComponentMask',-1180,where,r=chan,g=not chan,b=False,a=False)
        sh.input(cr,m,'');return m
    col=node('AppendVector',-906,-240)
    sh.input(ab,col,'A');sh.input(mask(True,130),col,'B')
    sh.use(col,'BASE_COLOR')
    if thin:
        sh.use(sh.mul(col,.658 if name=='Corolla' else .435,-563,226),'SUBSURFACE_COLOR')
        sh.use(sh.mul(col,.068 if name=='Corolla'else .036,-511,41),'EMISSIVE_COLOR')
    sh.use(mask(False,384),'ROUGHNESS')
    sh.use(node('Constant',-459,368,r=.259 if name=='Corolla' else .385),'SPECULAR')
    if name=='Snap':sh.use(node('Constant',-607,-55,r=.845),'METALLIC')
    TES.layout_material_expressions(sh.obj)
    if GPU:TES.recompile_material(sh.obj)
    return sh.done()
def run():
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    library={k:lamina(k)for k in ('Webbing','Snap','Corolla','Leaf')}
    out={}
    for k in ('RoseStem','DriftPetal'):
        typ=u.FBXImportType.FBXIT_STATIC_MESH
        opt=props(u.FbxImportUI(),automated_import_should_detect_type=False,original_import_type=typ,mesh_type_to_import=typ,import_as_skeletal=False,
            import_mesh=True,import_animations=False,import_textures=False,import_materials=False)
        props(get(opt,'static_mesh_import_data'),convert_scene=True,convert_scene_unit=True,auto_generate_collision=False,generate_lightmap_u_vs=False,combine_meshes=True,
            normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        mesh=task(B/'Art/Hardware'/('SM_PS_'+k+'.fbx'),MODELS,u.StaticMesh,opt,True)
        mats=list(get(mesh,'static_materials'));slots=[]
        for m0 in mats:
            nm=str(get(m0,'material_slot_name')).removeprefix('MAT_')
            props(m0,material_interface=library[nm]);slots.append(nm)
        props(mesh,static_materials=mats);save(mesh)
        bounds=mesh.get_bounding_box()
        ss=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
        if hasattr(ss,'get_num_uv_channels'):assert ss.get_num_uv_channels(mesh,0)==3
        else:out['uvMethods']=[k for k in dir(ss)if 'uv' in k]
        out[k]=[slots,xyz(bounds.min),xyz(bounds.max)]
    out['original']=fingerprint()
    return out


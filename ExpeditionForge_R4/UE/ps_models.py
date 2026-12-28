"""Two-channel hard surface material and independent lights for interactive objects."""
from core import *
from ps_clips import task
F=B/'Art/Hardware'
MODELS=BASE+'/Hardware';MAT=MODELS+'/Finish'
TES=u.MaterialEditingLibrary
MP=u.MaterialProperty
S=u.MaterialSamplerType;T=u.TextureCompressionSettings
METAL='/Game/TWE/Accessories/Display/Materials/Textures/T_ZT07_Metal_'
def geo(k):return MODELS+'/SM_PS_'+k
def tex(n,source,profile='color',folder=MAT,renew=False):
    ref=folder+'/'+n
    if AS.does_asset_exist(ref)and not renew:return load(ref)
    path=source/(n+'.png');assert path.exists()
    t=props(u.AssetImportTask(),filename=str(path),automated=True,destination_path=folder,destination_name=n,save=False,replace_existing=renew,replace_existing_settings=renew)
    TOOLS.import_asset_tasks([t]);obj=next(x for x in t.get_objects() if isinstance(x,u.Texture2D))
    props(obj,compression_settings=T.TC_NORMALMAP if profile=='normal' else T.TC_MASKS if profile=='mask'else T.TC_EDITOR_ICON if profile=='ui' else T.TC_DEFAULT,srgb=profile not in ('normal','mask'),flip_green_channel=False,virtual_texture_streaming=False)
    if profile in ('mask','atlas','ui'):props(obj,mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,filter=u.TextureFilter.TF_BILINEAR)
    if profile=='ui':props(obj,lod_group=u.TextureGroup.TEXTUREGROUP_UI,address_x=u.TextureAddress.TA_CLAMP,address_y=u.TextureAddress.TA_CLAMP)
    assert obj.get_path_name().split('.')[0]==ref
    return save(obj)
class Shader:
    def __init__(self,n):
        self.n=n
        self.obj=new(MAT+'/M_'+n,u.Material,u.MaterialFactoryNew())
        TES.delete_all_material_expressions(self.obj)
        props(self.obj,two_sided=False,blend_mode=u.BlendMode.BLEND_OPAQUE)
    def node(self,cls,x,y,**v):
        out=TES.create_material_expression(self.obj,getattr(u,'MaterialExpression'+cls),x,y)
        assert out,cls
        return props(out,**v)
    def input(self,a,b,pin,output=''):
        assert TES.connect_material_expressions(a,output,b,pin),(a,b,pin)
        return b
    def use(self,a,s,output=''):
        assert TES.connect_material_property(a,output,getattr(MP,'MP_'+s)),s
    def mul(self,a,b,x,y,sa='',sb=''):
        o=self.node('Multiply',x,y)
        for arg,pin,s,k in [(a,'A',sa,'const_a'),(b,'B',sb,'const_b')]:
            if type(arg)in (float,int):o.set_editor_property(k,arg)
            else:self.input(arg,o,pin,s)
        return o
    def done(self):
        return save(self.obj)
def alloy():
    sh=Shader('PS_Alloy')
    node=sh.node
    coord=node('TextureCoordinate',-1970,-399,coordinate_index=1)
    def sample(affix,x,y,chart=False):
        path='T_PS_Alloy_'+affix
        tex0=tex(path,F,'mask'if affix=='ORM'else'atlas')if chart else load(METAL+affix)
        sampler={'BC':S.SAMPLERTYPE_COLOR,'E':S.SAMPLERTYPE_COLOR,'ORM':S.SAMPLERTYPE_MASKS,'N':S.SAMPLERTYPE_NORMAL}[affix]
        t=node('TextureSample',x,y,texture=tex0,sampler_type=sampler)
        if chart:sh.input(coord,t,'UVs')
        return t
    paint=sample('BC',-1630,-870,True);mask=sample('ORM',-1630,-440,True);em=sample('E',-1010,550,True)
    grain=sample('BC',-1580,-40);pores=sample('ORM',-1510,390);normal=sample('N',-723,243)
    w=node('LinearInterpolate',-1020,-665,const_a=1.,const_alpha=.537);sh.input(grain,w,'B','RGB')
    color=sh.mul(paint,w,-542,-676,'RGB');sh.use(color,'BASE_COLOR')
    occlusion=sh.mul(mask,pores,-541,-387,'R','R');sh.use(occlusion,'AMBIENT_OCCLUSION')
    rough=node('LinearInterpolate',-489,-142,const_alpha=.29)
    sh.input(mask,rough,'A','G');sh.input(pores,rough,'B','G')
    sh.use(rough,'ROUGHNESS');sh.use(mask,'METALLIC','B')
    sh.use(normal,'NORMAL','RGB')
    sh.use(sh.mul(em,6.5,-493,600,'RGB'),'EMISSIVE_COLOR')
    return sh.done()
def special(code):
    sh=Shader(code);node=sh.node
    if code=='PS_Ink':
        art=node('TextureSample',-874,77,texture=tex('T_PS_Ink',F,'color',renew=ARG=='refresh'),sampler_type=S.SAMPLERTYPE_COLOR)
        sh.use(art,'BASE_COLOR','RGB');sh.use(node('Constant',-330,-193,r=.516),'ROUGHNESS')
        sh.use(node('Constant',-339,180,r=.128),'METALLIC')
    elif code=='PS_Scrim':
        # Woven arctic fabric over the folded silhouette. Keep vertex-corner occlusion and a soft nap.
        art=node('TextureSample',-1286,-441,texture=tex('T_PS_Fabric',F,'color',renew=ARG=='refresh'),sampler_type=S.SAMPLERTYPE_COLOR)
        uv=node('TextureCoordinate',-1730,44,coordinate_index=1)
        occ=node('TextureSample',-1299,39,texture=tex('T_PS_Alloy_ORM',F,'mask'),sampler_type=S.SAMPLERTYPE_MASKS)
        sh.input(uv,occ,'UVs')
        st=node('TextureSample',-1266,501,texture=tex('T_PS_Stitch',F,'normal',renew=ARG=='refresh'),sampler_type=S.SAMPLERTYPE_NORMAL)
        sh.use(sh.mul(art,occ,-603,-351,'RGB','R'),'BASE_COLOR');sh.use(occ,'AMBIENT_OCCLUSION','R')
        sh.use(node('Constant',-462,42,r=.415),'ROUGHNESS');sh.use(st,'NORMAL','RGB')
    elif code=='PS_Stencil':
        t=node('TextureSample',-610,-68,texture=tex('T_PS_Marks',F),sampler_type=S.SAMPLERTYPE_COLOR)
        sh.use(t,'BASE_COLOR','RGB');sh.use(sh.mul(t,.154,-282,166,'RGB'),'EMISSIVE_COLOR')
        sh.use(node('Constant',-330,-193,r=.617),'ROUGHNESS')
    elif code=='PS_Lens':
        props(sh.obj,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,two_sided=True)
        sh.use(node('Constant3Vector',-350,-109,constant=u.LinearColor(.046,.100,.139,1.)),'BASE_COLOR')
        sh.use(node('Constant',-343,95,r=.236),'OPACITY')
    else:
        sh.obj.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        glow=node('VectorParameter',-852,-417,parameter_name='FluxTint',default_value=u.LinearColor(.09,.882,1.,1.))
        bright=node('ScalarParameter',-813,-109,parameter_name='Power',default_value=3.4)
        lit=sh.mul(glow,bright,-468,-378)
        if code=='PS_Meter':
            uv=node('TextureCoordinate',-1786,5)
            a=node('ComponentMask',-1530,80,r=True,g=False,b=False,a=False)
            sh.input(uv,a,'')
            b=node('ScalarParameter',-1498,290,parameter_name='Level',default_value=1.)
            def cut(par,at,x,y):
                z=node('If',x,y)
                sh.input(par,z,'A');sh.input(at,z,'B')
                bright=node('Constant',x-210,y+404,r=1.)
                dark=node('Constant',x-205,y+574,r=.025)
                sh.input(bright,z,'ALessThanB');sh.input(bright,z,'AEqualsB')
                sh.input(dark,z,'AGreaterThanB')
                return z
            level=cut(a,b,-1100,71)
            count=sh.mul(a,16.,-1650,903)
            frac=sh.input(count,node('Frac',-1390,909),'')
            dash=cut(frac,node('Constant',-1397,1102,r=.788),-1040,934)
            lit=sh.mul(lit,sh.mul(level,dash,-632,210),-275,64)
        sh.use(lit,'EMISSIVE_COLOR')
    return sh.done()
def static(name,meta,replace=False):
    file=F/meta['file'];assert file.is_file()and hashlib.sha256(file.read_bytes()).hexdigest()==meta['sha256']
    dst=MODELS+'/'+name
    if not AS.does_asset_exist(dst) or replace:
        kind=u.FBXImportType.FBXIT_STATIC_MESH
        opt=props(u.FbxImportUI(),automated_import_should_detect_type=False,original_import_type=kind,mesh_type_to_import=kind,import_as_skeletal=False,import_mesh=True,import_animations=False,import_textures=False,import_materials=False)
        props(get(opt,'static_mesh_import_data'),convert_scene=True,convert_scene_unit=True,auto_generate_collision=False,generate_lightmap_u_vs=False,combine_meshes=True,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        mesh=task(file,MODELS,u.StaticMesh,opt,replace)
    else:mesh=load(dst,u.StaticMesh)
    slots=get(mesh,'static_materials')
    actual=[]
    for i,item in enumerate(slots):
        n=str(get(item,'material_slot_name'))
        actual.append(n)
        mesh.set_material(i,load(MAT+'/M_'+n,u.Material))
    assert sorted(actual)==sorted(meta['slots']),(name,actual,meta['slots'])
    save(mesh)
    box=mesh.get_bounding_box()
    err=max(math.dist(x,y)for x,y in zip([xyz(box.min),xyz(box.max)],meta['bounds_cm']))*10
    assert err<.08,(name,err)
    return dict(asset=dst,slots=actual,extent_mm=err)
def run():
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    data=read(B/'Data/Geo/Models.json');items={}
    for key in ['PS_Alloy','PS_Flux','PS_Stencil','PS_Meter','PS_Lamp','PS_Lens','PS_Scrim','PS_Ink']:
        if not AS.does_asset_exist(MAT+'/M_'+key)or ARG in ('materials','all',key)or (ARG=='refresh'and key in ['PS_Ink','PS_Scrim']):
            o=alloy()if key=='PS_Alloy'else special(key)
            log('Material '+o.get_name())
    for name,meta in data.items():
        if ARG=='materials':break
        if ARG=='grip' and name[6:] not in ['Lux','Ion','Cell']:continue
        if ARG and ARG not in ['all',name[6:],name,'missing','grip']:continue
        if ARG=='missing'and AS.does_asset_exist(MODELS+'/'+name):continue
        items[name]=static(name,meta,ARG in ['grip','all',name[6:],name])
        log('Mesh '+name+' '+str(meta['triangles']))
    return items

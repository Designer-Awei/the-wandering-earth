"""Dedicated alloy atlas, local occlusion, fiducials and power indicators for Bastion."""
from ps_models import *
SRC=B/'Bastion/Gun/Assets'
LUT={'Palette_BC':'atlas','Palette_ORM':'mask','Palette_E':'atlas','Grain':'normal','Surface':'mask','Marks':'color'}
def textures(renew=False,check=False):
    data={}
    for suffix,profile in LUT.items():
        n='T_BG_'+suffix
        if check or (not renew and AS.does_asset_exist(MAT+'/'+n)):t=load(MAT+'/'+n,u.Texture2D)
        else:
            t=tex(n,SRC,profile,MAT,renew)
            if suffix in ('Surface','Grain','Marks'):
                props(t,mip_gen_settings=u.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP,filter=u.TextureFilter.TF_DEFAULT,
                    lod_group=u.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if suffix=='Grain' else u.TextureGroup.TEXTUREGROUP_WORLD,
                    address_x=u.TextureAddress.TA_WRAP,address_y=u.TextureAddress.TA_WRAP,never_stream=False)
            else:
                props(t,mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,filter=u.TextureFilter.TF_BILINEAR,
                    address_x=u.TextureAddress.TA_CLAMP,address_y=u.TextureAddress.TA_CLAMP,never_stream=True)
            save(t)
        assert get(t,'srgb')==(profile in ('atlas','color')),(n,profile)
        data[n]=propertyset(t,'srgb compression_settings mip_gen_settings')
    return data
def make(name):
    sh=Shader(name);node=sh.node
    def sample(suffix,x,y,uv=None):
        mode=LUT[suffix]
        kind=S.SAMPLERTYPE_MASKS if mode=='mask' else S.SAMPLERTYPE_NORMAL if mode=='normal' else S.SAMPLERTYPE_COLOR
        f=node('TextureSample',x,y,texture=load(MAT+'/T_BG_'+suffix,u.Texture2D),sampler_type=kind)
        if uv:sh.input(uv,f,'UVs')
        return f
    def blend(a,b,w,x,y,sa='',sb='',sw=''):
        n=node('LinearInterpolate',x,y)
        for z,k,s in [(a,'A',sa),(b,'B',sb),(w,'Alpha',sw)]:
            if isinstance(z,(int,float)):n.set_editor_property('const_'+k.lower(),float(z))
            else:sh.input(z,n,k,s)
        return n
    def control(k,d,x,y):return node('ScalarParameter',x,y,parameter_name=k,default_value=float(d))
    def color(rgb,x,y):return node('Constant3Vector',x,y,constant=u.LinearColor(*rgb,1.))
    if name=='BG_Paint':
        palette=node('TextureCoordinate',-2600,-605,coordinate_index=1)
        edge=node('TextureCoordinate',-2475,481,coordinate_index=2)
        bc=sample('Palette_BC',-2239,-1085,palette)
        orm=sample('Palette_ORM',-2224,-539,palette)
        emis=sample('Palette_E',-2193,-122,palette)
        grain=sample('Surface',-1943,581)
        normal=sample('Grain',-865,795)
        mask=node('ComponentMask',-2054,315,r=True,g=False,b=False,a=False);sh.input(edge,mask,'')
        loss=sh.mul(sh.mul(mask,grain,-1490,407,'','B'),control('Scuff',1.11,-1574,731),-1182,465)
        clamp=sh.input(loss,node('Saturate',-964,377),'')
        pigment=sh.mul(bc,sh.mul(grain,1.239,-1530,-888,'R'),-1249,-1030,'RGB')
        sh.use(blend(pigment,color((.283,.305,.314),-968,-1274),clamp,-412,-1005),'BASE_COLOR')
        sh.use(orm,'AMBIENT_OCCLUSION','R')
        sh.use(blend(orm,.845,clamp,-477,-691,'B'),'METALLIC')
        base_rough=blend(orm,grain,.305,-1404,-287,'G','G')
        sh.use(blend(base_rough,.439,clamp,-451,-440),'ROUGHNESS')
        sh.use(normal,'NORMAL','RGB')
        sh.use(sh.mul(emis,control('StationGlow',6.12,-964,52),-579,-71,'RGB'),'EMISSIVE_COLOR')
    elif name in ('BG_Imprint','BG_Optic'):
        art=sample('Marks',-771,-391)
        sh.use(art,'BASE_COLOR','RGB')
        sh.use(node('Constant',-379,-153,r=.443 if name=='BG_Optic' else .595),'ROUGHNESS')
        sh.use(node('Constant',-357,105,r=.181 if name=='BG_Optic' else .124),'METALLIC')
        sh.use(sh.mul(art,1.875 if name=='BG_Optic' else .054,-415,319,'RGB'),'EMISSIVE_COLOR')
    elif name=='BG_Charge':
        sh.obj.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        tint=node('VectorParameter',-975,-214,parameter_name='FluxTint',default_value=u.LinearColor(.112,.781,.784,1.))
        sh.use(sh.mul(tint,control('Power',3.64,-965,121),-437,16),'EMISSIVE_COLOR')
    else:raise ValueError(name)
    if GPU:TES.recompile_material(sh.obj)
    return sh.done()

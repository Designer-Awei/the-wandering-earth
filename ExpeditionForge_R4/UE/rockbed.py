"""Local material for the two newly formed passes. The source environment package stays read-only."""
from ps_models import *
EXT='/Game/TWE/Environment/Materials/Textures/T_PH_'
CLAY=B/'Art/Geology'
def patch(tag,label):
    doc=read(CLAY/'rock3.json')[tag]['2k']['jpg']
    f=CLAY/doc['url'].split('/')[-1];assert hashlib.md5(f.read_bytes()).hexdigest()==doc['md5']
    nm='T_PS_Talus_'+label;key=MAT+'/'+nm
    if AS.does_asset_exist(key):return load(key)
    t=props(u.AssetImportTask(),filename=str(f),automated=True,destination_path=MAT,destination_name=nm,save=False,replace_existing=True)
    TOOLS.import_asset_tasks([t])
    obj=next(x for x in t.get_objects()if isinstance(x,u.Texture2D))
    props(obj,compression_settings=T.TC_NORMALMAP if label=='Normal' else T.TC_MASKS,srgb=False,
           flip_green_channel=False,virtual_texture_streaming=False)
    assert obj.get_path_name().split('.')[0]==key
    return save(obj)
def formula(sh,name,code,params,n=3):
    args=[props(u.CustomInput(),input_name=k)for k in params]
    f=sh.node('Custom',-600,0,description=name,code=code,inputs=args,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(n)))
    for k,v in params.items():
        if isinstance(v,tuple):sh.input(v[0],f,k,v[1])
        else:sh.input(v,f,k)
    return f
def couloir():
    sh=Shader('PS_Couloir')
    base=sh.node('TextureCoordinate',-2614,-550,coordinate_index=0)
    frost=sh.node('TextureCoordinate',-2614,340,coordinate_index=1)
    drift=sh.mul(base,3.654,-2219,216)
    def tile(tex0,uv=base,kind='COLOR'):
        n=sh.node('TextureSample',-1346,0,texture=tex0,sampler_type=getattr(S,'SAMPLERTYPE_'+kind))
        sh.input(uv,n,'UVs');return n
    stone=tile(load(EXT+'Moraine_Color'))
    snow=tile(load(EXT+'Powder_Color'),drift)
    n=tile(patch('nor_dx','Normal'),base,'NORMAL')
    dust=tile(load(EXT+'Powder_Grain'),drift,'NORMAL')
    cavities=tile(patch('AO','Shelter'),base,'MASKS')
    ridge=tile(patch('Displacement','Contour'),base,'MASKS')
    raw=tile(patch('Rough','Chalk'),base,'MASKS')
    amount=formula(sh,'Lee deposits',"""
        float f = Coat.x + .337*(.601-Hill.x) + .126*(.83-Cavity.x) + .136*(Flake.g-.548);
        return lerp(1.,smoothstep(.34,.814,f), Coat.y);
        """,dict(Hill=ridge,Coat=frost,Cavity=cavities,Flake=snow),1)
    c=formula(sh,'Basalt to wind slab',"""
        float3 under = float3(.029,.035,.042) + Stone*float3(.475,.599,.656);
        float3 upper = (float3(.331,.398,.467)+Powder*float3(.461,.482,.518));
        float3 result = lerp(under,upper,saturate(Blanket));
        return result * lerp(.756 + .268*Cover.r, .996, Blanket);
        """,dict(Stone=stone,Powder=snow,Cover=cavities,Blanket=amount))
    sh.use(c,'BASE_COLOR')
    m=formula(sh,'Eroded face',"""
        return normalize(float3(lerp(Bed.xy*.901,Flake.xy*.58,Blanket),1.));
        """,dict(Bed=n,Flake=dust,Blanket=amount))
    sh.use(m,'NORMAL')
    ao=formula(sh,'Occlusion','return lerp(.254+.746*Cover.r,.968,Blanket);',dict(Cover=cavities,Blanket=amount),1)
    sh.use(ao,'AMBIENT_OCCLUSION')
    rough=formula(sh,'Powder crust','return lerp(.52+.42*Ridge.x,.814,Blanket);',dict(Ridge=raw,Blanket=amount),1)
    sh.use(rough,'ROUGHNESS');sh.use(sh.node('Constant',-480,220,r=.274),'SPECULAR')
    TES.layout_material_expressions(sh.obj)
    if GPU:TES.recompile_material(sh.obj)
    return sh.done()


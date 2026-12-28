"""Surface variants used by the freight terminal and the first person props.
The shared TWE shaders, colour palettes, UV sets and level geometry stay intact."""
from ps_models import *
from collections import Counter
FOLDER=BASE+'/Foundry'
INPUT=B/'Art/Foundry'
HULL='/Game/TWE/Environment/Materials/M_Hull'
CAT={}
def tag(obj):return obj.get_path_name().split('.')[0]
def import_sheet(name,normal=False,mask=True):
    title='T_FD_'+name
    asset=tex(title,INPUT,'normal' if normal else 'color',FOLDER,ARG=='maps')
    if not normal and mask:
        props(asset,compression_settings=T.TC_MASKS,srgb=False,mip_gen_settings=u.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP)
        if name=='Berth':props(asset,address_x=u.TextureAddress.TA_CLAMP,address_y=u.TextureAddress.TA_CLAMP)
    if name=='Insert':props(asset,address_x=u.TextureAddress.TA_CLAMP,address_y=u.TextureAddress.TA_CLAMP)
    return save(asset)
def formula(sh,name,code,params,xy,dim=3):
    args=[props(u.CustomInput(),input_name=k)for k in params]
    f=sh.node('Custom',*xy,description='FD07 '+name,code=code,inputs=args,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(dim)))
    for k,v in params.items():
        if isinstance(v,tuple):sh.input(v[0],f,k,v[1])
        else:sh.input(v,f,k)
    return f
def sample(sh,image,x,y,kind='MASKS',uv=None):
    t=sh.node('TextureSample',x,y,texture=image,sampler_type=getattr(S,'SAMPLERTYPE_'+kind))
    if uv:sh.input(uv,t,'UVs')
    return t
def old(sh,key):
    flag=getattr(MP,'MP_'+key)
    original=TES.get_material_property_input_node(sh.obj,flag)
    if not original:return None
    out=str(TES.get_material_property_input_node_output_name(sh.obj,flag))
    return original,out
def copy_shader(name,source):
    path=FOLDER+'/M_FD_'+name
    if AS.does_asset_exist(path):return None
    a=AS.duplicate_asset(source,path);assert a,source
    sh=Shader.__new__(Shader);sh.obj=a;sh.n=name
    a.modify()
    return sh
def complete(sh):
    TES.layout_material_expressions(sh.obj)
    if GPU:TES.recompile_material(sh.obj)
    return sh.done()
def inset(tex0):
    # Replace the second, neon, segmented meter with a satin trim plate. The only
    # number left is the AHUD live register. The adjacent real lamp still toggles.
    path=FOLDER+'/M_FD_Insert'
    if AS.does_asset_exist(path):return load(path)
    sh=Shader.__new__(Shader);sh.obj=new(path,u.Material,u.MaterialFactoryNew());sh.n='Insert'
    pigment=sample(sh,tex0,-640,-310,'COLOR')
    sh.use(pigment,'BASE_COLOR','RGB')
    sh.use(sh.node('Constant',-370,110,r=.52),'ROUGHNESS')
    sh.use(sh.node('Constant',-370,280,r=.47),'METALLIC')
    return complete(sh)
def handheld(sheet,relief):
    # Uses author UVs so scratches travel with the handheld prop. The same finish
    # must never swim in screen space or on its way to the shoulder.
    sh=copy_shader('FieldKit',MAT+'/M_PS_Enamel')
    if not sh:return
    uv=sh.node('TextureCoordinate',-1980,2155,coordinate_index=0,u_tiling=.78,v_tiling=.78)
    tone=sample(sh,sheet,-1370,2356,uv=uv)
    d=sample(sh,relief,-1139,2774,'NORMAL',uv)
    c=formula(sh,'satin finish',"""
        float3 rgb=SourcePaint.rgb;
        float y=dot(rgb,float3(.239,.682,.079));
        float a=smoothstep(.22,.55,y);
        float clean=1.-smoothstep(.12,.40,max(rgb.b,rgb.r)-rgb.g);
        float3 body=lerp(rgb,y.xxx,.26)*float3(.916,.921,.93);
        body*=lerp(1.,.611,a*clean);
        body*=clamp(1.05-.47*Dust.r+.087*Dust.g,.54,1.095);
        body=lerp(body,float3(.187,.173,.142),saturate(Dust.b*1.42)*.57);
        return body + float3(.0026,.0025,.0023);
        """,dict(SourcePaint=old(sh,'BASE_COLOR'),Dust=(tone,'RGB')),(386,-370))
    rough=formula(sh,'worn phosphate',"""
        return clamp(.146+Surface*.762+(Dust.g-.466)*.332-.103*Dust.b,.246,.826);
        """,dict(Surface=old(sh,'ROUGHNESS'),Dust=(tone,'RGB')),(368,255),1)
    nm=formula(sh,'small dents',"""
        return normalize(float3(OriginN.xy+DetailN.xy*.818,max(.15,OriginN.z)));
        """,dict(OriginN=old(sh,'NORMAL'),DetailN=(d,'RGB')),(350,859))
    sh.use(c,'BASE_COLOR');sh.use(rough,'ROUGHNESS');sh.use(nm,'NORMAL')
    complete(sh)
    sh=copy_shader('Pump',MAT+'/M_PS_Flux')
    if sh:
        lamp=old(sh,'EMISSIVE_COLOR')
        sh.use(formula(sh,'inspection light',"""
            float li=dot(Lamp.rgb,float3(.21,.72,.07));
            return lerp(li.xxx*float3(.975,.956,.87),Lamp.rgb,.47)*.431;
            """,dict(Lamp=lamp),(454,-62)),'EMISSIVE_COLOR')
        complete(sh)
def terminal(name,source,texture,relief,survey,onfloor,crate):
    sh=copy_shader(name,source)
    if sh is None:return load(FOLDER+'/M_FD_'+name)
    world=sh.node('WorldPosition',-3415,2382)
    uv=formula(sh,'paint datum',"""
        float3 p=Point.xyz;
        float3 n=abs(cross(ddx(p),ddy(p)));
        float2 plane=(n.z>max(n.x,n.y))?p.xy:((n.x>n.y)?float2(p.y,-p.z):float2(p.x,-p.z));
        return plane/177.4 + float2(.827,.193);
        """,dict(Point=world),(-2344,2178),2)
    mark=sample(sh,texture,-1957,2348,uv=uv)
    grain=sample(sh,relief,-1963,2662,'NORMAL',uv)
    # The projected pattern is coherent across wall modules and floor plates.
    # Use a second, offset lookup for slow tone changes across long corridors.
    macro_uv=sh.mul(uv,.2526,-2076,3078)
    macro=sample(sh,texture,-1787,3176,uv=macro_uv)
    paint=old(sh,'BASE_COLOR');bump=old(sh,'NORMAL');rough=old(sh,'ROUGHNESS')
    assert paint and rough and bump,name
    args=dict(BaseCoat=paint,Micro=(mark,'RGB'),Macro=(macro,'RGB'),Point=world)
    finish="""
        float3 c=BaseCoat.rgb;
        float3 p=Point.xyz;
        float lightness=dot(c,float3(.221,.704,.075));
        float3 dry=lerp(c,lightness.xxx,DESAT);
        float damp=(Macro.r-.41)*.43+(Micro.r-.408)*.871;
        dry*=clamp(.984-damp,.49,1.256);
        float edge=saturate(Micro.b*1.81);
        float3 metal=float3(.235,.213,.181);
        float3 pigment=lerp(dry,metal,EDGEWEAR*edge);
        pigment*=lerp(1.,.814,smoothstep(.28,.62,lightness));
    """
    finish=finish.replace('DESAT','.096' if crate else '.151').replace('EDGEWEAR','.516' if crate else '.32')
    finish+="""
        // Low kick plates accumulate dirt. Avoid a uniform black band.
        float low=saturate(1.-(p.z-3.)/35.)*smoothstep(1.,8.,p.z);
        pigment*=1.-low*(.142+.241*Micro.g);
    """
    ra=dict(Surface=rough,Micro=(mark,'RGB'),Macro=(macro,'RGB'))
    linear="""
        float r=Surface*.83+.095+(Micro.g-.49)*.293+(Macro.g-.48)*.137;
        r-=Micro.b*.077;
    """
    if onfloor:
        st=formula(sh,'aisle origin',"""
            return (Point.xy+float2(9400.,2300.))/float2(9200.,4600.);
            """,dict(Point=world),(-2347,3511),2)
        ink=sample(sh,survey,-1865,3501,uv=st)
        args['MapData']=(ink,'RGB');ra.update(MapData=(ink,'RGB'),Point=world)
        finish+="""
            float foot=1.-smoothstep(3.,7.,p.z);
            float rubber=MapData.g*foot;
            float stencil=MapData.b*foot*smoothstep(.19,.52,Micro.g);
            float scum=saturate((Micro.r-.368)*1.81+Macro.b*.527)*foot;
            pigment=lerp(pigment,float3(.595,.376,.103),stencil*.82);
            pigment=lerp(pigment,float3(.024,.021,.016),rubber*.735);
            pigment+=float3(.018,.017,.013)*scum;
            pigment*=lerp(1.,MapData.r,foot*.92);
        """
        linear+="""
            r+= (MapData.g*.179 + .13*(1.-MapData.r) - .072*MapData.b-.023)*(1.-smoothstep(3.,7.,Point.z));
        """
    finish+="""
        return max(pigment,float3(.003,.0033,.0035));
    """
    linear+='return clamp(r,.205,.841);'
    col=formula(sh,'rolling stock' if crate else 'witness marks',finish,args,(582,-452))
    gloss=formula(sh,'surface scatter',linear,ra,(556,189),1)
    norm=formula(sh,'mill relief',"""
        return normalize(float3(OldN.xy+NewN.xy*1.59,max(.15,OldN.z)));
        """,dict(OldN=bump,NewN=(grain,'RGB')),(540,822))
    sh.use(col,'BASE_COLOR');sh.use(gloss,'ROUGHNESS');sh.use(norm,'NORMAL')
    emit=old(sh,'EMISSIVE_COLOR')
    if emit:sh.use(sh.mul(emit[0],.623,80,1349,emit[1]),'EMISSIVE_COLOR')
    return complete(sh)
def fabric():
    # The campaign-specific D17 suits alone. We retain decals and the faceplate
    # shader, increasing separation of the red weave, edging and graphite gaskets.
    allm={}
    for k in ('Under','Canvas','Dark','Thread','Cuff','Rust','Ash','Tape','Nickel'):
        sh=copy_shader(k,MAT+'/M_PS_'+k+'_D17')
        if sh:
            pigment=old(sh,'BASE_COLOR')
            if pigment:
                coat=formula(sh,'textile',"""
                    float3 c=ClothIn.rgb;
                    float y=dot(c,float3(.26,.66,.08));
                    float a=saturate((.343-y)*3.38);
                    float3 dry=lerp(c,float3(y*1.037,y,y*.933),.143);
                    return dry*(.942+a*.377)+float3(.0092,.0086,.0074)*a;
                """,dict(ClothIn=pigment),(580,-187))
                sh.use(coat,'BASE_COLOR')
            rough=old(sh,'ROUGHNESS')
            if rough and k not in ('Nickel','Cuff'):
                sh.use(formula(sh,'insulated cloth','return clamp(R*.88+.115,.346,.897);',dict(R=rough),(601,170),1),'ROUGHNESS')
            props(sh.obj,used_with_skeletal_mesh=True)
            complete(sh)
        allm['M_PS_'+k+'_D17']=load(FOLDER+'/M_FD_'+k)
    return allm
def run():
    assert W.name=='B5_Foundry' and E==W/'PolarShift_R4'
    AS.make_directory(FOLDER)
    sheet=import_sheet('Sheet');relief=import_sheet('MillN',True)
    survey=import_sheet('Berth');panel=import_sheet('Insert',mask=False)
    inset(panel);handheld(sheet,relief)
    x=fabric()
    result={}
    for key,src,floor,crate in [('Load',MAT+'/M_PS_Alloy',False,True),('Deck',MAT+'/M_PS_Alloy',True,False),
                ('Wall',MAT+'/M_PS_Alloy',False,False),('Clad',HULL,False,True),('Sill',HULL,True,False)]:
        result[key]=tag(terminal(key,src,sheet,relief,survey,floor,crate))
    return dict(surfaces=result,textiles=list(x.keys()),all=list(AS.list_assets(FOLDER)))

"""Dedicated plating shader. All hardware keeps its original swatch, exposed
edges, baked local occlusion and alert lights. Other maps are untouched.
The primary wavelength of the pattern is 4–8 m on hulls in the flight area.
"""
from ps_models import *
def coat():
    sh=Shader('PS_HullPaint');node=sh.node
    board=node('TextureCoordinate',-3640,-1511,coordinate_index=1)
    grain=node('TextureCoordinate',-3627,72,coordinate_index=0,u_tiling=.1445,v_tiling=.1445)
    wear=node('TextureCoordinate',-3641,813,coordinate_index=2)
    def sample(sampler,image,uv,x,y):
        a=node('TextureSample',x,y,sampler_type=sampler,texture=image)
        if uv:sh.input(uv,a,'UVs')
        return a
    def rank(a,y=0):
        n=node('Saturate',-1101,y);sh.input(a,n,'');return n
    def add(a,b,x,y,sa='',sb=''):
        t=node('Add',x,y)
        for val,pin,part in [(a,'A',sa),(b,'B',sb)]:
            if type(val) in (float,int): t.set_editor_property('const_'+pin.lower(),float(val))
            else:sh.input(val,t,pin,part)
        return t
    def lerp(a,b,w,x,y,sa='',sb='',st=''):
        t=node('LinearInterpolate',x,y)
        for val,pin,out in [(a,'A',sa),(b,'B',sb),(w,'Alpha',st)]:
            if type(val) in (float,int):t.set_editor_property('const_'+pin.lower(),float(val))
            else:sh.input(val,t,pin,out)
        return t
    def vec(c,x,y):return node('Constant3Vector',x,y,constant=u.LinearColor(*c,1.))
    def atlas(n,y):
        return sample(S.SAMPLERTYPE_MASKS if n=='ORM' else S.SAMPLERTYPE_COLOR,
            load(MAT+'/T_PS_Alloy_'+n),board,-3228,y)
    paint=atlas('BC',-1572);orm=atlas('ORM',-1213);emit=atlas('E',-820)
    # Mip-mapped masks are essential here. Rivet rows are well below one
    # screen pixel when the first formations appear over the terminator.
    abc=sample(S.SAMPLERTYPE_MASKS,load(MAT+'/T_PS_RVPlates_ABC'),grain,-3177,-374)
    normal=sample(S.SAMPLERTYPE_NORMAL,load(MAT+'/T_PS_RVPlates_N'),grain,-3186,182)
    metal=sample(S.SAMPLERTYPE_NORMAL,load(METAL+'N'),None,-3204,568)
    f=node('ComponentMask',-3254,1065,r=True,g=False,b=False,a=False);sh.input(wear,f,'')
    edge=sh.mul(f,.379,-2732,905)
    steel=vec((.319,.331,.348),-1212,-1770)
    wear0=rank(add(sh.mul(abc,.775,-2559,96,'B'),edge,-1943,-22),-22)
    plates=sh.mul(abc,1.221,-2651,-438,'R')
    ao=lerp(.53,1.,orm,-2658,-1122,st='R')
    color0=sh.mul(sh.mul(paint,plates,-2219,-1324,'RGB'),ao,-1783,-1321)
    sh.use(lerp(color0,steel,wear0,-573,-1251),'BASE_COLOR')
    sh.use(lerp(orm,.804,wear0,-597,-879,'B'),'METALLIC')
    sh.use(sh.mul(orm,rank(plates,-441),-520,-546,'R'),'AMBIENT_OCCLUSION')
    rough=add(lerp(orm,abc,.31,-2071,-704,'G','G'),.045,-1602,-633)
    sh.use(lerp(rough,.397,wear0,-515,-286),'ROUGHNESS')
    flat=vec((0.,0.,1.),-2522,903)
    comb=lerp(lerp(flat,normal,.742,-2140,396,'','RGB'),metal,.201,-1744,500,'','RGB')
    norm=node('Normalize',-1022,429);sh.input(comb,norm,'');sh.use(norm,'NORMAL')
    sh.use(sh.mul(emit,4.828,-615,769,'RGB'),'EMISSIVE_COLOR')
    return sh.done()
def run():
    texs={}
    for suf,profile in [('ABC','mask'),('N','normal')]:
        n='T_PS_RVPlates_'+suf
        t=tex(n,F,profile,MAT,True)
        props(t,mip_gen_settings=u.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP,
            filter=u.TextureFilter.TF_DEFAULT,lod_group=u.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if profile=='normal'else u.TextureGroup.TEXTUREGROUP_WORLD,
            address_x=u.TextureAddress.TA_WRAP,address_y=u.TextureAddress.TA_WRAP,
            srgb=False,never_stream=False)
        save(t);texs[n]=propertyset(t,'compression_settings mip_gen_settings srgb')
    mat=coat()
    teams=read(B/'Data/Geo/Models.json')
    fitted=[]
    for name,rec in teams.items():
        if not name.startswith('SM_PS_RV')or 'PS_Enamel' not in rec['slots']:continue
        mesh=load(MODELS+'/'+name,u.StaticMesh)
        for i,k in enumerate(get(mesh,'static_materials')):
            if str(get(k,'material_slot_name'))!='PS_Enamel':continue
            mesh.set_material(i,mat);save(mesh);fitted.append(name)
            assert mesh.get_material(i)==mat
    return dict(shader=mat.get_path_name(),textures=texs,models=fitted)


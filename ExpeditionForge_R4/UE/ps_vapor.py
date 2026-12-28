"""Flipbooks lit in scene-linear space. One time parameter, no dynamic allocation on impact."""
from ps_models import *
def flip(kind,grid=4):
    sh=Shader('PS_'+kind);n=sh.node
    props(sh.obj,blend_mode=u.BlendMode.BLEND_ADDITIVE,two_sided=True,shading_model=u.MaterialShadingModel.MSM_UNLIT,enable_responsive_aa=True)
    t=tex('T_PS_'+kind,B/'Art/Atmos','color',renew=ARG=='refresh')
    props(t,address_x=u.TextureAddress.TA_CLAMP,address_y=u.TextureAddress.TA_CLAMP,never_stream=True);save(t)
    sample=n('TextureSample',-1250,-151,texture=t,sampler_type=S.SAMPLERTYPE_COLOR)
    # The final cell is dark. Normalized age is clamped by the Blueprint.
    p=n('ScalarParameter',-2880,110,parameter_name='Phase',default_value=0.)
    p=sh.input(sh.mul(p,float(grid*grid)-.001,-2625,136),n('Floor',-2443,154),'')
    p=sh.mul(p,1./grid,-2222,151)
    u0=sh.input(p,n('Frac',-2029,79),'')
    v0=sh.mul(sh.input(p,n('Floor',-2038,293),''),1./grid,-1824,293)
    origin=n('AppendVector',-1611,78);sh.input(u0,origin,'A');sh.input(v0,origin,'B')
    uv=n('Add',-1425,-97);sh.input(sh.mul(n('TextureCoordinate',-2039,-169),1./grid,-1768,-169),uv,'A');sh.input(origin,uv,'B')
    sh.input(uv,sample,'UVs')
    tint=n('VectorParameter',-1235,226,parameter_name='FluxTint',default_value=u.LinearColor(1.,1.,1.,1.))
    power=n('ScalarParameter',-928,392,parameter_name='Power',default_value=1.75)
    out=sh.mul(sh.mul(sample,tint,-912,-37,'RGB'),power,-699,-6)
    stable=n('EyeAdaptationInverse',-464,-1)
    sh.input(out,stable,'')
    sh.use(stable,'EMISSIVE_COLOR');sh.use(n('Constant',-338,197,r=1.),'OPACITY')
    if GPU:TES.recompile_material(sh.obj)
    return sh.done()
def run():
    if ARG=='vacuum':return {k:flip(k,8).get_path_name()for k in ('Outgas','Shear')}
    return {k:flip(k).get_path_name() for k in ('Flash','Sparks','Vapor')}
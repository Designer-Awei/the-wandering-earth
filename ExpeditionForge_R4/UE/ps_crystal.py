"""Depth-faded ice fragments carried by the orbital scene, independent of pilot and camera."""
from ps_models import *
def build_shader():
    sh=Shader('PS_Rime');n=sh.node
    props(sh.obj,blend_mode=u.BlendMode.BLEND_ADDITIVE,two_sided=True,shading_model=u.MaterialShadingModel.MSM_UNLIT,enable_responsive_aa=True)
    def cut(a,factor,offset,x,y):
        z=n('Add',x+244,y,const_b=offset)
        sh.input(sh.mul(a,factor,x,y),z,'A')
        return sh.input(z,n('Saturate',x+462,y),'')
    z=n('PixelDepth',-1921,-390)
    near=cut(z,.007142857,-1.,-1710,-506)
    far=cut(z,-.00185185,2.4259,-1710,-208)
    depth=sh.mul(near,far,-996,-379)
    uv=n('TextureCoordinate',-1911,99)
    id0=sh.input(uv,n('ComponentMask',-1684,95,r=True,g=False,b=False,a=False),'')
    strength=sh.mul(id0,id0,-1336,32)
    gain=n('ScalarParameter',-1232,301,parameter_name='Albedo',default_value=.618)
    light=sh.mul(sh.mul(strength,gain,-922,94),n('Constant3Vector',-915,364,constant=u.LinearColor(.685,.835,1.,1.)),-618,70)
    stable=sh.input(light,n('EyeAdaptationInverse',-391,70),'')
    sh.use(stable,'EMISSIVE_COLOR');sh.use(depth,'OPACITY')
    TES.recompile_material(sh.obj)
    return sh.done()
def run():
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    m=build_shader()
    meta=read(B/'Data/Geo/Rime.json')
    s=static('SM_PS_Rime',meta,ARG=='refresh')
    return dict(material=m.get_path_name(),mesh=s,flakes=meta['flakes'])
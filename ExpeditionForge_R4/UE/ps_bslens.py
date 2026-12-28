"""Analytical transients in view-independent exposure units. No animated noise maps."""
from ps_models import *
from rockbed import formula
WAVE="""
float2 z=st*2.0-1.0;
float r=length(z);
float a=atan2(z.y,z.x);
float edge=1.0-smoothstep(.924,.995,r);
float f=saturate(clockIn);
float front=.085+.856*(1.0-pow(1.0-f,2.55));
float filaments=.58+.19*sin(a*13.0+3.45*f)+.13*cos(19.0*a-5.52*f)+.07*cos(35.0*a+6.8*f);
float warp=(.016*sin(7.*a+f*3.04)+.0085*sin(17.*a-.77)+.005*sin(41.*a+f*7.)+.012*sin(3.*a+.147))*f;
float d=r-front*(1.+warp);
float blur=.018+.039*f;
float skin=exp(-abs(d)/blur)*.53+exp(-abs(d)/.006)*.64;
float wake=exp(-abs(d+.092+.04*f)/(.065+.087*f))*.137;
float roll=.51+.25*cos(4.*a+f*4.)+.15*sin(2.*a-.94);
float chrom=exp(-abs(d-.013)/.025);
float3 rainbow=lerp(float3(.56,.77,1.),float3(.986,.962,.969),chrom);
return rainbow*(wake+skin*(.47+filaments))*edge*roll*pow(1.-f,1.39);
"""
SPIKE="""
float2 d=abs(st*2.-1.);
float r=length(d);
float f=saturate(clockIn);
float hot=exp(-r*(22.+f*20.))*1.7;
float glass=exp(-r*6.8)*.21;
float spikeLux=exp(-d.y*144.)*pow(saturate(1.-d.x),2.13)*.888;
float aura=exp(-d.y*27.)*pow(saturate(1.-d.x),4.27)*.223;
float echo=exp(-abs(d.x-.279)*23.-d.y*38.)*.21;
float3 chroma=lerp(float3(1.,.93,.831),float3(.39,.732,1.),saturate(r*6.1));
return (chroma*(spikeLux+aura+echo)+float3(1.,.972,.913)*(hot+glass))*pow(saturate(1.-f),2.65)*(1.-smoothstep(.82,.994,r));
"""
JET="""
float2 p=st*2.0-1.;
float a=atan2(p.y,p.x);
float f=saturate(clockIn);
float r=length(p);
float w=.875-.41*f;
float center=exp(-r*r*7.8/w)*.15;
float n=.711+.15*sin(21.*a+3.*f)+.077*cos(47.*a-3.*f)+.051*sin(109.*a);
float flare=pow(saturate(.59+.41*cos(a*5.0+.22)),6.);
float draw=.23+f*.61;
float tail=exp(-abs(r-draw*n*(.63+flare*.6))*(10.-f*5.1));
float cut=1.-smoothstep(.81,.99,r);
float3 life=lerp(float3(1.,.924,.844),float3(.914,.414,.143),saturate(r*2.+f*.41));
return life*(center+tail*(.6+flare*1.5)*n)*cut*pow(1.-f,2.14);
"""
def make(tag,code):
    name='PS_BS'+tag
    sh=Shader(name);n=sh.node
    props(sh.obj,blend_mode=u.BlendMode.BLEND_ADDITIVE,two_sided=True,shading_model=u.MaterialShadingModel.MSM_UNLIT,enable_responsive_aa=True)
    uv=n('TextureCoordinate',-1450,-325)
    t=n('ScalarParameter',-1450,59,parameter_name='Phase',default_value=0.)
    intensity=n('ScalarParameter',-432,394,parameter_name='Power',default_value=1.)
    dye=n('VectorParameter',-741,316,parameter_name='FluxTint',default_value=u.LinearColor(1.,1.,1.,1.))
    value=formula(sh,name,code,dict(st=uv,clockIn=t))
    stable=n('EyeAdaptationInverse',-142,-54)
    sh.input(sh.mul(sh.mul(value,dye,-461,-11),intensity,-292,-57),stable,'')
    sh.use(stable,'EMISSIVE_COLOR');sh.use(n('Constant',-86,248,r=1.),'OPACITY')
    if GPU:TES.recompile_material(sh.obj)
    return sh.done().get_path_name()
def run():return [make('Wave',WAVE),make('Spike',SPIKE),make('Jet',JET)]

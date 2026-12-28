"""World-space plasma optics for Station 07. No post-process changes or full-screen overlays."""
from ps_bslens import make
from ps_models import *
from rockbed import formula
# Phase is fed from the physical emitter, not wall time. All effects freeze with F1.
PRE=r"""
float2 p=st*2.-1.;
float r=length(p)+.00001;
float a=atan2(p.y,p.x+.000001);
float t=saturate(clockIn);
float border=1.-smoothstep(.895,.991,r);
"""
FIELD=PRE+r"""
// Thin field lines, magnetic bubbles and fast ion filaments folding in on the bore.
float f=smoothstep(.016,.936,t);
float draw=.72-.58*f;
float pulse=(.5+.5*cos(18.8495559*t));
float span=abs(r-draw);
float curve=a-1.37*t*t+1.154*log(.07+r);
float br=0.;
[unroll]for(int k=0;k<3;k++){
    float ph=curve+float(k)*2.0944;
    float dr=draw*(.75+.163*cos(ph*3.+2.*t)+.08*cos(ph*7.-7.*t));
    dr+=.013*sin(ph*19.+11.*t)+.007*sin(ph*47.-18.*t);
    float d=abs(r-dr);
    float taper=pow(saturate(.48+.519*sin(ph+6.*t*t)),3.);
    br+=taper*(exp(-d*180.)+exp(-d*35.)*.32);
}
float n=sin(27.*curve+sin(a*12.-7.*t)*3.11);
float bands=pow(saturate(.5+.5*n),14.)*(.51+.49*sin(21.*a+45.*t-13.*r));
float reach=exp(-abs(r-draw)*5.784);
float centre=exp(-r*(19.-6.*f));
float field=br*.69+bands*reach*.573+exp(-span*24.)*.091+reach*.059;
return (field*float3(.264,.657,1.14)+centre*float3(.921,1.,1.1)*(1.+3.7*f))
    *border*smoothstep(0.,.15,t)*(.56+.33*pulse+.36*f);
"""
SHOCK=PRE+r"""
// A leading Mach line and a displaced pressure recess with a fragmented outer boundary.
float f=1.-pow(saturate(1.-t),2.21);
float wave=.071+.871*f;
float l=.447+.23*sin(3.*a-2.91*t)+.157*cos(7.*a+t)+.133*sin(15.*a+3.7*t);
float q=.203+.04*cos(23.*a-f)+.107*sin(12.*a+1.1)+.034*cos(67.*a-f);
float rip=.017*sin(a*5.-t*4.)+.007*sin(a*21.+t*2.)+.004*sin(a*44.-1.15);
float d=r-wave*(1.+rip);
float s=.012+.009*t;
float edge=exp(-abs(d)*196.)*(.57+.94*l);
float shell=exp(-abs(d+s)/(s*1.84))*(.28+q);
float thin=exp(-abs(d-.024-.013*sin(8.*a))*236.)*saturate(l-.201);
float fan=exp(-abs(d+.143)/.094)*.22*(.25+l);
float air=(.224+.47*q)*pow(saturate(1.01-abs(d+.089)/.124),1.231);
float detail=pow(saturate(.5+.295*cos(a*189.+1.43)+.227*cos(223.*a-t)),3.5);
float3 warm=float3(.978,.959,1.0)*(edge+thin);
float3 cool=float3(.376,.692,1.)*(shell+fan*(.267+detail)+air);
return (warm+cool)*border*pow(1.-t,1.078)*(.414+.726*l);
"""
REFRACT=PRE+r"""
float f=1.-pow(saturate(1.-t),2.21);
float w=.071+.871*f;
float d=r-w*(1.+.017*sin(a*5.-t*4.)+.007*sin(a*21.+t*2.)+.004*sin(a*44.-1.15));
float pressure=exp(-abs(d+.013)*29.)-.575*exp(-abs(d+.107)*18.)-.24*exp(-abs(d-.013)*109.);
float2 bend=(p/r)*pressure*border*smoothstep(.0,.057,t)*pow(1.-t,1.014);
return float2(.0064,.01137)*bend*strength;
"""
GAS=PRE+r"""
// Advected layers of gas. Break the outline into superheated knots without white grain.
float2 q=p/(.386+.688*(1.-pow(1.-t,2.73)));
q+=.121*float2(sin(q.y*5.7+t*3.1),sin(q.x*4.23-t*2.2));
float2 coord=q*3.12+45.735;
float f=0.,am=.61;
[unroll]for(int j=0;j<5;j++){
    float2 cell=floor(coord);
    float2 off=frac(coord);
    off=off*off*(3.-2.*off);
    float4 seed=cell.x+cell.y*67.+float4(0.,1.,67.,68.);
    float4 v=frac(seed*.1031);
    v=v*(v+33.337);
    v=frac(v*(v+v));
    float b=lerp(lerp(v.x,v.y,off.x),lerp(v.z,v.w,off.x),off.y);
    f+=abs(b-.448)*am;
    coord=mul(float2x2(1.71,1.286,-1.286,1.71),coord)+float2(.617*t,-1.89*t)+13.38;
    am*=.514;
}
float swirl=.871+.139*sin(a*6.+r*4.8)+.064*sin(a*17.-t*7.)+.033*cos(a*35.+t*12.91);
float dist=length(q)/swirl;
float front=.227+.409*(1.-pow(1.-t,4.4));
float w=saturate((front-dist)*.832+.68-1.344*f-.376*t);
float ribs=pow(saturate(1.-abs(f-.253)*5.3),5.);
float gate=smoothstep(.053,.31,w)*(1.-smoothstep(.677,1.226,dist));
float white=smoothstep(.581,.96,w);
float orange=smoothstep(.18,.71,w);
float3 flame=lerp(float3(.473,.035,.005),float3(1.42,.432,.044),orange);
flame=lerp(flame,float3(2.46,1.72,.855),white);
flame+=float3(.467,.137,.013)*ribs*(1.-t);
float flash=exp(-r*5.7)*pow(1.-t,7.27);
return (flame*gate*w*pow(1.-t,1.114)+float3(1.,.892,.633)*flash*2.035)*border;
"""
EJECT=PRE+r"""
// Erupting molten spall, individual streak lengths and ballistic head/tail asymmetry.
float rad=0.;
[unroll]for(int k=0;k<3;k++){
  float bandId=36.+21.*float(k);
  float p0=(a/6.2831853+.501)*bandId+float(k)*3.32;
  float h0=floor(p0);
  float q0=frac(h0*.1031);
  q0*=q0+33.331;
  float u=frac(q0*(q0+q0));
  float v=frac(u*971.341);
  float j=frac(u*733.616);
  float d=abs(frac(p0)-(.119+.762*j))*r;
  float speed=.211+.78*u;
  float radius=(.141+.86*(1.-pow(1.-t,2.233)))*speed;
  float head=r-radius;
  float along=exp(-abs(head)*(head>0.?329.:17.+57.*v+56.*t));
  float plasma=exp(-abs(head)*(head>0.?88.:6.1+15.*v+7.*t));
  rad+=along*exp(-d*137.)*(.42+u)+plasma*exp(-d*57.)*.22;
}
float3 dye=lerp(float3(1.16,.817,.459),float3(.98,.181,.027),smoothstep(.037,.865,t));
return rad*dye*border*pow(1.-t,1.441);
"""
def lens():
    sh=Shader('PS_BSDensity');n=sh.node
    method=next(getattr(u.RefractionMode,v)for v in dir(u.RefractionMode) if '2D' in v.replace('_','') and 'OFFSET' in v)
    props(sh.obj,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,two_sided=True,
          shading_model=u.MaterialShadingModel.MSM_UNLIT,refraction_method=method,
          enable_responsive_aa=True)
    uv=n('TextureCoordinate',-1450,-325)
    t=n('ScalarParameter',-1450,59,parameter_name='Phase',default_value=0.)
    strength=n('ScalarParameter',-1450,247,parameter_name='Power',default_value=1.)
    value=formula(sh,'Density gradient',REFRACT,dict(st=uv,clockIn=t,strength=strength),2)
    sh.use(value,'REFRACTION')
    sh.use(n('Constant',-87,173,r=.0003),'OPACITY')
    if GPU:TES.recompile_material(sh.obj)
    return sh.done().get_path_name()
def run():
    assert E==B/'Apogee/Stage/PolarShift_R4'
    result={k:make(k,code)for k,code in [('Inductor',FIELD),('Shell',SHOCK),('Plasma',GAS),('Spray',EJECT)]}
    result['Density']=lens()
    return result

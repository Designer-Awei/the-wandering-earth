"""Photometric crown and bounded storm volume over the reaction well."""
from ue_assets import *
from ue_sleet import planes
from ue_fx import sample
STORM="""
struct AirColumn {
    float noise3(Texture2D map,SamplerState filt,float3 p) {
        float3 i=floor(p);
        float3 f=frac(p);
        f=f*f*(3.-2.*f);
        float2 uv=(i.xy+float2(37.,17.)*i.z+f.xy+.5)/256.;
        float2 t=Texture2DSampleLevel(map,filt,uv,0.).rg;
        return lerp(t.r,t.g,f.z);
    }
    float mass(Texture2D map,SamplerState filt,float3 p,float clock) {
        float r=length(p.xy);
        float2 wind=float2(.036,-.11)*clock;
        float v=1.22*exp(-r*.0071)+.00019*clock;
        float2 flow=float2(p.x*cos(v)+p.y*sin(v),p.y*cos(v)-p.x*sin(v));
        float3 q=float3(flow*float2(.009,.0123)+wind*.086,p.z*.0231);
        float swell=noise3(map,filt,q+float3(19.091,49.44,-.529));
        float whorl=noise3(map,filt,q*2.484+float3(wind*.19,4.853));
        float ice=1.-abs(whorl*2.-1.);
        float height=156.3+min(109.,r*.48)+swell*19.+.24*p.y;
        float base=1.-abs((p.z-height)/(.168*r+32.));
        float value=.42*base+.78*swell+.187*ice-.673;
        float wall=smoothstep(354.,219.,r);
        float sky=smoothstep(116.,145.,p.z)*smoothstep(368.,294.,p.z);
        return value*wall*sky*lerp(.024,1.,smoothstep(7.,35.,r));
    }
};
AirColumn fluid;
float3 d=-normalize(Ray);
float3 cam=(Camera-Anchor)*.01;
cam.z+=242.;
float3 inv=sign(d+1.e-6)/max(abs(d),.00001);
float3 a=(float3(-362.,-362.,116.)-cam)*inv;
float3 b=(float3(362.,362.,368.)-cam)*inv;
float3 tin=min(a,b),tout=max(a,b);
float begin=max(0.,max(tin.z,max(tin.x,tin.y)));
float finish=min(tout.z,min(tout.x,tout.y));
float screenW=mul(float4(d,0.),ResolvedView.TranslatedWorldToClip).w;
finish=min(finish,Z*.01/max(.09,screenW));
if(finish<=begin)return float4(0.,0.,0.,0.);
float3 sun=normalize(float3(.85,-.387,.411));
float forward=pow(saturate(dot(sun,d)),8.);
float t=Time*.27;
float stepSize=clamp((finish-begin)*.0294,.17,17.);
float3 scatter=0.;
float transmission=1.;
float jitter=frac(52.982*frac(dot(floor(Frag.xy*float2(3311.,1881.)),float2(.06711056,.00583715))));
float at=begin+(.342+.311*jitter)*stepSize;
[loop] for (int k=0;k<46;++k) {
    if(at>=finish||transmission<.014) break;
    float3 p=cam+d*at;
    float r=length(p.xy);
    float f=fluid.mass(Weather,WeatherSampler,p,t);
    [branch] if(f>.001) {
        float n=fluid.noise3(Weather,WeatherSampler,p*float3(.044,.061,.103)+float3(.1,t*.146,-.033*t));
        float f2=saturate(f*3.34-saturate(1.-n)*.296);
        float q=fluid.mass(Weather,WeatherSampler,p+sun*19.4,t);
        float q2=fluid.mass(Weather,WeatherSampler,p+sun*73.4,t);
        float direct=exp(-max(.0,q)*5.37-max(.0,q2)*7.73);
        float rim=pow(saturate(1.-f2),3.327)*direct;
        float electrical=exp(-.021*r)*exp(-abs(p.z-219.)*.0036);
        float3 shadow=float3(.011,.022,.038)*(.86+.693*n+.181*forward);
        float3 high=float3(.494,.608,.819)*(.193+.198*forward);
        float3 vapor=shadow+high*direct+float3(.492,.411,.314)*(.19+.583*forward)*rim;
        float3 glow=float3(.066,.352,.693)*electrical*Power*(.372+1.13*direct+.431*n);
        float opacity=1.-exp(-f2*stepSize*.06691*Density);
        scatter+=transmission*(vapor+glow)*opacity;
        transmission*=1.-opacity;
    }
    at+=stepSize;
}
return float4(scatter/max(.0001,1.-transmission),saturate(1.-transmission));
"""
def storm(tx):
    s=Shader('Overcast','TRANSLUCENT',unlit=True)
    s.a.set_editor_property('disable_depth_test',True)
    noise=s.node('TextureObjectParameter',(-1376,-788),texture=tx['T_LFT_Cellular_Mask.png'],parameter_name='Lattice',sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    march=s.calc(STORM,dict(Ray=s.node('CameraVectorWS'),Camera=s.node('CameraPositionWS'),Anchor=s.node('ObjectPositionWS'),
                 Z=s.node('SceneDepth'),Frag=s.node('ScreenPosition'),Weather=noise,Time=s.clock(),Power=s.f('Load',1.),
                 Density=s.f('Density',.87)),4,(-674,71),'Vortex | transmission and in-scatter')
    return planes(s,march,(-273,-64))

def exhaust(kind,tx):
    s=Shader(kind,mode='ADDITIVE',unlit=True,two=True)
    st=s.node('TextureCoordinate',(-2356,-559))
    clock=s.clock((-2577,313))
    w=s.calc("""
float v=ST.y;
float u=ST.x*6.;
float curl=.063*sin(39.*v+18.8496*ST.x-T*.17)+.024*cos(18.8496*ST.x+23.*v);
return float2(u+curl+.014*T,v*1.613+T*.162);""",dict(ST=st,T=clock),2,(-1837,-576))
    p=s.calc("""
float w=sin(15.*ST.y+T*.381);
return float2(ST.x*21.+.103*w+.013*T,ST.y*2.317+T*.273);""",dict(ST=st,T=clock),2,(-1793,-315))
    c=sample(s,tx['T_SH_Field.png'],w,'Field','MASKS',(-1492,-535))
    m=sample(s,tx['T_ICE_Field.png'],p,'Granule','MASKS',(-1481,-257))
    gain=1. if kind=='Airglow' else 0.
    e=s.calc("""
float d=saturate(abs(dot(normalize(N),normalize(V))));
float a=saturate((1.-UV.y)*1.014);
float z=UV.y;
float strip=sin(UV.x*113.09734+5.*Fog.b-.632*Grain.r+17.*a);
float filaments=pow(saturate(.23*strip+.514*Grain.b+.571*Fog.r+.23*Fog.g),3.);
float strand=.26+.739*filaments+.931*Fog.b;
float fade=1.-smoothstep( .382,.832,a);
float edge=pow(d,3.19+Grain.r*2.29);
float flare=exp(-13.7*a);
float neck=exp(-abs(a-.136)*10.5)*(.147+.977*strand);
float core=pow(d,9.7)*(.649+Fog.g*.489);
float flicker=1.+.076*sin(T*2.179+UV.y*26.);
float3 light=float3(.069,.566,1.28);
float3 hot=float3(1.077,2.694,4.711);
float3 center=core*(hot*(1.38+.677*filaments)+light*strand);
float3 surface=light*(edge*(.526+strand*.829+filaments*1.446))*(.771+neck*.419);
float3 halo=float3(.084,.303,.593)*pow(d,3.739)*(.311+strand*.47+neck*.166);
float3 blue=lerp(surface+center,halo,Sheath)*(1.035+flare*1.319);
return max(0.,blue*fade*Power*flicker);
""",dict(N=s.node('PixelNormalWS'),V=s.node('CameraVectorWS'),Fog=c,Grain=m,UV=st,
           Power=s.f('Load',1.),T=clock,Sheath=s.f('Sheath',gain)),3,(-468,-182),'Confinement, ion filaments and halo')
    s.output(e,'EMISSIVE_COLOR')
    s.output(s.f('Gain',.947 if not gain else .719),'OPACITY')
    return s.finish()

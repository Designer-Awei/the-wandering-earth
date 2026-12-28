"""The observation window seen from the actual UE camera.
Measure coverage on the sun disc. It must disappear behind a strut, head or the wall.
"""
from ue_assets import *
from ue_flight import connected,param
from ue_fx import sample
def lens(tx):
    s=Shader('TransitGlass',unlit=True)
    s.a.set_editor_property('material_domain',u.MaterialDomain.MD_POST_PROCESS)
    s.a.set_editor_property('blendable_location',u.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING)
    h=connected(s,'Height',s.f('Height',.032),(-2552,-873))
    projected=s.calc("""
float3 dir=normalize(lerp(float3(.998,.05,.116),float3(.952,.344,.149-.15*H),smoothstep(.074,.598,H)));
float4 position=mul(float4(dir,0.),ResolvedView.TranslatedWorldToClip);
float2 center=.5+.5*float2(1.,-1.)*position.xy/max(.004,position.w);
return float3(center,position.w);
""",dict(H=h),3,(-2001,-667),'World sun through the current FOV')
    uv=s.calc('return P.xy;',dict(P=s.node('ScreenPosition',(-1591,961))),2,(-1247,919))
    def scene(x,y,coord=None):
        data=s.node('SceneTexture',(x,y),scene_texture_id=u.SceneTextureId.PPI_POST_PROCESS_INPUT0)
        if coord:s.link(coord,data,'UVs')
        return data
    taps={}
    for i,(du,dv) in enumerate(((0.,0.),(.004,.002),(-.004,-.002),(.001,-.007),(-.001,.007))):
        c=s.calc(f'return clamp(P.xy+float2({du},{dv}),.002,.998);',dict(P=projected),2,(-1451,-841+i*302),'Solar pupil')
        taps['T'+str(i)]=scene(-1047,-871+i*301,c)
    obj=dict(UV=uv,Scene=scene(-817,782),Pupil=projected,Extent=s.node('ViewSize'),H=h,
             Weight=s.f('Gain',1.),Mist=param(s,'ThroughCloud'),
             Noise=sample(s,tx['T_SH_Field.png'],uv,'Field','MASKS',(-912,1081)))
    obj.update(taps)
    s.output(s.calc("""
float2 center=Pupil.xy;
float2 border=.5-abs(center-.5);
float inFrame=smoothstep(.09,.56,Pupil.z)*smoothstep(-.021,.074,min(border.x,border.y));
float3 luminance=float3(.244,.657,.099);
float3 measured=(T0.rgb*2.+T1.rgb+T2.rgb+T3.rgb+T4.rgb)/6.;
float ratio=dot(luminance,measured);
float source=smoothstep(.468,.932,ratio);
float aperture=inFrame*source*Weight*(1.-.928*Mist);
float2 aspect=float2(1.,Extent.y/max(1.,Extent.x));
float2 p=(UV-center)*aspect;
float2 focus=(.5-center)*aspect;
float3 col=max(.0,Scene.rgb);
float r=length(p);
float space=smoothstep(.15,.59,H);
float3 arc=lerp(float3(1.,.633,.286),float3(.911,.962,1.0),space);
float haze=.633+.227*Noise.g+.138*Noise.b;
float hot=exp(-15.21*r);
float kern=.147*hot+.085*exp(-5.479*r)+.028*exp(-2.667*r);
float2 streak=exp(-abs(p.y)*float2(725.,118.))*exp(-abs(p.x)*float2(11.155,19.271));
float3 flare=kern*arc*haze+(.069*streak.x+.017*streak.y)*float3(.216,.528,.842);
float3 ghost=0.;
[unroll]for(int j=0;j<4;++j){
    float t=float(j);
    float width=(.011+.032*frac(t*2.733+.12));
    float ca=1.444+.493*t+.211*frac(t*7.64);
    float2 delta=p-ca*focus;
    float d=length(delta)/width;
    float edge=exp(-16.7*abs(d-.914));
    float amp=.32*(1.-smoothstep(.19,1.,d))+.28*edge;
    float3 wax=lerp(float3(.47,.911,.892),float3(.914,.651,.211),frac(t*.677));
    ghost+=amp*wax;
}
flare+=ghost*.043*saturate(length(focus)*7.);
float3 soft=col*(1.-smoothstep(.04,.77,col)*.053);
float3 mixColor=soft+aperture*flare*(1.-.569*saturate(col));
float brightness=dot(mixColor,luminance);
float shade=1.-smoothstep(.0,.134,brightness);
float3 toe=lerp(float3(.004,.006,.011),float3(.002,.004,.009),space)*shade;
float3 grade=lerp(mixColor,brightness.xxx,.058);
grade*=lerp(float3(.958,1.017,1.041),float3(1.033,1.004,.982),smoothstep(.008,.555,brightness));
return saturate(grade+toe);
""",obj,3,(-531,7),'Variable optical response to the visible disc'),'EMISSIVE_COLOR')
    return s.finish()

def mount(volume):
    pp=volume.get_editor_property('settings')
    item=u.WeightedBlendable()
    item.set_editor_properties(dict(weight=1.,object=load(MAT+'/MI_TransitGlass')))
    bag=u.WeightedBlendables()
    bag.set_editor_property('array',[item])
    pp.set_editor_property('weighted_blendables',bag)
    volume.set_editor_property('settings',pp)

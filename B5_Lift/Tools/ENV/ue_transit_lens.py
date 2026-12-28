"""The observation window seen from the actual UE camera.
Measure coverage on the sun disc. It must disappear behind a strut, head or the wall.
"""
from math import cos,sin,sqrt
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
    # The pupil controls the narrow streak. Integrate the much wider
    # atmospheric halo separately. A cable can occlude the solar disc
    # without switching the light from the entire surrounding sky off.
    extent=s.node('ViewSize',(-2389,1431))
    taps={}
    disc=((0.,0.),(.004,.002),(-.004,-.002),(.001,-.007),(-.001,.007))
    for i,(du,dv) in enumerate(disc):
        c=s.calc(f'return clamp(P.xy+float2({du},{dv}),.002,.998);',dict(P=projected),2,(-1451,-841+i*302),'Solar pupil')
        taps['T'+str(i)]=scene(-1047,-871+i*301,c)
    # Equal-area spiral, in screen-width units. Orientations do not change
    # with time or temporal jitter. The angular veil contracts above the air.
    radius=s.calc("""
float r=lerp(.049,.013,smoothstep(.477,.723,H));
return r*float2(1.,Extent.x/max(1.,Extent.y));
""",dict(Extent=extent,H=h),2,(-1956,2290),'Angular footprint of scattered sunlight')
    ring={}
    sample_count=24
    for i in range(sample_count):
        a=(i+.23)*2.39996323
        r=sqrt((i+.5)/sample_count)
        offset=f'float2({r*cos(a):.8f},{r*sin(a):.8f})'
        y=1345+i*266
        c=s.calc(f'return clamp(P.xy+Scale*{offset},.002,.998);',dict(P=projected,Scale=radius),2,(-1485,y),'Fixed solar aureole sample')
        ring['A'+str(i)]=scene(-1059,y,c)
    coverage='+'.join('smoothstep(.233,.883,dot(lum,'+k+'.rgb))' for k in ring)
    halo=s.calc('float3 lum=float3(.244,.657,.099);return ('+coverage+')/'+str(sample_count)+'.;',
                ring,1,(-844,1973),'Average the visible sky over a finite solid angle')
    obj=dict(UV=uv,Scene=scene(-817,782),Pupil=projected,Extent=extent,H=h,Surround=halo,
             Weight=s.f('Gain',1.),Mist=param(s,'ThroughCloud'),
             Noise=sample(s,tx['T_SH_Field.png'],uv,'Field','MASKS',(-912,1081)))
    obj.update(taps)
    s.output(s.calc("""
float2 center=Pupil.xy;
float2 border=.5-abs(center-.5);
float inFrame=smoothstep(.09,.56,Pupil.z)*smoothstep(-.021,.074,min(border.x,border.y));
float3 luminance=float3(.244,.657,.099);
float3 measured=(T0.rgb+T1.rgb+T2.rgb+T3.rgb+T4.rgb)*.2;
float ratio=dot(luminance,measured);
float direct=smoothstep(.211,.914,ratio);
float high=smoothstep(.477,.723,H);
float aureole=lerp(Surround,saturate(1.11*Surround+.14*direct),high);
float aperture=inFrame*Weight*(1.-.928*Mist)*(1.-.59*smoothstep(.441,.803,H));
float2 aspect=float2(1.,Extent.y/max(1.,Extent.x));
float2 p=(UV-center)*aspect;
float2 focus=(.5-center)*aspect;
float3 col=max(.0,Scene.rgb);
float r=length(p);
float space=smoothstep(.15,.59,H);
float3 arc=lerp(float3(1.,.633,.286),float3(.911,.962,1.0),space);
float haze=.633+.227*Noise.g+.138*Noise.b;
float hot=exp(-15.21*r);
float kern=.147*hot*lerp(aureole,direct,.166+.308*high)
          +(.085*exp(-5.479*r)+.028*exp(-2.667*r))*aureole;
float2 streak=exp(-abs(p.y)*float2(725.,118.))*exp(-abs(p.x)*float2(11.155,19.271));
float3 flare=kern*arc*haze+direct*(.069*streak.x+.017*streak.y)*float3(.216,.528,.842);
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
flare+=ghost*lerp(aureole,direct,.35)*.043*saturate(length(focus)*7.);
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

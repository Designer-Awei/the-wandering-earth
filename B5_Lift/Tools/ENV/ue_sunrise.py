"""Local machinery vapour and engine wakes. Planetary weather is in ue_cloud."""
from ue_assets import *
from ue_fx import sample
from ue_flight import connected

def trail(tx):
    from ue_flight import param
    s=Shader('Fibre','TRANSLUCENT',unlit=True,two=False)
    s.a.set_editor_property('translucency_pass',u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
    t=connected(s,'Seconds',s.f('Preheat',0.),(-2127,421))
    st=s.node('TextureCoordinate',(-1937,57))
    pick=s.f('Trace',0.)
    strength=s.f('Diffuse',.3)
    history={}
    for flight in range(2):
        for k in range(1,4):
            loc=-1281+760*(k-1)
            inputs={axis:param(s,f'Scout{flight}_{k}{axis}',(-3512+886*flight,loc+215*j))
                    for j,axis in enumerate('XYZ')}
            history[f'S{flight}P{k}']=s.calc('return float3(X,Y,Z);',inputs,3,(-3158+886*flight,loc))
    s.output(s.calc("""
float x=saturate(UV.x);
float a=x*3.;
float b=saturate(Which-1.);
float3 p1=lerp(S0P1,S1P1,b);
float3 p2=lerp(S0P2,S1P2,b);
float3 p3=lerp(S0P3,S1P3,b);
float3 spline=a*(.5*(a-2.)*(a-3.)*p1-.5*(a-1.)*(a-3.)*p2+(a-1.)*(a-2.)*p3/6.);
float2 vortex=float2(sin(x*19.+x*7.11+T*.791),sin(x*32.+1.937-T*.612));
float radius=.746+5.71*pow(x,1.06)+.138*sin(187.*x)*exp(-13.*x);
float hot=step(.20,Kind);
float plumeSize=lerp(1.624,lerp(1.18,1.37,b),saturate(Which));
float pinch=hot*(.194+.237*smoothstep(.006,.154,x))*(1.-smoothstep(.246,.613,x));
float3 throat=Axis*(-pinch*plumeSize*radius+.032*sin(x*189.+T*17.)*exp(-21.*x));
return 100.*(saturate(Which)*spline+float3(vortex*x*x*2.37,0.)+throat);
""",dict(UV=st,Which=pick,T=t,Kind=strength,Axis=s.node('VertexNormalWS'),**history),3,(-816,1114),'Position history of both plumes / 1.335 seconds'),'WORLD_POSITION_OFFSET')
    noise=s.node('TextureObject',(-1478,-804),texture=tx['Convection3D'],sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    args=dict(AbsHeight=param(s,'Travel'),UV=st,N=s.node('PixelNormalWS'),View=s.node('CameraVectorWS'),T=t,
              Which=pick,Power=s.f('Power',4.),Diffuse=strength,Vapor=noise,
              Wake=connected(s,'Wake',s.f('Wake',1.),(-1548,1802)))
    plume=s.calc("""
float x=saturate(UV.x);
float r=UV.y*6.283185;
float3 pos=float3(cos(r)*.172,sin(r)*.172,x*4.36-T*1.721);
float4 v=Vapor.SampleLevel(VaporSampler,pos,.64);
float4 f=Vapor.SampleLevel(VaporSampler,pos*2.76-v.arg*.18,.75);
float raw=dot(v.rgb-.5,float3(.627,.736,.379))+.401*(f.r-.5);
float nozzle=step(.20,Diffuse);
float edge=saturate(abs(dot(normalize(View),normalize(N))));
float gradient=smoothstep(.011,.995,edge);
float impulse=exp(-x*25.8)*(.791+.271*cos(284.*x+T*12.6)+.65*raw);
float exhaust=exp(-x*7.3);
float fade=1.-smoothstep(.41,.984,x);
float steam=saturate(.51+1.147*raw+.217*(f.g-.5))*gradient*fade;
float tail=saturate(.151+.561*steam+.144*exhaust);
float start=lerp(2.089,lerp(5.46,6.31,saturate(Which-1.)),saturate(Which));
float alpha=smoothstep(start,start+.57,T)*(1.-smoothstep(.0,1.,(x*1.335-(T-start))+.87));
alpha*=lerp(Wake,1.-smoothstep(12.07,13.631,T),saturate(Which));
// Only the two fast courier plumes carry these short pressure cells.
float jet=nozzle*saturate(Which);
float diamonds=.76+.24*cos(361.*x-1.92*raw);
float jetCore=exp(-x*18.3)*diamonds;
float flame=nozzle*(.013+.987*gradient*gradient)*impulse*lerp(1.,.61*jetCore,jet);
float3 light=lerp(float3(.764,1.083,1.634),float3(2.522,1.319,.598),saturate(x*23.61));
float3 fog=lerp(float3(.331,.207,.251),float3(1.654,1.057,.591),saturate(.41+v.r*.6+.67*raw));
float3 shade=fog*(.52+.886*steam)+nozzle*exhaust*float3(1.793,.716,.288);
shade*=lerp(1.,(.62+.36*steam)*(.66+.34*exp(-x*11.)),jet);
float3 incandescence=light*Power*flame*(.796+4.36*exp(-x*71.));
float cover=saturate(pow(gradient,1.24)*tail*(.517+nozzle*.512)+flame*.879)*fade;
alpha*=1.-smoothstep(.041,.497,x)*(1.-smoothstep(171.,299.,AbsHeight));
alpha*=lerp(1.,smoothstep(7.94,9.245,T),saturate(Which));
return float4(shade+incandescence/max(.075,cover),alpha*cover);
""",args,4,(-754,-138),'Jet cores, heated turbulent mixing and cooling condensation')
    return scattering(s,plume)

# Small bounded volumes are cheaper than running more density tests on the
# full-screen cloud pass. The emitter is (-13,-31) from the box centre on YZ.
STEAM="""
struct SnowMist {
    float field(Texture3D values,SamplerState smp,float3 p,float t,float seed) {
        float h=saturate(p.z/62.);
        float3 q=(p-float3(0,t*3.171,t*4.24))*.0186+float3(.721,.386,.291)*seed;
        float4 flow=values.SampleLevel(smp,q,.21);
        float2 adv=p.xy-float2(1.35*sin(6.*h+seed)*h,34.*h*h+.26*p.z);
        adv+=(flow.ar-.5)*(3.1+h*12.1);
        float width=2.414+13.6*pow(h,.836);
        float radial=length(adv*float2(1.,1.-.321*h))/width;
        if(radial>1.71)return 0.;
        float4 billow=values.SampleLevel(smp,q*2.761+.16*flow.gra,.87);
        float4 foam=values.SampleLevel(smp,q*9.671+.19*billow.gar,1.38);
        float turbulent=dot(flow.rgb-.5,float3(.67,.32,.34))+dot(billow.rgb-.5,float3(.61,.32,.31))
                       +.276*(foam.r-.5)+.134*(foam.g-.50);
        float density=saturate(1.14-1.173*radial+turbulent*(.881+1.232*h));
        float falloff=smoothstep(-.47,1.348,p.z)*(1.-smoothstep(.36,.933,h));
        return density*falloff*exp(-2.239*h);
    }
};
SnowMist mist;
float3 d=-normalize(Eye.xyz);
float3 halfbox=float3(24.,39.,32.);
float3 origin=(Observer.xyz-Centre.xyz)*.01;
float3 rcpD=rcp(d+float3(.0000001,.0000001,.0000001));
float3 t1=(-halfbox-origin)*rcpD;
float3 t2=(halfbox-origin)*rcpD;
float3 tn=min(t1,t2),tf=max(t1,t2);
float4 clipd=mul(float4(d,0.),ResolvedView.TranslatedWorldToClip);
float nearT=max(0.,max(tn.x,max(tn.y,tn.z)));
float farT=min(SceneZ*.01/max(.184,clipd.w),min(tf.x,min(tf.y,tf.z)));
if(farT<=nearT)return 0.;
float seed=frac(.0023255*Centre.x+.0007243*Centre.y);
float ds=(farT-nearT)/43.;
float t=nearT+ds*.5;
float3 lightDir=normalize(float3(1.,.062,.167));
float forward=saturate(dot(d,lightDir));
float3 rim=float3(1.632,1.123,.67)*(.221+.974*pow(forward,7.)+1.046*pow(forward,105.));
float trans=1.;
float3 sum=0.;
[loop] for(int i=0;i<43;i++){
    float3 pos=origin+t*d;
    float3 p=pos+float3(0.,13.,31.);
    float dens=mist.field(Values,ValuesSampler,p,Clock,seed);
    if(dens>.005){
        float3 cut=smoothstep(float3(0.,0.,0.),float3(4.,6.,4.),halfbox-abs(pos));
        float lit=mist.field(Values,ValuesSampler,p+lightDir*4.343,Clock,seed);
        float attenuation=1.-exp(-.238*dens*ds*cut.x*cut.y*cut.z);
        float3 color=float3(.146,.176,.227)*(.721+.452*saturate(p.z*.12))+rim*exp(-2.962*lit);
        sum+=color*(trans*attenuation);
        trans*=1.-attenuation;
        if(trans<.038)break;
    }
    t+=ds;
}
return float4(sum/max(.0001,1.-trans),(1.-trans)*.91*(1.-smoothstep(857.,1280.,nearT)));
"""
def steam(tx):
    s=Shader('BoilerPlume','TRANSLUCENT',unlit=True,two=False)
    noise=s.node('TextureObject',(-1427,-942),texture=tx['Convection3D'],sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    s.a.set_editor_property('translucency_pass',u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
    args=dict(Eye=s.node('CameraVectorWS'),SceneZ=s.node('SceneDepth'),Observer=s.node('CameraPositionWS'),Centre=s.node('ObjectPositionWS'),Clock=connected(s,'Seconds',s.clock()),Values=noise)
    march=s.calc(STEAM,args,4,(-812,117),'Evaporator / scene-depth and self-shadowing')
    return scattering(s,march)

def scattering(s,march):
    color=s.node('ComponentMask',(-354,11),r=True,g=True,b=True,a=False)
    opacity=s.node('ComponentMask',(-336,283),r=False,g=False,b=False,a=True)
    s.link(march,color,'');s.link(march,opacity,'')
    s.output(color,'EMISSIVE_COLOR');s.output(opacity,'OPACITY')
    return s.finish()

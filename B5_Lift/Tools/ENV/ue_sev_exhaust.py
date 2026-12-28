"""Local metres in the paired launch streams. Only the eight optical envelopes are drawn."""
from sev_route import JET, RX

# UV selects the nozzle directly, so the integrals remain independent at
# intersections. Depth in metres truncates them against the pad and relays.
FIRE = """
if (Throttle <= .002) return 0.;
float j=floor(.5*UV.x+.05);
float3 base=float3((j<4.?-1.:1.)*@RX@, (fmod(j,4.)<2.?1.:-1.)*
                   (@JET@+(fmod(j,2.)-.5)*1.16),25.);
float3 c=((Cam-Pivot)*.01-base)*float3(1,1,-1);
float3 d=normalize(Eye)*float3(-1,-1,1);
float a=max(dot(d.xy,d.xy),.000001);
float crossT=-dot(c.xy,d.xy)/a;
float off=clamp(c.z+d.z*crossT,0.,50.);
float stretch=.044+.956*pow(Throttle,.644);
float endZ=50.*stretch;
float rad=.49+off*.076+.955*(1.-exp(-off*.3876));
float width=rad*rsqrt(a);
float4 clipRay=mul(float4(d.xy,-d.z,0.),ResolvedView.TranslatedWorldToClip);
float last=Depth*.01/max(.046,clipRay.w);
float invZ=(d.z<0.?-1.:1.)/max(.00001,abs(d.z));
float2 box=(float2(0.,endZ)-c.z)*invZ;
// Integrate through the convex gas boundary, including the view up its axis.
float lo=max(0.,min(box.x,box.y));
float hi=min(last,max(box.x,box.y));
if(a>.044){lo=max(lo,crossT-width*1.204);hi=min(hi,crossT+width*1.204);}
if(lo>=hi)return 0.;
float jetPhase=Sec*(1.74+.071*sin(j*3.86))+.178*j;
float burn=Throttle*(.94+.056*sin(Sec*21.21+2.351*j));
float vacuum=smoothstep(5.92,14.08,Sec);
float3 stream=lerp(float3(1.,.431,.114),float3(.448,.662,.771),vacuum);
float3 aura=lerp(float3(1.,.139,.019),float3(1.,.35,.087),vacuum);
float3 glint=float3(1.,.833,.592);
float3 sum=0.;
float ds=(hi-lo)/12.;
float mip=clamp(log2(ds*5.8),.0,2.15);
[loop] for(int k=0;k<12;++k){
    float3 p=c+d*(lo+(float(k)+.5)*ds);
    float z=max(.0,p.z);
    float u=z/stretch;
    float bell=.457+z*.06962+.916*(1.-exp(-z*.3876));
    float radius=length(p.xy);
    if(radius>=bell || u>50.) continue;
    float3 xyz=float3(p.xy*.168,z*.047-jetPhase*.51)+float3(.651*j,.417*j,.391);
    float4 m=Noise.SampleLevel(NoiseSampler,xyz,mip);
    float4 f=Noise.SampleLevel(NoiseSampler,xyz*2.587+m.arg*.163+jetPhase*float3(.012,-.023,.224),mip+1.);
    float plume=smoothstep(.24,5.3,u);
    float irregular=dot(m.agr-.5,float3(.71,1.09,.416))+dot(f.bga-.5,float3(.64,.593,.33));
    float2 wobble=plume*((m.ag-.5)*.394+(f.rg-.5)*.155);
    float r=length(p.xy/bell+wobble);
    float shear=saturate(.476+irregular*1.27+.088*plume);
    float disk=.5+.5*cos(5.15*u/(1.+.085*u)-.84+.362*irregular+1.94*r);
    float hotRadius=(.34-.086*disk+.094*shear+.023*u)/bell;
    float coreR=r/max(.091,hotRadius);
    float core=exp2(-1.78*coreR*coreR)*(1.-smoothstep(.57,1.54,coreR));
    float boundary=saturate(1.-smoothstep(.66,1.,radius/bell));
    float flare=exp2(-3.82*r*r)*(.27+.96*shear);
    float veil=exp2(-4.39*r*r)*lerp(.61,max(.018,1.378*shear-.217),plume);
    float impulse=exp2(-.592*u)*disk*disk;
    float unburnt=lerp(1.,.21+1.432*shear,plume);
    // Filaments are stable in nozzle space, narrowing before the exhaust fans out.
    float tongues=.54+.46*pow(abs(sin((p.x-p.y*.913)*37.+2.62*m.r+z*.227)),2.);
    float3 hot=(aura*(5.14+.763*burn)+glint*(.716+18.91*impulse))*core*exp2(-u*.438)*unburnt*tongues;
    float3 mid=aura*flare*exp2(-u*.497)*.95+stream*core*exp2(-u*.146)*unburnt*1.21;
    float3 trail=stream*veil*exp2(-u*.071)*.322/(.66+bell*.59);
    sum+=(hot+mid+trail)*boundary*(1.-smoothstep(29.,50.,u));
}
return sum*ds*(.26+.781*burn)*smoothstep(.002,.079,Throttle)*lerp(.62,1.,smoothstep(.03,.86,a));
"""

def plume(s, tx, st, sec, power):
    from ue_shell import tex_object
    from ue_assets import u
    args=dict(UV=st,Sec=sec,Throttle=power,Eye=s.node('CameraVectorWS',(-1741,134)),
              Cam=s.node('CameraPositionWS',(-1741,378)),Pivot=s.node('ObjectPositionWS',(-1793,632)),
              Depth=s.node('SceneDepth',(-1734,1083)),Noise=tex_object(s,tx,'Convection3D',-623,True))
    code=FIRE.replace('@JET@',str(JET)).replace('@RX@',str(RX))
    s.output(s.calc(code,args,3,(-642,-131),'Twin bell expanding flow and heated wake'),'EMISSIVE_COLOR')
    s.output(s.f('GasExposure',1.),'OPACITY')

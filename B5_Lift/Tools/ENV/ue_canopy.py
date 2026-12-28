"""LFT multi-pane glazing. The virtual reflections use the positions of the
canopy tubes and lamp racks from house.py. No secondary renderer required.
"""
from ue_assets import *
from ue_fx import sample
from ue_flight import connected,param
def canopy(tx):
    s=Shader('Laminate','TRANSLUCENT',unlit=True,two=True)
    st=s.node('TextureCoordinate',(-1859,-229))
    eye=s.node('CameraVectorWS',(-1314,236))
    p=s.node('WorldPosition',(-1331,422))
    uv=s.calc('return UV*float2(3.31,1.317);',dict(UV=st),2,(-1630,-427))
    grain=sample(s,tx['T_SH_Wear.png'],uv,'Abrasions','MASKS',(-1253,-466))
    uv2=s.calc('return UV*float2(1.091,.431)+float2(.42,.86);',dict(UV=st),2,(-1630,-89))
    dirt=sample(s,tx['T_SH_Field.png'],uv2,'Buildup','MASKS',(-1253,-153))
    params=dict(UV=st,V=eye,P=p,Grain=grain,Film=dirt,Amount=s.f('Smear',.49),Bounce=s.f('Return',.49),Height=connected(s,'Height',s.f('Height',.032)))
    params.update(Seconds=param(s,'Seconds'),Alarm=param(s,'Fault'))
    from ue_glint import reflected
    params['Planet']=reflected(s,tx,eye,params['Height'])
    q=s.calc("""
float3 d=-normalize(V);
float3 p=P*.01;
float3 r=float3(-abs(d.x),d.yz);
float facing=saturate(abs(d.x));
float fres=.032+.83*pow(1.-facing,4.7);
float2 edge=.5-abs(UV-.5);
float seam=min(edge.x*10.571,edge.y*4.246);
float grime=1.-smoothstep(.25,.58,seam+.236*(Film.g-.42));
float particulate=pow(saturate(.417*Film.g+.693*Grain.b-.18),3.4);
float erosion=Amount*(.048+.24*grime)*(.29*Film.r+4.41*particulate+smoothstep(.74,.92,Grain.r));
float3 tone=float3(.084,.115,.139)*(.77+.66*Film.g);
float3 a=p+r*(4.89-p.z)/max(.04,r.z);
float ux=(a.x+3.194)/1.038;
float frame=round(ux);
float dr=abs(ux-frame);
float band=abs(abs(a.y)-3.133);
float plate=(1.-smoothstep(.43,.486,band))*(1.-smoothstep(.154,.197,dr));
plate*=step(.0,frame)*step(frame,5.)*step(.0,r.z)*step(.3,abs(fmod(abs(frame),3.)-1.));
float four=abs(frac((a.x+3.194-frame*1.038)/.086)-.5);
float glint=plate*(1.-smoothstep(.286,.457,four));
float blur=exp(-2.5*dr-2.8*band)*step(-4.3,a.x)*step(a.x,2.74)*step(.02,r.z);
float3 b=p+r*(5.541*sign(r.y)-p.y)/((r.y<0.?-1.:1.)*max(.043,abs(r.y)));
float xx=(b.x+3.38)*.9634;
float cell=abs(xx-round(xx));
float led=exp(-49.*abs(b.z-3.061))*(1.-smoothstep(.11,.23,cell))*step(-4.,b.x)*step(b.x,2.);
float3 lamp=float3(.584,.781,1.087)*(glint*1.88+blur*.2)+float3(1.24,.632,.28)*led*.817;
float3 sunlight=normalize(lerp(float3(.998,.05,.116),float3(.952,.344,.149-.15*Height),smoothstep(.074,.598,Height)));
float catchlight=pow(saturate(dot(sunlight,d)),13.17);
float3 haze=lerp(float3(.743,.391,.166),float3(.478,.697,.888),smoothstep(.173,.588,Height));
float3 lit=lamp*Bounce+.387*tone;
float3 dirtColor=haze*.481*(.184+catchlight*1.713);
float amount=saturate(.038+fres*.874+erosion+.116*glint*Bounce+.072*led);
// Water on the exterior laminate, evaluated in metres on the actual window.
// Rivulets fall in world Z. A footprint filter protects grazing viewing angles.
struct Runoff {
    float3 sampleBeads(float2 pt,float clock,float scale,float rev,float tint){
        float2 uv=pt*float2(scale,scale*.253);
        float col=floor(uv.x);
        float speed=.47+.53*frac(sin(col*17.2131+rev)*1148.571);
        uv.y+=clock*speed*rev+sin(col*37.32)*3.863;
        float2 f=frac(uv);
        float2 cell=floor(uv);
        float3 n=frac(float3(cell.xyx)*float3(.1031,.11369,.13787));
        n+=dot(n,n.yzx+19.19+rev);
        float3 a=frac((n.xxy+n.yzz)*n.zyx);
        float fade=smoothstep(.035,.17,f.y)*(1.-smoothstep(.781,.996,f.y));
        float spread=lerp(.047,.126,a.g)*tint;
        float2 q=f-float2(.211+a.x*.594,.191+a.b*.361);
        q.x+=.036*sin(q.y*17.+a.y*5.53)+.017*sin(q.y*42.+a.z*7.11);
        float w=clamp(max(fwidth(pt.x),fwidth(pt.y))*scale,.004,.481);
        float head=length(q*float2(1.,2.44));
        float mask=1.-smoothstep(spread-.59*w,spread+.59*w,head);
        float glint=1.-smoothstep(.26*spread-w,.49*spread+w,length((q-float2(.38,-.169)*spread)*float2(1.,2.7)));
        float trail=1.-smoothstep(.22*spread-.43*w,.4*spread+.43*w,abs(q.x));
        trail*=smoothstep(-.05,.04,q.y)*(1.-smoothstep(.037,.439,q.y));
        float fog=exp(-abs(q.x)*11.)*(1.-smoothstep(.0,.697,abs(q.y)));
        float wet=smoothstep(.114,.746,a.g)*fade*(1.-smoothstep(.136,.42,w));
        return wet*float3(mask*.533+trail*.258,glint+.164*trail,fog);
    }
};
Runoff drops;
float3 raw=(lit*(fres+.014)+dirtColor*erosion);
float splash=smoothstep(5.61,8.198,Seconds)*(1.-smoothstep(10.48,16.81,Seconds));
float flow=Seconds+.087*pow(max(.0,Seconds-5.),2.);
[branch]if(splash>.0001){
    float3 rain=drops.sampleBeads(p.yz,flow,4.67,.687,1.);
    rain+=.61*drops.sampleBeads(p.yz+.381,flow,7.457,1.69,.762);
    float irregular=smoothstep(.26,.81,Film.r*.53+Grain.g*.117+Film.b*.468);
    float stream=splash*(.141+.517*irregular+.293*grime+.093*Grain.r);
    amount+=stream*(rain.x+.043*rain.z);
    raw+=stream*(rain.z*.084*haze+rain.y*float3(1.,.914,.699)*(.231+1.143*catchlight));
    float left=exp(-pow(2.12*(p.y-3.671),2.)-pow((p.z-1.49)*1.643,2.));
    raw+=left*.084*splash*float3(.248,.491,.741)*Film.g;
}
float2 refl=float2(b.x-1.507,b.z-4.19);
float beacon=exp(-abs(refl.x)*3.84-abs(refl.y)*21.);
raw+=float3(1.,.095,.014)*Alarm*beacon*(.581+.414*sin(6.2*Seconds));
// The outside face reflects the atmosphere and ground; the inside face
// retains its baked-in cabin lighting, beads and heating elements.
if(d.x<0.){
    float coverage=clamp(.047+fres*.511+.023*Film.g,.042,.47);
    float3 glass=Planet*float3(.848,.936,1.116);
    raw=raw*.46+coverage*glass;
    amount=amount*.618+coverage;
}
amount=saturate(amount);
return float4(raw/max(amount,.001),amount);
""",params,4,(-513,-169),'Fresnel, grime, lamp reflection and glare')
    rgb=s.node('ComponentMask',(-129,-11),r=True,g=True,b=True,a=False)
    alpha=s.node('ComponentMask',(-157,211),r=False,g=False,b=False,a=True)
    s.link(q,rgb,'');s.link(q,alpha,'')
    s.output(rgb,'EMISSIVE_COLOR');s.output(alpha,'OPACITY')
    return s.finish()

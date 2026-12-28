"""Weather reflected by the outer pressure glass and the passenger's faceplate.
Trace a short, rough reflected ray through the same 3D field as the view.
"""
from ue_assets import *
from ue_fx import sample
from ue_flight import connected
from ue_shell import GEOMETRY,AIR,tex_object
from ue_cloud import DENSITY

REFLECTION="""
// Rough specular reflection covers a wider angle than a direct view.
// Do not trace the cabin-facing side of the window.
[branch] if(d.x<=.0 || H<.061)return 0.;
float toward=pow(saturate(cosine),6.);
float day=1.-smoothstep(.321,.643,H);
float h=horizon;
float3 limbLight=exp(-abs(h)*38.)*float3(.073,.323,.814)+exp(-abs(h)*177.)*float3(.63,.931,1.89);
float footprint=max(pixelCone,SurfaceCone);
float3 airlight=lerp(float3(.002,.006,.014),float3(.106,.264,.461),exp(-abs(h)*11.4));
float3 twilight=float3(.57,.224,.127)+float3(.853,.587,.184)*toward;
float3 clear=lerp(float3(.022,.072,.156),airlight,smoothstep(-.009,.001,h));
clear=lerp(clear+limbLight,twilight,day);
clear+=float3(1.,.76,.477)*(.162*pow(saturate(cosine),24.7)+1.031*pow(saturate(cosine),413.)+9.827*pow(saturate(cosine),7310.));
float through=1.;
float3 result=0.;
float3 warm=lerp(float3(.817,.851,1.),float3(1.53,.891,.467),day);
// The wider reflected cone can use coarser subsets of the main
// volume lattice. The phase and the fade stay locked to the primary view.
float valleyWeight=mass.valleyWeight(H);
float3 valley=0.;
float valleyThrough=1.;
if(valleyWeight>0.){
    float3 observer=Origin.xyz*.01+float3(0.,0.,Travel)-(Clock-9.)*float3(2.03,-5.06,.421);
    float vz=abs(d.z)<.00001?.00001:d.z;
    float2 span=(float2(-12.,526.)-observer.z)/vz;
    float last=max(9.,min(span.x,span.y));
    float end=min(max(span.x,span.y),5950.);
    float radial=length(d.xy);
    float part=3.*(1.-frac(mass.valleyPhase(last,radial,d.z,observer.z)/3.));
    [loop] for(int j=0;j<76;++j){
        if(last>=end)break;
        float ds=min(end-last,mass.valleyStep(last,radial,d.z,part));
        float t=last+.5*ds;
        last+=ds;
        part=3.;
        float3 p=observer+d*t;
        float width=max(2.8,max(ds*.34,footprint*t));
        float rho=mass.local(Vapor,VaporSampler,p,width,Clock)*(1.-smoothstep(2340.,5930.,length(p.xy)));
        if(rho<.001)continue;
        float light=mass.local(Vapor,VaporSampler,p+sunDir*41.,max(6.,width),Clock);
        float opacity=1.-exp(-rho*.022*ds);
        valley+=valleyThrough*opacity*(float3(.073,.046,.074)+warm*(.16+.49*toward)*exp(-2.6*light));
        valleyThrough*=1.-opacity;
        if(valleyThrough<.025)break;
    }
    valley*=valleyWeight;
    valleyThrough=lerp(1.,valleyThrough,valleyWeight);
}
float c=(zEye-2.14)*(2.*R+zEye+2.14);
float delta=b*b-c;
if((valleyThrough>.025 || zEye>.33) && delta>0. && (c<0. || b<0.)){
    float exitT=-b+sqrt(delta);
    float entry=c>0.?c/max(.0001,exitT):0.;
    float dist=h<0.?min(tLand,exitT):exitT;
    float base=(zEye-.148)*(2.*R+zEye+.148);
    float dBase=b*b-base;
    if(base>=0. && dBase>0. && b<0.)dist=min(dist,base/(-b+sqrt(dBase)));
    if(base<0.)entry=max(0.,-b+sqrt(max(0.,dBase)));
    dist=min(dist,entry+lerp(41.,129.,smoothstep(2.4,53.,zEye)));
    float3 advect=(Clock-9.)*float3(.0033,-.0091,.0002);
    float dr=length(lateral);
    float last=max(entry,max(.0,1.72-length(xyEye-advect.xy))/max(.0001,dr));
    float z=air.altitude(zEye,b,last);
    float part=3.*(1.-frac(mass.arcPhase(last*dr,z)/3.));
    [loop] for(int i=0;i<61;++i){
        if(last>=dist)break;
        float ds=min(dist-last,mass.arcStep(last*dr,z,dr,(b+last)/(R+z),part));
        float t=last+.5*ds;
        last+=ds;
        z=air.altitude(zEye,b,last);
        part=3.;
        float3 p=float3(xyEye+t*lateral,air.altitude(zEye,b,t))-advect;
        if(p.z<.147 || p.z>2.14)continue;
        float width=clamp(max(t*footprint,ds*.311),.048,6.4);
        float cover=mass.hydro(Front,FrontSampler,Cells,CellsSampler,p.xy,width);
        float density=mass.density(Vapor,VaporSampler,p,cover,width)+mass.upper(Vapor,VaporSampler,p,width);
        if(density<.003)continue;
        float3 sdir=float3(tangentSun,(rr*sunUp+t*cosine)/(R+2.));
        float shade=mass.density(Vapor,VaporSampler,p+.364*sdir,cover,width);
        float lit=exp(-shade*3.384);
        float3 source=float3(.113,.157,.248)+warm*(.277+.684*lit);
        float opacity=1.-exp(-density*ds*5.47);
        result+=through*opacity*source;
        through*=1.-opacity;
        if(through<.025)break;
    }
}
float aboveValley=smoothstep(.313,.812,zEye)*smoothstep(.013,.217,-d.z);
result=lerp(valley+valleyThrough*result,result+through*valley,aboveValley);
through*=valleyThrough;
// At a glancing angle the camera sees the long air column in
// front of the reflected cloud field. Keep that blue limb continuous.
float depthInAir=smoothstep(.0006,.065,-h);
float visible=lerp(depthInAir*(1.-SurfaceCone*46.),1.,day);
float3 reflected=lerp(clear,result+through*clear,visible);
return reflected*smoothstep(.062,.533,H);
"""
def reflected(s,tx,v,height,n=None):
    inputs=dict(V=v)
    if n is not None:inputs['N']=n
    code=('return -reflect(-normalize(V),normalize(N));' if n is not None
          else 'return float3(-V.x,V.y,V.z);')
    ray=s.calc(code,inputs,3,(-2523,1013),'Reflection off the outward normal')
    args=dict(Eye=ray,H=height,Origin=s.node('WorldPosition',(-2477,1397)),
              Travel=connected(s,'Travel',s.f('Travel',0.),(-2416,1993)),
              Clock=connected(s,'Seconds',s.clock(),(-2389,2497)),
              Vapor=tex_object(s,tx,'Convection3D',2901,True),
              Front=tex_object(s,tx,'T_LFT_WeatherFront.jpg',3276),
              Cells=tex_object(s,tx,'T_LFT_WeatherCells.jpg',3689))
    # The external pane is laminated. The smoother visor resolves
    # a smaller solid angle per reflected sample.
    cone='.0072' if n is None else '.0018'
    return s.calc(GEOMETRY+AIR+DENSITY+REFLECTION.replace('SurfaceCone',cone),args,3,(-1423,1143),'Reflected ray through the local and planetary volumes')

def faceplate(tx):
    s=Shader('PressureVisor',unlit=False,two=True)
    h=connected(s,'Height',s.f('Height',.032),(-2523,348))
    eye=s.node('CameraVectorWS',(-2472,112))
    normal=s.node('PixelNormalWS',(-2472,-131))
    earth=reflected(s,tx,eye,h,normal)
    pos=s.node('WorldPosition',(-2484,-517))
    panel=s.calc('return P.yz*.0123;',dict(P=pos),2,(-1954,-657))
    dust=sample(s,tx['T_SH_Wear.png'],panel,'Dirt','MASKS',(-1493,-688))
    s.output(s.calc("""
float3 v=normalize(Eye);
float3 n=normalize(N);
float3 r=reflect(-v,n);
float3 p=P.xyz*.01;
float3 win=p+r*((2.842-p.x)/max(.01,r.x));
float2 xy=win.yz-float2(-.123,1.572);
float2 corner=max(float2(0,0),abs(xy)-float2(.91,.536));
float signedD=length(corner)-.236;
float mask=(1.-smoothstep(-.028,.046,signedD))*smoothstep(.03,.111,r.x);
float rim=exp(-abs(signedD+.012)*47.)*smoothstep(.03,.111,r.x);
float3 sky=Planet*float3(1.,.831,.661)*(.557+.279*Dust.r);
float3 edgeLight=float3(.332,.452,.619)*rim*.81;
float3 reflection=sky*mask+edgeLight;
float fres=pow(1.-abs(dot(n,v)),3.6);
float glint=exp(-abs(r.z-.567)*47.)*(1.-smoothstep(.21,.33,abs(r.y-.53)));
return reflection+float3(.839,.597,.316)*(.053*fres+.224*glint);
""",dict(Eye=eye,N=normal,P=pos,Planet=earth,Dust=dust),3,(-684,86),'Gold mirror, pressure aperture and limb'),'EMISSIVE_COLOR')
    s.output(s.tint('Coating',(.037,.021,.011)),'BASE_COLOR')
    s.output(s.f('Metal',.811),'METALLIC')
    s.output(s.calc('return clamp(.127+.092*Dust.b+.021*Dust.g,.133,.261);',dict(Dust=dust),1,(-701,-458)),'ROUGHNESS')
    return s.finish()

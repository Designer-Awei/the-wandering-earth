"""Sea under the terminal. Wind-advected slope field on the moving sea plane."""
from ue_assets import *
from ue_fx import sample
from ue_flight import connected

def water(tx):
    s=Shader('SeaWind','TRANSLUCENT',unlit=True)
    p=s.node('WorldPosition',(-2113,-181))
    tm=s.clock((-2133,371))
    maps=[]
    for j,expr in enumerate((
        'P.xy*.00003289+T*float2(.0047,.00092)',
        'P.yx*float2(.000087,-.0001051)-T*float2(.0002,.0114)',
        'P.xy*float2(.000331,.000517)+T*float2(.0081,.0211)')):
        uv=s.calc('return '+expr+';',dict(P=p,T=tm),2,(-1701,-689+312*j))
        maps.append(sample(s,tx['T_LFT_Swell_Mask.png'],uv,'Swell','MASKS',(-1329,-781+391*j)))
    c=s.calc("""
float3 eye=normalize(V);
float2 world=P.xy*.01;
float r=length(world);
float nearCoast=1.-smoothstep(211.,1261.,r);
float2 a=W.rg-.5;
float2 b=(B.gr-.5)*float2(-1.,1.);
float2 d=D.rg-.5;
float2 slopes=a*.346+b*.208+d*(.017+.124*nearCoast);
float3 n=normalize(float3(slopes,1.));
float3 light=normalize(float3(.998,.05,.116));
float distanceFade=smoothstep(380.,4260.,r);
float fresnel=pow(1.-abs(dot(n,eye)),4.);
float foam=smoothstep(.718,.93,W.b+.149*(B.b-.5))*.47;
float crest=saturate((W.b-.281)*1.397);
float3 reflected=reflect(-eye,n);
float glare=max(0.,dot(normalize(reflected),light));
float sheen=pow(glare,22.);
float trail=pow(glare,357.);
float beam=pow(glare,4393.);
float facing=pow(saturate(dot(-normalize(eye.xy),normalize(light.xy))),13.);
float3 deep=float3(.012,.032,.041);
float3 body=lerp(deep,float3(.048,.112,.142),.334+.561*crest);
float3 zenith=lerp(float3(.046,.082,.157),float3(.397,.287,.219),facing*facing);
float3 sun=float3(1.374,.766,.317);
float3 base=lerp(body,zenith,.166+.506*fresnel);
base+=sun*(.094*sheen+.956*trail+8.158*beam);
base=lerp(base,float3(.556,.551,.556),foam*.711);
float shadowOnTower=1.-smoothstep(26.,75.,abs(world.y+173.+max(.0,480.-world.x)*.052));
base*=1.-.817*shadowOnTower*(1.-smoothstep(457.,503.,world.x)) * smoothstep(-177.,146.,world.x);
float3 copper=float3(.319,.193,.146)+sun*facing*.31;
float3 fog=lerp(copper,float3(.111,.227,.356),smoothstep(.08,.29,Altitude));
return lerp(base,fog,.061+.93*distanceFade);
""",dict(P=p,V=s.node('CameraVectorWS'),W=maps[0],B=maps[1],D=maps[2],Altitude=connected(s,'Height',s.f('Height',.032))),3,(-471,-53),'Wind waves / grazing reflection')
    s.output(c,'EMISSIVE_COLOR')
    s.output(s.calc("""
float r=length(P.xy)*.01;
float zone=1.-smoothstep(1547.,4892.,r);
float aerial=1.-smoothstep(.146,.282,H);
return saturate(zone*aerial);
""",dict(P=p,H=connected(s,'Height',s.f('Altitude',.032),(-1814,1731))),1,(-725,861),'Hide the near sea in the lower cloud deck'),'OPACITY')
    return s.finish()

def wake(tx):
    s=Shader('SeaFoam','TRANSLUCENT',unlit=True,two=True)
    st=s.node('TextureCoordinate',(-1658,319))
    t=s.clock()
    coords=s.calc('return ST*float2(1.19,2.61)+float2(-T*.147,T*.008);',dict(ST=st,T=t),2,(-1374,-233))
    field=sample(s,tx['T_LFT_Swell_Mask.png'],coords,'Swell','MASKS')
    op=s.calc("""
float a=UV.x;
float b=abs(UV.y-.5);
float z=b/(.183+.328*a);
float whorl=smoothstep(.16,.61,F.b+.134*F.g);
float edge=smoothstep(.043,.0,abs(z-.686)-.061*F.g);
float d=1.-smoothstep(.57,.83,z+.21*(F.r-.54));
float weight=smoothstep(0.,.03,a)*(1.-smoothstep(.076,1.,a));
return saturate(whorl*(.381*d+.592*edge)*weight);
""",dict(UV=st,F=field),1,(-321,34))
    s.output(op,'OPACITY')
    s.output(s.tint('Foam',(.574,.58,.524)),'EMISSIVE_COLOR')
    return s.finish()

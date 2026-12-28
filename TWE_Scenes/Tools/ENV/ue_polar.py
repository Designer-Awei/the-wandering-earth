"""COR-08. A local solar sky and world-space response to a shared stage load."""
from ue_assets import *
from ue_fx import sample
from relay_datum import HEIGHT
def ray(tx):
    s=Shader('CoreBeam','ADDITIVE',unlit=True,two=True)
    uv=s.node('TextureCoordinate',(-1941,-715))
    t=s.clock((-2596,381))
    sweep=s.calc("""
float h=1.-ST.y;
float tilt=.031*sin(h*34.123+Time*.673)+.047*sin(h*8.37-Time*.871);
return float2(ST.x*12.+tilt,h*3.31-Time*.14);
""",dict(ST=uv,Time=t),2,(-1667,-472))
    cloud=sample(s,tx['T_SH_Field.png'],sweep,'Field','MASKS',(-1373,-621))
    e=s.calc("""
float edge=saturate(abs(dot(normalize(N),normalize(V))));
float along=saturate((1.-UV.y)*1.0138889);
float power=max(.0,Drive);
float ring=saturate(.174+.496*Noise.b+.379*Noise.r+.281*Noise.g);
float g=.791+.204*sin(UV.x*75.39822+13.*along+6.47*Noise.g);
float tail=exp(-along*along*2.716)*(1.-smoothstep(.676,.991,along));
float sheath=pow(edge,3.91)*g*ring*ring;
float white=pow(edge,10.4)*(.5+.82*Noise.g);
float3 blue=float3(.047,.721,1.63);
float3 jet=blue*1.68*sheath+float3(1.946,4.181,6.772)*white;
float3 corona=float3(.066,.328,.93)*pow(edge,4.86)*ring*ring*.741;
float neck=smoothstep(.039,.213,along);
float nearView=lerp(.021,1.,smoothstep(700.,2911.,D*.01));
float impulse=.79+.166*exp(-along*17.)+.034*sin(Time*5.2-along*10.);
float rise=lerp(neck*.51,1.,nearView);
return lerp(jet,corona,Halo)*impulse*power*rise*tail*Intensity;
""",dict(UV=uv,Noise=cloud,N=s.node('PixelNormalWS'),V=s.node('CameraVectorWS'),D=s.node('PixelDepth'),
           Time=t,Halo=s.f('Spread',0.),Drive=s.f('Load',0.),Intensity=s.f('Density',.871)),3,(-578,-117),
           'Driven ion column at two scales')
    s.output(e,'EMISSIVE_COLOR')
    s.output(s.f('Transmission',1.),'OPACITY')
    return s.finish()
def sun(tx):
    s=Shader('SolarDisk',unlit=True,sky=True)
    eye=s.node('CameraVectorWS',(-2234,-691))
    t=s.clock((-2253,127))
    ray=s.calc("""
float3 d=-normalize(Eye);
float a=-1.137+Clock*.00024;
return normalize(float3(d.x*cos(a)-d.y*sin(a),d.y*cos(a)+d.x*sin(a),.084+d.z*.842));
""",dict(Eye=eye,Clock=t),3,(-1525,-599),'Windward sky')
    hdr=s.node('TextureSampleParameterCube',(-1176,-563),texture=tx['T_PH_Dusk.hdr'],parameter_name='Sunfall',
               sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    s.link(ray,hdr,'UVs')
    st=s.node('TextureCoordinate',(-1855,497))
    stars=sample(s,tx['T_ORB_Starfield.png'],st,'Sky','COLOR',(-1314,81))
    loc=s.calc('float3 d=-normalize(Eye);return d.xy/(.279+max(-.12,d.z))*.18+float2(Clock*.000294,Clock*.00073);',dict(Eye=eye,Clock=t),2,(-1621,581))
    small=sample(s,tx['T_SH_Field.png'],loc,'Field','MASKS',(-1317,551))
    e=s.calc("""
float3 d=-normalize(Eye);
float3 l=normalize(Source.rgb);
float align=saturate(dot(d,l));
float solar=pow(align,7324.)*.917+pow(align,613.)*.29;
float strength=pow(align,lerp(27.,235.,smoothstep(220.,1441.,Camera.z*.01-Surface)));
float flare=smoothstep(.999893,.999943,align);
float g=dot(TextureSky,float3(.236,.675,.089));
float lens=saturate((log2(.23+g)-.273)*.47);
float open=1.-smoothstep(.016,.614,d.z);
float close=saturate((Weather.b+Weather.r)*.561-.027);
float3 cloud=lerp(float3(.061,.083,.121),float3(.588,.523,.537),lens);
float3 pink=lerp(cloud,float3(1.132,.644,.327),smoothstep(.51,.983,lens)*smoothstep(-.086,.449,d.x));
float3 ice=lerp(float3(.023,.058,.152),pink,open);
ice+=(.343*open+.316*lens)*float3(.281,.243,.199)*(.53+.76*close);
float mist=pow(saturate(1.-abs(d.z)),12.);
ice+=float3(.348,.293,.218)*mist*(.3+strength);
float z=max(.0,Camera.z*.01-Surface);
float rise=smoothstep(187.,1176.,z);
float3 voidColor=float3(.0027,.0046,.0089)+pow(Catalog,1.33)*.841;
voidColor+=float3(.018,.028,.061)*pow(align,6.23);
float3 warm=float3(1.28,.664,.361);
float3 solarDisk=lerp(warm,float3(1.21,1.16,.981),rise)*((.43*strength+solar)*1.4+flare*36.62);
float floor=1.-smoothstep(-.093,.021,d.z);
ice=lerp(ice,float3(.062,.087,.102),floor*.917);
return lerp(ice,voidColor,rise)+solarDisk;
""",dict(Eye=eye,Source=s.tint('Sun'),TextureSky=hdr,Weather=small,Catalog=stars,Camera=s.node('CameraPositionWS'),Surface=s.f('Altitude',HEIGHT)),3,(-531,-411),'Upper hemisphere | ground sunrise to black sky')
    s.output(e,'EMISSIVE_COLOR')
    return s.finish()

def air(tx):
    # Local Rayleigh/Mie transition at the foot of the stack, clipped against
    # actual world depth. Other parts of the map retain their original fog.
    s=Shader('PolarAir','TRANSLUCENT',unlit=True)
    s.a.set_editor_property('disable_depth_test',True)
    eye=s.node('CameraVectorWS')
    p=s.node('CameraPositionWS')
    z=s.node('SceneDepth')
    clock=s.clock((-2083,497))
    st=s.calc("""
float3 ray=-normalize(Eye);
float2 v=(Camera.xy*.01+ray.xy*312.)/float2(1054.,1604.);
return v+float2(.0021,-.00113)*Time;
""",dict(Eye=eye,Camera=p,Time=clock),2,(-1406,527))
    field=sample(s,tx['T_SH_Field.png'],st,'Field','MASKS',(-973,488))
    a=s.calc("""
float3 d=-normalize(Eye);
float clipW=mul(float4(d,0.),ResolvedView.TranslatedWorldToClip).w;
float dist=min(2017.,Z*.01/max(.09,clipW));
float3 cam=Camera*.01;
cam.z-=Surface;
float altitude=cam.z;
float slope=dist*d.z/186.;
float march=exp(clamp(-altitude*.005376,-27.,3.));
float avg=(abs(slope)<.001)?1.:(1.-exp(clamp(-slope,-6.,6.)))/slope;
float air=max(.0,dist*avg*march);
float p=1.-exp(-air*Density*.001456);
float angle=pow(saturate(dot(d,normalize(Sun))),11.);
float3 ice=lerp(float3(.183,.261,.339),float3(.503,.341,.191),angle*.881);
float3 plumes=lerp(float3(.237,.292,.369),float3(.467,.596,.712),saturate(Flakes.g*1.431));
float powder=smoothstep(.369,.921,Flakes.g*.76+Flakes.b*.411);
float focus=pow(saturate(dot(d,normalize(-cam+float3(0.,0.,162.)))),15.);
float3 glow=float3(.013,.161,.266)*focus*Power*Power;
float base=pow(saturate(1.-abs(d.z)),4.5);
float3 horizon=ice*.763+plumes*(.127+.314*base*powder);
float fade=(1.-smoothstep(632.,1381.,altitude))*(1.-smoothstep(1731.,2623.,length(cam.xy)));
float opacity=saturate(p+base*powder*.111*smoothstep(17.,233.,dist));
return float4(horizon+glow,opacity*fade);
""",dict(Eye=eye,Camera=p,Z=z,Sun=s.tint('Sun'),Surface=s.f('Altitude',HEIGHT),Density=s.f('Density',.847),
           Power=s.f('Load',0.),Flakes=field),4,(-478,-105),'Summit depth haze and wind-packed powder')
    from ue_sleet import planes
    return planes(s,a,(-225,-21))
def ice(tx):
    s=Shader('Ridgeline','MASKED')
    p=s.node('WorldPosition',(-1989,-114))
    n=s.node('PixelNormalWS',(-1621,-581))
    wide=s.calc('return P.xy*.0000131+float2(.231,.817);',dict(P=p),2,(-1698,-116))
    fine=s.calc('return (P.xy+float2(.319,.372)*P.z)*.000486;',dict(P=p),2,(-1742,251))
    small=s.calc('return (P.xy+float2(.172,.131)*P.z)*.002146;',dict(P=p),2,(-1674,477))
    bank=sample(s,tx['T_SH_Field.png'],wide,'Field','MASKS',(-1344,-271))
    chip=sample(s,tx['T_PH_Moraine_Color.jpg'],fine,'Cliff','COLOR',(-1314,167))
    snow=sample(s,tx['T_PH_Powder_Color.jpg'],small,'Chalk','COLOR',(-1353,453))
    normal=sample(s,tx['T_PH_Powder_Grain.jpg'],small,'Grain','NORMAL',(-1353,763))
    ice=s.calc("""
float r=length(W.xy)*.01;
float ridges=.716*B.r+.533*B.g+.183*B.b;
float slope=smoothstep(.086,.947,N.z+.367*(ridges-.77));
float distal=smoothstep(493.,1681.,r);
float3 frost=Snow*float3(.881,.951,1.024);
float3 ore=lerp(float3(.037,.049,.061),Stone,.291+.241*B.g);
float3 crag=lerp(ore,frost,slope*.815+.111);
return crag*(.657+.519*ridges)*lerp(1.,.689,distal);
""",dict(W=p,N=n,B=bank,Stone=chip,Snow=snow),3,(-459,-288),'Ice sheet and moraine slope')
    s.output(ice,'BASE_COLOR')
    s.output(s.calc('return normalize(float3(Grain.xy*.578,1.));',dict(Grain=normal),3,(-618,566)),'NORMAL')
    s.output(s.calc('return clamp(.927-Ridge.r*.247,.421,.917);',dict(Ridge=bank),1,(-561,373)),'ROUGHNESS')
    mask=s.calc("""
float r=length(W.xy)*.01;
float a=atan2(W.y,W.x);
float jitter=102.*sin(a*8.+.137)+82.*sin(a*20.+.741)+36.*sin(a*32.);
float ridge=932.+(.431+.945*B.r+.45*B.g)*197.+jitter+137.*(Stone.g-.14)+146.*Chalk.g;
return smoothstep(-54.,55.,ridge-r);
""",dict(W=p,B=bank,Stone=chip,Chalk=snow),1,(-561,46),'Irregular extent of firn')
    s.output(mask,'OPACITY_MASK')
    return s.finish()

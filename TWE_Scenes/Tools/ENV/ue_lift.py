"""Ascent. Looking past the rail car, into the lower stratosphere."""
from ue_assets import *
from ue_fx import sample
from ue_flight import connected
def height_field(tx):
    s=Shader('Stratos',unlit=True,sky=True,two=True)
    t=s.clock((-2390,-483))
    alt=connected(s,'Height',s.f('Height',.572),(-2103,1829))
    eye=s.node('CameraVectorWS',(-2112,-194))
    uv0=s.node('TextureCoordinate',(-2090,141))
    # Planetary intersection in scale-free coordinates. Return the apparent
    # altitude of the ray and horizontal displacement inside the cloud deck.
    projection=s.calc("""
float3 dir=-normalize(V);
float e=max(0.,H);
float lean=smoothstep(.233,.978,e);
float2 pitch=float2(.116,.027)*lean;
float3 up=normalize(float3(-pitch,1.));
float3 east=normalize(cross(float3(0.,1.,0.),up));
dir=float3(dot(dir,east),dot(dir,cross(up,east)),dot(dir,up));
float a=.000087+(.00919+.01371*smoothstep(.301,.99,e))*e*e;
float r=1.+a;
float horizon=sqrt(max(0.,1.-1./(r*r)));
float h=dir.z+horizon;
float z=max(.0001,-dir.z*r);
float l=min(sqrt(2.*a+a*a),(2.*a+a*a)/(z+sqrt(max(0.,z*z-2.*a-a*a))));
return float3(dir.xy*l,h);
""",dict(V=eye,H=alt),3,(-1771,-364),'Ray / curved cloud deck')
    st=s.calc('return float2(.853,.509)+float2(Location.y,-Location.x)*.943+Clock*float2(.000021,.000012);',dict(Location=projection,Clock=t),2,(-1534,-535))
    globe=sample(s,tx['T_ORB_Earth.jpg'],st,'Earth','COLOR',(-1031,-904))
    clouds=sample(s,tx['T_ORB_Clouds_Mask.jpg'],st,'CloudMap','MASKS',(-1031,-625))
    st2=s.calc('return CloudST+float2(.000371,-.00118);',dict(CloudST=st),2,(-1331,-412))
    height=sample(s,tx['T_ORB_Clouds_Mask.jpg'],st2,'CloudMap','MASKS',(-1031,-336))
    st3=s.calc('return CloudST*1.714+float2(-.1205,.217);',dict(CloudST=st),2,(-1381,23))
    detail=sample(s,tx['T_ORB_Cloud_Field.png'],st3,'CloudFlow','MASKS',(-1072,-9))
    sweep=s.calc('return float2(.242,.491)+Location.yx*float2(4.2,-4.2)+.000036*Clock;',dict(Location=projection,Clock=t),2,(-1452,887))
    filaments=sample(s,tx['T_ORB_Clouds_Mask.jpg'],sweep,'CloudMap','MASKS',(-1122,1041))
    micro=s.calc('return float2(.87,.52)+Location.yx*float2(8.7,-8.7)+.00011*Clock;',dict(Location=projection,Clock=t),2,(-1452,1233))
    wisps=sample(s,tx['T_ORB_Cloud_Field.png'],micro,'CloudFlow','MASKS',(-1122,1381))
    stars=sample(s,tx['T_ORB_Starfield.png'],uv0,'Catalog','COLOR',(-1044,333))
    # 3D sampling from a tiled field. Six octaves with a small offset for direct sunlight.
    field=s.node('TextureObjectParameter',(-1114,748),texture=tx['T_SH_Field.png'],parameter_name='Noise',sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    inputs=dict(Projection=projection,Eye=eye,Surface=globe,Cloud=clouds,West=height,Fibre=detail,Stars=stars,Filaments=filaments,Small=wisps,CloudNoise=field,Clock=t,H=alt)
    color=s.calc("""
float3 R=-normalize(Eye);
float3 L=normalize(lerp(float3(.998,.05,.116),float3(.952,.344,.149-.15*H),smoothstep(.074,.598,H)));
float facing=saturate(dot(L,R));
float h=Projection.z;
float Haze=exp(-abs(h)*(.613+H)*18.91);
float scatter=pow(facing,13.);
float aureole=pow(facing,396.);
float disk=pow(facing,22071.);
float3 amber=float3(1.,.643,.285);
float3 ice=float3(.391,.709,1.194);
float3 black=float3(.00032,.00174,.0051);
float3 azure=lerp(float3(.082,.252,.497),float3(.00081,.0031,.0141),smoothstep(.067,.667,H));
float3 sky=lerp(azure,black,smoothstep(.021,.717,R.z));
sky+=Stars*(.12+smoothstep(.169,.733,R.z)*.99)*smoothstep(.281,.892,H);
float3 rim=lerp(float3(.306,.547,1.218),float3(.017,.156,.612),H);
float3 ambient=lerp(float3(.29,.551,1.176),float3(.96,.537,.246),scatter);
sky+=rim*(Haze*1.502+.013+scatter*.083);
sky+=float3(.419,.795,1.099)*1.24*exp(-abs(h)*139.);
sky+=scatter*amber*(.058+.612*Haze);
sky+=float3(1.,.58,.24)*((.191-.109*H)*pow(facing,44.)+aureole*(2.398-.971*H)+disk*34.7);
sky+=float3(.57,.44,.276)*pow(facing,129.)*exp(-abs(L.z-R.z)*314.)*2.043;
sky+=float3(.131,.298,.573)*exp(-abs(h)*9.1)*.48;
float3 terrain=lerp(float3(.008,.031,.084),Surface*float3(.22,.368,.426),.644);
float3 world=terrain+float3(.008,.032,.079);
float detailMask=smoothstep(.004,.083,-h);
float thread=(Filaments.r-.24)*.59+(Small.g-.53)*.608;
float cover=saturate(Cloud.r*.901+Fibre.r*.329+Fibre.b*.079+detailMask*thread);
float detail=(Cloud.r-West.r)*.73+Fibre.g*.176+detailMask*(.341*thread+(Small.b-.48)*.231);
float3 snow=lerp(float3(.098,.172,.291),float3(1.027,1.108,1.236),saturate(cover*.714+detail+.172));
snow+=amber*(.233+detail)*scatter;
world=lerp(world,snow,smoothstep(.146,.819,cover));
world+=float3(.144,.304,.561)*Haze;
float3 col=lerp(world,sky,smoothstep(-.032+.021*H,.001,h));
// Close condensate above the cloud sheet. Layer lengths increase toward the
// horizon. The main field follows height, so a climb has no background cut.

float att=saturate(1.38-1.22*H)*(1.-smoothstep(-.076,.027,h));
if(att>.001){
    float2 coord=Projection.xy*9.441+float2(.271,.371)+Clock*float2(.0006,-.00012);
    float optical=0.;
    float3 volume=0.;
    float jitter=frac(sin(dot(floor(coord*8192.),float2(23.943,288.273)))*9812.);
    [unroll] for(int k=0;k<12;++k){
        float d=(float(k)+.21+.46*jitter)/12.;
        float2 pos=coord*(.655+.5*d);
        float3 low=Texture2DSampleLevel(CloudNoise,CloudNoiseSampler,pos,float(1.4)).rgb;
        float3 fine=Texture2DSampleLevel(CloudNoise,CloudNoiseSampler,pos*3.167+d*.031,float(.77)).rgb;
        float3 shade=Texture2DSampleLevel(CloudNoise,CloudNoiseSampler,pos+float2(.009,.005),float(1.4)).rgb;
        float vapor=.398*low.g+.331*low.r+.295*fine.b+cover*.21-abs(d-.511)*.72;
        float thick=smoothstep(.456,.852,vapor)*.32;
        float light=saturate(.83-d*.54+1.129*(low.r-shade.r)+.133*(fine.g-.51));
        float3 tint=lerp(float3(.091,.159,.296),float3(.981,1.061,1.17),light);
        float3 local=tint+scatter*light*float3(.532,.371,.194);
        volume+=(1.-optical)*thick*local;
        optical+=(1.-optical)*thick;
    }
    col=col*(1.-att*optical)+volume*att;
}
return col;
""",inputs,3,(-450,21),'Flight path, air, trace, cloud and sea')
    from ue_sunrise import low_sun
    s.output(low_sun(s,tx,eye,alt,t,color),'EMISSIVE_COLOR')
    return s.finish()
def lift(kind,tx):
    if kind in ('Fibre','Stratum'):
        from ue_sunrise import trail,volume
        return trail(tx) if kind=='Fibre' else volume(tx)
    if kind=='Stratos':return height_field(tx)
    if kind=='DustMotes':
        s=Shader(kind,'ADDITIVE',unlit=True,two=True)
        st=s.node('TextureCoordinate')
        t=s.clock()
        s.output(s.calc("""
float2 seed=floor(UV*.5);
float a=dot(seed,float2(2.117,3.841));
float b=sin(.794*T+a);
float h=cos(.392*T+a);
return float3(7.31*h,6.719*sin(a+T*.29),12.3*b+7.412*h);
""",dict(UV=st,T=t),3,(-438,611),'Dust drift in cm'),'WORLD_POSITION_OFFSET')
        s.output(s.calc("""
float2 seed=floor(UV*.5);
float2 p=(UV-2.*seed)*2.-1.;
float a=dot(seed,float2(2.117,3.841));
float shaft=.083+.59*saturate(sin(1.173*T+a));
return pow(saturate(1.-dot(p,p)),2.849)*shaft*D*smoothstep(37.,128.,Dist)*(1.-smoothstep(511.,844.,Dist));
""",dict(UV=st,T=t,D=s.f('Density',.691),Dist=s.node('PixelDepth')),1,(-477,33),'Lens falloff'),'OPACITY')
        s.output(s.tint('Tone',(.59,.694,.891)),'EMISSIVE_COLOR')
        return s.finish()
    if kind=='Defrost':
        s=Shader(kind,mode='TRANSLUCENT',unlit=True,two=True)
        tex=s.node('TextureCoordinate')
        s.output(s.calc("""
float y=abs(ST.y-.5);
float wire=abs(frac(y*71.)-.5);
float aa=min(.49,max(.023,fwidth(y)*52.));
float fine=1.-smoothstep(.018-aa,.061+aa,wire);
float fade=1.-smoothstep(127.,462.,Depth);
return saturate(smoothstep(.422,.449,y)*fine*fade*.44);
""",dict(ST=tex,Depth=s.node('PixelDepth')),1),'OPACITY')
        s.output(s.tint('Tint',(.032,.041,.056)),'EMISSIVE_COLOR')
        return s.finish()
    if kind in ('Diagnostic','Fault'):
        s=Shader(kind,unlit=True,two=True)
        if kind=='Diagnostic':
            base=s.f('Secured',0.)
            a=connected(s,'Collar',base,(-1899,648))
            b=connected(s,'Released',base,(-1899,1176))
            c=s.calc('return lerp(float3(9.71,.23,.048),float3(.156,4.751,3.617),saturate(lerp(Clamped,Free,External)));',
                     dict(Clamped=a,Free=b,External=s.f('Guide',0.)))
        else:
            c=s.calc('float a=saturate(Active)*smoothstep(-.81,.81,sin(Clock*8.2));return lerp(float3(.042,.011,.01),float3(9.47,.344,.071),a);',dict(Active=connected(s,'Fault',s.f('Alarm',1.)),Clock=s.clock()))
        s.output(c,'EMISSIVE_COLOR')
    elif kind=='VeilCloud':
        s=Shader(kind,mode='TRANSLUCENT',unlit=True,two=True)
        uv=s.node('TextureCoordinate');t=s.clock()
        q=s.calc('return float2(UV.x,UV.y*.63)+float2(.006,.049)*Clock;',dict(UV=uv,Clock=t),2,(-1034,-333))
        q2=s.calc('return 2.831*ST+Clock*.004;',dict(ST=q,Clock=t),2,(-1012,37))
        cloud=sample(s,tx['T_SH_Field.png'],q,loc=(-791,-344))
        detail=sample(s,tx['T_SH_Field.png'],q2,loc=(-816,25))
        s.output(s.calc("""
float2 p=2.*(UV-.5);
float edge=1.-smoothstep(.04,.99,dot(p,p));
float d=saturate((Cloud.r*.81+Frost.g*.391-.37)*1.497);
return .59*edge*d*Alpha;
""",dict(Cloud=cloud,Frost=detail,UV=uv,Alpha=connected(s,'Bank',s.f('Opacity',.62))),1,(-407,188)),'OPACITY')
        s.output(s.calc('return float3(.671,.81,.971)*(.613+.346*Cloud.g+.124*Frost.b);',dict(Cloud=cloud,Frost=detail),3,(-421,-215)),'EMISSIVE_COLOR')
    elif kind=='Embers':
        s=Shader(kind,mode='ADDITIVE',unlit=True,two=True)
        st=s.node('TextureCoordinate');tm=s.clock()
        init="""
float2 seed=floor(UV*.5);
float r=frac(seed.x*.517+seed.y*.692);
float th=frac(seed.y*.3761)*6.283;
float p=frac(Clock*1.17+frac(seed.y*.1703)*.26);
"""
        s.output(s.calc(init+"""
float v=(1.-(1.-p)*(1.-p))*.731;
return float3(cos(th)*71.*v,sin(th)*v*82.,p*(273.+153.*r)-611.*p*p);
""",dict(UV=st,Clock=tm),3,(-742,146),'Connector discharge'),'WORLD_POSITION_OFFSET')
        s.output(s.calc(init+"""
float spark=smoothstep(-.23,.51,sin(Clock*6.22))*saturate((.571-p)*4.);
float2 l=(UV-2.*seed)*2.-1.;
return spark*(1.-smoothstep(.045,1.04,dot(l,l)))*Active;
""",dict(UV=st,Clock=tm,Active=connected(s,'Spark',s.f('Alarm',1.))),1,(-334,-42)),'OPACITY')
        s.output(s.tint('Tint',(28.,9.966,2.417)),'EMISSIVE_COLOR')
    else: raise KeyError(kind)
    return s.finish()

"""Optical model for two nearby bodies, with completely separate depth, lighting
and cloud shells. Named scalar controls are deliberately accessible from UE.
Credits for the observational data are in Resources/Textures/ENV.
"""
from ue_assets import *
from ue_fx import sample
LIGHT="""
float3 N=normalize(Normal);
float3 L=normalize(Sun.rgb);
float3 V=normalize(Eye);
float nl=dot(N,L);
float nv=saturate(dot(N,V));
float f=pow(1.-nv,4.28);
float twilight=smoothstep(-.23,.245,nl);
float day=pow(saturate(nl*.93+.113),.761);
float ray=pow(1.-nv,2.33);
float3 veil=float3(.0046,.0075,.0089);
"""
def optics(kind,tx,sun):
    if kind=='Field':
        s=Shader(kind,unlit=True)
        star=s.tex(tx['T_ORB_Starfield.png'],'Artwork')
        noise=s.tex(tx['T_SH_Field.png'],'Field','MASKS')
        sky=s.calc("""
float3 look=-normalize(View);
float warm=smoothstep(.028,.791,dot(look,normalize(float3(.721,.535,.439))));
float cold=smoothstep(-.38,.83,dot(look,normalize(float3(.501,-.164,-.849))));
float3 catalog=pow(Stars.rgb,1.46);
float3 background=lerp(float3(.006,.008,.0091),float3(.0031,.0018,.0023),warm);
background+=float3(.0048,.0064,.0061)*cold;
float scattered=dot(look,normalize(Source));
float3 fill=float3(.061,.038,.019)*pow(saturate(scattered),7.5);
float3 dusk=lerp(float3(.009,.0072,.0112),float3(.0189,.0113,.0174),pow(saturate(scattered),2.16));
float3 sky=lerp(background+fill,dusk+float3(.043,.067,.092)*pow(saturate(scattered),37.),Night);
float3 haze=lerp(float3(.021,.028,.032),float3(.045,.066,.073),saturate(-look.z*1.91+.11));
sky=lerp(sky,float3(.0069,.0037,.0051)*(.296+.67*warm),DeepSpace);
return lerp(sky,haze,DustMass)*(.868+Dust.g*.279)+pow(catalog,1.156)*StarsGain;
""",dict(View=s.node('CameraVectorWS'),Source=s.tint('Sun',sun),Stars=star,Dust=noise,StarsGain=s.f('StarPower',.881),Night=s.f('Night',.37),DustMass=s.f('DustMass',0.),DeepSpace=s.f('DeepSpace',0.)),3,(-381,0),'Dim field with direction-dependent scatter')
        s.output(sky,'EMISSIVE_COLOR')
        return s.finish()
    s=Shader(kind,mode={'Cirrus':'TRANSLUCENT','Atmos':'ADDITIVE','Aerosol':'ADDITIVE'}.get(kind,'OPAQUE'),unlit=True)
    n=s.node('PixelNormalWS',(-2132,-214))
    st=s.node('TextureCoordinate',(-2000,29))
    e=s.node('CameraVectorWS',(-2016,326))
    inputs=dict(Sun=s.tint('Sun',sun),Normal=n,Eye=e)
    if kind in ('Terra','Cirrus','Atmos'):
        inputs['Pole']=s.f('Polar',0.)
    if kind=='Jove':
        # Two local Lambert-like projections of measured Juno storm structures
        # augment the global Cassini + Juno map. Fade before the source limb.
        encounter=s.f('Encounter',0.)
        atlas=sample(s,tx['T_ORB_Jupiter.png'],st,'SurfaceMap','COLOR',(-1091,-712))
        storm=s.calc("""
float3 N=normalize(Unit);
float3 axis=normalize(float3(-.63,.611,-.488));
float3 pole=normalize(float3(-.26,-.737,-.624));
float3 up=normalize(cross(pole,axis));
float2 aft=float2(.503,.466)+float2(.509*dot(N,axis),1.129*dot(N,up));
float3 scan=normalize(float3(.777,.624,.192));
float3 down=normalize(cross(float3(-.573,.778,-.274),scan));
float2 dwell=float2(.469,.386)+float2(.918*dot(N,scan),2.171*dot(N,down));
return lerp(aft,dwell,Flyby);
""",dict(Unit=n,Flyby=encounter),2,(-1497,-267),'Perijove projection')
        eddies=sample(s,tx['T_ORB_Perijove.jpg'],storm,'Eddies','COLOR',(-1083,-309))
        small=s.calc("""
float3 N=normalize(Unit);
float3 a=normalize(float3(-.64,.619,-.448));
float3 b=normalize(float3(.714,.356,-.597));
float2 p=float2(dot(N,a),dot(N,b));
float2 aft=float2(.55,.51)+float2(p.x*.797-.112*p.y,p.y*1.777+p.x*.187);
float3 scan=normalize(float3(.698,.554,-.29));
float3 down=normalize(cross(float3(-.611,.782,-.118),scan));
return lerp(aft,float2(.647,.417)+float2(.736*dot(N,scan),1.49*dot(N,down)),Flyby);
""",dict(Unit=n,Flyby=encounter),2,(-1476,139),'Upper shear')
        swirl=sample(s,tx['T_ORB_Vortex.jpg'],small,'Vorticity','COLOR',(-1098,72))
        params=dict(**inputs,Map=atlas,UV1=storm,UV2=small,Hi=eddies,Local=swirl,Power=s.f('Flux',1.094),Storm=s.f('Storm',0.),Flyby=encounter)
        col=s.calc(LIGHT+"""
float mapLum=dot(Map,float3(.417,.461,.122));
float bulk=saturate((mapLum-.154)*1.491);
float m1=smoothstep(.09,.254,UV1.x)*(1.-smoothstep(.742,.91,UV1.x))*smoothstep(.01,.112,UV1.y)*(1.-smoothstep(.841,.998,UV1.y));
float m2=smoothstep(.214,.362,UV2.x)*(1.-smoothstep(.741,.857,UV2.x))*smoothstep(.101,.263,UV2.y)*(1.-smoothstep(.769,.949,UV2.y));
float local=saturate(pow(max(.001,dot(Hi,float3(.347,.382,.271))),.469)*1.32);
float belts=dot(Local,float3(.381,.487,.132));
float wisps=pow(max(.001,belts),.512);
float smallStorm=(wisps-.425)*m2;
float shift=lerp(bulk,local,.83*m1)+.349*smallStorm;
float detail=clamp((shift-.424)*1.5,-.55,.821);
float sunlit=saturate((nl+.169)*1.315);
float fall=smoothstep(-.316,.233,nl);
float energy=pow(sunlit,1.49);
float base=saturate((.273+.532*shift+.296*detail)*(.441+.524*sunlit+.139*ray));
float3 wine=lerp(float3(.0081,.00162,.0029),float3(.102,.0223,.015),base);
float3 rust=lerp(float3(.101,.023,.015),float3(.619,.214,.092),pow(base,1.4));
float3 chalk=lerp(float3(.613,.286,.137),float3(1.26,.868,.593),smoothstep(.417,1.,base));
float3 top=lerp(rust,chalk,smoothstep(.224,.791,sunlit)*smoothstep(.23,.801,shift));
float3 field=lerp(wine,top,energy)*(.284+.891*shift+.28*detail);
float3 fire=pow(saturate(f),1.2)*float3(.513,.196,.063)*smoothstep(-.226,.753,nl);
float penumbra=saturate((nl+.322)*1.46);
float3 redLight=pow(saturate(penumbra),1.34)*float3(.013,.00271,.0048);
float3 back=float3(.0023,.0011,.0021)+float3(.011,.0033,.0051)*fall;
float3 whorls=(Map.rgb-mapLum)*float3(.387,.521,.384);
float3 zest=lerp(float3(.271,.119,.099),float3(.944,.767,.776),smoothstep(.26,.786,shift));
float3 scarlet=field*float3(1.09,.793,.706)+whorls*sunlit*.236;
float3 bright=pow(saturate((nl-.143)*1.175),2.16)*zest*pow(saturate(shift),2.1)*.647;
float3 pale=lerp(field,scarlet+bright,Storm);
float beltFade=lerp(1.,smoothstep(.012,.631,N.z+.092),Storm);
float3 heat=lerp(float3(.047,.018,.018),pale,saturate(beltFade*.955+.096));
float3 umbra=lerp(heat*.332,heat+(whorls+.191)*.063*saturate(nl*2.),beltFade);
float3 ordinary=(umbra*fall+fire*beltFade+redLight)*Power+back;
float v=pow(saturate((nl+.184)*1.431),1.42);
float3 tint=lerp(float3(.014,.0027,.0051),float3(.389,.153,.094),v);
float3 whitecaps=lerp(tint,float3(.966,.748,.667),v*smoothstep(.151,.713,shift));
float3 amber=lerp(float3(.094,.0119,.0271),whitecaps,smoothstep(-.121,.313,nl));
float3 warm=amber*pow(max(.048,shift+.068),1.36)*smoothstep(-.25,.226,nl);
float3 obsidian=lerp(float3(.0008,.0002,.0008),float3(.02,.0067,.0129),smoothstep(-.195,.137,nl));
float3 sheen=(Hi.rgb-dot(Hi,float3(.328,.534,.138)))*m1*.283;
float horizon=smoothstep(-.14,.32,nl+.19);
float east=pow(saturate(nl+.071),1.41);
float south=smoothstep(-.76,-.097,N.z);
float columns=pow(clamp(.071+shift,0.,1.26),.743);
float3 aerial=lerp(float3(.101,.023,.026),float3(.237,.103,.068),v);
float3 mixed=lerp(amber,float3(.99,.638,.39),.171*v);
float3 burn=lerp(warm,mixed*pow(max(.046,shift+.081),1.11)*smoothstep(-.252,.076,nl),.54);
float3 layer=aerial*columns*pow(saturate(horizon),1.72)*(.526+.326*v);
float3 direct=burn*(.394+.451*south)+layer+(.23*whorls+sheen*.871)*v;
float3 encounter=(direct+fire*.346*south)*Power+obsidian;
encounter+=float3(.13,.093,.082)*v*columns*pow(south,3.684)+float3(.024,.011,.021)*horizon;
float3 orange=float3(1.137,.824,.674)*encounter;
float3 deep=lerp(orange,encounter*float3(.946,.937,1.1),smoothstep(.042,.376,encounter.g));
float heating=pow(saturate(1.-length((N-float3(-.368,.89,-.157))*float3(1.4,1.3,1.93))),2.749);
float3 hot=heating*float3(.581,.358,.202)*pow(max(.016,shift),1.14);
float3 dark=lerp(float3(.487,.532,.591),float3(1.061,1.021,.891),smoothstep(-.747,-.306,N.z));
float3 approach=deep*dark+hot+float3(.119,.061,.039)*smoothstep(.267,.719,nl)*columns;
return max(0.,lerp(ordinary,approach,Flyby));
""",params,3,(-443,-198),'Ammonia haze and deep umber terminator')
    elif kind=='Aerosol':
        col=s.calc(LIGHT+"""
float shell=smoothstep(.011,.137,nv)*exp(-max(.0,nv-.117)*28.);
float soft=pow(saturate(nl+.192),1.42);
return (float3(.719,.326,.164)*shell+float3(.076,.027,.016)*exp(-nv*6.31))*soft*Gain;
""",{**inputs,'Gain':s.f('Limb',.682)},3,(-443,-164),'Jovian high aerosol')
        s.output(s.f('Density',1.),'OPACITY')
    elif kind in ('Terra','Cirrus'):
        tm=s.clock((-2311,516))
        air=s.calc('return ST+float2(Clock*Drift,0.);',dict(ST=st,Clock=tm,Drift=s.f('Flow',.000004)),2,(-1510,-113),'Cloud UV')
        layer=sample(s,tx['T_ORB_Clouds_Mask.jpg'],air,'CloudMap','MASKS',(-1097,-101))
        haze=sample(s,tx['T_ORB_Cloud_Field.png'],air,'Wisps','MASKS',(-1092,187))
        if kind=='Terra':
            land=sample(s,tx['T_ORB_Earth.jpg'],st,'SurfaceMap','COLOR',(-1086,539))
            night=sample(s,tx['T_ORB_Night.jpg'],st,'CityMap','COLOR',(-1079,899))
            col=s.calc(LIGHT+"""
float water=smoothstep(.008,.036,Earth.b-Earth.g*.71-Earth.r*.226);
float vegetation=saturate(dot(Earth.rgb,float3(.373,.541,.086))*2.18);
float3 ocean=lerp(float3(.024,.071,.099),float3(.052,.128,.142),saturate(Earth.g*4.));
float3 continent=lerp(float3(.025,.078,.091),float3(.239,.247,.233),vegetation);
float3 ground=lerp(continent,ocean,water);
float cover=1.-(.361*Cloud.r+.091*Wisps.b);
float3 glint=pow(saturate(dot(reflect(-L,N),V)),83.69)*water*float3(.767,.831,.817);
float elevation=saturate(nl+.162);
float3 horizon=lerp(float3(.041,.144,.208),float3(.388,.538,.591),ray);
float3 blue=lerp((ground*cover+.019)*.861,horizon,.093+.69*ray);
float3 shadow=veil+float3(.0037,.009,.012)+ground*.019*cover;
float3 city=City*float3(.417,.34,.25)*(1.-twilight)*(.61-.47*Cloud.r);
float3 earthshine=(blue*day*1.372+glint*.671)+horizon*elevation*f*.547;
float3 surface=shadow+city+earthshine*Gain;
float3 nightfall=float3(.023,.009,.012)+float3(.037,.014,.013)*twilight+earthshine*.12;
float3 blueDawn=lerp(float3(.021,.027,.029),surface*float3(.817,.901,1.094),smoothstep(-.26,.439,nl));
blueDawn+=float3(.136,.159,.171)*smoothstep(.154,.651,nl)+float3(.211,.237,.291)*ray*twilight;
blueDawn=lerp(float3(.026,.032,.033),blueDawn,smoothstep(-.311,.243,nl));
float3 standard=lerp(lerp(surface,nightfall,Blackout),blueDawn,BlueHour);
float d=length(N.xy);
float ragged=.041*sin(N.x*36.+7.*N.y)+.026*sin(103.*N.y-27.*N.x);
float r=d+ragged+.097*(.61-Wisps.r)-.051*Cloud.r;
float extent=1.-smoothstep(.102,.287,r);
float frost=saturate(.173+Wisps.g*.396+.761*Cloud.r+.174*Wisps.r);
float3 crag=lerp(float3(.091,.138,.19),float3(.435,.612,.734),frost);
float3 snow=crag*(.212+.902*day)*(.761+frost*.414)+.013;
float3 icecap=lerp(snow,float3(.15,.181,.214),.331*ray);
return lerp(standard,icecap,extent*Pole*step(.61,N.z));
""",{**inputs,'Earth':land,'City':night,'Cloud':layer,'Wisps':haze,'Gain':s.f('SeaGain',1.084),'Blackout':s.f('Deep',0.),'BlueHour':s.f('BlueHour',0.)},3,(-410,41),'Marine haze and cool diffuse light')
        else:
            shear=s.calc('return CloudST+float2(.000831,.000613);',dict(CloudST=air),2,(-1516,462))
            neighbor=sample(s,tx['T_ORB_Clouds_Mask.jpg'],shear,'CloudMap','MASKS',(-1097,551))
            p={**inputs,'Cloud':layer,'Wisps':haze,'West':neighbor}
            col=s.calc(LIGHT+"""
float density=saturate(Cloud.r*.886+Wisps.g*.18);
float hills=clamp((Cloud.r-West.r)*.664,-.186,.27);
float3 dust=lerp(float3(.097,.148,.172),float3(.536,.568,.57),saturate(.17+density*.746+hills));
float3 ice=lerp(dust,float3(.459,.599,.637),.19+.76*ray);
float3 sky=float3(.019,.046,.057)*twilight;
float icefield=Pole*step(.61,N.z)*(1.-smoothstep(.075,.26,length(N.xy)));
return ice*(.022+day*.951+.156*icefield)+sky+veil+float3(.002,.008,.008);
""",p,3,(-429,-231),'Cloud relief under a slant sun')
            op=s.calc(LIGHT+"""
float vapor=smoothstep(.123,.703,Cloud.r)*.772+.183*Cloud.r+.111*Wisps.r;
float icefield=Pole*step(.61,N.z);
float r=length(N.xy);
float wave=smoothstep(.023,.094,r)*(1.-smoothstep(.14,.27,r));
float cirrus=wave*(.147+.396*Wisps.b+.235*Wisps.g)+vapor*smoothstep(.016,.092,r);
return saturate(lerp(vapor,cirrus,icefield)*Coverage)*smoothstep(.018,.166,nv)*(.241+.701*twilight);
""",{**p,'Coverage':s.f('Coverage',.948)},1,(-366,288),'Slant optical thickness')
            s.output(op,'OPACITY')
    elif kind=='Atmos':
        col=s.calc(LIGHT+"""
float3 ice=lerp(float3(.079,.221,.301),float3(.543,.718,.784),smoothstep(.053,.121,nv));
float thick=pow(smoothstep(.0,.112,nv),1.459)*exp(-max(nv-.108,0.)*23.);
float3 dawn=float3(.127,.107,.061)*exp(-abs(nl)*15.)*thick;
float3 upper=pow(saturate(nl+.271),.807)*ice*thick;
float3 rim=float3(.357,.641,.774)*exp(-abs(nv-.113)*95.)*twilight;
float emit=pow(saturate(nl+.033),2.27);
float3 edge=float3(.07,.378,.817)*emit*exp(-max(0.,nv-.17)*7.98);
float3 light=float3(.381,.787,1.)*emit*thick*2.642;
return (upper+dawn+rim+ice*.041*thick+Arc*(edge+light))*Gain*lerp(1.,smoothstep(-.217,.261,nl),Moonlight)
       *lerp(1.,smoothstep(.145,.331,length(N.xy)),Pole*step(.6,N.z));
""",{**inputs,'Gain':s.f('Limb',.811),'Arc':s.f('Arc',0.),'Moonlight':s.f('BlueHour',0.)},3,(-397,-113),'Diffuse high atmosphere')
        s.output(s.f('Density',1.),'OPACITY')
    else:raise KeyError(kind)
    s.output(col,'EMISSIVE_COLOR')
    return s.finish()

"""Actuated glass, tyre work in slush, and world-locked tread imprints."""
from ue_assets import *
from ue_fx import sample
def planes(s,v,xy):
    b=s.node('ComponentMask',xy,r=True,g=True,b=True,a=False)
    a=s.node('ComponentMask',(xy[0],xy[1]+204),r=False,g=False,b=False,a=True)
    s.link(v,b,'');s.link(v,a,'')
    s.output(b,'EMISSIVE_COLOR')
    s.output(a,'OPACITY')
    return s.finish()
def frost(tx):
    s=Shader('Hoarfrost','TRANSLUCENT',unlit=True,two=True)
    uv=s.node('TextureCoordinate',(-2337,14))
    st=s.calc('return float2(frac(ST.x*.5)*2.,ST.y);',dict(ST=uv),2,(-1991,-344))
    a=s.calc('return ST*float2(.813,.568)+float2(.137,.31);',dict(ST=st),2,(-1623,-367))
    b=s.calc('return ST*float2(1.976,1.31);',dict(ST=st),2,(-1623,31))
    thin=sample(s,tx['T_SH_Field.png'],a,'Field','MASKS',(-1188,-513))
    fronds=sample(s,tx['T_ICE_Rime_Mask.png'],b,'Fronds','MASKS',(-1189,-163))
    fine=sample(s,tx['T_ICE_Field.png'],a,'Grit','MASKS',(-1189,238))
    params=dict(ST=st,Pane=uv,Fog=thin,Crystal=fronds,Noise=fine,
          Motion=s.f('Stroke',0.),Travel=s.f('Wiped',1.),Rime=s.f('Density',.91),
          Wet=s.f('Melt',.361),Sun=s.tint('Albedo',(.338,.441,.529)))
    q=s.calc("""
float glass=1.-step(1.5,Pane.x);
float2 uv=saturate(ST);
float2 rim=min(uv,1.-uv);
float edge=max(abs(uv.x-.5),abs(uv.y-.5));
float gasket=1.-smoothstep(.017,.117,min(1.487*rim.x,rim.y)+.027*(Fog.r-.45));
float border=smoothstep(.324,.556,edge+.061*(Fog.g-.317)+.109*(Crystal.r-.33));
float cloud=saturate((Fog.g-.286)*.741+(Noise.g-.24)*.832+.102*Crystal.b);
float cover=saturate(.324+.721*cloud+.23*border+.42*gasket);
float branching=saturate(Crystal.g*.648+Crystal.b*.315+.217*Noise.b);
float2 p=float2(.066+uv.x*(2.329-.094*(1.-uv.y))-.459,(1.-uv.y)*1.56332-.05523);
float radius=max(.0001,length(p));
float phi=atan2(p.y,p.x)-.014-asin(min(.999,.0821/radius));
float angle=phi/1.53589;
float edgeW=max(.0013,fwidth(radius)*.74);
float within=smoothstep(.232-edgeW,.254+edgeW,radius)*(1.-smoothstep(1.314-edgeW,1.345+edgeW,radius));
float arc=glass*within*smoothstep(-.024,.007,angle);
float masked=arc*(1.-smoothstep(-.008,.007,angle-max(Motion,Travel)));
float water=saturate(.33+.267*Noise.b+.171*Fog.r+.229*Crystal.g);
float swarf=sin((radius+Noise.g*.00037)*248.+Fog.b*1.319)*.5+.5;
swarf=lerp(swarf,.48,smoothstep(.004,.009,fwidth(radius)));
float belt=exp(-abs(radius-1.329)*68.)*glass*smoothstep(.0,.039,angle)*(1.-smoothstep(.97,1.03,angle))*Travel;
float lip=exp(-abs(angle-Motion)*66.)*glass*within;
float white=lerp(.64*cover*(.873+.316*branching),.019*water+Wet*.091*water*swarf,masked);
white+=.19*belt*(.48+branching)+.074*lip;
float fogOnly=.043+.313*border+.091*cloud;
float ice=lerp(fogOnly,white,glass);
float3 lit=Sun*(.318+.226*Fog.r+.228*Noise.b+.321*branching);
float crystalLine=pow(saturate(Crystal.g*1.431),3.17)*cover*(1.-masked);
lit+=crystalLine*float3(.12,.18,.241);
return float4(lit,saturate((ice+.236*gasket)*Rime));
""",params,4,(-482,-226),'Blade footprint in metres, stroke memory and slush ridge')
    return planes(s,q,(-156,-171))
def spray(tx):
    s=Shader('WheelMist','TRANSLUCENT',unlit=True,two=True)
    uv=s.node('TextureCoordinate',(-2161,-421))
    # The UV row is inverted on FBX import. Undo that before decoding the seed.
    t=s.clock((-2314,137))
    q=s.calc('return float2(ST.x,1.-ST.y);',dict(ST=uv),2,(-1931,-487))
    p=dict(UV=q,T=t,Velocity=s.f('Speed',0.),Slip=s.f('Slip',0.),Wet=s.f('Water',.17))
    setup="""
float2 seed=floor((UV+.12)*.5);
float id=seed.y*1.171+seed.x*3.929;
float kind=floor(seed.x*.5);
float side=frac(seed.x*.5)*4.-1.;
float a=frac(42.161*sin(id*17.173));
float b=frac(131.239*sin(id*.649));
float speed=abs(Velocity);
float load=saturate(.054*speed+.317*abs(Slip));
float rate=(1.419+.89*load+.49*a)*(kind>.5?1.722:1.);
float age=frac(T*rate+a+b);
"""
    kick=s.calc(setup+"""
float rise=4.*age*(1.-age);
float time=age/rate;
float arc=(kind<.5?.098+.337*b:kind<1.5?.194+.374*a:.058+.231*b);
float h=load*rise*arc*(.787+abs(Slip)*.613);
float outflow=(side*(.43+.66*b)+Slip*1.69)*age*load;
float drift=-Velocity*time*(.269+.267*b);
float wobble=sin(age*6.28+id)*.18*load*age;
return 100.*float3(drift,outflow+wobble,h);
""",p,3,(-1082,-522),'Tyre-relative travel, ejection cone and gravity')
    world=s.node('Transform',(-503,-547),
        transform_source_type=u.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,
        transform_type=u.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    s.link(kick,world,'')
    s.output(world,'WORLD_POSITION_OFFSET')
    st=s.calc('return .197*UV+float2(.281,.447);',dict(UV=q),2,(-1672,256))
    noise=sample(s,tx['T_SH_Field.png'],st,'Field','MASKS',(-1438,311))
    amount=s.calc(setup+"""
float2 pc=(UV-seed*2.)*2.-1.;
float r=dot(pc,pc);
float fog=pow(saturate(1.-r),2.016)*(.9*Noise.g+.75*Noise.r)*.418;
float bead=1.-smoothstep(.147,.63,r+Noise.b*.117);
float mix=smoothstep(.036,.16,age)*(1.-smoothstep(.587,.992,age));
float life=mix*load*smoothstep(.071,.421,speed+abs(Slip));
float soft=smoothstep(18.,47.,Depth)*(1.-smoothstep(2963.,7451.,Depth));
float alpha=kind<.5?fog*(1.-Wet*.647):bead*(kind<1.5?.711-Wet*.177:.53+Wet*.376);
return saturate(alpha*life*Density*soft);
""",dict(**p,Noise=noise,Density=s.f('Density',.921),Depth=s.node('PixelDepth')),1,(-625,19),'Cold powder, grit and spray')
    s.output(amount,'OPACITY')
    s.output(s.calc('return lerp(float3(.397,.472,.559),float3(.099,.17,.241),Wet)*(.382+.619*Cloud.r);',dict(Wet=p['Wet'],Cloud=noise),3,(-643,422)),'EMISSIVE_COLOR')
    return s.finish()
def stamp(tx):
    s=Shader('Groove','TRANSLUCENT',unlit=True,two=True)
    st=s.node('TextureCoordinate',(-1952,-318))
    world=s.node('WorldPosition',(-2139,138))
    uv=s.calc('return P.xy*float2(.00183,.00115);',dict(P=world),2,(-1773,148))
    soil=sample(s,tx['T_ICE_Field.png'],uv,'Field','MASKS',(-1361,146))
    out=s.calc("""
float across=(ST.y-.5)*2.;
float x=abs(across);
float foot=1.-smoothstep(.728,.938,x+Noise.b*.15);
float pitch=ST.x*4.+x*.631+.248*step(0.,across);
float pattern=abs(frac(pitch)-.5);
float aa=max(.018,fwidth(pitch)*.643);
float chevron=smoothstep(.151-aa,.192+aa,pattern);
float bead=exp(-abs(x-.812+.081*(Noise.b-.5))*31.)*saturate(Noise.g*1.6-.147);
float cap=saturate((.432+chevron*.394)*foot+.196*bead);
float cut=1.-smoothstep(.451,.505,abs(ST.x-.5));
float3 dark=lerp(float3(.036,.051,.067),float3(.011,.021,.032),Wet);
float3 wet=dark*(1.643-.741*chevron+.671*(Noise.r-.427));
float3 powder=float3(.281,.328,.381)*saturate(.673*Noise.r+.544*Noise.g);
float alpha=Compaction*cut*saturate(cap+bead*.711);
return float4(lerp(wet,powder,bead),alpha);
""",dict(ST=st,Noise=soil,Wet=s.f('Wetness',.393),Compaction=s.f('Compaction',.73)),4,(-638,-90),'Pressure ridge at shoulder of footprint')
    return planes(s,out,(-258,-116))
def casing(tx):
    s=Shader('Casing')
    uv=s.node('TextureCoordinate',(-2254,-388))
    wide=s.calc('return float2(UV.x*4.,UV.y*1.064);',dict(UV=uv),2,(-1774,-631))
    narrow=s.calc('return float2(UV.x*11.,UV.y*2.443);',dict(UV=uv),2,(-1772,211))
    cloud=sample(s,tx['T_SH_Field.png'],wide,'Field','MASKS',(-1347,-717))
    ice=sample(s,tx['T_PH_Powder_Color.jpg'],narrow,'Chalk','COLOR',(-1269,-466))
    rime=sample(s,tx['T_ICE_Rime_Mask.png'],wide,'Fronds','MASKS',(-1267,-148))
    snow=sample(s,tx['T_PH_Powder_Grain.jpg'],narrow,'IceNormal','NORMAL',(-1263,186))
    rubber=sample(s,tx['T_PH_Grit_Grain.jpg'],narrow,'RubberGrain','NORMAL',(-1261,538))
    micro=sample(s,tx['T_SH_Wear.png'],narrow,'WearMap','MASKS',(-1260,882))
    crust=s.calc("""
float radial=abs(UV.y-.45);
float hump=exp(-pow((radial-.19)*10.,2.))+exp(-pow((radial-.343)*39.,2.))*.46;
float band=.368*saturate(hump);
float patch=.463*Field.g+.377*Crystal.r+.313*Crystal.g+.074*Wear.b+.216*Field.r;
return smoothstep(.669,1.051,band+patch-.017+Chill*.151);
""",dict(UV=uv,Field=cloud,Crystal=rime,Wear=micro,Chill=s.f('SaltLoad',.521)),1,(-774,-457),'Ice adheres at the rolled shoulders')
    s.output(s.calc("""
float3 polymer=float3(.016,.021,.026)*(.372+.817*Variation.r+.466*Scratch.g);
float granule=pow(saturate(Scratch.b*.764+.427*Variation.g),4.5);
float3 grime=polymer*(.844+.98*granule);
return lerp(grime,mixIce*float3(.54,.631,.727)*(.446+.693*Scratch.b),Crust*Crust*.82);
""",dict(Variation=cloud,Scratch=micro,mixIce=ice,Crust=crust),3,(-315,-518),'Impregnated rubber and salt lenses'),'BASE_COLOR')
    s.output(s.calc('return normalize(float3(lerp(Grain.xy*.514,Cap.xy*.936,Crust),1.));',dict(Cap=snow,Grain=rubber,Crust=crust),3,(-419,241)),'NORMAL')
    s.output(s.calc('return clamp(.381+.247*Variation.g+Crust*.266,.325,.937);',dict(Variation=micro,Crust=crust),1,(-299,547)),'ROUGHNESS')
    return s.finish()

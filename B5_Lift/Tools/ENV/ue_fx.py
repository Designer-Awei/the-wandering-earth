"""Shader graphs for generated weather fields, rock, orbital bodies and VFX."""
from ue_assets import *
def uv(s,p,scale,y=None,pos=(-1070,-620)):
    return s.calc('return Pos.xy*float2(%.10f,%.10f);'%(scale,y or scale),dict(Pos=p),2,pos,'World / cm')
def sample(s,tex,coords=None,param='Field',sampler='MASKS',loc=(-826,-605)):
    t=s.node('TextureSampleParameter2D',loc,texture=tex,parameter_name=param,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+sampler))
    if coords is not None:s.link(coords,t,'UVs')
    return t
def special(kind,tx):
    if kind=='Ablative02':
        from ue_sev import ceramic
        return ceramic(tx)
    if kind in ('ArcJet','CoreJet','Inductor'):
        from ue_sev import shader
        return shader(kind,tx)
    if kind=='Cirque':
        from ue_groundlight import cirque
        return cirque(tx)
    if kind=='Blowdown':
        from ue_departure import condensate
        return condensate(tx)
    if kind=='Scarlet':
        s=Shader('Scarlet',two=True)
        uv=s.node('TextureCoordinate',(-1972,247))
        micro=s.calc('return UV*float2(.137,.179);',dict(UV=uv),2,(-1563,376))
        field=sample(s,tx['T_SH_Field.png'],micro,'Mesophyll','MASKS',(-1231,293))
        blade=s.calc("""
float x=2.*ST.x-1.,v=1.-ST.y;
float rays=11.*x*(1.341-.39*v)+.213*sin(7.*v+4.*x);
float lace=pow(abs(cos(rays*4.7)),11.)+.21*sin(rays*15.);
float vein=pow(abs(cos(rays)),47.);
float fold=.541+.353*v+.118*sin(rays)+.107*abs(x)+.043*lace;
float3 hue=lerp(float3(.049,.0004,.0021),float3(.317,.0032,.009),saturate(fold*OpenField));
float3 inner=hue*(.38+.627*smoothstep(.017,.749,v));
float edge=smoothstep(.89,1.,v)+smoothstep(.84,1.,abs(x))*.573;
float3 rim=float3(.067,.0019,.004)*edge;
return (inner+rim)*OpenField*(.781+.429*F.g)+float3(.041,.0024,.004)*vein;
""",dict(ST=uv,OpenField=s.f('Open',1.),F=field),3,(-551,-231),'Anthocyanin and vascular tissue')
        s.output(blade,'BASE_COLOR')
        s.output(s.calc('return Blade*(.041+.069*smoothstep(.47,1.,1.-UV.y));',dict(Blade=blade,UV=uv),3,(-359,122)),'EMISSIVE_COLOR')
        s.output(s.calc('return normalize(float3((F.rg-.5)*float2(.157,.071),1.));',dict(F=field),3,(-558,589)),'NORMAL')
        s.output(s.f('PetalVelvet',.473),'ROUGHNESS');s.output(s.f('Dew',.057),'SPECULAR')
        return s.finish()
    if kind=='DockReady':
        from ue_flight import connected
        s=Shader(kind,unlit=True)
        s.output(s.calc("""
float warn=.217+.913*pow(.5+.5*sin(T*13.71),3.);
return lerp(float3(4.72,1.073,.123)*warn,float3(.121,3.861,2.741),smoothstep(41.68,41.803,T));
""",dict(T=connected(s,'Seconds',s.f('Seconds',0.))),3,(-513,82),'Dock status'),'EMISSIVE_COLOR')
        return s.finish()
    if kind in ('SeaWind','SeaFoam'):
        from ue_harbour import water,wake
        return water(tx) if kind=='SeaWind' else wake(tx)
    if kind=='Flexible':
        from ue_textile import flexible
        return flexible(tx)
    if kind=='DriveGlass':
        from ue_dashboard import display
        return display(tx)
    if kind=='Blindspot':
        from ue_rear import blindspot
        return blindspot()
    if kind in ('Hoarfrost','WheelMist','Groove','Casing'):
        from ue_sleet import frost,spray,stamp,casing
        return dict(Hoarfrost=frost,WheelMist=spray,Groove=stamp,Casing=casing)[kind](tx)
    if kind=='Repeater':
        from ue_repeater import gauge
        return gauge(tx)
    if kind=='TransitGlass':
        from ue_transit_lens import lens
        return lens(tx)
    if kind=='Laminate':
        from ue_canopy import canopy
        return canopy(tx)
    if kind in ('Radiance','Schlieren','Heatsink'):
        from ue_thermal import thermal
        return thermal(kind,tx)
    if kind=='CloudSea':
        from ue_jovian import clouds
        return clouds(tx)
    if kind=='PackIce':
        s=Shader(kind)
        field=tx['T_ICE_Field.png']
        p=s.node('WorldPosition')
        broad=sample(s,field,uv(s,p,.000097,.00028))
        micro=sample(s,field,uv(s,p,.00119,.0014,(-1040,-150)),loc=(-820,-141))
        soil=sample(s,tx['T_PH_Grit_Color.jpg'],uv(s,p,.00218,.00218,(-1043,336)),'Soil','COLOR',(-825,312))
        powder=sample(s,tx['T_PH_Powder_Color.jpg'],uv(s,p,.0018,.0018,(-1053,634)),'SnowColor','COLOR',(-843,619))
        sand=sample(s,tx['T_PH_Grit_Grain.jpg'],uv(s,p,.00218,.00218,(-1049,921)),'Rubble','NORMAL',(-823,918))
        snow=sample(s,tx['T_PH_Powder_Grain.jpg'],uv(s,p,.0018,.0018,(-1044,1185)),'SnowNormal','NORMAL',(-807,1210))
        params=dict(P=p,B=broad,D=micro)
        imprint=s.calc("""
float offset=smoothstep(500.,4890.,P.x)*660.;
float2 L=float2(P.x,P.y-offset);
float wave=8.*sin(L.x*.0011)+3.*sin(.007*L.x);
float rut=abs(abs(L.y+wave)-246.);
float other=abs(abs(P.y+17.*sin(.002*P.x))-240.);
float main=smoothstep(45.,73.,rut+B.g*27.+D.r*6.);
float bend=smoothstep(28.,67.,other+B.g*17.+D.r*15.);
float chevron=frac(L.x*.05+abs(rut)*.031+sin(L.x*.002)*.07);
float grip=smoothstep(.142,.220,chevron)*(1.-smoothstep(.34,.428,chevron));
float reveal=smoothstep(.103,.71,B.g*.73+D.g*.37);
return saturate((1.-main)*(.571+.31*reveal+.161*grip)+(1.-bend)*reveal*.57);
""",params,1,(-554,-525),'Compacted wheel tracks')
        cover=s.calc("""
float fresh=.85*B.r+.31*B.g+.22*D.g+.106*D.r-.58*Tread;
fresh+=smoothstep(790.,1539.,abs(P.y))*.54;
return smoothstep(.261,1.068,fresh);
""",dict(P=p,B=broad,D=micro,Tread=imprint),1,(-362,-319),'Churned snow')
        s.output(s.calc("""
float lum=dot(Chalk,float3(.3,.58,.12));
float3 ice=lerp(float3(.024,.037,.048),Soil.rgb*float3(.65,.878,1.06),.46);
float3 pack=lerp(Chalk*float3(.69,.86,.98),float3(.522,.641,.73),.31);
float fleck=saturate(D.r*.364+.602+D.g*.197+(D.b-.56)*.66);
return lerp(ice,pack,powder)*fleck*(.69+.42*B.b);
""",dict(powder=cover,Soil=soil,Chalk=powder,B=broad,D=micro),3,(-134,-125),'Ice and salt aggregate'),'BASE_COLOR')
        s.output(s.calc('return clamp(.21+powder*.516+B.b*.16+D.b*.19-Tread*.139,.153,.95);',dict(powder=cover,B=broad,D=micro,Tread=imprint),1,(-436,301)),'ROUGHNESS')
        s.output(s.calc('float2 n=lerp(Rubble.xy*.35,Drift.xy*.91,cap);return normalize(float3(n,1.));',dict(Rubble=sand,Drift=snow,cap=cover),3,(-412,739)),'NORMAL')
    else: return weather(kind,tx)
    return s.finish()

def weather(kind,tx):
    field=tx['T_SH_Field.png']
    if kind=='Ceiling':
        s=Shader(kind,unlit=True,two=True,sky=True)
        v=s.node('CameraVectorWS')
        t=s.clock()
        c=s.calc("""float3 ray=-Eye;
float2 st=ray.xy/max(.14,.23+ray.z);
return st*float2(.161,.083)+float2(-.00074,.0022)*Clock;""",dict(Eye=v,Clock=t),2,(-1090,-385))
        clouds=sample(s,field,c,loc=(-812,-355))
        b=sample(s,field,s.calc("return UV*float2(2.12,3.04)+Clock*.0006;",dict(UV=c,Clock=t),2,(-815,-89)),loc=(-568,-87))
        s.output(s.calc("""
float3 ray=-Eye;
float cloud=smoothstep(.09,.955,Weather.r*.86+Storm.b*.36);
float h=smoothstep(-.04,.58,ray.z);
float disk=saturate(dot(ray,normalize(float3(.87,-.491,.331))));
float light=pow(disk,11.)*.17+pow(disk,48.)*.97+pow(disk,197.)*1.48+pow(disk,4096.)*3.04;
float3 zenith=float3(.047,.11,.171)*(.59+cloud*.64);
float3 horizon=float3(.281,.394,.491);
float3 ice=lerp(horizon,zenith,h);
float3 sky=lerp(ice,float3(.339,.477,.569),pow(cloud,2.3)*.7);
sky*=.21+.77*cloud+Storm.g*.26;
sky+=light*float3(1,.822,.601)*(1.21-cloud*1.136);
return lerp(float3(.082,.111,.132),sky,smoothstep(-.44,-.035,ray.z));
""",dict(Weather=clouds,Storm=b,Eye=v),3,(-301,140),'Broken ceiling'),'EMISSIVE_COLOR')
    elif kind in ('Drift','Steam'):
        s=Shader(kind,mode='TRANSLUCENT',unlit=True,two=True)
        st=s.node('TextureCoordinate')
        tm=s.clock()
        motion={'Drift':'float2(-.041,.008)','Steam':'float2(.028,-.17)'}[kind]
        a=s.calc('return UV*float2(1.16,.5)+Clock*'+motion+';',dict(UV=st,Clock=tm),2,(-1110,-384))
        b=s.calc('return UV*float2(2.51,1.19)+Clock*.47*'+motion+';',dict(UV=st,Clock=tm),2,(-1110,144))
        low=sample(s,field,a)
        high=sample(s,field,b,loc=(-784,-135))
        calc={'Drift':"""
float2 p=abs(UV-.5)*2.;
float edge=1.-smoothstep(.12,1.,length(p));
float density=saturate((Haze.g*.65+Cloud.r*.41-.28)*1.67);
return saturate(edge*density*.664);
""",'Steam':"""
float2 p=(UV-.5)*2.;
float d=length(float2(p.x*(1.21+p.y*.23)+(Cloud.r-.5)*.61,p.y));
return saturate((1.-smoothstep(.17,.97,d))*(Cloud.b*.61+Haze.g*.45-.17)*.55);
"""}[kind]
        al=s.calc(calc,dict(UV=st,Cloud=low,Haze=high),1,(-386,157),kind+' falloff')
        s.output(s.mul(al,s.f('Density',1.),(-179,217)),'OPACITY')
        s.output(s.tint('Albedo',((.217,.317,.424) if kind=='Drift' else (.428,.571,.638)) if kind!='Steam' else (.233,.294,.317)),'EMISSIVE_COLOR')
    elif kind=='Spindrift':
        s=Shader(kind,mode='TRANSLUCENT',unlit=True,two=True)
        st=s.node('TextureCoordinate')
        t=s.clock()
        dp=s.node('PixelDepth')
        params=dict(Clock=t,UV=st)
        seed="""
float2 seed=floor(UV*.5);
float phase=frac(dot(seed,float2(.13714,.71293)));
float speed=.128+.071*frac(dot(seed,float2(.587,.179)));
float progress=frac(Clock*speed+phase);
"""
        s.output(s.calc(seed+"""
float xx=sin(Clock*2.36+seed.y)*44.+(progress-.5)*263.;
return float3(xx,2420.*(progress-.5),-831.*(progress-.5)+sin(Clock*3.+phase*6.28)*39.);
""",params,3,(-739,-299),'Wind and gravitational fall'),'WORLD_POSITION_OFFSET')
        s.output(s.calc(seed+"""
float2 p=(UV-2.*seed)*2.-1.;
float d=dot(p,p*float2(.756,1.031));
float soft=exp(-2.6*d)*(1.-smoothstep(.64,1.,d));
float wrap=smoothstep(.0,.09,min(progress,1.-progress));
float dist=smoothstep(174.,293.,Depth)*(1.-smoothstep(3943.,11752.,Depth));
return soft*wrap*dist*(.231+.514*phase);
""",dict(Clock=t,UV=st,Depth=dp),1,(-363,262),'Soft streak, close lens exclusion'),'OPACITY')
        s.output(s.tint('Albedo',(.852,1.173,1.534)),'EMISSIVE_COLOR')
    elif kind in ('Plume','Airglow'):
        from ue_volute import exhaust
        return exhaust(kind,tx)
    elif kind=='Overcast':
        from ue_volute import storm
        return storm(tx)
    elif kind=='Beam':
        s=Shader(kind,mode='ADDITIVE',unlit=True)
        uv0=s.node('TextureCoordinate')
        eye=s.node('CameraVectorWS')
        n=s.node('PixelNormalWS')
        s.output(s.calc("""
float2 p=ST*2.-1.;
float d=length(p*float2(2.17,1.));
float gain=smoothstep(.033,.977,dot(N,V));
float core=.23*exp(-6.17*d);
float haze=.088*exp(-2.08*d);
float spike=.076*exp(-abs(p.y)*32.)*pow(1.-abs(p.x),1.12);
return (1.-smoothstep(.71,1.,length(p)))*gain*(core+haze+spike);
""",dict(ST=uv0,N=n,V=eye),1,(-559,-88),'Lens scatter near a working lamp'),'OPACITY')
        s.output(s.calc('return N.x>0.?float3(2.873,2.14,1.591):float3(1.831,.118,.018);',dict(N=n),3,(-348,271)),'EMISSIVE_COLOR')
    elif kind=='Schist':
        s=Shader(kind)
        p=s.node('WorldPosition')
        n=s.node('PixelNormalWS')
        uv1=s.calc('return float2(P.x*.000081+P.y*.000044,P.y*.000036-P.z*.000169);',dict(P=p),2,(-1050,-370))
        uv2=s.calc('return float2(P.x*.00072-P.y*.00031,P.y*.00025+P.z*.00091);',dict(P=p),2,(-1050,-42))
        a=sample(s,field,uv1)
        b=sample(s,field,uv2,loc=(-820,-241))
        raw=sample(s,tx['T_PH_Moraine_Color.jpg'],uv1,'RockFace','COLOR',(-932,180))
        s.output(s.calc("""
float powder=smoothstep(.39,.827,N.z+(Rock.g-.491)*.57+(Grain.r-.43)*.54);
float lines=pow(saturate(Grain.b*.676+Rock.g*.632-.14),2.26);
float3 base=lerp(float3(.018,.027,.036),Slate*float3(.386,.515,.594),.593)*(.688+lines*.772);
float3 frost=lerp(float3(.331,.427,.53),float3(.68,.773,.842),Grain.b);
return lerp(base,frost,powder)*(.68+Rock.r*.46+Grain.g*.18);
""",dict(N=n,Rock=a,Grain=b,Slate=raw),3,(-461,-56),'Windward ice'),'BASE_COLOR')
        s.output(s.f('Rough',.84),'ROUGHNESS')
    elif kind in ('PolarAir','Ridgeline'):
        from ue_polar import air,ice
        return air(tx) if kind=='PolarAir' else ice(tx)
    elif kind in ('CoreBeam','SolarDisk'):
        from ue_polar import ray,sun
        return ray(tx) if kind=='CoreBeam' else sun(tx)
    elif kind in ('SightGlass','Horizon','TrimBand'):
        from ue_core import core
        return core(kind,tx)
    else:
        from ue_space import space
        return space(kind,tx)
    return s.finish()

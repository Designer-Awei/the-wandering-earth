"""Stage independently driven telltales and pressure relief in the engine hall."""
from ue_assets import *
from ue_fx import sample
def thermal(kind,tx):
    if kind=='Radiance':
        s=Shader(kind,unlit=True)
        glow=s.calc("""
float a=saturate(Load);
float b=saturate(Bypass);
float3 idle=float3(.024,.017,.009);
float3 hot=lerp(float3(1.13,.363,.084),float3(1.64,.922,.465),a*a);
float3 bleed=float3(.133,.691,.92);
float k=1.+.172*cos(Sector*1.43+Clock*2.7);
float bright=a*(.48+4.271*a);
return idle+(hot*bright+bleed*2.61*b)*k;
""",dict(Load=s.f('Load',.0),Bypass=s.f('Bypass',0.),Sector=s.f('Sector',0.),Clock=s.clock()),3,(-493,126),'Pickup banks and cold gas bypass')
        s.output(glow,'EMISSIVE_COLOR')
        return s.finish()
    s=Shader(kind,'TRANSLUCENT',unlit=True,two=True)
    heat=s.f('Heat',.23)
    uv=s.node('TextureCoordinate',(-2057,-263))
    tm=s.clock()
    drift=s.calc("""
float2 p=UV;
p.x+=(.011+.053*(1.-p.y))*sin(p.y*8.91-Clock*1.681);
return p*float2(.724,1.26)+float2(-.056,.146)*Clock*Speed+frac(Pos.xz*.017);
""",dict(UV=uv,Clock=tm,Pos=s.node('ObjectPositionWS'),Speed=s.f('Speed',1.)),2,(-1482,-346))
    fine=s.calc('return UV*float2(1.97,1.479)+float2(.15,.102)*Clock;',dict(UV=drift,Clock=tm),2,(-1417,63))
    flow=sample(s,tx['T_SH_Field.png'],drift,'Mist','MASKS',(-1127,-344))
    wakes=sample(s,tx['T_SH_Field.png'],fine,'Mist','MASKS',(-1068,-52))
    depth=s.node('PixelDepth',(-1271,413))
    mask=s.calc("""
float rise=saturate(1.-UV.y);
float a=abs(UV.x-.5+.091*(Cloud.g-.51)+rise*.11*(Grit.b-.572));
float v=saturate(a/(.049+.411*rise));
float coverage=(1.-smoothstep(.04,.965,v))*smoothstep(.01,.119,rise)*(1.-smoothstep(.187,.977,rise));
float dust=smoothstep(.159,.91,Cloud.r*.831+Grit.g*.416-.153*Grit.b);
return coverage*(.141+.891*dust)*smoothstep(70.,222.,Dist);
""",dict(UV=uv,Cloud=flow,Grit=wakes,Dist=depth),1,(-676,-49),'Momentum envelope')
    if kind=='Schlieren':
        label=next(n for n in dir(u.RefractionMode) if '2DOFFSET' in n.replace('_','').upper())
        s.a.set_editor_property('refraction_method',getattr(u.RefractionMode,label))
        offset=s.calc("""
return ((A.rg-.5)*.661+(B.gb-.5)*.472)*Mask*Heat*(.011/(1.+D*.000161));
""",dict(A=flow,B=wakes,Mask=mask,Heat=heat,D=depth),2,(-314,-222),'Wavering exhaust')
        s.output(offset,'REFRACTION')
        s.output(s.calc('return Envelope*.013;',dict(Envelope=mask),1,(-411,61)),'OPACITY')
        s.output(s.calc('return float3(.61,.199,.056);',{},3,(-412,277)),'EMISSIVE_COLOR')
    else:
        s.output(s.calc("""
float k=.73+.47*F.r+.31*(G.b-.41);
float3 mist=lerp(float3(.196,.274,.356),float3(.863,.306,.082),Heat);
return mist*k;
""",dict(Heat=heat,F=flow,G=wakes),3,(-324,-341),'Cold steam / hot coolant'),'EMISSIVE_COLOR')
        s.output(s.calc('return clamp(Density*Mask,0.,.814);',dict(Density=s.f('Density',.21),Mask=mask),1,(-361,241)),'OPACITY')
    return s.finish()

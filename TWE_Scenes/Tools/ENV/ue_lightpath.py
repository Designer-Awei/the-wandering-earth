"""Thermally separated streams, engine plumes and the exterior camera optical stack."""
from ue_assets import *
from ue_fx import sample

def optical(s,tx):
    s.a.set_editor_property('material_domain',u.MaterialDomain.MD_POST_PROCESS)
    s.a.set_editor_property('blendable_location',u.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING)
    uv=s.calc('return P.xy;',dict(P=s.node('ScreenPosition')),2,(-1590,-230))
    raw=s.node('SceneTexture',scene_texture_id=u.SceneTextureId.PPI_POST_PROCESS_INPUT0)
    grain=sample(s,tx['T_SH_Field.png'],uv,'Field',loc=(-931,-286))
    s.output(s.calc("""
float2 uv=UV;
float4 projected=mul(float4(normalize(SunVec.rgb),0.),ResolvedView.TranslatedWorldToClip);
float2 centre=.5+.5*float2(1.,-1.)*projected.xy/max(.005,projected.w);
float exposure=smoothstep(.03,.91,projected.w)*Power;
float2 metric=float2(1.0,.5625);
float2 loc=(uv-centre)*metric;
float r=length(loc);
float glow=1.383*exp(-15.91*r)+.248*exp(-5.128*r)+.053*exp(-2.882*r);
float3 air=glow*float3(.561,.748,.839);
float haze=(Dust.r*.31+Dust.b*.18+.753);
float ghosts=0.;
[unroll]for(int k=0;k<9;k++){
    float phase=frac((k+1.)*12.417);
    float dist=.237+phase*.443;
    float angle=sin(k*9.827+1.479);
    float2 source=centre+float2(-.051*cos(phase*14.81),dist*1.531+angle*.07);
    float2 p=(uv-source)*float2(1.56,.593);
    float b=.009+.023*frac(k*16.911);
    ghosts+=exp(-dot(p,p)/(b*b))*(.026+.054*frac(k*32.366));
}
float3 flare=exposure*(air+ghosts*float3(.611,.861,.966)*min(1.,6.*glow+.191))*haze;
flare=lerp(flare,flare*float3(1.468,1.089,.991),Warm);
float3 lift=float3(.0221,.0145,.0272)*(.731+.591*Dust.g);
float3 col=Scene.rgb;
float3 shadow=col*(.918+.118*smoothstep(.017,.56,col));
float3 rolled=shadow*(1.-.183*air)+flare+lift*Veil;
float3 ink=lerp(rolled*.41,rolled*float3(.854,.827,.909),smoothstep(.116,.692,rolled));
rolled=lerp(rolled,ink+float3(.039,.035,.056),PrintCurve);
float3 silver=rolled*float3(.939,1.027,.947)+float3(.037,.061,.038)*(1.-saturate(rolled*2.));
rolled=lerp(rolled,silver,WindowTint);
float3 ash=lerp(float3(.054,.064,.059),float3(.061,.069,.069),UV.y*UV.y);
float3 blue=rolled*float3(.747,.791,.815)+ash;
return saturate(lerp(rolled,blue,GreenCast));
""",dict(UV=uv,Scene=raw,SunVec=s.tint('GlareSource',(.893,.372,.245)),Power=s.f('Glare',.673),Veil=s.f('Veil',1.),Dust=grain,GreenCast=s.f('GreenCast',0.),Warm=s.f('Amber',0.),PrintCurve=s.f('Print',0.),WindowTint=s.f('SeaDrop',0.)),3,(-447,-71),'Projected optical scatter, veiling glare and dark toe'),'EMISSIVE_COLOR')
    return s.finish()

def currents(kind,tx):
    if kind=='Spectral':return optical(Shader(kind,unlit=True),tx)
    s=Shader(kind,'ADDITIVE',True,True)
    st=s.node('TextureCoordinate',(-2004,-144))
    tm=s.node('Time',(-2061,101))
    time=s.calc('return Manual < 0 ? Anim : Manual;',dict(Manual=s.f('CaptureTime',-1.),Anim=tm),1,(-1785,247))
    w=s.calc('return ST*float2(1.72,.747)+float2(T*Rate,0.);',dict(ST=st,T=time,Rate=s.f('Drift',.0041)),2,(-1623,141))
    streak=sample(s,tx['T_SH_Field.png'],w,'Turbulence',loc=(-1372,96))
    if kind=='Stream':
        adv=s.calc("""
float2 drift=float2(sin(T*.086+Delta.r*4.12)*.0017,(Delta.g-.5)*.0064);
return UV+drift*(smoothstep(.0,.21,UV.x)*(1.-smoothstep(.87,.998,UV.x)));
""",dict(UV=st,Delta=streak,T=time),2,(-1142,-359),'Velocity perturbation')
        gas=sample(s,tx['T_ORB_Shear_Mask.png'],adv,'Thickness','MASKS',(-894,-313))
        col=s.calc("""
float x=UV.x;
float y=UV.y;
float s=saturate((x-.109)/.849);
float t=pow(saturate((s-.19)*1.613),1.11);
float3 d=Density*Density;
float crosssection=smoothstep(.004,.156,x)*(1.-smoothstep(.922,.999,x));
float boundary=d.g*(.531+.604*Delta.r);
float knots=d.b*d.b;
float3 fog=lerp(float3(.901,.281,.109),float3(.138,.193,.373),t);
float3 rim=lerp(float3(1.274,.642,.417),float3(.191,.471,.916),t);
float3 bright=lerp(float3(1.234,.852,.664),float3(.364,.679,1.113),t);
float corona=exp(-pow(abs(s-.211)*3.92,2.));
float filament=pow(1.-min(1.,s),3.71);
float tail=pow(saturate(s),7.511);
float hot=(.062+1.231*corona+.201*filament+.287*tail);
float fade=1.-smoothstep(.17,.468,abs(y-.5));
float3 energy=(.381*fog*d.r+rim*boundary+1.471*bright*knots)*hot;
float3 strand=lerp(energy,float3(.059,.131,.233)*(.244*d.r+boundary+.587*knots)*(.391+s),Tail);
float3 oxygen=lerp(float3(.83,.433,.281),float3(.837,.701,.557),boundary);
float3 eruption=lerp(oxygen,float3(1.41,.413,.159),.331)*(.17*d.r+.381*boundary+.331*knots)*(.68+.688*filament);
strand=lerp(strand,eruption,Escape);
float3 trail=float3(.042,.194,.431)*(.171*d.r+.647*boundary+.27*knots)*pow(1.-s,3.84);
return lerp(strand,trail,Curl)*crosssection*fade*Gain;
""",dict(UV=st,Density=gas,Delta=streak,Gain=s.f('Power',1.381),Tail=s.f('Trail',0.),Escape=s.f('Escape',0.),Curl=s.f('Curl',0.)),3,(-457,-187),'Shear luminosity and ionized gas')
    elif kind=='IonJet':
        col=s.calc("""
float x=UV.x;
float width=.117+.151*x;
float dy=abs(UV.y-.5+.013*(Grain.r-.561));
float stream=exp(-pow(dy/width,2.63))*exp(-x*5.1);
float core=exp(-pow(dy/.116,4.))*exp(-x*12.31);
float flare=exp(-dy*6.216-x*7.921);
float falloff=1.-smoothstep(.44,.94,x);
float3 v=float3(.026,.344,1.124)*stream*2.337+float3(.701,1.344,2.21)*core*5.251+float3(.16,.207,.421)*flare;
return Thrust*v*(.782+.47*Grain.g)*falloff*(1.-smoothstep(.317,.5,dy));
""",dict(UV=st,Grain=streak,Thrust=s.f('Thrust',1.)),3,(-432,-159),'Exhaust core')
    else:
        col=s.calc("""
float2 d=(UV-.5)*2.;
float r=length(d);
float glow=.813*exp(-6.1*r)+.123*exp(-r*2.067);
float disc=exp(-r*32.1);
float spread=exp(-abs(d.y)*17.1-abs(d.x)*3.72);
float rays=lerp(1.,.71+Grain.g*.461,smoothstep(.0,.35,r));
return Tint.rgb*Power*rays*(glow+disc*1.161+spread*.036)*(1.-smoothstep(.54,.986,r));
""",dict(UV=st,Grain=streak,Tint=s.tint('Hue',(.213,.629,1.)),Power=s.f('Power',.482)),3,(-421,-197),'Gas scattering')
    s.output(col,'EMISSIVE_COLOR')
    view=s.node('CameraVectorWS')
    normal=s.node('PixelNormalWS')
    s.output(s.calc('return Gain*smoothstep(.03,.361,abs(dot(normalize(View),normalize(N))));',dict(Gain=s.f('Coverage',1.),View=view,N=normal),1,(-441,286)),'OPACITY')
    return s.finish()

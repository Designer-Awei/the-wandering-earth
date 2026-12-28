"""Analytical late-afternoon scatter through the lower cloud layer.
The shadowed mist is integrated only as far as scene depth. It is not a camera plate.
"""
from ue_assets import *
from ue_fx import sample
from ue_flight import connected

def low_sun(s,tx,eye,alt,clock,color):
    ray=s.calc("""
float3 d=-normalize(V);
float3 dir=float3(d.x,d.y,max(.004,abs(d.z+.108)*.924+.015));
float angle=Phase;
float2 v=float2(dir.x*cos(angle)-dir.y*sin(angle),dir.y*cos(angle)+dir.x*sin(angle));
return normalize(float3(v,dir.z));
""",dict(V=eye,Phase=s.f('DuskAngle',.47)),3,(-1661,1018),'Altitude above haze')
    dusk=s.node('TextureSampleParameterCube',(-1187,1131),texture=tx['T_PH_Dusk.hdr'],parameter_name='Sunfall',sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    s.link(ray,dusk,'UVs')
    return s.calc("""
float3 d=-normalize(Eye);
float3 sun=normalize(lerp(float3(.998,.05,.116),float3(.952,.344,.149-.15*H),smoothstep(.074,.598,H)));
float a=saturate(dot(d,sun));
float facing=pow(a,11.34);
float hot=pow(a,89.);
float focus=pow(a,3719.);
float g=dot(Late,float3(.283,.616,.101));
float gleam=saturate((log2(.73+g)-.183)*.341);
float3 cloud=lerp(float3(.157,.133,.174),float3(1.25,.664,.233),gleam);
float3 warm=lerp(cloud,float3(2.273,1.434,.799),pow(gleam,4.9));
float horizon=exp(-abs(d.z+.041)*4.31);
float3 sky=warm*(.389+.654*gleam+.365*facing)+float3(.219,.149,.217)*horizon;
sky+=float3(1.34,.926,.437)*(1.27*hot+.24*facing+focus*17.);
float soil=saturate((-d.z-.04)*2.18);
sky=lerp(sky,float3(.221,.146,.152)+float3(.581,.292,.098)*facing,soil);
float curve=smoothstep(.061,.458,H);
float3 zenith=lerp(float3(.357,.271,.329),sky,1.-smoothstep(.05,.59,d.z));
float3 amber=zenith+float3(.661,.223,.061)*pow(a,4.71)*horizon*.134;
float3 transition=lerp(amber,Orbital,curve);
return max(.0,lerp(transition*float3(.872,.594,.299),transition,curve));
""",dict(Orbital=color,Late=dusk,Eye=eye,H=alt),3,(43,44),'Late daylight to low orbit')
def trail(tx):
    s=Shader('Fibre','ADDITIVE',unlit=True,two=True)
    st=s.node('TextureCoordinate',(-1882,71))
    tm=s.clock((-1837,568))
    adv=s.calc('return float2(UV.x*5.594-T*.97,UV.y*.92);',dict(UV=st,T=tm),2,(-1453,-242))
    grain=sample(s,tx['T_SH_Field.png'],adv,'Noise','MASKS',(-1161,-176))
    s.output(s.calc("""
float x=UV.x;
float y=abs(UV.y-.5+.039*x*sin(x*22.+Tip.g*8.4));
float u=1.-smoothstep(.3,1.,x);
float2 base=exp(-float2(274.,32.)*y*y);
float core=exp(-x*8.84);
float wind=lerp(1.,.271+.916*Tip.g,smoothstep(.04,.81,x));
float plume=(core+.136*exp(-x*2.62))*base.x+Diffuse*base.y*(.816+.211*Tip.g);
return float3(1.271,1.147,.894)*Gain*plume*wind*u;
""",dict(UV=st,Tip=grain,Gain=s.f('Power',1.),Diffuse=s.f('Diffuse',.3)),3,(-446,-170),'Water vapour and hot core'),'EMISSIVE_COLOR')
    s.output(connected(s,'Wake',s.f('Wake',1.)),'OPACITY')
    return s.finish()

VOLUME="""
struct Condensation {
    float layer(Texture2D values, SamplerState smp,float3 p) {
        float3 i=floor(p);
        float3 f=frac(p);
        f=f*f*(3.-2.*f);
        float2 uv=(i.xy+float2(37.,17.)*i.z+f.xy+.5)/256.;
        float2 taps=Texture2DSampleLevel(values,smp,uv,0.).rg;
        return lerp(taps.x,taps.y,f.z);
    }
    float base(float3 p){
        float upper=(p.z-103.)/106.;
        float lower=(p.z+193.)/99.;
        float bed=.607-abs(lower)*.32;
        float sky=.617-abs(upper)*.36;
        float3 veil=(p-float3(251.,-132.,-107.))/float3(80.,33.,133.);
        float3 bank=(p-float3(223.,-67.,-169.))/float3(67.,39.,56.);
        float local=max(.856-.397*length(veil),.799-.321*length(bank));
        float3 foot=(p-float3(563.,-18.,-284.))/float3(124.,142.,64.);
        local=max(local,.751-.281*length(foot));
        float inlet=(p.z+226.)/54.;
        float foil=.478-.195*abs(inlet)-abs(p.x-621.)*.00091;
        float land=saturate((p.x-357.)*.0024);
        float farFog=max(max(lerp(bed-.162,bed,land),sky),foil)-.58*(1.-smoothstep(348.,711.,p.x));
        float harbour=.27*exp(-pow((p.y-281.)/167.,2.)-pow((p.x-812.)/296.,2.));
        // Sheared wind across the launch shaft. A torn lower sheet, a full pass
        // inside the denser layer, then wisps along its leeward upper edge.
        float3 gasket=(p-float3(45.,-31.,94.))/float3(64.,97.,19.);
        float3 plume=(p-float3(37.,63.,134.))/float3(125.,121.,52.);
        float wave=p.z-176.+.124*p.y+.083*p.x;
        float3 crossing=float3((p.x-11.)/225.,(p.y+22.)/215.,wave/54.);
        float3 crest=(p-float3(104.,-64.,226.))/float3(136.,93.,32.);
        float thin=max(.693-.226*length(gasket),.781-.302*length(plume));
        float curtain=max(.994-.369*length(crossing),.749-.312*length(crest));
        float solid=max(thin,curtain)-.47*(1.-smoothstep(51.,89.,p.z));
        return max(max(farFog-harbour,local),solid);
    }
    float vapor(Texture2D values, SamplerState smp,float3 p,float wind){
        float3 q=p*float3(.00815,.00871,.0121)+float3(16.43,19.291+wind,2.379);
        float low=layer(values,smp,q);
        float mid=layer(values,smp,2.136*q);
        float ridge=abs(layer(values,smp,q*4.454)-.538);
        float b=low*.623+mid*.244-ridge*.328+.031;
        return base(p)+b-.866;
    }
    float density(Texture2D values,SamplerState smp,float3 p,float wind,float b){
        float3 q=p*float3(.00815,.00871,.0121)+float3(16.43,19.291+wind,2.379);
        float cell=abs(layer(values,smp,q*9.167)-.51);
        float tuft=layer(values,smp,q*18.31);
        float fine=layer(values,smp,q*34.18);
        return saturate((b-.121*cell+.079*tuft+.058*fine-.054)*3.43);
    }
};
Condensation mist;
float3 d=-normalize(Eye);
float3 p0=(Origin.xyz-Centre.xyz)*.01;
float rise=H*H*4281.;
p0.z+=rise;
float4 screen=mul(float4(d,0.),ResolvedView.TranslatedWorldToClip);
float along=SceneZ*.01/max(.179,screen.w);
float3 sun=normalize(lerp(float3(.998,.05,.116),float3(.952,.344,.149-.15*H),smoothstep(.074,.598,H)));
float a=saturate(dot(d,sun));
float halo=pow(a,8.64);
float glow=pow(a,74.);
float descent=saturate(.92-1.431*H);
float3 white=float3(1.438,.791,.279);
float3 daylight=float3(.757,.891,1.351);
float3 dawn=lerp(daylight,white,saturate(1.19-H*1.69));
float3 dusk=lerp(float3(.137,.211,.352),float3(.039,.033,.069),saturate(1.28-H*2.77));
float3 thickTint=lerp(float3(.279,.467,.694),float3(.351,.181,.089),saturate(1.19-H*1.69));
float adv=.00743*Clock;
float3 scatter=0.;
float alpha=0.;
float air=max(0.,Haze)*(.000162+.000121*halo);
float fog=0.;
float jitter=frac(52.982*.5*frac(dot(floor(ScreenUV.xy*float2(3117.,1741.)),float2(.06711056,.00583715))));
float dist=9.;
float stepLength=6.1;
float trans=1.;
[branch]if(H<.55){
[loop]for(int i=0;i<52;++i){
    if(dist>=along||trans<.016)break;
    float stepSize=min(stepLength,max(.01,along-dist));
    float t=dist+stepSize*(.31+jitter*.38);
    float3 p=p0+d*t;
    float b=mist.vapor(Values,ValuesSampler,p,adv);
    [branch]if(b>-.103){
        float cover=mist.density(Values,ValuesSampler,p,adv,b);
        [branch]if(cover>.001){
            float h1=max(.0,mist.vapor(Values,ValuesSampler,p+sun*18.,adv));
            float h2=max(.0,mist.vapor(Values,ValuesSampler,p+sun*46.,adv));
            float h3=max(.0,mist.vapor(Values,ValuesSampler,p+sun*102.,adv));
            float shadow=exp(-7.748*h1-6.817*h2-4.61*h3);
            float edge=pow(saturate(1.-cover),2.29)*saturate(shadow+.391);
            float powder=shadow*(.67+.381*halo+.194*glow)+edge*.237;
            float layer=1.-exp(-stepSize*cover*.0531*Thickness);
            float glint=pow(halo,2.991)*(1.42+.57*shadow)*edge;
            float up=saturate((p.z+212.)*.0097);
            float3 c=dusk*(.731+.69*up)+thickTint*(.107+.254*halo);
            c+=dawn*(.819*powder+.274*glint+.09*glow);
            c=lerp(c,thickTint+.131*dawn,saturate(t*.000321)*.571);
            float coldFront=1.-smoothstep(276.,527.,t);
            float over=smoothstep(29.,87.,p.z);
            float shaft=smoothstep(88.,225.,p.z);
            float light=shadow+.71*shaft;
            float visibility=exp(-pow((rise-183.)/35.,2.));
            float3 absorb=lerp(float3(.038,.052,.083),float3(.362,.251,.284),shaft);
            float3 lit=lerp(absorb,dawn*(.552+.482*halo+.19*glow),saturate(.659*light+.131));
            lit+=dawn*((.162+.541*halo+.414*glow)*(1.-cover*.743)+.493*visibility);
            lit+=float3(.167,.261,.393)*shaft*shaft;
            c=lerp(c,lerp(float3(.027,.029,.067)+.041*c,lit,over),coldFront);
            scatter+=trans*c*layer;
            trans*=1.-layer;
        }
    }
    float airAbsorb=1.-exp(-air*stepSize);
    scatter+=trans*airAbsorb*(thickTint*(.576+.612*halo)+.386*glow*dawn);
    trans*=1.-airAbsorb;
    dist+=stepLength;
    stepLength*=1.0581;
}}
alpha=saturate(1.-trans);
return float4(scatter/max(.001,alpha),alpha*(1.-smoothstep(.313,.551,H)));
"""
def volume(tx):
    s=Shader('Stratum','TRANSLUCENT',unlit=True,two=True)
    s.a.set_editor_property('disable_depth_test',True)
    noise=s.node('TextureObjectParameter',(-1287,-742),texture=tx['T_LFT_Cellular_Mask.png'],parameter_name='Lattice',sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    eye=s.node('CameraVectorWS',(-1772,-492))
    origin=s.node('CameraPositionWS',(-1789,-39))
    obj=s.node('ObjectPositionWS',(-1637,253))
    depth=s.node('SceneDepth',(-2018,576))
    args=dict(Eye=eye,SceneZ=depth,Origin=origin,Centre=obj,ScreenUV=s.node('ScreenPosition'),Clock=s.clock(),H=connected(s,'Height',s.f('Height',.572)),Haze=s.f('Haze',.69),Thickness=s.f('Opacity',.891),Values=noise)
    march=s.calc(VOLUME,args,4,(-783,83),'Depth-limited integration of the ascent volume')
    color=s.node('ComponentMask',(-354,11),r=True,g=True,b=True,a=False)
    opacity=s.node('ComponentMask',(-336,283),r=False,g=False,b=False,a=True)
    s.link(march,color,'');s.link(march,opacity,'')
    s.output(color,'EMISSIVE_COLOR');s.output(opacity,'OPACITY')
    return s.finish()

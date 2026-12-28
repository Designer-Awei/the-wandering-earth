from ue_assets import *
from ue_fx import sample

def core(kind,tx):
    if kind=='SightGlass':
        s=Shader(kind,'TRANSLUCENT',unlit=True)
        uv=s.node('TextureCoordinate')
        wear=sample(s,tx['T_SH_Wear.png'],uv,'Scratches')
        grain=sample(s,tx['T_SH_Field.png'],s.calc('return UV*.621;',dict(UV=uv),2,(-1008,194)),'Packing',loc=(-823,194))
        normal=s.node('PixelNormalWS')
        props=dict(UV=uv,G=grain,W=wear,E=s.node('CameraVectorWS'),N=normal)
        s.output(s.calc("""
float side=pow(1.-abs(dot(E,N)),3.);
float smear=smoothstep(.4,.92,W.b)*(.5+G.g*.72);
float3 sky=lerp(float3(.069,.167,.193),float3(.364,.429,.471),side);
return sky*(.67+.57*G.g+smear*.64);
""",props,3,(-321,-114)),'EMISSIVE_COLOR')
        s.output(s.calc("""
float side=pow(1.-abs(dot(E,N)),3.);
float edge=smoothstep(1.521,1.817,max(abs(UV.x),abs(UV.y))+.147*(G.r-.38));
float edge2=1.-smoothstep(.043,.136,abs(UV.x));
float dirt=.13*smoothstep(.49,.973,W.b)*(.38+G.g);
return saturate(Clarity+dirt+.641*side+(.396*edge+.25*edge2)*(.38+W.g));
""",dict(props,Clarity=s.f('Veil',.057)),1,(-333,271)),'OPACITY')
    elif kind=='Horizon':
        s=Shader(kind,unlit=True)
        st=s.node('TextureCoordinate')
        clock=s.clock()
        power=s.f('Phase',.0);wind=s.f('Wind',1.)
        uv0=s.calc('return float2(UV.x*.815+Clock*Wind*.00461,UV.y*.421);',dict(UV=st,Clock=clock,Wind=wind),2,(-1182,131))
        sky=sample(s,tx['T_SH_Field.png'],uv0)
        hills=sample(s,tx['T_SH_Field.png'],s.calc('return float2(UV.x*.73,.352);',dict(UV=st),2,(-1021,-177)),loc=(-768,153))
        signals=sample(s,tx['T_COR_Telemetry_Panel.png'],st,'Readout','COLOR',(-715,426))
        ray=s.calc("""
float a=1.768+.731*UV.x+.00241*Wind*Clock;
return normalize(float3(cos(a),sin(a),.082+.469*(.684-UV.y)));
""",dict(UV=st,Wind=wind,Clock=clock),3,(-1517,709))
        late=s.node('TextureSampleParameterCube',(-1069,659),texture=tx['T_PH_Dusk.hdr'],parameter_name='Sunfall',sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        s.link(ray,late,'UVs')
        s.output(s.calc("""
float2 q=UV;
float y=1.-UV.y;
float2 sun=float2(.61,.264+.291*Phase);
float dist=length((UV-sun)*float2(1.,.5454));
float luma=dot(Late,float3(.251,.658,.091));
float g=saturate((log2(.25+luma)-.121)*.421);
float h=smoothstep(.121,.647,UV.y);
float3 top=lerp(float3(.069,.088,.151),float3(.387,.299,.271),g);
float3 warm=lerp(float3(.232,.109,.047),float3(1.319,.535,.117),g);
float3 rgb=lerp(top,warm,h);
float mist=smoothstep(.29,.748,.23*Cloud.g+g*.831);
rgb*=.743+.216*mist+.131*Cloud.r;
rgb+=float3(1.391,.478,.051)*.051/(.051+dist)+float3(1.816,.767,.211)*exp(-23.*dist);
rgb+=float3(3.46,2.263,1.4)*(1.-smoothstep(.041,.043,dist))*(.651+.39*g);
float ridge=.266+.184*Terrain.g+.024*sin(q.x*23.);
float rear=.337+Terrain.r*.136+.033*sin(q.x*22.);
float basin=smoothstep(.055,.4,abs(q.x-.61));
ridge=lerp(.381+.026*(Terrain.g-.46),ridge,basin);
rear=lerp(.395+.041*(Terrain.r-.54),rear,basin);
float coverage=smoothstep(y-.001,y+.001,rear);
rgb=lerp(rgb,float3(.114,.066,.064)+rgb*.189,coverage);
if(y<ridge)rgb=float3(.038,.032,.039)+Terrain.b*.031+pow(saturate(y/.45),3.91)*float3(.083,.049,.021);
if(y<ridge-.031-.149*Terrain.r)rgb*=.479;
float flag=.241-q.x;
float pole=(1.-smoothstep(.0016,.0027,abs(flag)))*step(y,.59);
float shift=y-.525-.014*sin(Clock*Wind*6.3+flag*59.)*smoothstep(.0,.095,flag)-.141*flag;
float banner=step(0.,flag)*step(flag,.107)*step(0.,shift)*step(shift,.051);
rgb=lerp(rgb,float3(.014,.013,.026),saturate(pole+banner));
if(abs(q.y-.61)<.002 && frac(28.*q.x)<.31)rgb+=float3(.43,.278,.129);
if(abs(q.x-.923)<.009 && frac(q.y*19.)<.068 && abs(q.y-.5)<.31)rgb+=.419;
if(q.y<.134 || q.y>.859)rgb=rgb*.061+float3(.016,.022,.037);
if(length((q-float2(.037,.068))*float2(1.,.5454))<.009)rgb=float3(2.,.061,.01);
return (rgb+Labels*.996)*(.978+.022*cos(UV.y*623.));
""",dict(UV=st,Phase=power,Clock=clock,Wind=wind,Cloud=sky,Terrain=hills,Labels=signals,Late=late),3,(-358,-96),'Descending sun • wind independent of load'),'EMISSIVE_COLOR')
    elif kind=='TrimBand':
        s=Shader(kind,unlit=True)
        st=s.node('TextureCoordinate',(-2219,-188))
        face=sample(s,tx['T_COR_Trim_Panel.png'],st,'Face','COLOR',(-847,-581))
        p=dict(UV=st,Brake=s.f('Brake',.0),Coast=s.f('Coast',.0))
        glyph=s.calc("""
float predicted=step(.5,UV.x);
float x=frac(UV.x*2.)*.5;
float q=(x-.053)/.094;
float a=q-step(3.,q)*.219;
float i=clamp(floor(a),0.,3.);
float value=round(clamp((Brake+Coast*predicted)*1000.,0.,9999.));
float digit=fmod(floor(value*pow(10.,i-3.)),10.);
float dx=saturate(a-i);
if((i==0. && value<1000.) || (q>3. && q<3.219))dx=.001;
float dy=saturate((UV.y-.305)/.296);
return float2((digit+dx)*.1,.011+dy*.978);
""",p,2,(-1362,-12),'Tenths of a percent')
        digits=sample(s,tx['T_COR_Numeric_Panel.png'],glyph,'Numbers','COLOR',(-926,-55))
        s.output(s.calc("""
float y=UV.y;
float x=(UV.x-.06836)/.8628;
float u=frac(UV.x*2.)*.5;
float dec=length((float2(u,y)-float2(.343,.539))*float2(2.,1.));
float d=max(Digits.r*(1.-step(.332,u)*step(u,.354)),1.-smoothstep(.011,.017,dec));
float3 cyan=float3(.321,1.187,1.374);
float3 amber=float3(1.91,.797,.136);
float3 rgb=Face.rgb*1.061;
float target=Brake+Coast;
float3 green=float3(.296,1.59,.786);
if(abs(target-1.)<.05001)amber=green;
else if(target>1.05)amber=float3(2.44,.132,.025);
if(y>.281 && y<.608)rgb+=d*(UV.x<.5?cyan:amber);
if(x>=0. && x<1. && y>.664 && y<.862){
    if(y<.711 && x<Brake/1.2)rgb=cyan;
    if(abs(x-Brake/1.2)<.0041 && y<.791)rgb=cyan;
    if(y>.792 && y<.848 && x<target/1.2 && frac(24.*x)<.587)rgb=amber;
    if(abs(x-target/1.2)<.0051 && y>.735)rgb=amber;
}
return rgb*(.974+.026*cos(638.*y));
""",dict(p,Digits=digits,Face=face),3,(-411,-42),'Solid actual / dashed at release'),'EMISSIVE_COLOR')
    else:raise KeyError(kind)
    return s.finish()

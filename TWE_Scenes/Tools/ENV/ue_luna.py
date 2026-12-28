"""Ejecta with separate shading models for near shards, optical dust and the disc."""
from ue_assets import *
from ue_fx import sample
def lunar(kind,tx):
    s=Shader(kind,'TRANSLUCENT' if kind in ('Ejecta','Accretion') else 'OPAQUE',True,kind!='Luna')
    st=s.node('TextureCoordinate',(-1932,-443))
    if kind=='Accretion':
        t=s.clock()
        uv=s.calc('return UV*float2(1.311,.84)+float2(Clock*.001,Clock*.00043);',dict(UV=st,Clock=t),2,(-1593,-627))
        st2=s.calc('return float2(2.17*C.x+.67*C.y,.18*C.x+2.661*C.y);',dict(C=uv),2,(-1566,-183))
        ff=sample(s,tx['T_SH_Field.png'],uv,'Noise','MASKS',(-1221,-571))
        f2=sample(s,tx['T_SH_Field.png'],st2,'Noise','MASKS',(-1214,-107))
        s.output(s.calc("""
float h=UV.y+.069*(Dust.r-.51);
float edge=smoothstep(-.013,.163,h)*(1.-smoothstep(.679,1.,h));
float start=smoothstep(.026,.277,UV.x)*(1.-smoothstep(.713,.981,UV.x));
float phase=exp(-abs(h-.193)*6.31)*.436;
float base=saturate(.38+.391*Dust.r+.461*Flecks.g+.131*Flecks.b);
return start*edge*pow(base,1.85)*Gain*(.497+phase);
""",dict(UV=st,Dust=ff,Flecks=f2,Gain=s.f('Depth',.341)),1,(-461,27),'Fine plume opacity'),'OPACITY')
        s.output(s.tint('Haze',(.071,.079,.094)),'EMISSIVE_COLOR')
    elif kind=='Ejecta':
        coarse=sample(s,tx['T_SH_Field.png'],st,'Field',loc=(-1195,-413))
        brush=s.calc('return float2(V.x*2.97+V.y*.41,V.y*1.783);',dict(V=st),2,(-1571,111))
        fine=sample(s,tx['T_SH_Field.png'],brush,'Field',loc=(-1195,33))
        op=s.calc("""
float x=UV.x; float y=UV.y;
float edge=smoothstep(.018,.298,x)*smoothstep(.017,.214,1.-x);
float ripple=Low.r*.218+Low.g*.111+High.r*.186-.261;
float dist=abs(y-.45+.078*sin(5.1*x)+ripple*.617);
float dust=pow(saturate((Low.g*.851+Low.b*.587+High.r*.831+High.g*.418-.971)),1.41);
return edge*exp(-dist*6.12)*Halo*Density*dust*smoothstep(0.,.21,y)*smoothstep(.0,.22,1.-y);
""",dict(UV=st,Low=coarse,High=fine,Density=s.f('Density',.1),Halo=s.f('Halo',1.2)),1,(-473,-57),'Optical thickness')
        s.output(op,'OPACITY')
        s.output(s.tint('Mist',(.163,.177,.196)),'EMISSIVE_COLOR')
    elif kind=='Shard':
        base=sample(s,tx['T_PH_Moraine_Color.jpg'],st,'Stone','COLOR',(-1257,-523))
        grit=sample(s,tx['T_PH_Grit_Color.jpg'],st,'Grit','COLOR',(-1261,-135))
        normal=sample(s,tx['T_PH_Grit_Grain.jpg'],st,'Rough','NORMAL',(-1217,275))
        grain=sample(s,tx['T_SH_Field.png'],st,'Field',loc=(-1164,684))
        col=s.calc("""
float3 n=normalize(Normal+Roughness.xyy*.681);
float3 l=normalize(Solar.rgb);
float3 v=normalize(View);
float incidence=dot(n,l);
float sun=smoothstep(-.052,.16,incidence)*saturate(incidence);
float glint=pow(saturate(dot(reflect(-l,n),v)),13.84)*Facets;
float rock=dot((Grit*.961+Stone*.533),float3(.384,.522,.217));
float p=rock*(.722+Dust.g*.517);
float3 a=lerp(float3(.071,.084,.087),float3(.61,.711,.714),saturate(p*2.71))*p*2.383;
float3 cold=float3(.0181,.0247,.0277)+p*.043;
return cold+Gain*(a*sun*2.116+float3(.353,.407,.463)*glint*sun);
""",dict(Solar=s.tint('Solar'),Normal=s.node('PixelNormalWS'),View=s.node('CameraVectorWS'),Stone=base,Grit=grit,Roughness=normal,Dust=grain,Gain=s.f('Gain',1.),Facets=s.f('Facets',.5)),3,(-412,-230),'Frozen silicates')
        s.output(col,'EMISSIVE_COLOR')
    else:
        # 16-bit G16 heights, not an 8-bit colour compression. Central differences
        # in texel space recover slant lighting at the edge of the disc.
        pos=s.calc('return float2(frac(UV.x+Roll),clamp(UV.y,.001,.999));',dict(UV=st,Roll=s.f('Spin',0.)),2,(-1630,-731))
        albedo=sample(s,tx['T_ORB_Lunar.tif'],pos,'Albedo','COLOR',(-1217,-822))
        relief=s.node('TextureObjectParameter',(-1254,-398),texture=tx['T_ORB_Altimetry_Mask.tif'],parameter_name='Relief',sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
        st2=s.calc('return UV*float2(21.137,11.417);',dict(UV=st),2,(-1608,101))
        field=sample(s,tx['T_SH_Field.png'],st2,'Field',loc=(-1277,104))
        st3=s.calc('return ST*3.7142+float2(.151,.791);',dict(ST=st2),2,(-1568,405))
        micro=sample(s,tx['T_SH_Field.png'],st3,'Field',loc=(-1256,449))
        col=s.calc("""
float3 n=normalize(Normal);
float3 sun=normalize(float3(-.691,-.151,.329));
float v=saturate(dot(n,normalize(Eye)));
float2 stepU=float2(.0001736111,0.);
float2 stepV=float2(0.,.0003472222);
float h0=Texture2DSampleLevel(Topo,TopoSampler,Coord,0.).r;
float east=Texture2DSampleLevel(Topo,TopoSampler,Coord+stepU,0.).r;
float west=Texture2DSampleLevel(Topo,TopoSampler,Coord-stepU,0.).r;
float north=Texture2DSampleLevel(Topo,TopoSampler,Coord-stepV,0.).r;
float south=Texture2DSampleLevel(Topo,TopoSampler,Coord+stepV,0.).r;
float2 slope=float2(east-west,north-south)*float2(18.25,17.341)*Terrain;
float cavity=clamp((4.*h0-west-east-north-south)*17.738,-.33,.391);
float lambert=saturate(dot(n,sun)*.839+.185-dot(slope,float2(.941,-.351)));
float terrain=max(.121,lambert+cavity*.86);
float lon=6.28318531*UV.x;
float lat=3.14159265*(.5-UV.y);
float3 q=float3(cos(lon)*cos(lat),-sin(lon)*cos(lat),sin(lat));
float3 impact=normalize(float3(-.457485,-.887013,-.062581));
float3 u=normalize(cross(impact,float3(0.,0.,1.)));
float3 b=normalize(cross(impact,u));
float2 p=float2(dot(q,u),dot(q,b));
float r=length(p);
float a=atan2(p.y,p.x);
float grain=Grain.r+.362*Micro.g-.662;
float jitter=.007*grain+.0019*(Micro.b-.5);
float twist=a+.008*sin(11.*a)+.027*sin(4.*a)+jitter+.021*grain+.009*Micro.b;
float angular=saturate(1.-.354*fwidth(a)*160.);
float cut=pow(saturate(.56+.44*cos(twist*57.+3.17*sin(18.*a)+r*5.46)),3.47);
float split=pow(saturate(cos(127.*twist+.88*sin(214.*a)+r*8.77)),6.13);
float streak=sin(479.*a+2.69*Grain.b+Micro.g)*cos(a*223.-r*13.+5.29*Grain.r);
float ray=pow(abs(streak),1.746)*angular;
float fissure=pow(saturate(cos(twist*311.+11.*r+Grain.b*1.257)),11.216)*angular;
float field=smoothstep(.012,.074,r)*(1.-smoothstep(.183,.551,r)) * smoothstep(.53,.84,dot(impact,q))*Impact;
float fractures=(.209*cut+.349*split+.331*fissure+.361*ray)*field*smoothstep(.204,.716,Grain.g+.41*grain);
float ring=exp(-abs(r-.057-.008*grain)*258.)*Impact;
float depression=exp(-pow(r*24.9,2.21))*Impact;
float limestone=dot(Stone,float3(.276,.618,.106));
float soil=clamp(.341+1.42*pow(max(.002,limestone),.59)+.249*grain+.338*(Micro.g-.497),.13,1.21);
float surface=soil*(1.-.849*min(.93,fractures))*(1.-.521*depression)+ring*.071;
float3 sky=float3(.010,.013,.013)*(.823+.526*Micro.b);
float shadow=(.122+.826*pow(1.-v,1.329));
float3 light=surface*float3(.411,.428,.412)*shadow*terrain;
float3 haze=float3(.121,.143,.151)*(.046+.031*field+.121*ray*field);
return max(.0,sky+light+haze);
""",dict(Normal=s.node('PixelNormalWS'),Eye=s.node('CameraVectorWS'),UV=st,Coord=pos,Topo=relief,Stone=albedo,Grain=field,Micro=micro,Impact=s.f('Impact',1.),Terrain=s.f('Terrain',1.)),3,(-482,-273),'LROC albedo, LOLA slopes and impact ejecta')
        s.output(col,'EMISSIVE_COLOR')
    return s.finish()

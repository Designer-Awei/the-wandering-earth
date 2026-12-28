"""Grazing Jovian light, high-magnification view of a collector passing the limb."""
from ue_assets import *
from ue_fx import sample

def clouds(tx):
    sh=Shader('CloudSea',unlit=True)
    facing=sh.node('PixelNormalWS',(-1923,-617))
    view=sh.node('CameraVectorWS',(-1823,-303))
    st=sh.calc("""
float3 n=normalize(N);
float2 uv=float2(n.y,-n.z);
return float2(.531,.537)+uv*float2(.974,2.251)+float2(.086*uv.y,-.043*uv.x);
""",dict(N=facing),2,(-1569,-812),'Clip the disc near the swirls')
    st2=sh.calc("""
float3 n=normalize(N);
float2 uv=float2(n.y,-n.z);
return float2(.562,.459)+uv*float2(1.123,2.16)+float2(.212*uv.y,-.269*uv.x);
""",dict(N=facing),2,(-1523,-328),'Secondary storm layer')
    source=sh.node('TextureObjectParameter',(-1372,-1094),texture=tx['T_ORB_Vortex.jpg'],parameter_name='Vortex',sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    storm=sh.calc("""
float3 low=Texture2DSampleLevel(Data,DataSampler,UV,1.03).rgb;
float3 hi=Texture2DSampleLevel(Data,DataSampler,UV,2.17).rgb;
return lerp(low,hi,.493);
""",dict(Data=source,UV=st),3,(-1129,-822),'Integrate atmospheric detail')
    pearl=sample(sh,tx['T_ORB_Perijove.jpg'],st2,'Pearl','COLOR',(-1198,-411))
    surface=sample(sh,tx['T_ORB_Jupiter.png'],sh.node('TextureCoordinate',(-1438,32)),'Map','COLOR',(-1083,12))
    col=sh.calc("""
float3 n=normalize(N);
float3 v=normalize(Eye);
float gas=dot(Belt,float3(.421,.493,.086));
float age=dot(Marble,float3(.212,.692,.096));
float t=dot(Whirl,float3(.341,.554,.105));
float mask=1.-smoothstep(.249,.337,max(abs(n.y),abs(n.z)*2.24));
float tone=saturate(.731*pow(max(.001,t),.48)+.325*pow(max(.001,age),.39));
float raw=lerp(.92*gas,tone,mask);
float nl=dot(normalize(float3(-.13,1.,.117)),n);
float light=smoothstep(-.193,.369,nl);
float root=pow(saturate((raw-.041)*1.312),1.46);
float3 clay=lerp(float3(.052,.011,.021),float3(.558,.206,.133),smoothstep(.016,.674,root));
float3 high=lerp(float3(.413,.158,.112),float3(1.373,1.024,.827),smoothstep(.274,.743,root));
float3 base=lerp(clay,high,smoothstep(.207,.714,raw))*(.412+1.361*root);
float3 lit=base*float3(.968,.863,.828)*(.226+1.229*light*light);
float3 sheen=(Marble-age)*float3(.042,.051,.047)*mask;
float ring=saturate(1.-dot(n,v));
float edge=smoothstep(-.036,.192,n.y);
float3 storm=Power*(.454+.406*edge)*max(.007,(lit+sheen)+float3(.012,.005,.017)+pow(ring,4.11)*float3(.128,.046,.033));
float terminator=1.-.743*exp(-10.19*abs(n.y+.02));
return storm*float3(.996,.862,.694)*terminator+float3(.073,.071,.102)*edge*edge;
""",dict(N=facing,Eye=view,Whirl=storm,Marble=pearl,Belt=surface,Power=sh.f('Flux',1.)),3,(-462,-251),'Vermilion belts under a setting sun')
    sh.output(col,'EMISSIVE_COLOR')
    return sh.finish()

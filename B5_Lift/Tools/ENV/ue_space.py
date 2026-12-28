"""Optical surfaces for the orbital and upper-atmosphere scenes in UE.
All lighting vectors here are given in the Earth close-up's UE world frame.
"""
from ue_assets import *
from ue_fx import sample
SUN=(.548,-.787,.293)
def visor(tx):
    s=Shader('Visor',unlit=True)
    s.a.set_editor_property('material_domain',u.MaterialDomain.MD_POST_PROCESS)
    s.a.set_editor_property('blendable_location',u.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING)
    st=s.node('ScreenPosition')
    raw=s.node('SceneTexture',scene_texture_id=u.SceneTextureId.PPI_POST_PROCESS_INPUT0)
    coord=s.calc('return Coord.xy;',dict(Coord=st),2,(-1080,-315))
    ink=sample(s,tx['T_ORB_HUD.png'],coord,'Artwork','COLOR',(-810,-342))
    s.output(s.calc("""
float2 p=2.*UV-1.;
float d=dot(p,p*float2(.62,.873));
float scatter=smoothstep(.56,1.34,d)*.45;
float corners=smoothstep(.12,.85,p.y)*smoothstep(.423,.66,abs(p.x));
float rim=smoothstep(.433,.964,p.y)*.63;
float3 field=Scene.rgb*(1.-scatter)*(1.-rim)*(1.-.641*corners)+float3(.001,.01,.019)*scatter;
return lerp(field,Marks.rgb*1.39,saturate(Opacity*Level));
""",dict(UV=coord,Scene=raw,Marks=ink,Opacity=(ink,'A'),Level=s.f('Signal',.977)),3,(-420,37),'Helmet projection'),'EMISSIVE_COLOR')
    return s.finish()
OPTICAL="""
float3 N=normalize(Normal);
float3 L=normalize(Sun.rgb);
float3 V=normalize(Eye);
float nl=dot(N,L);
float nv=saturate(dot(N,V));
float day=smoothstep(-.166,.186,nl);
float sun=pow(saturate(nl),.62);
float limb=1.-nv;
"""
def space(kind,tx):
    if kind in ('Shard','Luna','Ejecta','Accretion'):
        from ue_luna import lunar
        return lunar(kind,tx)
    if kind in ('Stream','Spectral','IonJet','Stellar'):
        from ue_lightpath import currents
        return currents(kind,tx)
    if kind=='Visor':return visor(tx)
    if kind=='PressureVisor':
        from ue_glint import faceplate
        return faceplate(tx)
    if kind=='BoilerPlume':
        from ue_sunrise import steam
        return steam(tx)
    if kind in ('Cells','Shield'):return hardware(kind,tx)
    if kind in ('Terra','Cirrus','Atmos','Field','Jove','Aerosol'):
        from atmosphere import optics
        return optics(kind,tx,SUN)
    if kind in ('Stratos','Defrost','Diagnostic','Fault','Embers','Cloudtop','Fibre','Stratum','DustMotes'):
        from ue_lift import lift
        return lift(kind,tx)
    raise ValueError('No shader for '+kind)
def hardware(kind,tx):
    s=Shader(kind,two=True)
    if kind=='Cells':
        pane=s.tex(tx['T_ORB_Cells.png'],'Artwork')
        angle=s.node('Fresnel',exponent=2.21,base_reflect_fraction=.08)
        s.output(s.calc('return Light.rgb*lerp(float3(.59,.691,.811),float3(1.17,.811,.466),Lobe);',dict(Light=pane,Lobe=angle)),'BASE_COLOR')
        s.output(s.f('Metal',.43),'METALLIC')
        s.output(s.f('Rough',.28),'ROUGHNESS')
        s.output(s.mul(pane,s.f('Glow',.137),(-399,473)),'EMISSIVE_COLOR')
    else:
        st=s.node('TextureCoordinate',(-1921,-274))
        field=tx['T_SH_Field.png']
        grain=sample(s,field,st,'Field',loc=(-1408,-566))
        mark=s.calc('return float2(ST.x+ST.y*.191,ST.y*.351)*2.1;',dict(ST=st),2,(-1668,39))
        grain2=sample(s,field,mark,'Field',loc=(-1429,60))
        s.output(s.calc("""
float2 crease=sin((Cloud.gb-.5)*float2(22.,27.)+Rug.rg*4.5);
float2 micro=cos(Rug.bg*float2(37.,19.93));
float2 n=crease*.078+micro*.044+Rug.rg*.171-.086;
return normalize(float3(n,1.));
""",dict(Cloud=grain,Rug=grain2),3,(-419,322),'Microcrumple'),'NORMAL')
        s.output(s.calc('return Tint.rgb*(.799+.18*Foil.g+.083*Rug.b);',dict(Tint=s.tint('Tint'),Foil=grain,Rug=grain2),3,(-512,-345)),'BASE_COLOR')
        s.output(s.f('Metal',.639),'METALLIC')
        s.output(s.calc('return saturate(Slope+(Foil.b-.48)*.163);',dict(Slope=s.f('Slope',.411),Foil=grain),1,(-381,-22)),'ROUGHNESS')
    return s.finish()

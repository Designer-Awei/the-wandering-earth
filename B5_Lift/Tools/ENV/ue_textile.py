"""Fabric response for pressure suits, stowed bags and restraint pads. No rust."""
from ue_assets import Shader
from ue_fx import sample

def flexible(tx):
    s=Shader('Flexible')
    uv=s.node('TextureCoordinate',(-2190,-715))
    le=s.f('Leather')
    st=s.calc('return UV*Repeat;',dict(UV=uv,Repeat=s.f('Repeat',3.8)),2,(-1720,-694))
    a=sample(s,tx['T_LFT_Stitch_Mask.png'],st,'Loom','MASKS',(-1381,-733))
    b=sample(s,tx['T_LFT_Warp_Mask.png'],st,'Warp','MASKS',(-1370,86))
    c=sample(s,tx['T_LFT_Weft_Mask.png'],st,'Weft','MASKS',(-1370,496))
    mottling=sample(s,tx['T_SH_Field.png'],uv,'ColourVariation','MASKS',(-1381,-297))
    macros=sample(s,tx['T_SH_Wear.png'],uv,'Finish','MASKS',(-1100,922))
    observed=sample(s,tx['T_PH_Twill_Color.jpg'],st,'Observed','COLOR',(-974,-936))
    grooves=sample(s,tx['T_PH_Twill_Grain.jpg'],st,'Grooves','NORMAL',(-936,-68))
    response=sample(s,tx['T_PH_Twill_Mask.jpg'],st,'AOCloth','MASKS',(-878,1223))
    base=s.calc("""
float thread=lerp(A.r,A.g,Hide);
float fibres=1.+(thread-.51)*lerp(.842,.377,Hide);
float d=1.+(A.b-.5)*.851+(Wide.r-.5)*.39+(Wide.g-.5)*.28;
float rub=pow(saturate((N.b-.471)*2.9),1.7);
float chips=dot(Colour,float3(.38,.48,.14));
float scan=clamp(lerp(chips/.148,chips/.131,Hide),.22,2.4);
float abrasion=lerp(.53,.83,Hide);
float recess=lerp(.53,1.13,saturate(M.r*1.67));
float burnish=pow(saturate((M.r-.51)*3.67),2.8);
float3 exposed=lerp(Tint,Tint*float3(1.73,1.547,1.394)+.001,Hide*burnish);
return exposed*(fibres*d*(1.-.223*rub))*lerp(1.,scan,abrasion)*recess;
""",dict(A=a,Wide=mottling,N=macros,Tint=s.tint('WeaveColor'),Hide=le,Colour=observed,M=response),3,(-377,-561),'Woven flight cloth / leather')
    s.output(base,'BASE_COLOR')
    normal=s.calc("""
float2 warp=lerp(B.rg,float2(B.b,C.r),Hide)-.5;
float2 v=warp*lerp(.55,.37,Hide)+(C.gb-.5)*.20;
v+=Grooves.xy*lerp(1.642,2.281,Hide);
return normalize(float3(v,1.));
""",dict(B=b,C=c,Hide=le,Grooves=grooves),3,(-347,261),'Twisted thread or pebbled leather')
    s.output(normal,'NORMAL')
    s.output(s.calc('return clamp(Gloss+.177*(A.b-.52)+.154*(W.g-.47)+.1*(N.g-.55)+.72*(Film.g-lerp(.81,.46,Hide)),.292,.96);',
                     dict(Gloss=s.f('Matte',.79),A=a,W=mottling,N=macros,Film=response,Hide=le),1,(-463,718)),'ROUGHNESS')
    s.output(s.calc('return .142+Hide*.189;',dict(Hide=le),1,(-232,969)),'SPECULAR')
    s.output(s.calc('return saturate(R.r*1.43);',dict(R=response),1,(-276,1240)),'AMBIENT_OCCLUSION')
    return s.finish()

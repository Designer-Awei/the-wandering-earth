"""B4 in-world indicator. No UI layer and no tick outside UE material evaluation."""
from ue_assets import *
from ue_fx import sample
from ue_flight import connected,param
def gauge(tx):
    s=Shader('Repeater',unlit=True,two=True)
    uv=s.node('TextureCoordinate',(-2288,-171))
    h=connected(s,'Height',s.f('Height',.032),(-2133,291))
    alarm=connected(s,'Fault',s.f('Fault',0.),(-2133,772))
    clamped=connected(s,'Collar',s.f('Secured',1.),(-2133,1311))
    key=s.calc("""
float row=(Fault>.161 || (Clamp<.43&&H<.981)) ? 2. : (H>=.981 ? 3. : (H>.0324 ? 1. : 0.));
return float2(UV.x,(clamp(UV.y,.018,.982)+row)*.25);
""",dict(UV=uv,H=h,Fault=alarm,Clamp=clamped),2,(-1613,-381),'Clamp and transfer indications')
    legends=sample(s,tx['T_LFT_Repeater_Panel.png'],key,'Legends','COLOR',(-1172,-524))
    digits=s.node('TextureObjectParameter',(-1101,-29),texture=tx['T_COR_Numeric_Panel.png'],
                  parameter_name='Digits',sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    q=s.calc("""
float2 p=UV*float2(2048.,512.);
float height=saturate((H-.032)/.968);
float readout=round(100.*height);
float x=(p.x-697.)/182.;
float slot=clamp(floor(x),0.,2.);
float divisor=(slot<.5 ? 100. : (slot<1.5 ? 10. : 1.));
float digit=fmod(floor((readout+.01)/divisor),10.);
float2 uv=float2((digit+clamp(frac(x),.021,.979))*.1,clamp((p.y-124.)/259.,.021,.979));
float active=step(0.,x)*step(x,3.)*step(126.,p.y)*step(p.y,378.);
float mip=clamp(log2(max(.5,fwidth(p.y)*.972)),0.,6.);
float value=Texture2DSampleLevel(Digits,DigitsSampler,uv,mip).r;
float gauge=(p.x-78.)/(1959.-78.);
float segments=step(0.,gauge)*step(gauge,height)*(1.-smoothstep(12.,19.,abs(p.y-431.)));
float bands=1.-smoothstep(.38,.458,abs(frac(40.*gauge)-.5));
float3 status=lerp(float3(.43,.854,.961),float3(1.074,.306,.092),Fault);
float glow=lerp(1.,.764+.19*sin(4.57*Clock),Fault);
float3 dial=legend.rgb*glow+float3(.72,.844,.963)*active*value;
dial+=status*segments*bands*.786;
return dial*Gain;
""",dict(UV=uv,H=h,Fault=alarm,Digits=digits,legend=legends,Gain=s.f('Gain',.631),Clock=param(s,'Seconds')),3,(-518,8),'Ascent percentage from the live travel bus')
    s.output(q,'EMISSIVE_COLOR')
    return s.finish()

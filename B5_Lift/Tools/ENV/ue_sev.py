"""SEV-02 propulsion, induction and annular hoist handoff for L_LFT."""
from math import sin
from ue_assets import Shader,u
from ue_fx import sample
from ue_flight import connected
from sev_route import *

def ceramic(tx):
    # The textured breakup belongs to the skin of this vehicle only. All
    # lookups use metre-scale UVs, so an opening door carries its wear with it.
    s=Shader('Ablative02')
    st=s.node('TextureCoordinate',(-2287,67))
    # Four physical scales. The small relief and the elongated streaks use
    # separate charts, while the seam is filtered at the actual pixel footprint.
    panels=s.calc('return UV*float2(.336,.297)+float2(.151,.281);',dict(UV=st),2,(-2196,-220))
    water=s.calc('return UV*float2(.44,.112)+float2(.246,.093);',dict(UV=st),2,(-2196,166))
    micro=s.calc('return UV*float2(1.675,.173);',dict(UV=st),2,(-2196,663))
    stain=sample(s,tx['T_PH_Stain_Color.jpg'],water,'Runoff','COLOR',(-1759,86))
    plate=sample(s,tx['T_PH_Patina_Color.jpg'],panels,'Plates','COLOR',(-1759,-635))
    surf=sample(s,tx['T_PH_Patina_Mask.jpg'],panels,'Finish','MASKS',(-1759,-278))
    grain=sample(s,tx['T_SH_Wear.png'],micro,'Dust','MASKS',(-1759,418))
    normal=sample(s,tx['T_PH_Patina_Grain.jpg'],panels,'Tooling','NORMAL',(-1759,844))
    base=s.tint('CoatColour')
    features=s.calc("""
float2 period=float2(1.393,.849);
float2 q=(UV+float2(.673,.191))/period;
float2 cell=floor(q);
float2 edge=min(frac(q),1.-frac(q))*period;
float2 px=clamp(fwidth(UV),.0014,.48);
float2 groove=1.-smoothstep(.0015,.0041+.684*px,edge);
groove*=min(1.,.0102/px);
float2 sel=smoothstep(-.82,.51,sin(float2(cell.y*5.14+1.45,cell.x*3.86+.328)));
float cut=max(groove.x*sel.x,groove.y*sel.y);
float rim=max(exp2(-edge.x*29.)*sel.x,exp2(-edge.y*39.)*sel.y);
float wash=1.-smoothstep(.037,.251,S.r);
float tracks=smoothstep(.52,.88,G.r*.394+1.-.72*G.g-.28*G.b);
float stain=saturate((.35+.64*wash)*tracks+.23*rim);
float panel=.5+.5*sin(dot(cell,float2(6.811,11.683)));
return float4(cut,rim,stain,panel);
""",dict(UV=st,S=stain,G=grain),4,(-1237,346),'Filtered join, salt bloom and runoff')
    s.output(s.calc("""
float l=dot(P,float3(.24,.55,.21));
float wear=smoothstep(.56,.86,(1.-M.g)*.51+(1.-M.r)*1.24+G.b*.52);
float3 faded=Tint*(.648+.396*smoothstep(.019,.14,l))*(.91+.08*J.a+.141*(G.r-.739));
float3 dirt=lerp(float3(.09,.081,.069),float3(.079,.102,.111),G.g);
float3 enamel=lerp(faded,dirt,saturate(.413*J.b+.134*J.g+.461*wear+1.09*(1.-M.r)));
return lerp(enamel,float3(.041,.059,.064)+P*.125,.789*J.r);
""",dict(P=plate,M=surf,J=features,G=grain,Tint=base),3,(-647,-312),'Ceramic coat with chemically stripped joints'),'BASE_COLOR')
    s.output(s.calc("""
return clamp(.041+Rough+(M.g-.632)*.391+(G.g-.5)*.145+.112*J.b-.127*J.r-.092*J.a,.229,.769);
""",dict(M=surf,G=grain,J=features,Rough=s.f('Rough',.44)),1,(-562,137)),'ROUGHNESS')
    s.output(s.calc('return saturate(.115+.39*(1.-M.r)+.412*J.r+.157*J.g);',dict(M=surf,J=features),1,(-584,354)),'METALLIC')
    s.output(s.calc("""
float2 v=frac((UV+float2(.673,.191))/float2(1.393,.849));
float2 lip=(1.-smoothstep(.003,.012,min(v,1.-v)))*sign(.5-v);
return normalize(float3(N.xy*1.159+lip*.236*J.g,1.));
""",dict(N=normal,UV=st,J=features),3,(-495,611),'Rolled metal edge and mineral grain'),'NORMAL')
    s.output(s.calc('return M.r*(1.-.356*J.r-.216*J.g);',dict(M=surf,J=features),1,(-507,855)),'AMBIENT_OCCLUSION')
    return s.finish()

def shader(kind,tx):
    s=Shader(kind,'ADDITIVE' if kind=='ArcJet' else 'OPAQUE',unlit=True)
    sec=connected(s,'Seconds',s.f('Seconds',0.),(-2364,972))
    power=connected(s,'SEVThrust',s.f('SEVThrust',0.),(-2254,1512))
    if kind=='CoreJet':
        s.output(s.calc("""
float load=smoothstep(.002,.22,Throttle);
return float3(.007,.005,.004)+load*float3(6.4,1.63,.222)*(1.+Throttle*3.67)
        *(.981+.019*sin(57.*Sec));
""",dict(Throttle=power,Sec=sec),3,(-413,-95),'Chamber temperature'),'EMISSIVE_COLOR')
    elif kind=='Inductor':
        phase=connected(s,'Induction',s.f('Induction',0.),(-1712,381))
        s.output(s.calc("""
float wave=Phase*(.89+.11*sin(Sec*27.));
return float3(.91,.34,.068)*(.59+.43*Throttle)+
       float3(9.82,6.63,3.69)*wave+float3(.24,.76,1.06)*smoothstep(.71,1.,wave);
""",dict(Phase=phase,Sec=sec,Throttle=power),3,(-551,-91),'Induction field'),'EMISSIVE_COLOR')
    else:
        from ue_sev_exhaust import plume
        s.a.set_editor_property('translucency_pass',u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
        plume(s,tx,s.node('TextureCoordinate',(-2312,-216)),sec,power)
    return s.finish()

def light_rig(s):
    # Short range glows move with the engine, not the landscape.
    for i in (-1,1):
        for d in (-1,1):
            x=CX+RX*i
            s.lamp(f'JetPool_{i}_{d}',(x+i*.43,d*11.948,EXIT-1.521),(1.,.361,.073),0.,8.94,
                soft=.79,scatter=0.)
    # The port flood catches the upper tiers at a grazing angle. The
    # occluding guides and latches project real shadows across the hatch.
    s.lamp('ELV_-1',(-12.861,-18.92,11.57),(1.,.778,.548),3470.,34.61,
           (-5.407,-1.416,4.078),32.,.584,True,scatter=0.)
    s.lamp('ELV_1',(-11.863,13.86,8.171),(.426,.631,.804),388.,25.49,
           (-5.32,4.681,3.857),44.,1.818,False,scatter=0.)
    s.lamp('InductionGlass',(6.197,-.231,2.87),(1.,.587,.235),0.,9.978,
           (1.181,.293,1.135),42.,.51,True,scatter=.0)
    s.lamp('InductionKeel',(-5.09,.128,-6.816),(.574,.788,1.),0.,15.47,
           (CX,.0,-2.51),67.,1.311,False,scatter=0.)
    s.actors['PurgeJets'].static_mesh_component.set_editor_property('translucency_sort_priority',-1)

def drive(seq):
    for n in range(len(STATIONS)):
        for k in range(4):
            seq.movement(f'Ram_{n}_{k}',lambda t,p,r:((p[0],p[1],magnet(t,n)),r),1,.14)
            seq.movement(f'Claw_{n}_{k}',lambda t,p,r:((-2.61-STROKE*jaw(t,n),p[1],p[2]),r),1,.043)
    for d in (-1,1):
        seq.movement('ThermalLeaf'+('L' if d>0 else 'R'),lambda t,p,r:((p[0],-d*shell_shift(t),p[2]),r),1,.026)
        for i in (-1,1):
            seq.light(f'JetPool_{i}_{d}',lambda t:2316.*thrust(t)**.87*(.97+.03*sin(28.631*t+i+d*.67)),2)
        def shoulder(t):
            space=segment(t,10.7,22.3)
            shade=1.-.61*exp(-((t-8.91)/.851)**2)
            mast=1.-.64*exp(-((t-3.23)/.218)**2)-.51*exp(-((t-4.323)/.164)**2)
            # Warm hand-off at each relay, diminishing in free flight.
            return ((388.-220.*space+172.*boost(t))*shade if d>0 else
                    (3470.-2461.*space+1266.*boost(t))*shade*mast)
        seq.light(f'ELV_{d}',shoulder,2)
    def ripples(t):
        return sum(.73*exp(-((t-p+.167)/.108)**2)+exp(-((t-p-.127)/.117)**2) for p in STATIONS)
    seq.light('InductionGlass',lambda t:2912.*ripples(t),1)
    seq.light('InductionKeel',lambda t:1411.*boost(t)+891.*shock(t)+471.*thrust(t),2)

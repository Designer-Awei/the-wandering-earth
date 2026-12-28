"""The other lanes in the first cloud opening and practical exterior lighting."""
from math import exp,atan2,degrees,hypot
from ue_levels import *
from ue_fx import sample
from ue_flight import connected
from layout_wheel import light_group
from lift_path import interpolate,segment,ascent

from slipway import pose as scout,SCALE

def airspace(s):
    for i,size in enumerate(SCALE):
        key='CloudScout_'+str(i)
        a=s.part('LFT-02','Surveyor',p=scout(0.,i)[0],label=key,scale=(size,)*3,
                 folder='54_Valley/Flight',move=True,collide=False,shade=True)
        a.static_mesh_component.set_editor_property('lighting_channels',light_group(1))
        a.static_mesh_component.set_cull_distance(364100.)
        b=s.part('LFT-02','Vortices',label='Ribbons_'+str(i),parent=a,
                 material={j:f'Flight{i}'+k for j,k in enumerate(s.data['LFT-02']['meshes']['Vortices']['slots'])},
                 folder='54_Valley/Flight',move=True,collide=False,shade=False)
        b.static_mesh_component.set_editor_property('translucency_sort_priority',-3)
        b.static_mesh_component.set_bounds_scale(2.7)
        b.static_mesh_component.set_cull_distance(279000.)

def reflected_jet(t,n):
    # Project the hot core behind each nozzle onto a virtual light
    # outside the pressure glass. The mullions cast the moving shadows.
    when=(9.552,10.523)[n]
    at=max(when-.53,min(when+.83,t))
    (x,y,z),_=scout(at,n)
    proj=4.64/max(24.,x-5.1)
    p=(5.94,.25+(y-.25)*proj,1.48+(z-1.48-14.*SCALE[n])*proj)
    dx,dy,dz=(-p[0]+.43,.25-p[1],1.49-p[2])
    return p,(degrees(atan2(dz,hypot(dx,dy))),degrees(atan2(-dy,dx)),0.)

def practicals(s):
    for i in range(2):
        key='SlipGlow_'+str(i)
        s.lamp(key,reflected_jet(0.,i)[0],(1.,.512,.199),0.,10.7,(.43,.25,1.49),36.,.217,True,scatter=.0)
    s.lamp('ApricotBounce',(-5.82,-10.31,-4.63),(1.,.411,.127),.0,17.56,(-3.39,.21,1.44),38.,1.96,False,scatter=.0)
    # Continuous bundles stay on the exact bearing centres.
    for d in (-1,1):
        for k in (-1,1):
            rail=s.actors[f'Reach_{d}_{k}']
            rail.set_actor_scale3d(u.Vector(1.,1.,1.))
            rail.static_mesh_component.set_cast_shadow(False)
    from ue_sev import light_rig
    light_rig(s)
    # Short throw, local sources. They only wash the metal, never the cabin.
    for sign in (-1,1):
        y=sign*3.8
        s.lamp('AftReturn'+str(sign),(-10.91,y,6.74),(.661,.797,1.),73.,8.731,(-5.58,y,2.989),43.,.98,False,scatter=0.)
        s.lamp('Sill'+str(sign),(-6.238,1.223*sign,4.031),(1.,.517,.207),13.,3.3,(-5.041,1.237*sign,1.38),42.,.212,False,scatter=0.)
        s.lamp('Crown'+str(sign),(-9.91,sign*8.31,14.89),(.617,.749,1.),226.,16.23,(-1.7,y,7.16),38.,2.54,False,scatter=0.)
        s.lamp('RailWork'+str(sign),(-6.71,sign*9.82,10.8),(.913,.682,.413),164.,10.8,(-2.29,sign*8.32,9.1),48.,.91,False,scatter=0.)
        s.lamp('Jog'+str(sign),(-3.674,sign*6.37,12.11),(1.,.583,.293),83.,5.85,(-3.61,sign*4.56,8.68),54.,.41,False,scatter=0.)
        s.lamp('Drive'+str(sign),(3.921,sign*11.47,4.817),(.671,.791,1.),401.,7.983,(-.89,sign*6.54,2.418),51.,.661,False,scatter=0.)
        s.lamp('Purge'+str(sign),(-.547,sign*2.391,-4.097),(1.,.512,.194),0.,6.84,
               (-.617,sign*2.61,-1.821),78.,.72,False,scatter=0.)
        a=s.lamp('GantryPool'+str(sign),(-3.,sign*9.763,4.921),(1.,.582,.263),6837.,21.371,
               (4.,sign*7.741,-7.079),48.,1.21,False,parent=s.actors['District'],scatter=0.)
        a.get_component_by_class(u.PointLightComponent).set_editor_property('lighting_channels',light_group(1))

def launch_cues(seq):
    for i in range(2):seq.movement('CloudScout_'+str(i),lambda t,p,r:scout(t,i),1,.038)
    for i,when in enumerate((9.552,10.523)):
        key='SlipGlow_'+str(i)
        seq.movement(key,lambda t,p,r:reflected_jet(t,i),1,.014)
        seq.light(key,lambda t:391.*exp(-((t-when-.162)/.164)**2)+83.*exp(-((t-when-.216)/.278)**2),1)
    seq.light('ApricotBounce',lambda t:3547.*segment(t,4.4,8.9)*(1.-segment(t,13.2,19.6)),5)
    def wash(t):
        rise=segment(t,2.516,3.091)
        cloud=exp(-((t-8.93)/.92)**2)
        return rise*(1.-segment(t,12.47,16.013))*(.831+.174*cloud+.061*sin(16.2*t))
    for sign in (-1,1):
        k=str(sign)
        seq.light('Purge'+k,lambda t:681.*wash(t),2)
        seq.light('AftReturn'+k,lambda t:73.-26.*segment(t,9.19,18.72)+87.*segment(t,37.69,41.83))
        seq.light('Crown'+k,lambda t:226.-98.*segment(t,11.,19.))

def condensate(tx):
    s=Shader('Blowdown','ADDITIVE',unlit=True,two=True)
    st=s.node('TextureCoordinate',(-1898,39))
    t=connected(s,'Seconds',s.f('Seconds',0.))
    moving=s.calc('return float2(UV.x*3.841-Sec*.672,UV.y*.59+Sec*.014);',dict(UV=st,Sec=t),2,(-1561,-52))
    tex=sample(s,tx['T_SH_Field.png'],moving,'Mist','MASKS',(-1197,-232))
    s.output(s.calc("""
float x=UV.x;
float y=abs(UV.y-.5+.147*(Dust.b-.5)*x+.03*sin(x*73.-Sec*9.4)*x);
float k=pow(saturate(1.-x),2.4);
float taper=.46+.54*exp(-x*3.47);
float width=y/max(.036,taper);
float beam=exp(-127.*width*width);
float cloud=exp(-21.*y*y);
float plume=cloud*(.141+.511*Dust.g)*(.37+.72*Dust.r);
float core=exp(-8.71*x)*beam*(1.37+.26*sin(53.*x-.46*Sec));
float edge=.114*exp(-28.*width*width)*exp(-x*6.412);
float flare=exp(-35.12*x)*exp(-64.*y*y);
float condensation=smoothstep(6.62,8.2,Sec)*(1.-smoothstep(8.9,10.46,Sec));
float3 gas=float3(.63,.734,.866)*plume*(.27+.78*condensation);
float3 thrust=float3(1.,.547,.194)*(core+edge)+float3(.893,.914,1.14)*flare*4.;
return (gas+thrust)*k*(.854+.133*Dust.r);
""",dict(UV=st,Dust=tex,Sec=t),3,(-752,-189),'Vented gas and condensation'),'EMISSIVE_COLOR')
    s.output(s.calc("""
float lengthNow=smoothstep(2.517,5.118,Sec);
float fade=smoothstep(2.48,2.86,Sec)*(1.-smoothstep(12.47,16.013,Sec));
return fade*(1.-smoothstep(.019+lengthNow*.62,.082+lengthNow,UV.x));
""",dict(UV=st,Sec=t),1,(-761,271),'Live purge valve'),'OPACITY')
    return s.finish()

"""In-game station elevation, transfer bridges and a film-matched high horizon."""
from journeyset import *
from math import sin,sqrt
from ps_models import MAT
ml=u.MaterialEditingLibrary
DECK=42000.
RADIUS=11720.
ICE='/Game/TWE/Environment/ICE/SM_ICE_08_'
def engine_table():
    # Two mountainside nozzles flank the main one from the lookout.
    # Outlying fields are revealed only on the pull-back. Their nozzles
    # retain a common thrust axis. The apparent fall-off is from scale and drive.
    return [
     (1320.,-1065.,.65,.36,1.04,2.21),
     (1160.,  747.,.54,.29,.89,2.804),
     (2720., 1140.,.49,.37,.72,3.341),
     (1010.,-2370.,.58,.28,.93,4.023),
     (-618., 2194.,.51,.36,.76,4.167),
     (2157.,-2866.,.48,.34,.89,4.571),
     (2576., 2534.,.51,.26,.78,4.794),
     ( 530., 3793.,.52,.26,.81,5.622),
     (  55.,-4016.,.47,.32,.72,5.931),
     (2078.,-4713.,.51,.27,.97,6.386),
     (-938., 5297.,.56,.24,.79,6.716),
     (1618., 6082.,.49,.29,.72,7.389),
     (2994.,-5865.,.46,.29,.78,7.728)]
def world(x,y,z=0.):return (100*x,100*y,100*(z+DECK))
def ground(x,y):return sqrt(RADIUS**2-x*x-y*y)-RADIUS

FIELD=engine_table()
def tune(parent,name,**args):
    m=new(MAT+'/MI_PS_'+name,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    ml.set_material_instance_parent(m,parent)
    for k,v in args.items():
        if isinstance(v,tuple):
            ok=ml.set_material_instance_vector_parameter_value(m,k,u.LinearColor(*v,1.))
        else:ok=ml.set_material_instance_scalar_parameter_value(m,k,float(v))
        assert ok,(parent.get_name(),k)
    ml.update_material_instance(m)
    return save(m)
def beacon():
    return tune(load(MAT+'/M_PS_Flux'),'Lanterns',FluxTint=(1.,.535,.236),Power=6.39)
def sky(s,intro=False):
    # Material bases and geometry remain those in the team's delivery.
    data=read(B/'Checks/earthread.json')['data']['COR']
    for name,params in [('Summit_Terra',dict(SeaGain=1.79,BlueHour=.045)),
            ('Summit_Cirrus',dict(Coverage=1.062)),('Summit_Atmos',dict(Limb=1.438,Arc=.751)),('COR_UpperSky',{})]:
        r=data[name]
        if intro:
            a=module(name,r['mesh'],r['pos'],r['rot'],r['scale'],group='42 | Callsign')
        else:a=s[name]
        c=comp(a)
        props(c,ld_max_draw_distance=0.,translucency_sort_priority=int(r['extra']['translucency_sort_priority']))
        c.set_cast_shadow(False)
        m=load(r['mats'][0])
        if params:m=tune(m,name,**params)
        c.set_material(0,m)
def spawn(key,name,p,r=0.):
    a=module(name,key,p,r,group='38 | Thermal field')
    c=comp(a)
    props(c,ld_max_draw_distance=118300.)
    return a
def setfield(s):
    sky(s)
    result={}
    num=0
    def fixed(k,x,y,z,scale,yaw=0.):
        nonlocal num
        num+=1
        a=spawn(ICE+k,'Pole_'+str(num)+'_'+k,world(x,y,z),(0.,0.,yaw))
        a.set_actor_scale3d(V(*scale))
        return a
    # Route from the forecourt, with trussed transmission towers repeating in perspective.
    # Avoid an unrealistically large city surrounding the ignition collar.
    for i in range(5):
        x=-307.+33.6*i
        y=-62.
        fixed('Carrier',x,y,-2.79,(.7,.7,.762))
        if i<4:fixed('Catenary',x,y,-2.79,(.7,.7,.762))
    for x,y,rw,th,h,yaw in [
      (-214.,-99.,.82,.98,.773,11.),(-190.,-111.,.69,.8,1.102,-9.),
      (-184.,-73.,.69,1.32,.412,9.),(-161.,-133.,.84,.92,1.301,14.),
      (-164.,-156.,.98,.74,.587,-12.),(-121.,-182.,.72,.83,1.007,7.),
      (-181.,126.,.79,1.1,.94,-9.),(-132.,155.,.97,.92,.542,15.),
      (-218.,114.,.87,.91,.687,12.),(-237.,144.,.79,.97,1.118,5.),
      (-187.,89.,.79,1.2,.421,-4.),(-143.,184.,1.19,.78,1.306,13.),
      (-253.,123.,.71,.9,.618,-6.),(-248.,171.,.83,.76,.815,14.)]:
        fixed('Depot',x,y,ground(x,y)-.88,(rw,th,h),yaw)
    for x,y,z,k,angle in [(-236.,81.,-3.53,.931,201.),(-165.,-100.,-2.38,.83,-6.),(-175.,149.,-3.39,37./43.,-17.)]:
        fixed('Crane',x,y,z,(k,k,k),angle)
    # Paired service gantries and lamps span the foreground. The feed line from
    # the right runs into the chain of cargo depots, like the ICE truck road.
    lanterns=beacon()
    for j in range(14):
        x=-202.;y=-142.+j*21.6
        fixed('Lineway',x,y,-2.9,(.9,.847,2.86),90.)
        for i in range(2):
            py=y+i*10.8+.092
            a=spawn('/Engine/BasicShapes/Cube','CineSignal_%d_%d'%(j,i),world(x-1.584,py,15.018))
            a.set_actor_scale3d(V(.251,.673,.411))
            a.static_mesh_component.set_material(0,lanterns)
            a.static_mesh_component.set_cast_shadow(False)
    for j in range(5):
        fixed('Lineway',-335.+j*24.,74.,-2.9,(1.,.9,2.22))
    # Parked work trucks below the bridge. Distortion reuses the crew's
    # Schlieren material, with its real depth fade and scene refraction.
    for x,y,angle in [(-219.,-21.,90.),(-221.,30.,90.),(-231.,-62.,-117.),(-248.,42.,-7.)]:
        fixed('Freighter',x,y,ground(x,y)-.424,(.924,.924,.924),angle)
    refract=load('/Game/TWE/Environment/Materials/MI_Refract')
    for i in range(8):
        x=-365.+5.67*sin(4.32*i)
        a=spawn('/Engine/BasicShapes/Plane','CineHeat_'+str(i),world(x,-37.+i*14.,35.+2.2*sin(2.73*i)),(-90.,0.,90.))
        a.set_actor_scale3d(V(39.126,31.34,1.))
        a.static_mesh_component.set_material(0,refract)
        result['AirLens'+str(i)]=a
        a.static_mesh_component.set_cast_shadow(False)

    for i,(x,y,w,h,gain,delay)in enumerate(FIELD):
        base=ground(x,y)-.761
        if i<3:
            a=fixed('Stack',x,y,base-4.*w,(w,w,w))
            c=comp(a);c.set_cast_shadow(False);props(c,ld_max_draw_distance=685000.)
        for layer,k,priority in [('Jet','COR_Jet',-6),('Halo','COR_Glow',-5)]:
            item='Distant'+layer+str(i+1)
            src=comp(s[k])
            obj=module(item,src.static_mesh,world(x,y,base+160.4*w),0.,(w,w,h),group='38 | Thermal field')
            c=comp(obj);c.set_material(0,src.get_material(0))
            props(c,translucency_sort_priority=priority,ld_max_draw_distance=0.)
            c.set_cast_shadow(False)
            result[item]=obj
    for n in ('COR_Jet','COR_Glow','Summit_Stream','Summit_Exhaust'):
        c=comp(s[n]);props(c,ld_max_draw_distance=0.)
        c.set_mobility(u.ComponentMobility.MOVABLE)
    for a in result.values():comp(a).set_mobility(u.ComponentMobility.MOVABLE)
    return result

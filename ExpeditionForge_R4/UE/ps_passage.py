"""Pressure hatches of the orbital station, floating soft stowage, and corridor service lights."""
from journeyset import *
DOORS=GAME+'/BP_PS_TransitLock'
CASE=GAME+'/BP_PS_Stowage'
def write_bp(p,b,config,init,tick):
    config();build(b)
    out=graph(b,form([ev('self.ReceiveBeginPlay',*routequery(),*init),ev('self.ReceiveTick',
        iff(isvalid(me('RouteNode')),iff(inv(sattr('Paused')),tick)))]))
    config();defaults(b,p);save(b)
    return len(out)
def cabin(c):
    for i,o in enumerate(c.get_materials()):
        if not o:continue
        ref0='/Game/TWE/Environment/Materials/MI_Cabin'+o.get_name().removeprefix('MI_')
        if AS.does_asset_exist(ref0):c.set_material(i,load(ref0))
def lamp(b,n,p,col):
    a=sub(b,n,u.PointLightComponent)
    a.set_mobility(u.ComponentMobility.MOVABLE)
    props(a,relative_location=V(*p),intensity_units=u.LightUnits.CANDELAS,attenuation_radius=272.,source_radius=13.)
    a.set_light_color(u.LinearColor(*col,1.),False);a.set_intensity(.13);a.set_cast_shadows(False)
def pressure():
    p={'RouteNode':(sceneclass(NODE),None,'Transit')}
    vars0(p,'OutsideDoor','Transit',FLAG,False,True)
    vars0(p,'OpenRequest InMotion','Transit',FLAG,False)
    vars0(p,'Aperture PanelProgress StepSeconds','Transit')
    b=setupbp(DOORS,u.Actor,p)
    def config():
        for i,k in [(-1,'Left'),(1,'Right')]:
            c=sub(b,k+'Leaf',u.StaticMeshComponent)
            c.set_static_mesh(load(path('ORB','Leaf')))
            c.set_mobility(u.ComponentMobility.MOVABLE);nocollide(c);cabin(c)
            props(c,relative_location=V(0.,i*80.65,0.),relative_rotation=R(yaw=180. if i==1 else 0.))
            o=sub(b,k+'Contact',u.BoxComponent)
            o.set_box_extent(V(12.,80.45,161.6),False)
            o.set_collision_profile_name('BlockAllDynamic');o.set_mobility(u.ComponentMobility.MOVABLE)
            props(o,can_ever_affect_navigation=False,hidden_in_game=True,generate_overlap_events=False,relative_location=V(0.,80.65*i,0.))
        lamp(b,'Heat',(-37.,131.,44.),(.991,.132,.021))
        lamp(b,'Chill',(-34.,-125.,53.),(.088,.753,.973))
    outside=me('OutsideDoor');ap=me('Aperture');progress=me('PanelProgress')
    active=either(both(outside,sattr('HatchOpen')),both(inv(outside),sattr('HoldDoors')))
    tick=[put('StepSeconds','DeltaSeconds'),
        iff(ne(me('OpenRequest'),active),[put('OpenRequest',active),put('InMotion',True),
            play('Free',.44,choose(active,.65,.718))]),
        sm('Aperture',select(active),1.184,True),
        put('PanelProgress',mul(ap,ap,minus(3.,mul(2.,ap)))),
        bind('y0',mix(80.65,225.3,progress)),
        iff(me('InMotion'),[
            *(move(k+n,vector(0.,mul('y0',sign),0.))for sign,k in [(-1.,'Left'),(1.,'Right')]for n in ('Leaf','Contact')),
            iff(either(le(ap,0.),ge(ap,1.)),[put('InMotion',False),play('Latch',.44,choose(active,.819,.692))])]),
        call('LightComponent.SetIntensity',me('Heat'),mix(11.,.31,ap)),
        call('LightComponent.SetIntensity',me('Chill'),mix(.48,15.,ap)),
        iff(outside,setattr0('LaunchTime',progress),setattr0('GateAlpha',progress))]
    return write_bp(p,b,config,[],tick)
def stowage():
    p={'RouteNode':(sceneclass(NODE),None,'Transit')}
    vars0(p,'PhaseOffset Span','Transit',REAL,0.,True)
    vars0(p,'RestingPoint','Transit',VEC,None)
    vars0(p,'Attitude','Transit',ROT,None)
    b=setupbp(CASE,u.Actor,p)
    def config():
        a=debug_mesh(b,'Tote','Locker',(0.,0.,-41.),(.51,.511,.544));nocollide(a)
        c=sub(b,'CollisionBody',u.BoxComponent)
        c.set_box_extent(V(55.13,61.12,40.8),False);c.set_collision_profile_name('BlockAllDynamic')
        props(c,can_ever_affect_navigation=False,hidden_in_game=True,generate_overlap_events=False)
    init=[put('RestingPoint',actorpos()),put('Attitude',user('K2_GetActorRotation'))]
    t='wave'
    def f(h,w):return mul(h,m('Sin',mul(w,t)))
    tick=[bind(t,plus(me('PhaseOffset'),sattr('SequenceTime'))),
        user('K2_SetActorLocationAndRotation',plus(me('RestingPoint'),vector(f(22.,.71),f(44.,.534),f(me('Span'),.317))),
            compose(me('Attitude'),rot(f(18.,.27),f(33.,.29),f(14.,.47))),False,False)]
    return write_bp(p,b,config,init,tick)
def run():return dict(seal=pressure(),pack=stowage())
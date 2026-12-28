"""Mechanical feedback for the freight line and its two manual switches."""
from journeyset import *
from story import ramp
from rg_layout import TERMINALS
import rg_trip

ASSET=GAME+'/BP_PS_CargoInterlocks'
ORIGIN=rg_trip.ORIGIN
BEAM_Y=-197.
STOPS=(-4860.,-6230.)
def station(i):
    return TERMINALS[i][0]+8.8-ORIGIN
def config(b):
    def part(k,asset,pos,p,y=0.,scale=(1.,1.,1.)):
        c=sub(b,k,u.StaticMeshComponent)
        c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_static_mesh(load(asset,u.StaticMesh))
        nocollide(c)
        props(c,relative_location=V(*pos),relative_rotation=R(pitch=p,yaw=y),
            relative_scale3d=V(*scale),cast_hidden_shadow=False)
    def lamp(k,pos,rgb,rad,power):
        c=sub(b,k,u.PointLightComponent)
        c.set_mobility(u.ComponentMobility.MOVABLE)
        props(c,relative_location=V(*pos),attenuation_radius=rad,source_radius=16.,
            intensity_units=u.LightUnits.CANDELAS,affect_translucent_lighting=False)
        c.set_light_color(u.LinearColor(*rgb,1.),False)
        c.set_cast_shadows(False);c.set_intensity(power)
    rg_trip.config(b,part,lamp)
    for tag,asset in [('Suspended','Lander'),('Yoke','Spreader')]:
        part(tag,geo(asset),(STOPS[0]-ORIGIN,BEAM_Y,388.),0.)
    part('HeadPlate',path('COR','Tread'),(STOPS[0]-ORIGIN,BEAM_Y,837.),0.,scale=(.423,.278,.45))
    lamp('CarriageGlow',(STOPS[0]-ORIGIN,BEAM_Y,379.),(1.,.337,.086),486.,0.)
    for i in range(2):
        dx=station(i)
        part('Lever'+str(i),path('COR','Handle'),(dx-20.88,-1695.29,97.48),-18.,-90.,(.907,.924,.94))
        part('Contact'+str(i),path('COR','Release'),(dx+2.31,-1672.16,100.2),0.,-90.,(.907,.924,.94))
        lamp('Ready'+str(i),(dx,-1621.,143.),(.082,.884,1.),299.,13.2)
        lamp('Closed'+str(i),(dx,-1632.,128.),(.112,1.,.428),275.,0.)
def power(tag,val):
    return call('LightComponent.SetIntensity',me(tag),val)
def turn(i):
    k=str(i);q=me('Action'+k)
    # Forward rotation and a depressed safety button remain visible at rest.
    return iff(both(ge(sattr('DockBypass'),i+1),lt(q,.675)),[
        increment('Action'+k,'DeltaSeconds'),
        bind('turn'+k,ramp(q,.044,.521)),
        bind('button'+k,clamp(mul(q,13.))),
        at('Lever'+k,vector(station(i)-20.88,-1695.29,97.48),rot(mix(-18.,31.,'turn'+k),-90.)),
        move('Contact'+k,vector(station(i)+2.31,-1672.16,minus(100.2,mul(1.99,'button'+k)))),
        power('Closed'+k,mul(17.1,'turn'+k)),
        power('Ready'+k,mul(13.2,minus(1.,'turn'+k)))])
def crane():
    t=me('CraneTime')
    # One loaded travel, coast and brake. It is entirely above the playable
    # clearance. The contact shadow and moving work light give the room depth.
    return fn('CraneStroke',
        bind('travel',ramp(t,.23,6.93)),
        bind('x',mix(STOPS[0]-ORIGIN,STOPS[1]-ORIGIN,'travel')),
        bind('z',plus(388.,rg_trip.decoast(),mul(-3.21,m('Sin',mul(3.14159,'travel'))))),
        move('Suspended',vector('x',BEAM_Y,'z')),
        move('Yoke',vector('x',BEAM_Y,'z')),
        move('HeadPlate',vector('x',BEAM_Y,837.)),
        move('CarriageGlow',vector('x',BEAM_Y,minus('z',11.))),
        power('CarriageGlow',mul(38.,rg_trip.braking(),ramp(t,.02,.36),minus(1.,ramp(t,6.86,7.61)))))
def build_rig():
    fields={'RouteNode':(sceneclass(NODE),None,'Station')}
    vars0(fields,'CraneTime Action0 Action1 InterlockStep','Station')
    rg_trip.fields(fields)
    functions=[crane(),*rg_trip.funcs()]
    bp=setupbp(ASSET,u.Actor,fields,graphlabels(functions))
    config(bp);build(bp)
    start=ev('self.ReceiveBeginPlay',*routequery(),
        bind('pawn',g('GetPlayerCharacter',0)),
        iff(isvalid('pawn'),user('AddTickPrerequisiteActor','pawn')),
        iff(isvalid(me('RouteNode')),iff(isvalid(sattr('DockGuard4')),user('AddTickPrerequisiteActor',sattr('DockGuard4')))))
    frame=ev('self.ReceiveTick',iff(isvalid(me('RouteNode')),[rg_trip.hold_audio(),
        iff(both(inv(sattr('Paused')),inv(sattr('Broken'))),[
            put('InterlockStep','DeltaSeconds'),
            turn(0),turn(1),user('RunTrip'),
            iff(both(ge(sattr('DockZone'),2),lt(me('CraneTime'),7.89),inv(me('BreakerQuiet'))),[
                increment('CraneTime',mul('DeltaSeconds',rg_trip.braking())),user('CraneStroke')]),
            iff(both(sattr('Cleared'),gt(sattr('GateAlpha'),.922),
                either(me('BreakerQuiet'),both(inv(me('PowerTripped')),gt(me('CraneTime'),7.88)))),
                user('SetActorTickEnabled',False))])]))
    result=graph(bp,form(functions+[start,frame]))
    config(bp);defaults(bp,fields);save(bp)
    return dict(asset=ASSET,graph=len(result))
def place():
    rg_trip.place()
    for k in (-1.,1.):
        for j in range(4):
            x=-6145.+j*400.
            art('Conduit',(x,BEAM_Y+k*53.,845.),0.,(1.,.682,.5),'CargoTrack')
    unit0('MaterialTransfer',ASSET,(ORIGIN,0.,0.))

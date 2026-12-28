"""The hoist branch box and its one-shot mechanical response.

On receipt of an impact the load brake closes under the actual travel time.
The falling cover and short spray are finite, ballistic and non-blocking.
They spend no tick budget outside their event. The circuit stays open.
"""
from math import sin,cos,radians,sqrt
from journeyset import *
from rg_breaker import BOX,SIZE,BUS,SLOT
from rg_contact import ATT
from ps_audio import tone
from ps_models import MAT
from story import ramp

# The parent is BP_PS_CargoInterlocks, at (ORIGIN, 0, 0). World coordinates
# are used for effects so their debris does not move with a moving trolley.
ORIGIN=-5100.
X,Y,Z=BOX
X0,Y0,Z0=-6281.,190.,387.4
T0=.854
T1=.245  # time between both metal contacts in the recorded sound
T2=.315
GRAVITY=980.
VX,VY=-211.,-83.
FACE_H=15.825
FACE_D=1.48
FIRST=-422.
endWindow=1.885
DROP=me('BreakerAge')
CUT=me('PowerTripped')
# Velocity is specified in world cm/s. Grouped releases come from the live
# and neutral contacts, followed by a short, lower-energy rain of hot swarf.
PARTICLES=(
    (.002,-318.,-114.,112.,1.04),(.019,-142.,-192.,88.,.92),(.018,-74.,-104.,-158.,1.12),
    (.028,-246.,-67.,-16.,1.07),(.036,-121.,-46.,-275.,.83),(.057,-407.,-21.,135.,.79),
    (.082,-109.,-88.,-103.,.64),(.103,-183.,-79.,65.,.973),(.174,-168.,-22.,-76.,.77),
    (.202,-153.,-173.,-64.,.95),(.228,-116.,-147.,67.,.72),(.252,-189.,-41.,-224.,.85),
    (.311,-251.,-63.,-194.,.72),(.400,-116.,-30.,-211.,.76))
def place():
    # Two back-to-back service bays and a threaded drop with stamped collars.
    # The collision belongs to the fixed switchgear behind the pop-off cover.
    p=block('Feed07',BOX,SIZE)
    p.set_editor_property('tags',[u.Name(BUS)])
    art('Conduit',(X,Y+3.,598.),(0.,90.,0.),(.888,.366,.565),'PowerDrop')
    tpl('ORB','Manifold0',(X+2.,Y,Z),180.,(.792,.585,.896),label='Regulators')
    tpl('ORB','Kit1',(X-2.,Y,Z),0.,(.896,.572,.935),label='RelayPlate')
    for h in (Z+41.,Z-35.):
        tpl('COR','Tread',(X,Y,h),0.,(.137,.183,.104),label='MountRim')
def fields(v):
    vars0(v,'PowerTripped CoverLanded BreakerQuiet CircuitPaused','Transfer lock',FLAG,False)
    vars0(v,'TripSource LastMeter TripCount','Transfer lock',INT,0)
    vars0(v,'BreakerAge ContactTravel ShotSignal','Transfer lock')
    v['ShotSignal']=(REAL,-99.,'Transfer lock')
    vars0(v,'CoverPosition','Transfer lock',VEC,None)
def hold_audio():
    # Pause transient sounds together with the suspended load and plate.
    return iff(ne(me('CircuitPaused'),sattr('Paused')),[
        put('CircuitPaused',sattr('Paused')),
        call('AudioComponent.SetPaused',me('TripSound'),me('CircuitPaused')),
        call('AudioComponent.SetPaused',me('PlateSound'),me('CircuitPaused'))])
def config(bp,part,lamp):
    def emitter(name,key,alt,where,gain):
        code=key if AS.does_asset_exist(tone(key))else alt
        c=sub(bp,name,u.AudioComponent)
        props(c,relative_location=V(*where),auto_activate=False,volume_multiplier=gain,
            allow_spatialization=True,override_attenuation=False,sound=load(tone(code),u.SoundWave))
        if AS.does_asset_exist(ATT):props(c,attenuation_settings=load(ATT))
    emitter('TripSound','RelayTrip','D17Tear',(X-ORIGIN,Y,Z),.56)
    emitter('PlateSound','ClipFall','D17Contact0',(X0-ORIGIN+VX*T0,Y0+VY*T0,9.),.49)
    part('BreakCover',geo('SignVolt'),(X0-ORIGIN,Y0,Z0),0.,0.,(.476,.313,.368))
    lamp('WorkBulb',(X-67.-ORIGIN,Y-22.,Z+9.),(.471,.748,1.),411.,41.)
    lamp('ShortLamp',(X-75.-ORIGIN,Y-44.,Z-26.),(1.,.491,.167),528.,0.)
    lamp('FloorFire',(X-264.-ORIGIN,Y-100.,36.),(1.,.356,.094),233.,0.)
    for j in range(len(PARTICLES)):
        c=prop(bp,'Swarf%02d'%j,'Filament',False,True)
        props(c,visible_in_ray_tracing=False,receives_decals=False,affect_distance_field_lighting=False,
            cast_dynamic_shadow=False,cast_hidden_shadow=False)
    for name,material in [('FaultCore','Sparks'),('FaultMist','Vapor')]:
        c=sub(bp,name,u.StaticMeshComponent);c.set_static_mesh(load('/Engine/BasicShapes/Plane'))
        c.set_material(0,load(MAT+'/M_PS_'+material))
        nocollide(c)
        props(c,cast_dynamic_shadow=False,cast_shadow=False,receives_decals=False,
              hidden_in_game=True,visible_in_ray_tracing=False,affect_distance_field_lighting=False)
def host(a):return call(HERO+'.'+a,'operator')
def enemy(a,obj):return call(FOE+'.'+a,obj)
def on_contact():
    # A small tolerance accounts for the 1.2 cm used to float the pilot's
    # contact effect away from the physical face. The box is the only solid
    # at this height in the volume.
    pilot=iff(isvalid('operator'),iff(ne(host('TotalPulses'),me('LastMeter')),[
        put('LastMeter',host('TotalPulses')),
        bind('(rx ry rz)',m('BreakVector',minus(host('RayEnd'),vector(*BOX)))),
        iff(both(host('SurfaceFound'),lt(ab('rx'),SIZE[0]*.5+2.),
            lt(ab('ry'),SIZE[1]*.5+2.),lt(ab('rz'),SIZE[2]*.5+2.)),put('TripSource',1))]))
    guards=[]
    for j in range(1,8):
        n='defender'+str(j)
        guards.extend([bind(n,cast(FOE,sattr('DockGuard'+str(j)))),
            iff(isvalid(n),iff(enemy('BusSpent',n),put('TripSource',2)))])
    return fn('CheckCargoDamage',
        bind('operator',cast(HERO,g('GetPlayerCharacter',0))),pilot,
        iff(ne(me('ShotSignal'),sattr('ThreatTime')),[
            put('ShotSignal',sattr('ThreatTime')),*guards]),
        iff(gt(me('TripSource'),0),[
            put('PowerTripped',True),put('BreakerAge',0.),put('ContactTravel',me('CraneTime')),
            bind('disruptor',cast(FOE,sattr('DockGuard'+str(SLOT)))),
            iff(isvalid('disruptor'),seton(FOE,'disruptor','BusSpent',True)),
            increment('TripCount'),user('RaiseFault')]))
def activate():
    burst=[]
    for j,(_,vx,vy,vz,w) in enumerate(PARTICLES):
        name='Swarf%02d'%j
        tint0=(1.,.517,.193)if j%3==0 else(1.,.279,.077) if j%3==1 else(1.,.748,.395)
        burst.extend([tint(name,vector(*tint0)),mat(name,'Power',12.8 if j%3==0 else 7.43)])
    return fn('RaiseFault',*burst,
        mat('FaultCore','Power',4.41),mat('FaultMist','Power',.367),
        call('AudioComponent.Play',me('TripSound'),0.))
def setlamp(k,v):return call('LightComponent.SetIntensity',me(k),v)
def bell(t,up,mid,off):
    return mul(ramp(t,up,mid),minus(1.,ramp(t,mid,off)))
def lights():
    return fn('FaultLight',
        bind('first',minus(1.,ramp(DROP,.029,.177))),
        bind('second',bell(DROP,.141,.204,.318)),
        bind('tail',bell(DROP,.259,.323,.573)),
        setlamp('WorkBulb',plus(mul(213.,'first'),mul(73.,'second'))),
        setlamp('ShortLamp',plus(mul(198.,'first'),mul(125.,'second'),mul(61.,'tail'))),
        setlamp('FloorFire',plus(mul(10.8,bell(DROP,.493,.793,1.07)),
            mul(6.77,bell(DROP,.954,1.072,1.391)))))
def braking():
    return choose(CUT,minus(1.,ramp(DROP,.013,.743)),1.)
def decoast():
    # A suspended load sags, then comes back up by a few centimetres as
    # the brake seats. Motion converges without moving the cargo onto a lane.
    return choose(CUT,mul(-7.31,m('Sin',mul(DROP,12.42)),m('Exp',mul(-3.64,DROP))),0.)

def radius(a):
    return FACE_H*abs(cos(radians(a)))+FACE_D*abs(sin(radians(a)))+.13
def drop_cover():
    # Solve the ballistic launch so the lower edge, not the board's centre,
    # contacts the floor on the same tick as the first recorded plate impact.
    vz=(radius(FIRST)-Z0+.5*GRAVITY*T0*T0)/T0
    return fn('DropBreakerCover',
        bind('time',least(DROP,T0)),
        bind('arc',ramp(DROP,T0,T0+T1,False)),
        bind('slide',ramp(DROP,T0+T1,T0+T1+T2)),
        bind('settle',ramp(DROP,T0+T1,T0+T1+T2,False)),
        bind('pitch',plus(mul(FIRST/T0,'time'),mul(-43.,'arc'),mul(15.,'slide'))),
        bind('theta',mul(.017453293,'pitch')),
        bind('base',plus(.13,mul(FACE_H,ab(m('Cos','theta'))),mul(FACE_D,ab(m('Sin','theta'))))),
        bind('tail',plus(mul(.428*T1,'arc'),mul(.167*T2,'slide'))),
        bind('x',plus(X0,mul(VX,plus('time','tail')))),
        bind('y',plus(Y0,mul(VY,plus('time','tail')))),
        bind('z',choose(lt(DROP,T0),
            peak('base',plus(Z0,mul(vz,'time'),mul(-490.,'time','time'))),
            plus('base',mul(.5*GRAVITY*T1*T1,'arc',minus(1.,'arc')),
                mul(2.136,'settle',minus(1.,'settle'))))),
        bind('turn',plus(mul(-31.,'time'),mul(-9.,'arc'),mul(-4.,'slide'))),
        put('CoverPosition',vector('x','y','z')),
        at('BreakCover',me('CoverPosition'),rot('pitch','turn'),True),
        iff(both(ge(DROP,T0),inv(me('CoverLanded'))),[
            put('CoverLanded',True),call('AudioComponent.Play',me('PlateSound'),0.)]))
def angle_strip(k,seconds,threshold,rise,offset,d,sz):
    u0=k+'t'
    eye='toCamera'+k
    return iff(lt(DROP,seconds+threshold),[
        bind(u0,ramp(DROP,threshold,seconds+threshold,False)),
        bind('at'+k,vector(plus(X0-5.,mul(-24.,u0)),Y-24.,plus(Z+offset,mul(rise,u0)))),
        bind(eye,m('MakeRotFromZ',minus('watcher','at'+k))),
        visible(k,True),at(k,'at'+k,compose(eye,rot(0.,d)),True),
        mat(k,'Phase',u0),component(k,'SetWorldScale3D',vector(sz,sz,1.))
    ],visible(k,False))
def plume():
    return fn('FaultHaze',
        bind('watcher',call('PlayerCameraManager.GetCameraLocation',g('GetPlayerCameraManager',0))),
        angle_strip('FaultCore',.347,0.,-9.,3.,32.,2.7),
        angle_strip('FaultMist',.943,.026,88.,-6.,-16.,2.19))
def cinders(j):
    wait,vx,vy,vz,w=PARTICLES[j]
    x=X0+4.;y=Y-23. if j%2 else Y-7.;z=Z+13. if j%3 else Z-9.
    impact=(vz+sqrt(vz*vz+2.*GRAVITY*(z-.85)))/GRAVITY
    rebound=min(.328,(impact*GRAVITY-vz)*(.00028 if j%3==1 else .00035))
    name='Swarf%02d'%j
    def v(n):return n+str(j)
    def b(n,expr):return bind(v(n),expr)
    f=v('fly');a=v('age');r=v('ric');p=v('point');u=v('velocity')
    # Direction follows the actual derivative of the trajectory. The hot
    # streak is shortest at the apex, and each chip bounces once then cools.
    return iff(both(ge(DROP,wait),lt(DROP,wait+impact+rebound)),[
        b('age',minus(DROP,wait)),
        b('fly',least(a,impact)),b('ric',peak(0.,minus(a,impact))),
        b('lat',plus(f,mul(.432,r))),
        b('high',plus(z,mul(vz,f),mul(-490.,f,f),mul(490.,r,minus(rebound,r)))),
        b('point',vector(plus(x,mul(vx,v('lat'))),plus(y,mul(vy,v('lat'))),v('high'))),
        b('vertical',choose(gt(r,0.),minus(490.*rebound,mul(GRAVITY,r)),minus(vz,mul(GRAVITY,f)))),
        b('flat',choose(gt(r,0.),.432,1.)),
        b('velocity',vector(mul(vx,v('flat')),mul(vy,v('flat')),v('vertical'))),
        b('cool',minus(1.,ramp(a,.372,impact+rebound))),
        b('thickness',mul(w,mix(.23,1.,v('cool')))),
        b('streak',least(mul(mix(.46,1.,v('cool')),clamp(mul(.033,vsize(u)),3.,19.)),
            div(mul(vsize(u),peak(.14,minus(v('high'),.41))),peak(1.,v('vertical'))))),
        visible(name,True),
        at(name,p,m('MakeRotFromX',scale(u,-1.)),True),
        component(name,'SetWorldScale3D',vector(v('streak'),v('thickness'),v('thickness')))
    ],visible(name,False))
def cascade():
    # A short, finite set of motions. No actor spawns or simulated physics.
    return [fn('Scatter'+str(group),*(cinders(j)for j in range(group,len(PARTICLES),3)))
        for group in range(3)]
def advance():
    return fn('RunTrip',
        iff(inv(CUT),user('CheckCargoDamage')),
        iff(both(CUT,inv(me('BreakerQuiet'))),[
            increment('BreakerAge',me('InterlockStep')),
            user('DropBreakerCover'),user('FaultLight'),user('FaultHaze'),
            *(user('Scatter'+str(group))for group in range(3)),
            iff(ge(DROP,endWindow),[
                put('BreakerQuiet',True),
                setlamp('ShortLamp',0.),setlamp('FloorFire',0.),setlamp('WorkBulb',0.),
                *(visible('Swarf%02d'%j,False)for j in range(len(PARTICLES)))])
        ]))
def funcs():return [on_contact(),activate(),advance(),drop_cover(),lights(),plume(),*cascade()]


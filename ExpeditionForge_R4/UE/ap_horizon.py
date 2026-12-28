"""Carrier division high above the player engagement, in true world space.

Four non-colliding silhouettes beyond the 600m targeting fan. The close ships stay
independently targetable. Progression and damage are owned by the original raid.
"""
from rv_fx import *
from story import ramp,lerp
import fleet_audio as sound
F=sattr('FleetClock');T=sattr('CollapseAge');LOST=sattr('Severed')
BLUE=(.32,.742,1.);RUST=(1.,.244,.058)
CAPS=(('Aurora','RVDaybreak',1.,BLUE),('Sentry','RVGalley',3.67,RUST),
      ('Tender','RVSpear',1.766,BLUE),('Picket','RVGalley',1.975,RUST))
SIDES=(('Port',BLUE),('Starboard',RUST))
def declare(p):
    vars0(p,'PortCall StarboardCall','Distant convoy',FLAG,False)
    vars0(p,'DistantReports','Distant convoy',INT,0)
def setup(bp):
    for name,mesh_name,size,col in CAPS:
        c=prop(bp,name,mesh_name)
        props(c,mobility=u.ComponentMobility.MOVABLE,cast_shadow=False,cast_hidden_shadow=False,
              relative_scale3d=u.Vector(size,size,size),receives_decals=False,
              visible_in_ray_tracing=False,affect_distance_field_lighting=False,
              can_ever_affect_navigation=False,use_attach_parent_bound=False)
    for key in ('WakeP','WakeS'):flare(bp,key,'Flash')
    for side,col in SIDES:
        for k in ('A','B'):flare(bp,'Lance'+side+k,mesh0='Filament')
        for k,m0 in [('Blast','BSSpike'),('Disrupt','BSPlasma'),('Spindrift','BSSpray'),('Thrust','BSSpike')]:
            flare(bp,k+side,m0)
def init():
    ops=[]
    for name,_,size,col in CAPS:
        ops.extend([tint(name,vector(*col)),mat(name,'Power',5.02)])
    ops.extend(tint(key,vector(*BLUE)) for key in ('WakeP','WakeS'))
    for side,col in SIDES:
        ops.extend([tint(k+side,vector(*c)) for k,c in [('Blast',col),('Thrust',col),
             ('Disrupt',(1.,.93,.743)),('Spindrift',(1.,.85,.38))]])
        ops.extend([tint('Lance'+side+k,vector(*col)) for k in ('A','B')])
    return ops
def local(p,r,x,y,z):return plus(p,m('GreaterGreater_VectorRotator',vector(x,y,z),r))
def pair(i,side):
    ally=i==0
    period=6.384 if ally else 5.693
    a='start'+side;b='stop'+side;time='pulse'+side;wake='aft'+side
    pos,r=('blueLead','blueTurn')if ally else ('redLead','redTurn')
    other,rr=('redLead','redTurn')if ally else ('blueLead','blueTurn')
    # Fade the distant volleys during the battery pulse without interrupting them.
    gate=both(ist(sattr('Phase'),[6,7]),inv(LOST))
    turn='impact'+side;hot='battery'+side;bar='salvo'+side
    clock=me(side+'Call')
    ops=[bind(time,m('Percent_FloatFloat',plus(F,1.873 if ally else .765),period)),
         bind(a,local(pos,r,10807. if ally else 7030.,-1187. if ally else 931.,369. if ally else -257.)),
         bind(b,local(other,rr,mul(3721.,m('Sin',mul(F,.41))),861. if ally else -1652.,83.)),
         bind(wake,local(pos,r,-9767. if ally else -6900.,0.,-92.)),
         bind(hot,both(gate,lt(time,.282))),
         bind(turn,both(gate,ge(time,.791),lt(time,1.871))),
         bind(bar,mix(1.,.316,sattr('BastionPressure'))),
         iff(both(hot,inv(clock)),[put(side+'Call',True),increment('DistantReports'),
            # The helmet renders remote hull telemetry inside the existing
            # attenuation range and preserves the source bearing in head space.
            sound.played('Broadside' if ally else 'Volley2',
                         plus(cam(),scale(normalize(minus(a,cam())),20330.)),
                         .722 if ally else .806,.493 if ally else .864)]),
         iff(inv(hot),put(side+'Call',False)),
         *halo('Thrust'+side,wake,54.2 if ally else 35.6,.187,1.14,True,.767),
         *halo('Blast'+side,a,93.1,ramp(time,.0,.282,False),mul(5.61,bar),hot,.529),
         *halo('Disrupt'+side,b,69.24,ramp(time,.791,1.871,False),mul(3.23,bar),turn,.88,23. if ally else -41.),
         *halo('Spindrift'+side,b,103.19,ramp(time,.791,1.871,False),mul(2.07,bar),turn,.841,42. if ally else -57.)]
    for key,step in [('A',0.),('B',.124)]:
        t0='through'+key+side
        start=a if key=='A' else local(a,r,0.,2381. if ally else -1864.,0.)
        ops.extend([bind(t0,ramp(time,step,.791+step,False)),
              *beam('Lance'+side+key,lerp(start,b,peak(0.,minus(t0,.188))),lerp(start,b,t0),
                    85.7 if ally else 68.9,mul(7.41,bar),both(gate,gt(t0,0.),lt(t0,1.)))])
    return ops
def script():
    return fn('OuterConvoy',
        bind('drift',ramp(F,-1.,79.)),bind('pitch',m('Sin',minus(mul(F,.047),.973))),
        bind('escape',mul(select(LOST),ramp(T,.56,13.4))),
        bind('blueLead',vector(plus(63210.,mul(9467.,'drift'),mul(17233.,'escape')),
             plus(-30750.,mul(39440.,'drift'),mul(64871.,'escape')),plus(21300.,mul(4410.,minus(1.,ramp(F,24.,44.))),mul(2751.,'pitch'),mul(18672.,'escape')))),
        bind('redLead',vector(plus(87941.,mul(-13946.,'drift'),mul(114473.,'escape')),
             plus(42314.,mul(-16101.,'drift'),mul(119137.,'escape')),plus(18412.,mul(-4882.,'pitch'),mul(65772.,'escape')))),
        bind('blueTurn',rot(plus(-6.,mul(16.,'escape')),72.,plus(-13.57,mul(5.3,'pitch')))),
        bind('redTurn',rot(plus(4.3,mul(27.,'escape')),plus(-123.,mul(164.,'escape')),minus(17.,mul(24.,'escape')))),
        at('Aurora','blueLead','blueTurn',True),
        at('Sentry','redLead','redTurn',True),
        at('Tender',plus('blueLead',vector(14327.,-13764.,-5486.)),compose('blueTurn',rot(3.,-12.,21.)),True),
        at('Picket',plus('redLead',vector(5873.,11341.,5121.)),compose('redTurn',rot(4.,26.,3.)),True),
        bind('power',plus(1.497,mul(.184,m('Sin',mul(4.1,F))),mul(2.1,'escape'))),
        *halo('WakeP',local('blueLead','blueTurn',-9878.,-2280.,-124.),33.4,.147,'power',True),
        *halo('WakeS',local('blueLead','blueTurn',-9878.,2280.,-124.),33.4,.147,'power',True),
        *pair(0,'Port'),*pair(1,'Starboard'))

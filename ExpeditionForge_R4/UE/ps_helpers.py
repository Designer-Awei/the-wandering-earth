"""Transit service machines. The relay is the sole link to the expedition state.
All motion runs in cooked Blueprint. Each pivot is a rigid component at authored scale.
"""
from sector import *
sys.path.insert(0,str(B/'Art'))
import kinematic as K
WALK=GAME+'/BP_PS_Benben';HATCH=GAME+'/BP_PS_Framer';LOOK=GAME+'/BP_PS_Moss'
now=me('AgeAtPoint');dt=me('StepSeconds');clock=me('RunningTime')
S=(-1,1)
def ease(v):return mul(v,v,minus(3.,mul(2.,v)))
def ramp(v,a,b):return ease(clamp(div(minus(v,float(a)),float(b-a))))
def sn(v,k):return m('Sin',mul(v,k))
def cs(v,k):return m('Cos',mul(v,k))
def idle(b):
    p={'RouteNode':(sceneclass(NODE),None,'02   Signal')}
    vars0(p,'RunningTime AgeAtPoint StepSeconds Bank EyeTilt EyeYaw StateValue PowerMW BeatTime ViewerRange Away Jounce TotalTurn TotalTravel TotalSlip PilotDelta','02   Signal')
    vars0(p,'Ready Awake Latched Signaled StopLamp DoorFree Settled','02   Signal',FLAG,False)
    vars0(p,'HomePoint','02   Signal',VEC,None)
    vars0(p,'HomeFacing','02   Signal',ROT,None)
    vars0(p,'TravelCM SideCM RestAngle WaitSecs TransitSecs DelayTime','01   Setup',REAL,0.,True)
    vars0(p,'OpenOnPhase','01   Setup',INT,0,True)
    vars0(p,'DisplayCycle','01   Setup',FLAG,False,True)
    p['TravelCM']=(REAL,186.,'01   Setup','Body displacement, cm',True)
    p['TransitSecs']=(REAL,2.76,'01   Setup','Route duration',True)
    return p
def build_units(path,parts,fnlist,update,collides=None,extra=None):
    p=idle(path)
    if extra:extra(p)
    lights=[n for n,(code,*_)in parts.items()if 'PS_Flux'in read(B/'Data/Geo/Models.json')['SM_PS_'+code]['slots']]
    blink=fn('Indicator',put('BeatTime',0.),
        *(mat(n,'Power',me('PowerMW'))for n in lights),
        *(tint(n,me('Lantern'))for n in lights))
    vars0(p,'Lantern','02   Signal',VEC,None)
    funcs=fnlist+[blink]
    b=setupbp(path,u.Actor,p,graphlabels(funcs))
    def config():
        for n,(code,parent,pos,r)in parts.items():
            k=sub(b,n,u.StaticMeshComponent,parent)
            k.set_static_mesh(load(geo(code),u.StaticMesh));nocollide(k)
            props(k,cast_hidden_shadow=False,relative_location=V(*pos),relative_rotation=R(pitch=r[0],yaw=r[1],roll=r[2]),light_attachments_as_group=False)
            k.set_mobility(u.ComponentMobility.MOVABLE)
        if collides:collides(b)
    config();build(b)
    root=ev('self.ReceiveBeginPlay',*routequery(),put('HomePoint',actorpos()),put('HomeFacing',user('K2_GetActorRotation')),
        put('PowerMW',1.29),put('Lantern',vector(.161,.711,1.)),put('BeatTime',1.),put('Ready',True),user('Indicator'))
    body=ev('self.ReceiveTick',
        put('StepSeconds','DeltaSeconds'),
        iff(isvalid(g('GetPlayerCharacter',0)),[
            put('ViewerRange',vsize(minus(actorpos(g('GetPlayerCharacter',0)),actorpos()))),
            iff(isvalid(me('RouteNode')),[
                iff(inv(sattr('Paused')),[
                    increment('RunningTime',dt),increment('BeatTime',dt),
                    *update,iff(ge(me('BeatTime'),.063),user('Indicator'))])
            ])]))
    out=graph(b,form(funcs+[root,body]))
    config();defaults(b,p);save(b)
    return dict(asset=path,source_length=len(out),components=len(parts),lights=lights)
def bearing():
    return [bind('ray0',minus(actorpos(g('GetPlayerCharacter',0)),actorpos())),
        bind('bearing',m('DegAtan2',dot('ray0',user('GetActorRightVector')),dot('ray0',user('GetActorForwardVector'))))]
def pilotlight():
    p=K.navparts(0.,-12.,0.)
    aim=fn('PointOut',*bearing(),
        put('Signaled',both(ge(sattr('Phase'),me('OpenOnPhase')),lt(me('ViewerRange'),1140.))),
        sm('StateValue',select(me('Signaled')),3.4),
        bind('toward',clamp('bearing',-68.,68.)),
        sm('EyeYaw',mix('toward',plus(me('RestAngle'),mul(4.73,sn(clock,2.72))),me('StateValue')),5.3),
        sm('EyeTilt',plus(-16.8,mul(5.74,cs(clock,2.33)),mul(-12.43,me('StateValue'))),4.12),
        sm('Bank',plus(mul(-22.6,me('StateValue')),mul(8.91,sn(clock,3.71))),5.77),
        at('Slew',vector(0.,0.,124.),rot(0.,me('EyeYaw'))),
        at('Pitch',vector(0.,0.,-39.),rot(me('EyeTilt'))),
        at('Roll',vector(),rot(0.,0.,me('Bank'))),
        put('PowerMW',plus(1.63,mul(.68,sn(clock,6.6)),me('StateValue'))),
        put('Lantern',cvec(me('Signaled'),vector(.086,.882,.938),vector(.86,.483,.073))))
    return build_units(LOOK,p,[aim],[user('PointOut')])
def rotate_wheels():
    rows=[bind('rise',minus(me('Jounce'),10.8)),bind('pitch0',m('DegAtan2',5.37,'rise')),
        bind('elbow',m('DegAcos',clamp(div(m('Sqrt',plus(mul('rise','rise'),28.8369)),53.2)))),
        move('Saddle',vector(0.,0.,me('Jounce'))),
        at('Pivot',vector(31.8,0.,16.5),rot(0.,me('EyeYaw'))),
        at('Probe',vector(9.,0.,15.),rot(me('EyeTilt'),0.,mul(2.62,sn(clock,2.25))))]
    for i in S:
        for j in S:
            tag=('F'if i>0 else'B')+('L'if j<0 else'R')
            dist=minus(minus(me('TotalTravel'),mul(float(i*j),me('TotalSlip'))),mul(float(j)*math.pi*(K.TRACK+K.LENGTH)/180.,me('TotalTurn')))
            rows.extend([at('Hip'+tag,vector(i*31.,j*26.16,0.),rot(mul(float(i),minus('pitch0','elbow')))),
                at('Knee'+tag,vector(0.,0.,-26.6),rot(mul(i*2.,'elbow'))),
                at('Axle'+tag,vector(0.,0.,-26.6),rot(mul(-float(i),plus('pitch0','elbow')))),
                at('Hub'+tag,vector(0.,j*13.87,0.),rot(mul(-180./(K.WHEEL*math.pi),dist)))])
    return fn('Suspension',*rows)
def travel():
    p=K.rolling(0,0,0,0,0,-8.,0.)
    guide=fn('Lead',*bearing(),
        iff(both(ge(sattr('Phase'),me('OpenOnPhase')),lt(me('ViewerRange'),964.),ge(clock,me('DelayTime'))),put('Awake',True)),
        iff(both(me('Awake'),lt(me('ViewerRange'),944.)),increment('AgeAtPoint',dt)),
        bind('rt',clamp(div(now,peak(me('TransitSecs'),.1)))),
        put('TotalTravel',mul(me('TravelCM'),ramp('rt',0,.73))),
        put('TotalSlip',mul(me('SideCM'),ramp('rt',.42,.844))),
        put('TotalTurn',mul(me('RestAngle'),ramp('rt',.844,1.))),
        bind('space',minus(1.,'rt')),
        bind('exit',plus(me('HomePoint'),scale(forward(me('HomeFacing')),me('TotalTravel')),scale(right(me('HomeFacing')),me('TotalSlip')))),
        user('K2_SetActorLocation','exit',False,False),
        user('K2_SetActorRotation',compose(me('HomeFacing'),rot(0.,me('TotalTurn'))),False),
        put('Settled',ge('rt',.998)),
        bind('asking',either(me('Settled'),inv(me('Awake')),gt(me('ViewerRange'),935.))),
        sm('StateValue',choose('asking',1.,0.),5.3),
        sm('EyeYaw',mix(mul(6.37,sn(clock,2.1)),clamp('bearing',-39.2,39.2),me('StateValue')),4.13),
        sm('EyeTilt',plus(-10.,mul(17.,me('StateValue')),mul(4.33,sn(clock,3.22))),5.7),
        put('Jounce',plus(50.18,mul(.375,sn(clock,3.22)),mul(-2.96,me('StateValue')),mul(-1.96,ramp('rt',.63,.72),minus(1.,ramp('rt',.72,.79))))),
        put('Lantern',cvec(me('Awake'),vector(.023,.991,.951),vector(.06,.52,.99))),
        put('PowerMW',plus(1.85,mul(.69,sn(clock,6.1)),me('StateValue'))),user('Suspension'))
    return build_units(WALK,p,[guide,rotate_wheels()],[user('Lead')])
def run():
    import ps_reference
    return ps_reference.run()

def double_contact(b):
    def solid(tag,extent,pos):
        o=sub(b,tag,u.BoxComponent);o.set_box_extent(V(*extent),False)
        o.set_collision_profile_name('BlockAllDynamic')
        props(o,can_ever_affect_navigation=False,hidden_in_game=True,generate_overlap_events=False,relative_location=V(*pos))
        o.set_mobility(u.ComponentMobility.MOVABLE)
    solid('Lintel',(19.21,167.82,23.46),(0.,0.,235.76))
    for s in S:
        tag='L' if s<0 else 'R'
        solid('Front'+tag,(10.72,32.13,100.),(15.,32.35*s,106.92))
        solid('Rear'+tag,(10.72,32.13,100.),(-10.,93.22*s,106.92))
        solid('Hinge'+tag,(33.41,20.6,107.41),(0.,173.*s,108.15))
def ankles():
    out=[]
    for j,tag in enumerate('LR'):
        out.extend([bind('ratio'+tag,clamp(div(minus(now,.19+.82*j),.761))),
            bind('stride'+tag,minus(mul(48.,ease('ratio'+tag)),me('TotalTravel'))),
            bind('raise'+tag,m('Sin',mul(3.14159265,'ratio'+tag))),
            bind('depth'+tag,minus(plus(118.,me('Jounce')),mul(12.4,'raise'+tag,'raise'+tag))),
            bind('lean'+tag,m('DegAtan2','stride'+tag,'depth'+tag)),
            bind('bend'+tag,m('DegAcos',clamp(div(m('Sqrt',plus(mul('stride'+tag,'stride'+tag),mul('depth'+tag,'depth'+tag))),130.)))),
            move('Wing'+tag,vector(0.,-173. if j==0 else 173.,me('Jounce'))),
            at('Drive'+tag,vector(0.,0.,136.),rot(plus('lean'+tag,'bend'+tag))),
            at('Leg'+tag,vector(0.,0.,-65.),rot(mul(-2.,'bend'+tag))),
            at('Toe'+tag,vector(0.,0.,-65.),rot(minus('bend'+tag,'lean'+tag)))])
    return fn('Weight',*out)
def leaves():
    out=[move('Arch',vector(0.,0.,me('Jounce'))),
        at('Beacon',vector(42.8,0.,plus(241.95,me('Jounce'))),rot(me('EyeTilt'),me('EyeYaw'))),
        bind('outer',ramp(me('StateValue'),.18,1.)),bind('inner',ease(me('StateValue')))]
    for s in S:
        tag='L'if s<0 else'R'
        for k,col,x,y,y1,f0 in [('Inner','Front',15.,32.35,74.25,'inner'),('Outer','Rear',-10.,93.22,13.88,'outer')]:
            p=vector(x,mul(float(s),plus(y,mul(y1,f0))),plus(106.92,me('Jounce')))
            out.extend([move(k+tag,p),move(col+tag,p)])
    out.extend([setattr0('GateAlpha','inner'),
        iff(both(ge('inner',.991),inv(me('DoorFree'))),[put('DoorFree',True),setattr0('GateClear',True),play('Seat',.468,.71)]),
        put('Lantern',cvec(me('DoorFree'),vector(.041,.916,.478),cvec(gt(me('StateValue'),.017),vector(.987,.363,.024),vector(.923,.039,.011)))),
        put('PowerMW',choose(me('DoorFree'),1.492,plus(1.26,mul(.684,sn(clock,6.44)))))])
    return fn('Leaves',*out)
def shutter():
    p=K.hpose(1)[2]
    def jolt(time):
        return mul(ramp(now,time-.144,time),minus(1.,ramp(now,time,time+.24)))
    f=fn('Interlock',
        *bearing(),
        iff(either(sattr('Alarm'),sattr('ReleaseLock'),me('DisplayCycle'),both(eq(sattr('Chapter'),2),sattr('Cutscene'),gt(sattr('CutTime'),3.73))),put('Awake',True)),
        iff(me('Awake'),increment('AgeAtPoint',dt)),
        iff(sattr('ReleaseLock'),put('AgeAtPoint',peak(now,1.89))),
        put('TotalTravel',mul(48.,ramp(now,.15,1.88))),
        user('K2_SetActorLocation',plus(me('HomePoint'),scale(forward(me('HomeFacing')),minus(me('TotalTravel'),48.))),False,False),
        put('Jounce',minus(mul(.534,sn(clock,3.44)),mul(3.83,plus(jolt(.251),jolt(.961),jolt(1.794))))),
        sm('EyeYaw',clamp('bearing',-17.,17.),4.56),
        sm('EyeTilt',choose(me('Latched'),-19.,plus(-7.3,mul(3.31,sn(clock,2.3)))),4.46),
        iff(both(inv(me('Latched')),either(sattr('ReleaseLock'),both(me('DisplayCycle'),gt(now,2.6)))),[put('Latched',True),play('Start',.47,.71)]),
        sm('StateValue',select(me('Latched')),.746,True),
        user('Weight'),user('Leaves'))
    return build_units(HATCH,p,[ankles(),leaves(),f],[user('Interlock')],double_contact)
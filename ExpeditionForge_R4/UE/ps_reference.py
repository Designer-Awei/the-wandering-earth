"""Animation of the reference-based cast in the playable scenes. Rigid pivots match the .blend timelines."""
from ps_helpers import *
import refrigs as rr
def moss():
    p=rr.terminal(0.,0.,0.,-11.8,.0,0.,0.)
    aim=fn('PointOut',*bearing(),
        bind('eye',worldpos('Optics')),
        bind('toEye',minus(plus(actorpos(g('GetPlayerCharacter',0)),vector(0.,0.,51.)), 'eye')),
        bind('alt',dot('toEye',vector(0.,0.,1.))),
        bind('horizontal',vsize(minus('toEye',vector(0.,0.,'alt')))),
        put('Signaled',both(ge(sattr('Phase'),me('OpenOnPhase')),lt(me('ViewerRange'),1137.))),
        sm('StateValue',select(me('Signaled')),3.4),
        sm('Bank',plus(mul(-5.71,sn(clock,2.131)),mul(4.33,cs(clock,1.93))),4.721),
        sm('EyeYaw',mix(plus(me('RestAngle'),mul(11.731,sn(clock,1.27))),clamp('bearing',-84.,84.),me('StateValue')),5.47),
        sm('EyeTilt',mix(plus(-16.8,mul(6.13,cs(clock,2.12))),clamp(m('DegAtan2','alt',peak('horizontal',4.)),-51.72,6.491),me('StateValue')),5.414),
        bind('focus',plus(mul(.168,cs(clock,3.649)),mul(.418,me('StateValue')))),
        at('Swivel',vector(0.,0.,-19.532),rot(0.,minus(me('EyeYaw'),me('Bank')))),
        at('Riser',vector(0.,-37.52,-9.937),rot(0.,me('Bank'))),
        at('Arm',vector(0.,0.,plus(-44.226,mul(-1.336,me('StateValue'))))),
        at('Housing',vector(0.,37.52,0.),rot(me('EyeTilt'))),
        move('Optics',vector(plus(17.921,'focus'),-3.693,15.381)),
        at('Monitor',vector(10.433,1.322,-27.611),rot(0.,mul(.377,me('EyeYaw')))),
        at('Sounder',vector(1.193,-15.293,-21.571),rot(0.,0.,plus(42.,mul(9.42,sn(clock,1.411))))),
        put('PowerMW',plus(3.381,mul(.411,sn(clock,6.6)),mul(3.15,me('StateValue')))),
        put('Lantern',vector(1.,.006,.017)))
    return build_units(LOOK,p,[aim],[user('PointOut')])
def run():
    choices={'nav':moss}
    if 'cart'in globals():choices['omni']=cart
    if 'border'in globals():choices['gate']=border
    return {n:fn0() for n,fn0 in choices.items()if ARG in ('',n,'all')}

def smoothwindow(v,a,b,c,d):return mul(ramp(v,a,b),minus(1.,ramp(v,c,d)))
def joints():
    # Ratio of wheel rolling speed to advance, strafe and turning comes from the roller geometry.
    row=[bind('sag',me('Jounce')),
         bind('rise',plus(21.5,mul(18.62,m('DegCos','sag')))),
         bind('setback',mul(18.62,minus(m('DegSin','sag'),math.sin(math.radians(40.))))),
         move('Chassis',vector(0.,0.,'rise')),
         bind('lift',plus(mul(4.672,me('Away')),mul(.334,me('StateValue')))),
         move('Platform',vector(0.,0.,plus(11.12,'lift'))),
         move('Yoke',vector(35.79,0.,plus(21.25,'lift'))),
         at('OpticalHead',vector(),rot(plus(me('EyeTilt'),mul(180.,ease(me('Bank')))))),
         bind('blinking',clamp(mul(117.,minus(sn(clock,2.318),.9783)))),
         move('Pixels',vector(plus(-5.428,mul(.419,'blinking')),0.,.382)),
         bind('fold',minus(180.,mul(129.,me('Away')))),
         bind('upper',mul(-41.1,ramp(me('Away'),.276,1.))),
         bind('end',plus(180.,mul(117.,ramp(me('Away'),.518,1.)))),
         bind('palm',plus(180.,mul(104.,ramp(me('Away'),.58,1.)))),
         bind('jaw',plus(-5.35,mul(21.76,me('Away'),minus(.95,mul(.59,sn(now,6.77))))))]
    for j in S:
        n='L' if j<0 else 'R'
        row.append(at('Brow'+n,vector(-5.433,j*4.831,plus(-3.66,mul(j*.614,me('EyeYaw')))),rot(180.,0.,plus(33.*j,mul(39.*j,me('EyeYaw'))))))
        for h in S:
            tag=('F'if h>0 else 'B')+n
            dist=plus(me('TotalTravel'),mul(-float(j*h),me('TotalSlip')),mul(-j*63.93*math.pi/180.,me('TotalTurn')),mul(float(h),'setback'))
            row.extend([at('Cover'+tag,vector(0.,0.,-10.7),rot(mul(float(h),'sag'))),
                        at('Drive'+tag,vector(0.,j*.551,-18.62),rot(minus(mul(-180./(10.8*math.pi),dist),mul(float(h),'sag'))))])
        row.extend([at('First'+n,vector(0.,j*29.05,0.),rot('fold')),
            at('Second'+n,vector(33.,-6.72*j,.0),rot(minus('upper','fold'))),
            at('Third'+n,vector(20.6,-6.4*j,.0),rot(minus('end','upper'))),
            at('Palm'+n,vector(19.4,-6.36*j,-3.86),rot(minus('palm','end')))])
        for q,k in [(-1,'Down'),(1,'Up')]:
            row.append(at('Finger'+k+n,vector(3.276,0.,q*1.98),rot(mul(float(q),'jaw'))))
    return fn('Suspension',*row)
def cart():
    p=rr.dogs(1)[2]
    # Staggered rollout, no movement while the pilot is paused or too far behind.
    guide=fn('Lead',*bearing(),
        iff(both(ge(sattr('Phase'),me('OpenOnPhase')),lt(me('ViewerRange'),964.),ge(clock,me('DelayTime'))),put('Awake',True)),
        iff(both(me('Awake'),lt(me('ViewerRange'),944.)),increment('AgeAtPoint',dt)),
        bind('rt',clamp(div(now,peak(me('TransitSecs'),.113)))),
        put('TotalTravel',mul(me('TravelCM'),ramp('rt',.032,.717))),
        put('TotalSlip',mul(me('SideCM'),ramp('rt',.33,.79))),
        put('TotalTurn',mul(me('RestAngle'),ramp('rt',.728,1.))),
        bind('exit',plus(me('HomePoint'),scale(forward(me('HomeFacing')),me('TotalTravel')),scale(right(me('HomeFacing')),me('TotalSlip')))),
        user('K2_SetActorLocation','exit',False,False),
        user('K2_SetActorRotation',compose(me('HomeFacing'),rot(0.,me('TotalTurn'))),False),
        put('Settled',ge('rt',.998)),
        bind('asking',either(me('Settled'),inv(me('Awake')),gt(me('ViewerRange'),935.))),
        sm('StateValue',select('asking'),5.3),
        sm('Bank',select(both('asking',lt(me('ViewerRange'),818.))),1.179,True),
        sm('EyeYaw',mul(me('Bank'),clamp(plus(div('bearing',81.),mul(.513,sn(clock,2.1))),-1.,1.)),3.73),
        sm('EyeTilt',plus(-6.,mul(16.,me('StateValue')),mul(4.33,sn(clock,3.22))),5.7),
        bind('workTime',minus(now,me('TransitSecs'))),
        put('Away',mul(smoothwindow('workTime',.38,1.74,2.41,3.847),select(me('DisplayCycle')))),
        put('Jounce',plus(40.3,mul(.92,sn(clock,3.22)),mul(4.19,me('StateValue')),mul(6.94,me('Away')),mul(3.411,smoothwindow('rt',.62,.72,.732,.799)))),
        put('Lantern',cvec(me('Awake'),vector(.278,.919,1.),vector(.847,.957,.99))),
        put('PowerMW',plus(1.693,mul(.326,sn(clock,6.1)),me('StateValue'))),user('Suspension'))
    import rg_guide
    return build_units(WALK,p,[guide,joints(),*rg_guide.funcs()],
                       [iff(eq(sattr('Chapter'),2),user('GuidePilot'),user('Lead'))],
                       extra=rg_guide.declare)

def curtain(b):
    def box(tag,extent,pos):
        ob=sub(b,tag,u.BoxComponent);ob.set_box_extent(V(*extent),False)
        ob.set_collision_profile_name('BlockAllDynamic')
        props(ob,can_ever_affect_navigation=False,hidden_in_game=True,generate_overlap_events=False,relative_location=V(*pos))
        ob.set_mobility(u.ComponentMobility.MOVABLE)
    box('Header',(19.,81.,18.),(0.,0.,233.))
    for q in S:
        n='L' if q<0 else 'R'
        box('Base'+n,(37.44,11.44,105.31),(-10.6,q*71.53,104.775))
        box('Guard'+n,(29.76,34.713,65.881),(-47.,q*110.033,65.721))
        box('Bar'+n,(9.214,47.93,96.126),(-47.,q*48.119,96.174))
def f_leg(s):
    tag='L'if s<0 else'R'
    # Same two effective link lengths as the Blender pass. Travel and heel lift are independent.
    return fn('Plant'+tag,
        bind('age',minus(now,.011 if s<0 else .977)),
        bind('advance',mul(29.37,ramp('age',.162,.923))),
        bind('rail',mul(9.48,smoothwindow('age',.131,.42,.494,.911))),
        bind('raise',mul(8.3,smoothwindow('age',0.,.151,.237,.553))),
        bind('stepZ',mul(8.71,smoothwindow('age',.074,.352,.478,.942))),
        bind('lift',plus(10.,mul(19.91,m('DegSin','raise')),mul(.094,minus(1.,m('DegCos','raise'))))),
        bind('dx',minus(minus('advance','rail'),me('TotalTravel'))),
        bind('dz',minus(minus(me('Jounce'),'lift'),'stepZ')),
        bind('diag',m('Sqrt',plus(mul('dx','dx'),mul('dz','dz')))),
        bind('split',clamp(plus(4.363,mul(1.16,minus(223.,'diag'))),1.2,39.)),
        bind('r2',plus(3114.,mul(2970.,m('DegCos','split')))),
        bind('reach',m('Sqrt','r2')),
        bind('beta',plus(m('DegAtan2','dx','dz'),m('DegAcos',clamp(div(minus(plus('r2',mul('diag','diag')),21025.),mul(2.,'reach','diag')),-1.,1.)))),
        bind('alpha',minus('beta',m('DegAtan2',mul(33.,m('DegSin','split')),plus(45.,mul(33.,m('DegCos','split')))))),
        bind('gamma',m('DegAtan2',minus('dx',mul('reach',m('DegSin','beta'))),minus('dz',mul('reach',m('DegCos','beta'))))),
        at('Plate'+tag,vector(0.,s*77.16,0.),rot(minus('alpha',me('Bank')))),
        at('Pivot'+tag,vector(0.,-s*9.54,-45.),rot('split')),
        at('Shank'+tag,vector(0.,0.,-33.),rot(minus('gamma',plus('alpha','split')))),
        at('Heel'+tag,vector(0.,0.,-145.),rot(minus(mul(-1.,'raise'),'gamma'))),
        at('Foot'+tag,vector(plus(mul('rail',m('DegCos','raise')),mul('lift',m('DegSin','raise'))),0.,
            minus(mul('rail',m('DegSin','raise')),mul('lift',m('DegCos','raise')))),rot('raise')))
def border():
    p=rr.framer(1)[2]
    for j in S:
        n='L' if j<0 else'R'
        p['Stand'+n]=('RefAGuard'+n,'',(-47.,j*110.033,0.),rr.ZERO)
        p['Slide'+n]=('RefADrop','',(-47.,j*48.119,96.174),rr.ZERO)
    # Safety rail belongs to the dock, set behind the moving frame. Its collision follows the visible beam.
    release=fn('Crossing',
        bind('spread',ease(me('StateValue'))),
        *[move(slot+n,vector(-47.,mul(float(j),plus(48.119,mul(90.68,'spread'))),96.174)) for slot in ['Slide','Bar']for j,n in [(-1,'L'),(1,'R')]],
        setattr0('GateAlpha','spread'),
        iff(both(ge('spread',.991),inv(me('DoorFree'))),[put('DoorFree',True),setattr0('GateClear',True),play('Seat',.468,.71)]),
        put('Lantern',cvec(me('DoorFree'),vector(.041,.776,.348),cvec(gt(me('StateValue'),.017),vector(.987,.363,.024),vector(.933,.044,.021)))),
        put('PowerMW',choose(me('DoorFree'),1.592,plus(1.361,mul(.481,sn(clock,6.44))))))
    entry=fn('Interlock',*bearing(),
        iff(either(sattr('Alarm'),sattr('ReleaseLock'),me('DisplayCycle'),both(eq(sattr('Chapter'),2),sattr('Cutscene'),gt(sattr('CutTime'),3.73))),put('Awake',True)),
        iff(me('Awake'),increment('AgeAtPoint',dt)),
        put('TotalTravel',mul(29.37,ramp(now,.037,1.891))),
        sm('Bank',choose(me('Latched'),0.,plus(-2.391,mul(1.773,sn(clock,1.621)))),3.63),
        put('Jounce',plus(232.096,mul(.414,me('Bank')),mul(-5.063,smoothwindow(now,.0,.4,1.542,1.927)))),
        sm('EyeTilt',choose(me('Latched'),-1.314,plus(-9.435,mul(3.411,sn(clock,2.3)))),4.463),
        at('Crossmember',vector(minus(me('TotalTravel'),29.37),0.,me('Jounce')),rot(me('Bank'))),
        at('Scanner',vector(3.327,40.964,.278),rot(minus(me('EyeTilt'),me('Bank')))),
        user('PlantL'),user('PlantR'),
        iff(both(inv(me('Latched')),either(sattr('ReleaseLock'),both(me('DisplayCycle'),gt(now,2.6)))),[put('Latched',True),play('Start',.47,.71)]),
        sm('StateValue',select(me('Latched')),.927,True),user('Crossing'))
    return build_units(HATCH,p,[entry,f_leg(-1),f_leg(1),release],[user('Interlock')],curtain)

"""Climb on the supplied TWE elevator. Return on the same cabin, in reverse."""
from story import *
from petal import drift
from berth_rows import curvepath as rowpath
SEAT=me('Seated');UP=ismap(3);ST=me('TransitTime')
LENGTH=choose(UP,42.,28.)
def setup(p):
    vars0(p,'Seated TravelEnd LockClick Ejecting','18   Cabin',FLAG,False)
    vars0(p,'TransitTime SeatYaw SeatPitch RideRatio','18   Cabin')
    vars0(p,'SeatEntry','18   Cabin',VEC,None)
def approach():
    return fn('BoardCabin',
        *goal((-168.,-97.,110.),173.),
        iff(both(NEAR,EKEY),[
            put('SeatEntry',plus(POS,vector(2.,0.,67.))),
            put('Seated',True),put('TravelEnd',False),put('TransitTime',0.),
            put('SeatYaw',35.5),put('SeatPitch',-18.2),
            setattr0('Boarded',True),setattr0('HatchOpen',True),*step(1),
            play('Hiss',.371,.97)]))
def settle():
    return [setattr0('HatchOpen',False),play('Latch',.71,.813),play('Hiss',.35,.853)]
def onboard():
    import bodycams
    return fn('Weightlessness',*bodycams.timed('P01',0.,4.4))
def travel():
    return fn('RideCabin',
        increment('TransitTime',D),
        bind('elapsed',minus(ST,1.27)),
        put('RideRatio',clamp(div('elapsed',LENGTH))),
        setattr0('LiftTime',me('RideRatio')),setattr0('LaunchTime',ST),
        iff(both(ge(ST,.891),lt(minus(ST,D),.891)),[play('Latch',.819,1.118),play('SuitFold',.362,.866)]),
        iff(both(ge(ST,1.291),lt(minus(ST,D),1.291)),play('Lift',.648,.625)),
        iff(both(ge(ST,1.873),lt(minus(ST,D),1.873),inv(UP)),play('Latch',.44,.935)),
        iff(either(ge('elapsed',LENGTH),both(gt(ST,1.35),me('PressNext'))),[
            put('RideRatio',1.),setattr0('LiftTime',1.),put('TravelEnd',True),
            setattr0('Landing',True),*step(2,False),
            iff(both(UP,inv(me('PressNext')),ge('elapsed',LENGTH)),
                cut(31,4.4),settle())]))
def eye():
    # The player controls yaw and pitch throughout the main portion of the ride.
    return fn('PassengerView',
        bind('settled',ramp(ST,.24,1.391)),
        bind('ratio',me('RideRatio')),
        bind('kick',mul(me('CameraSway'),ramp(ST,1.165,1.617),minus(1.,ramp('ratio',.26,.932)))),
        iff(gt(ST,.895),[
            put('SeatYaw',clamp(plus(me('SeatYaw'),mul(me('MouseDX'),me('LookScale'))),-28.,205.)),
            put('SeatPitch',clamp(plus(me('SeatPitch'),mul(me('MouseDY'),me('LookScale'))),-76.,65.))]),
        bind('load',plus(mul('kick',.641,m('Sin',mul(ST,37.17))),mul('kick',.23,m('Cos',mul(ST,56.5))))),
        bind('pan',plus(mix(-18.5,me('SeatYaw'),'settled'),mul(.111,'load'))),
        bind('tilt',plus(mix(-22.16,me('SeatPitch'),'settled'),mul(.421,'load'),mul(17.77,ramp(ST,.93,3.65)))),
        bind('eye',plus(call('CurveVector.GetVectorValue',ref(rowpath('Return')),ST),
            vector(mul('kick',.43,m('Cos',mul(ST,29.89))),0.,plus('load',mul(.15,m('Sin',mul(A,1.751))))))),
        put('Dolly',plus('eye',scale(minus(me('SeatEntry'),vector(-266.,-41.,168.)),minus(1.,ramp(ST,.002,.541))))),
        put('DollyView',rot(clamp('tilt',-76.,76.),'pan',mul(.192,'load'))),
        put('Focal',mix(84.,80.3,'settled')))
def getoff():
    return fn('LeaveCabin',
        iff(isstep(2),[
            put('InReach',gt(sattr('GateAlpha'),.801)),put('CanSync',NEAR),
            iff(both(NEAR,EKEY),[
                setattr0('Boarded',False),put('Seated',False),
                user('K2_SetActorLocation',vector(-255.,-69.,101.),False,True),
                *focus(172.6,-2.69),*step(3),play('Free',.736,.897),put('PostAge',0.)])]),
        iff(isstep(3),[
            *goal((-810.,0.,125.),211.),
            iff(both(NEAR,EKEY),iff(UP,jump(4),jump(6)))]))
def ride():
    return [approach(),travel(),eye(),getoff(),onboard(),fn('Rendezvous',
        iff(isstep(0),user('BoardCabin')),
        iff(isstep(1),user('RideCabin')),
        iff(ge(S,2),user('LeaveCabin')),
        iff(SEAT,user('PassengerView')),
        put('StageRatio',me('RideRatio')))]


"""07 loading bay. The pawn owns one grip, one transfer and one custody bit.
The truck rig only samples the same clock. Input never changes maps until delivery.
"""
from story import *
AGE=me('UnloadingAge'); GRIP=me('CargoGrip'); READY=me('PowerDocked')
FREE=me('CargoFreed'); GAZE=me('TrackFreight'); TURN=me('TruckHeading')
LOCK=me('CargoHandle'); PACK=me('CargoFocus')
def declare(p):
    vars0(p,'CargoGrip UnloadingAge','19   Driver')
    vars0(p,'CargoFreed PowerDocked TrackFreight CargoArmed','19   Driver',FLAG,False)
    vars0(p,'CargoHandle CargoFocus','19   Driver',VEC,None)
def point(x,y,z):
    return plus(me('CabPos'),m('GreaterGreater_VectorRotator',vector(x,y,z),me('CabOrient')))
def begin():
    return [put('CargoFreed',ismap(6)),put('PowerDocked',ismap(6)),put('UnloadingAge',choose(ismap(6),6.,0.)),
            put('TrackFreight',False),put('CargoGrip',0.),put('CargoArmed',False)]
def leave_vehicle():
    # The cab is nine metres forward of the body datum. Look towards the rack on the driver side.
    return [put('CargoArmed',False),put('CargoGrip',0.),put('TrackFreight',False),
            put('CargoHandle',point(0.,-345.,152.)),
            bind('(rackDX rackDY rackDZ)',m('BreakVector',minus(LOCK,POS))),
            *focus(choose(READY,0.,m('DegAtan2','rackDY','rackDX')),choose(READY,-2.6,-3.8))]
def lift_position():
    # Visual centre of the actual load. The hoist keeps its own mesh pivot at the bottom.
    return [bind('(pickX pickY pickZ)',m('BreakVector',point(8.4,0.,533.2))),
            bind('hoistX',mix('pickX',12865.,ramp(AGE,1.66,3.92))),
            bind('hoistY',plus(mix('pickY',0.,ramp(AGE,1.66,3.92)),mul(-674.,ramp(AGE,3.87,4.93)))),
            bind('hoistZ',mix(mix('pickZ',902.,ramp(AGE,.48,1.69)),294.,ramp(AGE,4.9,5.86))),
            put('CargoFocus',vector('hoistX','hoistY','hoistZ'))]
def follow():
    # Ease the player's real aim, without a camera cut or locking movement.
    # Cancel tracking immediately on an intentional turn, movement or a camera switch.
    return fn('FollowTransfer',
        iff(either(me('ThirdPerson'),me('OrbitActive'),me('PressView'),
            gt(plus(ab(me('MouseDX')),ab(me('MouseDY'))),1.15),
            both(gt(AGE,.25),gt(plus(ab(me('GoRight')),ab(me('GoForward'))),.15))),put('TrackFreight',False)),
        iff(GAZE,[
            bind('watch',lerp(LOCK,PACK,ramp(AGE,0.,.73))),
            bind('(lookX lookY lookZ)',m('BreakVector',minus('watch',plus(POS,vector(0.,0.,64.))))),
            bind('desiredYaw',m('DegAtan2','lookY','lookX')),
            bind('horiz',vsize(vector('lookX','lookY',0.))),
            bind('desiredTilt',clamp(m('DegAtan2','lookZ',peak('horiz',78.)),-32.,69.)),
            bind('turnErr',angle(minus('desiredYaw',me('LookHeading')))),
            put('LookHeading',angle(plus(me('LookHeading'),mul('turnErr',clamp(mul(6.5,D)))))),
            sm('LookAngle','desiredTilt',6.75)]))
def handle():
    from storymix import play0
    return fn('TransferPower',
        put('CargoHandle',point(0.,-345.,152.)),
        iff(inv(DO),put('CargoArmed',True)),
        iff(inv(FREE),[
            bind('align',dot(normalize(minus(LOCK,POS)),forward(rot(0.,me('LookHeading'))))),
            bind('frontSide',dot(minus(POS,LOCK),right(rot(0.,TURN)))),
            bind('accessOK',both(lt('frontSide',65.),either(gt('align',.18),lt(dist(LOCK),151.)))),
            *goal(LOCK,354.,'accessOK'),
            iff(both(me('CanSync'),DO,me('CargoArmed'),gt(EL,.35)),[
                put('CargoGrip',clamp(plus(GRIP,div(D,1.10)))),
                iff(ge(GRIP,.99999),[
                    put('CargoFreed',True),put('CargoGrip',1.),put('UnloadingAge',0.),
                    put('CanSync',False),put('InReach',False),put('TrackFreight',True),
                    *play0('TrackAudio','HaulLift',.605)])],
                put('CargoGrip',0.))]),
        iff(both(FREE,inv(READY)),[
            put('UnloadingAge',least(6.,plus(AGE,D))),*lift_position(),
            put('TargetSpot',PACK),put('ObjectiveRange',dist(PACK)),setattr0('GoalSpot',PACK),
            put('CanSync',False),put('InReach',False),
            iff(GAZE,user('FollowTransfer')),
            iff(ge(AGE,5.9999),[
                put('UnloadingAge',6.),put('PowerDocked',True),put('TrackFreight',False),put('CargoGrip',0.),
                put('StatusAge',0.),put('StageRatio',1.)])]))
def feet():
    # A release after dismount is mandatory; re-entering the cab cannot unlock a load.
    # During the lift the player may walk, look away, or wait at the door.
    return fn('CrewLane',
        bind('access',cvec(isstep(5),vector(plus(me('TruckX'),686.),142.,112.),vector(plus(me('TruckX'),582.),3320.,599.))),
        bind('door',vector(14222.,0.,152.)),
        put('NearTruck',lt(dist('access'),choose(isstep(5),242.,351.))),
        iff(isstep(5),[
            put('AltGoal','access'),iff(inv(DO),put('CargoArmed',True)),
            iff(inv(READY),user('TransferPower')),
            iff(READY,[
                *goal('door',248.,gt(EL,.49)),
                iff(both(NEAR,EKEY,gt(EL,.49)),jump(2))])],
            [*goal('access',351.)]),
        bind('allowed',either(inv(isstep(5)),READY,inv(FREE))),
        bind('cabDir',dot(normalize(minus('access',POS)),forward(rot(0.,me('LookHeading'))))),
        bind('toCab',both('allowed',me('NearTruck'),either(inv(isstep(5)),both(inv(NEAR),gt('cabDir',.12),me('CargoArmed'))))),
        iff('toCab',put('CanSync',True)),
        iff(both(gt(EL,.535),'allowed',either(both(EKEY,'toCab'),tap('BackSpace'))),[
            put('Driving',True),put('RoadClosed',False),put('CargoGrip',0.),put('TrackFreight',False),
            put('MountAge',0.),put('RoadLook',0.),put('RoadTilt',0.),put('PostAge',0.),
            user('K2_SetActorLocation',vector(13949.,0.,101.),False,True),
            *step(m('SelectInt',4,1,isstep(5))),play('Latch',.62,.863)]))

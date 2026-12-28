"""Closed-loop carrier guide. A lane change must go through a real gap in
the cable trays. Wheels integrate the actual forward, lateral and yaw travel.
"""
from ps_helpers import *
from rg_contact import cue
from rg_layout import CROSSINGS,DOG_MAIN,DOG
SPOT=actorpos();Y=me('LeadLine');SPD=me('ApproachSpeed')
CROSS=me('ChangingLane');SIDE=me('InAisle');PH=sattr('Phase')
def declare(p):
    cat='R4   Escort'
    vars0(p,'ChangingLane InAisle WantsAisle SwitchingSide ReadyToRoll WaitingForPilot CheckedBack',cat,FLAG,False)
    vars0(p,'ApproachSpeed GuideClock LeadLine LeadX CrossX HaltTime TurnVelocity ClockRoll ClockAnswer FaceDemand',cat)
    vars0(p,'GuideDelta Destination',cat,VEC,None)
    vars0(p,'StopNumber',cat,INT,0)
def approach_line():
    # The pilot should see the carrier through the left of the windscreen.
    # Keep the route closer where cover geometry and the two pressure cells
    # allow it, while still leaving space for the hero to run past the escort.
    p='rx'
    bends=[mul(b[1]-a[1],ramp(p,a[0],b[0])) for a,b in zip(DOG_MAIN,DOG_MAIN[1:]) if b[1]!=a[1]]
    return plus(DOG_MAIN[0][1],*bends)
def choose_lane():
    first,second,third,last=CROSSINGS
    return fn('DispatchLane',
        bind('(px py pz)',m('BreakVector',actorpos(g('GetPlayerCharacter',0)))),
        bind('(rx ry rz)',m('BreakVector',SPOT)),
        # Do not drive away during the conversation or while the pilot stands
        # still at the unload point. An approaching pilot wakes the cart.
        iff(either(gt('px',-8124.),lt(me('ViewerRange'),241.)),put('Awake',True)),
        bind('(vx vy vz)',m('BreakVector',call('Actor.GetVelocity',g('GetPlayerCharacter',0)))),
        bind('earlyTurn',both(lt('px',-6510.),lt('py',-168.),lt('vy',-86.))),
        put('WantsAisle',both(lt('px',-2440.),gt('px',-7380.),eq(PH,1),
            either('earlyTurn',lt('py',-693.),both(gt(sattr('DockBypass'),0),lt('py',-539.))))),
        bind('crossing',choose(lt('rx',-6060.),first,choose(lt('rx',-4520.),second,choose(lt('rx',-3165.),third,last)))),
        iff(both(inv(CROSS),ne(SIDE,me('WantsAisle'))),[
            put('CrossX','crossing'),
            put('SwitchingSide',me('WantsAisle')),put('ChangingLane',True),
            put('ReadyToRoll',False)
        ]),
        # The return through the last gap only happens once the second
        # terminal is reached or the pilot has left the service aisle.
        iff(both(CROSS,lt(ab(minus('rx',me('CrossX'))),4.)),[put('ReadyToRoll',True),put('InAisle',me('SwitchingSide'))]),
        put('LeadLine',choose(SIDE,-1146.,approach_line())),
        iff(both(CROSS,me('ReadyToRoll'),lt(ab(minus('ry',Y)),6.)),[
            put('ReadyToRoll',False),put('ChangingLane',False)]),
        bind('deltaX',minus('px','rx')),
        bind('tooFar',both(gt(ab(minus('py','ry')),570.),lt('deltaX',206.),inv(CROSS))),
        bind('lead',choose(SIDE,choose(lt(ab(minus('py','ry')),394.),312.,168.),
             choose(lt(ab(minus('py','ry')),503.),plus(419.,clamp(mul(.174,'vx'),0.,74.)),181.))),
        bind('backFromService',eq(sattr('DockBypass'),2)),
        bind('lastStop',choose('backFromService',-1260.,-1114.)),
        bind('forwardX',clamp(plus('px','lead'),DOG[0],choose(SIDE,-2610.,choose(ge(PH,2),'lastStop',-1455.)))),
        # Hysteresis on the lead distance avoids the small vibration caused by
        # tracking a player who is rocking in place behind cover.
        put('LeadX',choose(CROSS,me('CrossX'),choose(either('tooFar',both(gt('rx','forwardX'),gt('deltaX',-586.))),'rx','forwardX'))),
        # When approaching from the bypass, leave the pilot the left lane
        # and wait on the other side of the entrance. Return in two doglegs.
        iff(both(inv(CROSS),inv(SIDE),'backFromService',gt('rx',-2620.)),[
            put('LeadLine',plus(-423.,mul(389.,ramp('rx',-2610.,-2220.)),mul(241.,ramp('rx',-1740.,-1480.))))]),
        iff(both(inv(CROSS),SIDE,eq(sattr('DockBypass'),0),lt('px',-6245.)),put('LeadX',least(me('LeadX'),-6228.))),
        iff(both(inv(CROSS),SIDE,eq(sattr('DockBypass'),1),lt('px',-2820.)),put('LeadX',least(me('LeadX'),-2842.))),
        iff(both(me('Awake'),ge(PH,1)),put('Destination',vector(me('LeadX'),Y,'rz')),put('Destination',SPOT)),
        put('StopNumber',m('SelectInt',6,
            m('SelectInt',5,m('SelectInt',4,m('SelectInt',3,m('SelectInt',2,
                m('SelectInt',1,0,me('Awake')),both(SIDE,eq(sattr('DockBypass'),0))),SIDE),both(SIDE,gt('rx',-3350.))),gt('rx',-2530.)),gt('rx',-1340.))))
def move_cart():
    return fn('FollowPilot',
        bind('toward',minus(me('Destination'),SPOT)),
        bind('dist',vsize('toward')),bind('axis',normalize('toward')),
        bind('pilot',minus(actorpos(g('GetPlayerCharacter',0)),SPOT)),
        bind('plane',minus('pilot',vector(0.,0.,dot('pilot',vector(0.,0.,1.))))),
        bind('nearCrew',both(lt(vsize('plane'),116.),gt(dot(normalize('plane'),'axis'),.163))),
        bind('limit',choose(CROSS,459.,choose(gt('dist',642.),604.,473.))),
        put('WaitingForPilot',either(inv(me('Awake')),lt('dist',choose(both(me('WaitingForPilot'),inv(CROSS)),17.,3.)),'nearCrew')),
        sm('ApproachSpeed',choose(me('WaitingForPilot'),0.,least('limit',plus(77.,mul(3.6,'dist')))),1070.,True),
        put('GuideDelta',scale('axis',choose(me('WaitingForPilot'),0.,least('dist',mul(dt,SPD))))),
        iff(me('WaitingForPilot'),increment('HaltTime',dt),put('HaltTime',0.)),
        iff(gt(vsize(me('GuideDelta')),.0001),[
            increment('TotalTravel',dot(me('GuideDelta'),user('GetActorForwardVector'))),
            increment('TotalSlip',dot(me('GuideDelta'),user('GetActorRightVector'))),
            user('K2_SetActorLocation',plus(SPOT,me('GuideDelta')),False,False)]),
        put('Settled',both(ge(me('StopNumber'),6),me('WaitingForPilot'))))
def look_back():
    return fn('CheckBehind',*bearing(),
        bind('asking',either(me('Settled'),gt(me('HaltTime'),.34))),
        # Above is the local bearing. Convert to world yaw before smoothing so
        # steering through +/-180 never winds the four rollers back a full turn.
        bind('head',angle(plus(me('TotalTurn'),'bearing'))),
        bind('normal',choose(both(CROSS,me('ReadyToRoll')),choose(SIDE,-34.,34.),0.)),
        bind('demand',choose('asking',choose(gt(ab('head'),165.),-178.,'head'),'normal')),
        bind('toAngle',angle(minus('demand',me('TotalTurn')))),
        sm('TurnVelocity',clamp(mul(3.68,'toAngle'),-143.,143.),672.,True),
        increment('TotalTurn',mul(me('TurnVelocity'),dt)),
        user('K2_SetActorRotation',compose(me('HomeFacing'),rot(0.,me('TotalTurn'))),False),
        sm('StateValue',select('asking'),4.36),
        sm('Bank',mul(.019,me('StateValue')),5.7),
        sm('EyeYaw',clamp(plus(div('bearing',92.),mul(.18,sn(clock,1.87))),-1.,1.),4.4),
        sm('EyeTilt',plus(-7.,mul(22.1,me('StateValue')),mul(2.33,sn(clock,2.64))),5.18),
        put('Away',0.),
        put('Jounce',plus(40.1,mul(.529,sn(clock,2.34)),mul(3.12,me('StateValue')),
            mul(1.41,clamp(div(SPD,290.)),sn(clock,15.74)))),
        put('Lantern',cvec('asking',vector(.102,.727,1.),vector(.167,1.,.884))),
        put('PowerMW',plus(1.911,mul(.255,sn(clock,5.8)),mul(.65,me('StateValue')))),
        user('Suspension'))
def voice():
    return fn('CartMotor',
        increment('ClockRoll',dt),increment('ClockAnswer',dt),
        iff(both(gt(SPD,51.),ge(me('ClockRoll'),.713)),[
            put('ClockRoll',0.),*cue('RoverRoll',SPOT,.313,mix(.85,1.122,clamp(div(SPD,432.))))]),
        iff(both(gt(me('HaltTime'),.632),me('Awake'),gt(me('ClockAnswer'),5.79),inv(me('CheckedBack'))),[
            put('CheckedBack',True),put('ClockAnswer',0.),*cue('RoverAck',SPOT,.383,1.019)]),
        iff(gt(SPD,92.),put('CheckedBack',False)))
def escort():
    return fn('GuidePilot',
        iff(both(inv(sattr('Cutscene')),ge(PH,1)),[
            user('DispatchLane'),user('FollowPilot'),user('CheckBehind'),user('CartMotor')],[
            put('WaitingForPilot',True),put('TotalTravel',0.),put('TotalSlip',0.),put('TotalTurn',0.),
            put('Jounce',plus(41.1,mul(.429,sn(clock,2.41)))),put('EyeTilt',plus(-5.,mul(3.617,sn(clock,1.17)))),
            put('EyeYaw',mul(.177,sn(clock,2.16))),user('Suspension')]),
        setattr0('GuideWaiting',me('WaitingForPilot')),setattr0('GuideSpot',SPOT),
        setattr0('GuideAtPanel',both(me('WaitingForPilot'),ist(me('StopNumber'),[2,4]))),
        setattr0('GuideStep',me('StopNumber')))
def funcs():
    return [choose_lane(),move_cart(),look_back(),voice(),escort()]


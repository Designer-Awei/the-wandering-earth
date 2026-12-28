"""R4. Airlock passage, exterior interception, recovery and the staffed return.
No pressure or mission transition can be satisfied by passing the hull outboard.
"""
from story import *
from rv_plan import EXIT,ENTRY,HELM,PORT,CATCH,TETHER,REQUEST,HOMING,RESCUE,BAY,CABLE,PIVOT,CENTRE,RANGE,FLAGSHIP,TOTAL,END_OF_WAVE,PER_WAVE
RW=me('RaidWave');Q=me('RaidAge')
Z=me('ThroatRadius');RX=me('PreviousLockX')
SAVED=me('Rescued');OUT=me('OutsideHull')
def declare0(p):
    import bastion_pilot
    bastion_pilot.declare(p)
    cat='17   Station'
    vars0(p,'Rescued StarLook OverWheel OutsideHull Reentered ChoseAirlock InChamber HasOutside HasWindow AtHelm NearHatch AtReturn NeedHome CameraReady',cat,FLAG,False)
    vars0(p,'DoorFade SealAge ShellPressure ReturnRange AftSpan TimeOutside InnerClear OuterClear HandoffAge NavReach',cat)
    vars0(p,'InsideAperture PassedAft PassedOuter HasClearance BoardingRequested ThroatCaptured HelpOffered',cat,FLAG,False)
    vars0(p,'ThroatRadius PreviousLockX PriorRadius CaptureAge ExitRange RescueRange RecoveryAge HeadingAge',cat)
    cat='25   Interception'
    vars0(p,'RaidWave DownThisWave ShieldLoss BarrierHits ContactId ApproachSide FleetScore ReliefScore',cat,INT,0)
    vars0(p,'EvacClear FleetOver ThreatActive ConfirmedCore FireBlocked OnAxis HasSignal AtMooring TookLink HasBearing',cat,FLAG,False)
    vars0(p,'RaidAge TransitionAge ShockClock FleetClock RetreatTimer UnlinkClock LastPing SearchRange ShieldAge CoreHealth RingRange NearCaliber',cat)
    vars0(p,'ClosestBeacon EscortSpot SkyWanted PulseBearing',cat,VEC,None)
    p['ShieldAge']=(REAL,9.,cat)
    p['LastPing']=(REAL,-9.,cat)
def restore():
    # Safe anchors respect both pressure leaves. During EVA the player returns
    # in vacuum, never to the cabin. Interception and rescue progress are intact.
    return fn('ReturnToAirlock',
        iff(SAVED,setattr0('RendezvousTime',A)),
        *clampstill(),put('CaptureAge',0.),put('SpinRate',0.),put('Recapture',False),
        put('SuitBank',0.),put('Zoom',0.),put('OrbitTilt',0.),put('OrbitYaw',0.),
        iff(ist(S,[7,8]),[
            user('K2_SetActorLocation',cvec(SAVED,v((335.,0.,177.)),v(TETHER)),False,True),
            put('BodyFrame',rot(0.,choose(SAVED,180.,0.))),put('PreviousLockX',335.),put('PassedOuter',False)
        ],iff(ist(S,[5,6,9,10]),[
            user('K2_SetActorLocation',v(CATCH),False,True),
            put('BodyFrame',rot(0.,choose(ge(S,9),180.,0.))),put('PreviousLockX',-412.),
            put('PassedOuter',False),put('PassedAft',False)
        ],[
            user('K2_SetActorLocation',cvec(SAVED,vector(-1562.,0.,175.),vector(-2947.,0.,177.)),False,True),
            put('BodyFrame',rot(0.,choose(SAVED,180.,0.))),put('PreviousLockX',-1600.),
            put('PassedAft',False),put('PassedOuter',False)])),
        put('PriorRadius',0.),play('Clear',.32,.82))
def gates():
    def enter(i):
        return [*step(i,False),put('SealAge',0.),put('CaptureAge',0.),put('HasClearance',True),
            *clampstill(),play('Free',.283,.741)]
    def equilibrate(i,opening):
        return [
            *goal(CATCH,225.,False),
            iff(both(lt(me('InnerClear'),.01),lt(me('OuterClear'),.01)),increment('SealAge',D)),
            put('ShellPressure',mix(0. if opening else 1.,1. if opening else 0.,ramp(me('SealAge'),0.,1.77))),
            iff(ge(me('SealAge'),1.77),[*step(i,False),put('HasClearance',False),
                put('PassedAft',False),put('PassedOuter',False),play('Latch',.207,.794),play('Clear',.209,.892)])]
    def crossing(x,k,clear,sign):
        a,b=mul(minus(RX,x),sign),mul(minus('px',x),sign)
        # This records a signed centreline crossing through an open disk.
        return [iff(both(lt(a,0.),ge(b,0.),ge(me(clear),.244),lt(me('PriorRadius'),146.),lt(Z,146.),lt(ab(minus('px',RX)),170.)),put(k,True)),
                iff(lt(b,-.001),put(k,False))]
    def settle(k,after):
        aboard=after==9
        paired=both(sattr('OutriderVisible'),sattr('CrewInSeal')) if aboard else True
        return [put('ThroatCaptured',both(me(k),me('InChamber'),lt(Z,127.),gt('px',-682.),lt('px',-302. if aboard else -150.))),
            iff(me('ThroatCaptured'),[
                increment('CaptureAge',least(D,.085)),
                put('Inertia',scale(me('Inertia'),m('Exp',mul(-7.8,D)))),
                iff(both(ge(me('CaptureAge'),.18),paired),enter(after))
            ],put('CaptureAge',0.))]
    return fn('PressureDoors',
        bind('(px py pz)',m('BreakVector',POS)),
        put('ThroatRadius',vsize(vector(0.,'py',minus('pz',177.)))),
        put('InnerClear',sattr('GateAlpha')),put('OuterClear',sattr('LaunchTime')),
        put('InsideAperture',lt(Z,140.)),
        put('InChamber',both(me('InsideAperture'),gt('px',-831.),lt('px',4.))),
        put('OutsideHull',either(isstep(7),both(isstep(8),inv(me('InChamber'))),both(isstep(6),ge('px',6.8)))),
        put('ThroatCaptured',False),
        iff(OUT,increment('TimeOutside',D)),
        iff(isstep(4),[
            *goal(CATCH,211.,False),
            *crossing(-833.,'PassedAft','InnerClear',1.),
            *settle('PassedAft',5),
            iff(both(isstep(4),lt('px',-1990.)),[*step(1),put('PassedAft',False)])]),
        iff(isstep(5),equilibrate(6,False)),
        iff(isstep(6),[
            *goal((512.,0.,177.),190.,False),
            *crossing(6.8,'PassedOuter','OuterClear',1.),
            iff(both(me('PassedOuter'),gt('px',180.)),[
                *step(7),put('HasOutside',True),put('PassedOuter',False),put('NearHatch',False),
                put('SafeTime',2.34),put('TimeOutside',0.),put('RaidWave',0),setattr0('PilotInVacuum',True)])]),
        iff(isstep(7),user('SpaceIntercept')),
        # Return requires E in front of the faceplate, then a distinct crossing.
        # No upper timeout on an opened outer hatch. Backing out cancels the
        # capture, and a subsequent clean crossing remains valid.
        iff(isstep(8),[
            *goal(CATCH,213.,False),
            *crossing(6.8,'PassedOuter','OuterClear',-1.),
            *settle('PassedOuter',9)]),
        iff(isstep(9),equilibrate(10,True)),
        iff(isstep(10),[
            *goal((-1301.,0.,177.),230.,False),
            *crossing(-833.,'PassedAft','InnerClear',-1.),
            bind('(passengerX passengerY passengerZ)',m('BreakVector',sattr('WatchPoint'))),
            iff(both(me('PassedAft'),lt('px',-1038.),SAVED,me('BoardingRequested'),
                     sattr('OutriderVisible'),lt('passengerX',-946.)),[
                *step(11),put('Reentered',True),setattr0('PilotInVacuum',False)])]),
        put('FlightHold',either(isstep(5),isstep(9))),
        iff(me('FlightHold'),[put('Inertia',vector()),put('DriftSpeed',0.)]),
        setattr0('HoldDoors',both(ist(S,[4,10]),lt(me('OuterClear'),.015))),
        setattr0('HatchOpen',both(ist(S,[6,8]),lt(me('InnerClear'),.015))),
        put('PreviousLockX','px'),put('PriorRadius',Z))
def recovery():
    return fn('RescueSignal',
        bind('(lx ly lz)',m('BreakVector',POS)),
        put('RailRatio',clamp(div(me('RescueRange'),8090.))),
        put('AtMooring',False),
        iff(both(inv(SAVED),lt(me('RescueRange'),263.),lt('lx',BAY[0]-26.),sattr('OutriderVisible')),[
            bind('(rescueHit blocked)',sysop('LineTraceSingle',POS,sattr('WatchPoint'),q('TraceTypeQuery1'),False,'_',q('None'),True)),
            put('AtMooring',inv('blocked'))]),
        put('ExitRange',dist(REQUEST)),
        put('NearHatch',both(SAVED,gt('lx',31.),lt('lx',429.),lt(Z,153.))),
        iff(inv(SAVED),[
            *goal(RESCUE,263.,me('AtMooring')),
            put('StageRatio',.83),
            iff(both(me('AtMooring'),EKEY,me('EvacClear')),[
                put('Rescued',True),put('HasSignal',True),setattr0('SignalAttached',True),
                setattr0('RendezvousTime',A),setattr0('Boarded',True),put('HandoffAge',0.),
                put('Life',100.),put('Energy',100.),put('CanSync',False),
                put('Inertia',scale(me('Inertia'),.13)),play('Clear',.452,1.22)])],
            [put('StageRatio',.91),
             *goal(REQUEST,301.,False),put('CanSync',me('NearHatch')),
             iff(both(EKEY,me('NearHatch'),gt(me('HandoffAge'),.42)),[
                *step(8),*clampstill(),put('BoardingRequested',True),put('PassedOuter',False),
                put('CaptureAge',0.),put('NearHatch',False),setattr0('LockArmed',True)])]))
def encounter():
    def launch(i):
        return [put('RaidWave',i),setattr0('RaidWave',i),put('RaidAge',0.),setattr0('RaidAge',0.),
            setattr0('WaveKills',0),put('DownThisWave',0),put('TransitionAge',0.),put('ThreatActive',True),
            put('Life',least(100.,plus(me('Life'),24.))),put('Energy',100.),*alarm(True),play('Warning',.246,.89 if i<3 else .635)]
    def nextwave(i):
        return iff(both(eq(RW,i),ge(me('OfflineCount'),END_OF_WAVE[i])),[
            increment('TransitionAge',D),put('ThreatActive',False),
            iff(ge(me('TransitionAge'),2.419),launch(i+1))])
    return fn('SpaceIntercept',
        put('DownThisWave',sattr('WaveKills')),put('ShieldLoss',sattr('NodeLoss')),
        increment('ShieldAge',D),
        put('RescueRange',dist(RESCUE)),
        put('RingRange',dist((0.,0.,177.))),
        put('AltGoal',v(REQUEST)),put('CanSync',False),
        iff(lt(dist(TETHER),481.),put('OverWheel',True)),
        iff(eq(RW,0),[
            *goal(TETHER,277.,False),
            iff(either(me('OverWheel'),gt(me('TimeOutside'),1.82)),launch(1))]),
        iff(both(ge(RW,1),le(RW,3)),[
            increment('RaidAge',D),setattr0('RaidAge',Q),
            *goal(PIVOT,198.,False),
            put('StageRatio',plus(.23,mul(.0335,m('Conv_IntToDouble',me('OfflineCount'))))),
            nextwave(1),nextwave(2),
            iff(both(eq(RW,3),sattr('Severed')),[
                put('FleetOver',True),*alarm(False),setattr0('Cleared',True),
                put('RaidWave',4),setattr0('RaidWave',4),put('ThreatActive',False),
                put('Life',100.),put('Energy',100.),put('ShockClock',0.),
                put('SafeTime',3.4),play('Clear',.534,.872)])]),
        iff(me('FleetOver'),[
            increment('ShockClock',D),setattr0('CollapseAge',me('ShockClock')),
            iff(ge(me('ShockClock'),1.29),put('QuietZone',True)),
            iff(ge(me('ShockClock'),2.48),[put('EvacClear',True),user('RescueSignal')])]))
def orb():
    return fn('StationVisit',
        bind('(sx sy sz)',m('BreakVector',POS)),
        iff(tap('BackSpace'),[iff(me('OnBastion'),user('ReleaseBattery')),user('ReturnToAirlock')]),
        put('AtReturn',both(lt(dist(EXIT),227.),SAVED,me('Reentered'),isstep(11))),
        put('AtHelm',lt(dist(HELM),221.)),
        put('HasWindow',lt(dist(PORT),224.)),
        iff(me('HasWindow'),put('StarLook',True)),
        put('ReturnRange',dist(EXIT)),put('AftSpan',dist(ENTRY)),put('NavReach',dist(HELM)),
        increment('FleetClock',D),setattr0('FleetClock',me('FleetClock')),
        iff(isstep(0),[
            put('ShellPressure',1.),*goal((-2582.,0.,177.),223.,False),put('QuietZone',True),
            iff(gt('sx',-2824.),[*step(1,False),play('Warning',.219,.824)])]),
        iff(isstep(1),[
            *goal(ENTRY,212.,False),put('StageRatio',.062),
            iff(gt('sx',-1950.),step(2,False))]),
        iff(ist(S,[2,3]),[
            put('NearHatch',both(lt(me('AftSpan'),269.),lt(ab('sy'),210.))),
            *goal(ENTRY,269.,me('NearHatch')),put('StageRatio',.124),
            iff(both(me('NearHatch'),EKEY),[
                *step(4),put('NearHatch',False),put('ChoseAirlock',True),put('TimeOutside',0.),
                put('PassedAft',False),put('CaptureAge',0.),put('StageRatio',.18)])]),
        iff(isstep(6),[put('StageRatio',.213),put('QuietZone',False)]),
        iff(SAVED,[increment('HandoffAge',D),setattr0('LinkAge',me('HandoffAge'))]),
        user('PressureDoors'),user('BatteryAccess'),
        iff(both(isstep(11),SAVED,me('Reentered')),[
            put('StageRatio',1.),*goal(EXIT,227.),put('CanSync',me('AtReturn')),
            iff(both(me('AtReturn'),EKEY),jump(5))]))
def orbit_functions():
    import bastion_pilot
    return [restore(),recovery(),encounter(),gates(),orb(),*bastion_pilot.pilots()]

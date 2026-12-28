"""Mission states. The relay carries common state read by the NPCs without a cyclic pilot dependency."""
from sector import *
from sites import *
A=me('InField');S=me('InSpace');H=me('Life');ENERGY=me('Energy')
STEP=me('Checkpoint');RANGE=me('ObjectiveRange')
WAIT=me('Interact');CLOCK=me('OpTime');DELTA=me('StepSeconds')
LOST=me('Downed');DONE=me('Delivered')
LOCKED=either(LOST,DONE)
route=me('RouteNode')
def declare(p):
    def row(k,x,tag='11   Story'):
        p[k]=(REAL,x,tag)
    for k in ['Life','Energy']:row(k,100.)
    for k in ['WoundAge','StatusAge','ChargeLag']:row(k,9.)
    row('RailPosition',FERRY[0])
    vars0(p,'Wound ImpactSide ImpactUp ObjectiveRange Interact OpTime OpAge RailPace StageRatio RailRatio StartGlow ReticleBoost FocusAge Exposure PointerX PointerY TargetSize ReadoutAge','11   Story')
    vars0(p,'DangerOrigin TargetSpot','11   Story',VEC,None)
    vars0(p,'ImpactBearing ImpactAmount ImpactLost ImpactFront','11   Story')
    vars0(p,'ImpactLocated','11   Story',FLAG,False)
    vars0(p,'Alerted Downed Delivered InReach CanSync HoldingLink OutsideRing TooQuick Exhausted Traversing Jammed ReadyToMove InFront InBriefing CanStart FlagHit','11   Story',FLAG,False)
    vars0(p,'Checkpoint OfflineCount Dings','11   Story',INT,0)
    for k,x,h in [('EscortRate',122.,'Freight speed in cm/s'),('Tether',525.,'Freight support distance'),('CatchRadius',292.,'Sync sphere radius'),('CatchVelocity',164.,'Maximum drift speed to lock'),('RepairTime',1.65,'Hold duration for sync'),('RechargeDelay',4.7,'Cooldown before health recovery'),('ReturnRate',6.25,'Health recovery per second')]:
        p[k]=(REAL,x,'01   Balance',h,True)
def mode_decide():
    return fn('LaunchMission',put('OpAge',0.),put('OpTime',0.),
        put('Life',100.),put('Energy',100.),put('WoundAge',9.),put('ImpactLocated',False),put('RailPosition',FERRY[0]),
        iff(S,[put('TargetSpot',vector(*LINKS[0])),put('Checkpoint',0)],
            [put('TargetSpot',vector(FERRY[0],0.,96.)),put('Checkpoint',0)]))
def damage():
    # This game uses a generic damage event for pulses from the simulated units.
    return ev('self.ReceiveAnyDamage',
        iff(both(A,inv(LOCKED),inv(me('FreezePose')),inv(me('InBriefing')),inv(me('InCut')),inv(me('JumpQueued')),le(me('SafeTime'),0.),gt(me('WoundAge'),.32)),[
            put('WoundAge',0.),put('Wound',clamp(div('Damage',17.))),increment('Dings'),
            put('ImpactAmount',clamp(div('Damage',11.5))),put('ImpactLost',least(H,'Damage')),
            put('ImpactLocated',False),put('ImpactSide',0.),put('ImpactUp',0.),put('ImpactFront',0.),
            put('Life',peak(0.,minus(H,'Damage'))),
            bind('impactLoud',mul(mix(.678,.996,me('ImpactAmount')),choose(gt(me('VoiceCode'),0),.612,1.))),
            iff(S,[play('HurtV',mul(.34,'impactLoud'),.979),play('DentV',mul(.786,'impactLoud'),1.)],
                [play('HurtD',mul(.331,'impactLoud'),1.013),play('DentD',mul(.764,'impactLoud'),1.)]),
            iff(me('HoldingLink'),put('Interact',peak(0.,minus(WAIT,.135)))),
            iff(isvalid('DamageCauser'),[
                put('DangerOrigin',actorpos('DamageCauser')),
                bind('incoming',normalize(minus(me('DangerOrigin'),actorpos()))),
                bind('viewAtImpact',call('PlayerCameraManager.GetCameraRotation',g('GetPlayerCameraManager',0))),
                put('ImpactSide',dot('incoming',right('viewAtImpact'))),
                put('ImpactFront',dot('incoming',forward('viewAtImpact'))),
                put('ImpactUp',dot('incoming',up('viewAtImpact'))),
                put('ImpactLocated',gt(vsize('incoming'),.45)),
                put('ImpactBearing',m('DegAtan2',me('ImpactSide'),plus(me('ImpactFront'),mul(me('ImpactUp'),choose(S,.831,.317))))),
                iff(S,put('Inertia',unit(minus(me('Inertia'),scale('incoming',mul('Damage',5.5))),me('BoostCap'))))
            ]),
            iff(le(H,0.),[put('Downed',True),setattr0('Broken',True),user('FinishOperation')])]))
def endurance():
    return fn('VitalSigns',
        increment('WoundAge',DELTA),increment('StatusAge',DELTA),increment('ReadoutAge',DELTA),
        sm('Wound',0.,1.89,True),
        iff(both(gt(me('WoundAge'),me('RechargeDelay')),lt(H,100.)),put('Life',least(100.,plus(H,mul(DELTA,me('ReturnRate')))))),
        iff(both(me('Sprinting'),gt(me('PlanarSpeed'),87.)),[
            put('Energy',peak(0.,minus(ENERGY,mul(DELTA,choose(S,18.,13.))))),put('ChargeLag',0.),
            iff(le(ENERGY,.04),put('Exhausted',True))
        ],[increment('ChargeLag',DELTA),iff(gt(me('ChargeLag'),.65),put('Energy',least(100.,plus(ENERGY,mul(DELTA,20.)))))]),
        iff(ge(ENERGY,24.),put('Exhausted',False)),
        iff(me('Exhausted'),put('HoldRun',False)))
def stop():
    return fn('FinishOperation',put('StatusAge',0.),put('Interact',0.),put('HoldingLink',False),
        put('Inertia',vector()),put('DriftSpeed',0.),put('PlanarSpeed',0.),put('IsSlow',False),g('SetGlobalTimeDilation',1.),
        put('Sprinting',False),put('Zoom',0.),put('Changing',False),put('Reloading',False),
        put('Switch',0.),put('Exchange',0.),put('RunAlpha',0.),put('TravelAlpha',0.),put('ArmTravel',0.),put('SprintArm',0.),put('Pulse',0.),put('Landing',0.),
        user('Settle'),
        call('MovementComponent.StopMovementImmediately',me('CharacterMovement')),

        iff(isvalid(route),[setattr0('Completed',DONE),put('OfflineCount',sattr('Losses'))]),
        iff(LOST,play('End',.65,.711),[play('End',.71),play('Clear',.74,.818)]))
def advance():
    return fn('Synchronize',increment('Checkpoint'),setattr0('Phase',STEP),
        put('Interact',0.),put('StatusAge',0.),put('HoldingLink',False),play('Seat',.65,1.02),
        put('Life',least(100.,plus(H,18.))),put('Energy',100.),put('Exhausted',False),
        iff(S,[
            iff(eq(STEP,1),put('TargetSpot',vector(*LINKS[1]))),
            iff(eq(STEP,2),put('TargetSpot',vector(*LINKS[2]))),
            setattr0('Position',me('TargetSpot')),
        ]),
        iff(either(both(S,ge(STEP,3)),both(inv(S),ge(STEP,5))),[put('Delivered',True),user('FinishOperation')],play('Clear',.52,1.06)))
def follow():
    return fn('CarryClock',
        bind('(px py pz)',m('BreakVector',actorpos())),
        put('InFront',both(gt('px',plus(me('RailPosition'),56.)),lt('px',plus(me('RailPosition'),156.)),lt(ab('py'),116.),lt('pz',224.))),
        put('Traversing',either(eq(STEP,1),eq(STEP,3))),
        put('Jammed',eq(STEP,2)),
        put('InReach',le(RANGE,choose(me('Traversing'),me('Tether'),350.))),
        put('OutsideRing',inv(me('InReach'))),
        put('ReadyToMove',both(me('InReach'),inv(me('InFront')),me('Traversing'))),
        sm('RailPace',choose(me('ReadyToMove'),me('EscortRate'),0.),4.7),
        iff(me('Traversing'),[
            bind('dest',choose(eq(STEP,1),HOLD,FINISH)),
            iff(inv(me('InFront')),put('RailPosition',least('dest',plus(me('RailPosition'),mul(me('RailPace'),DELTA))))),
            put('TargetSpot',vector(me('RailPosition'),0.,96.)),
            call('Actor.K2_SetActorLocation',route,vector(me('RailPosition'),0.,0.),False,False),
            iff(ge(me('RailPosition'),'dest'),[
                put('RailPace',0.),increment('Checkpoint'),setattr0('Phase',STEP),
                put('StatusAge',0.),play('Latch',.73,.87)
            ])
        ]),
        put('RailRatio',clamp(div(minus(me('RailPosition'),FERRY[0]),FINISH-FERRY[0]))),
        put('StageRatio',mul(m('Conv_IntToDouble',STEP),.2)),
        put('CanSync',both(me('InReach'),inv(me('Traversing')))),
        iff(both(eq(STEP,0),me('CanSync'),me('PressUse')),[user('Synchronize'),put('CanSync',False)]),
        iff(both(ge(STEP,2),me('CanSync'),me('HoldUse')),user('Work'),user('PauseWork')))
def restore():
    return fn('LineUp',
        bind('(xpos ypos zpos)',m('BreakVector',actorpos())),
        put('OutsideRing',either(*[either(lt(k,a+475.),gt(k,b-475.))for k,(a,b) in zip(('xpos','ypos','zpos'),ORB_BOUNDS)])),
        put('InReach',le(RANGE,me('CatchRadius'))),
        put('TooQuick',gt(me('DriftSpeed'),me('CatchVelocity'))),
        put('CanSync',both(me('InReach'),inv(me('TooQuick')))),
        put('StageRatio',clamp(div(plus(m('Conv_IntToDouble',STEP),WAIT),3.))),
        iff(both(me('HoldUse'),me('CanSync')),user('Work'),user('PauseWork')))
def interaction():
    return fn('Work',
        iff(inv(me('HoldingLink')),play('Start',.29,1.26)),
        put('HoldingLink',True),put('FocusAge',0.),
        increment('Interact',div(DELTA,me('RepairTime'))),
        iff(ge(WAIT,1.),user('Synchronize')))
def interrupted():
    return fn('PauseWork',
        put('HoldingLink',False),increment('FocusAge',DELTA),
        iff(gt(me('FocusAge'),.22),put('Interact',peak(0.,minus(WAIT,mul(DELTA,.331))))))
def stage():
    return fn('Exercise',
        iff(both(me('PressNext'),LOST),iff(S,warp(EVA),warp(CARGO))),
        iff(both(me('PressNext'),DONE),next_map()),
        setattr0('Paused',either(me('FreezePose'),me('InBriefing'))),
        iff(inv(either(LOCKED,me('FreezePose'),me('InBriefing'))),[
            increment('OpAge',DELTA),user('VitalSigns'),
            put('OfflineCount',sattr('Losses')),put('ObjectiveRange',vsize(minus(me('TargetSpot'),actorpos()))),
            iff(both(inv(me('Alerted')),either(gt(STEP,0),me('PressPulse'),me('HoldPulse'),me('PressUse'),
                    both(S,lt(RANGE,608.)))),[
                put('Alerted',True),setattr0('Alarm',True),play('Start',.47,1.12)]),
            iff(me('Alerted'),increment('OpTime',DELTA)),
            iff(S,[user('LineUp'),setattr0('LockClock',WAIT)],user('CarryClock'))
        ]))
def operations():return [mode_decide(),endurance(),stop(),advance(),follow(),restore(),interaction(),interrupted(),stage(),fn('Operation',iff(me('InStory'),user('Expedition'),user('Exercise')))]

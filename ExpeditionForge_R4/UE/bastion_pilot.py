"""Explicit transfer of control between the EVA suit and the fixed battery.
The visit is still checkpoint 7. No replacement pawn, map jump or duplicated save."""
from story import *
import bastion_plan as plan
import gun_schema as kit
R=me('OnBastion');IN=me('BastionAge');OUT=me('BastionExit');Z=me('BastionScope')
PITCH=me('BastionPitch');YAW=me('BastionYaw');ROT0=rot(PITCH,YAW)
def declare(p):
    cat='34   Boarding ladder'
    vars0(p,'OnBastion BastionLeaving BastionNear BastionOffered BastionPressed BastionStowed',cat,FLAG,False)
    vars0(p,'BastionAge BastionExit BastionScope BastionPitch BastionYaw BastionWheel BastionRange BastionRelease BastionTip BastionTilt BastionHeading BastionPermitTime',cat)
    vars0(p,'BastionCamStart BastionHandle BastionFrom BastionSeat BastionBefore',cat,VEC,None)
    vars0(p,'BastionRotStart BastionAim BastionOldView',cat,ROT,None)
    vars0(p,'BastionVisits BastionCredited',cat,INT,0)
def start():
    return fn('ReachBattery',put('OnBastion',True),put('BastionLeaving',False),
        put('BastionAge',0.),put('BastionExit',0.),put('BastionScope',0.),
        put('BastionPressed',True),increment('BastionVisits'),
        put('BastionCamStart',component('Sight','K2_GetComponentLocation')),
        put('BastionRotStart',component('Sight','K2_GetComponentRotation')),
        put('BastionBefore',actorpos()),put('BastionOldView',me('BodyFrame')),
        put('BastionWheel',0.),put('BastionStowed',me('QuietZone')),
        put('Life',least(100.,plus(me('Life'),choose(eq(me('BastionVisits'),1),22.,0.)))),
        put('SafeTime',1.42),put('QuietZone',True),put('FireBuffer',0.),
        put('SpinRate',0.),put('Recapture',False),put('ThrustAlpha',0.),put('BrakeAlpha',0.),
        put('BumpLevel',0.),put('OrbitTilt',0.),put('OrbitYaw',0.),put('OrbitActive',False),
        put('BastionPitch',0.),put('BastionYaw',0.),
        put('BastionTilt',choose(eq(me('RaidWave'),2),4.1,choose(ge(me('RaidWave'),3),-.97,2.5))),
        put('BastionHeading',choose(eq(me('RaidWave'),2),23.5,choose(ge(me('RaidWave'),3),-2.,-19.44))),
        *clampstill(),setattr0('BastionCrewed',True),setattr0('BastionPermit',False),
        user('SetActorEnableCollision',False),
        user('K2_SetActorLocation',v((1175.,1044.,1217.)),False,True))
def finish():
    # Restore a tested clear EVA point above the truss. Remount never sets the
    # magazine balance or the shot timestamp, including the Backspace bailout.
    return fn('ReleaseBattery',
        put('OnBastion',False),put('BastionLeaving',False),put('BastionExit',0.),
        put('BastionAge',0.),put('BastionScope',0.),put('BastionPermitTime',0.),
        setattr0('BastionCrewed',False),setattr0('BastionPermit',False),
        setattr0('BastionHeld',False),setattr0('BastionTrigger',False),setattr0('BastionServo',0.),
        put('QuietZone',either(me('BastionStowed'),me('FleetOver'))),put('SafeTime',.977),
        put('BodyFrame',rot(-3.,-1.,0.)),put('FlightLook',rot()),put('OrbitTilt',0.),put('OrbitYaw',0.),
        put('PressUse',False),put('HoldPulse',False),put('PressPulse',False),put('FireBuffer',0.),
        put('BastionRelease',.51),*clampstill(),
        user('K2_SetActorLocationAndRotation',v(plan.RECOVERY),me('BodyFrame'),False,True),
        user('SetActorEnableCollision',True))
def steer():
    return fn('TraverseCradle',
        bind('entering',lt(IN,.77)),bind('deploy',ramp(IN,.06,.732)),
        bind('aiming',both(inv('entering'),inv(me('BastionLeaving')))),
        sm('BastionScope',select(both('aiming',me('HoldAim'))),8.76),
        bind('sensitivity',mul(me('LookScale'),mix(.767,.308,Z))),
        bind('deltaX',mul(me('MouseDX'),'sensitivity')),bind('deltaY',mul(me('MouseDY'),'sensitivity')),
        iff('aiming',[
            put('BastionHeading',clamp(plus(me('BastionHeading'),'deltaX'),-kit.YAW_LIMIT,kit.YAW_LIMIT)),
            put('BastionTilt',clamp(plus(me('BastionTilt'),'deltaY'),-kit.PITCH_LIMIT,kit.PITCH_LIMIT)),
            # During the brief charge only, track the confirmed target, including parallax.
            iff(sattr('BastionCharging'),[
                bind('(lr lp ly)',m('BreakRotator',m('FindLookAtRotation',v(plan.PIVOT),sattr('BastionMark')))),
                sm('BastionHeading',clamp('ly',-kit.YAW_LIMIT,kit.YAW_LIMIT),17.81),
                sm('BastionTilt',clamp('lp',-kit.PITCH_LIMIT,kit.PITCH_LIMIT),17.81)])]),
        bind('wantX',mul(me('BastionHeading'),'deploy')),bind('wantY',mul(me('BastionTilt'),'deploy')),
        bind('residual',plus(ab(minus('wantX',YAW)),ab(minus('wantY',PITCH)))),
        sm('BastionWheel',clamp(mul('residual',.19)),9.3),
        sm('BastionYaw','wantX',102.,True),sm('BastionPitch','wantY',84.,True),
        bind('axis',ROT0),
        bind('eye',plus(v(plan.PIVOT),m('GreaterGreater_VectorRotator',v(kit.EYE),'axis'))),
        bind('view',rot(minus(PITCH,plan.SLOPE),YAW)),
        bind('seat',plus(v(plan.PIVOT),m('GreaterGreater_VectorRotator',v(kit.SEAT),'axis'))),
        put('BastionSeat','seat'),put('BastionAim','view'),put('BastionFrom','eye'),
        user('K2_SetActorLocation',plus('seat',vector(0.,0.,67.)),False,False),
        setattr0('BastionEye','eye'),setattr0('BastionView','view'),
        setattr0('BastionPitch',PITCH),setattr0('BastionYaw',YAW),
        setattr0('BastionServo',me('BastionWheel')),
        setattr0('BastionPhase',IN),setattr0('BastionPermit','aiming'),
        setattr0('BastionHeld',me('HoldPulse')),
        setattr0('BastionTrigger',both('aiming',inv(me('BastionPressed')),either(me('PressPulse'),me('HoldPulse')))),
        put('BastionPressed',either(me('PressPulse'),me('HoldPulse'))))
def camera():
    # Seat geometry and arm geometry rotate together. Camera kick is bounded in
    # centimetres and scales down with the player's existing camera motion setting.
    return fn('BatteryCamera',
        bind('ride',ramp(IN,0.,.823)),bind('leave',ramp(OUT,.0,.528)),
        bind('control',v((843.,617.,1420.))),
        bind('boom',plus(v(plan.PIVOT),m('GreaterGreater_VectorRotator',vector(-148.,0.,475.),ROT0))),
        bind('a',lerp(me('BastionCamStart'),'control','ride')),bind('b',lerp('control','boom','ride')),
        bind('c',lerp('boom',me('BastionFrom'),'ride')),
        bind('enter',lerp(lerp('a','b','ride'),lerp('b','c','ride'),'ride')),
        bind('p0',lerp('enter','boom','leave')),bind('p1',lerp('boom','control','leave')),
        bind('p2',lerp('control',plus(v(plan.RECOVERY),vector(0.,0.,70.4)),'leave')),
        bind('unsnap',lerp(lerp('p0','p1','leave'),lerp('p1','p2','leave'),'leave')),
        bind('viewchange',m('RLerp',me('BastionRotStart'),me('BastionAim'),'ride',True)),
        bind('rest',m('RLerp','viewchange',rot(-3.,-1.),'leave',True)),
        bind('dampen',mul(clamp(me('CameraSway'),0.,1.16),minus(1.,'leave'))),
        # Camera motion is additive only. The designator always sees the unsprung optical axis.
        bind('load',sattr('BastionCharge')),bind('stamp',sattr('BastionElapsed')),
        bind('collision',sattr('BastionHitAge')),
        bind('squeeze',ramp('load',.033,.956)),
        bind('buzz',mul(ramp('load',.26,.84),minus(1.,ramp('load',.88,.97)),m('Sin',mul(89.,'load')))),
        # Strike, travel to the hydraulic stop, then recover across neutral. A separate
        # impulse from the impact reaches the cradle later and lasts longer on capital kills.
        bind('travelback',mul(plus(.412,mul(.588,ramp('stamp',0.,.076))),minus(1.,ramp('stamp',.092,.392)))),
        bind('settle',mul(ramp('stamp',.206,.388),minus(1.,ramp('stamp',.388,.747)))),
        bind('strike',mul(m('Sin',mul(39.97,'stamp')),minus(1.,ramp('stamp',.044,.362)))),
        bind('scaleHit',choose(sattr('BastionLast'),1.24,choose(ist(sattr('BastionPayload'),[1,4,6]),1.,.536))),
        bind('blast',mul('scaleHit',ramp('collision',.051,.155),minus(1.,ramp('collision',.171,.614)))),
        bind('quake',mul('scaleHit',ramp('collision',.091,.178),minus(1.,ramp('collision',.26,1.12)),
            plus(m('Sin',mul(24.91,'collision')),mul(.39,m('Sin',mul(38.21,'collision')))))),
        bind('thrust',mul('dampen',plus(mul(-3.75,'squeeze'),mul(17.6,'travelback'),mul(-1.23,'settle'),
            mul(6.94,'blast'),mul(1.21,'quake'),mul(.24,'buzz')))),
        bind('rise',mul('dampen',mix(1.,.786,Z),plus(mul(3.63,'travelback'),mul(.57,'strike'),
            mul(-.73,'settle'),mul(.42,'blast'),mul(.64,'quake'),mul(.053,'buzz')))),
        bind('roll',mul('dampen',plus(mul(-1.35,'strike'),mul(-.58,'travelback'),mul(.68,'quake'),mul(.074,'buzz')))),
        put('Dolly',plus(minus('unsnap',scale(forward('rest'),'thrust')),
            scale(up('rest'),mul('dampen',plus(mul(1.65,'travelback'),mul(.67,'quake')))))),
        put('DollyView',compose('rest',rot('rise',mul(-.287,'roll'),'roll'))),
        bind('release',minus(1.,ramp('stamp',.059,.465))),
        put('Focal',plus(mix(mix(kit.FOV,46.,Z),me('FieldWide'),'leave'),
            mul('dampen',plus(mul(mix(-9.44,-5.58,Z),'squeeze'),mul(15.17,'release'),
            mul(5.48,'blast'),mul(-1.44,'settle'))))))
def interaction():
    return fn('BatteryAccess',
        # Keep fleet score in step with player kills, independent of where the gunner is
        # when the slug or delayed node surge resolves. Extra ships and EVA soldiers have
        # their own counters and do not belong in the original 16-target mission roster.
        bind('roster',plus(sattr('BastionDrones'),sattr('BastionSystems'))),
        iff(gt('roster',me('BastionCredited')),[
            put('FleetScore',plus(me('FleetScore'),minus('roster',me('BastionCredited')))),
            put('BastionCredited','roster')]),
        setattr0('BastionFreeBand',both(eq(me('VoiceCode'),0),gt(me('RadioRest'),.24))),
        put('BastionRelease',peak(0.,minus(me('BastionRelease'),D))),
        put('BastionHandle',v(plan.LADDER)),put('BastionRange',dist(plan.LADDER)),
        put('BastionOffered',both(isstep(7),isvalid(sattr('BatteryUnit')),inv(R),inv(me('FleetOver')),gt(sattr('BastionCount'),0))),
        bind('(px py pz)',m('BreakVector',POS)),
        # The approach cubic starts at the sight, including the third-person boom.
        # Reject rear views whose travel would cut through the cradle or the spent cells.
        bind('(cx cy cz)',m('BreakVector',component('Sight','K2_GetComponentLocation'))),
        bind('clearview',both(gt('cz',198.),either(lt('cy',682.),lt(plus(mul(2.,'cx'),'cy'),2510.),gt('cz',1296.),both(gt('cz',730.),lt('cx',862.))))),
        put('BastionNear',both(me('BastionOffered'),'clearview',gt('px',405.),lt('px',1265.),gt('pz',324.),gt('py',142.),
            le(me('BastionRange'),plan.REACH),le(me('BastionRelease'),.01))),
        iff(R,[
            increment('BastionAge',D),
            iff(either(both(EKEY,ge(IN,.35)),both(me('FleetOver'),gt(me('ShockClock'),3.647)),inv(isstep(7))),put('BastionLeaving',True)),
            iff(me('BastionLeaving'),increment('BastionExit',D)),
            iff(gt(OUT,.528),user('ReleaseBattery'))],
            iff(both(EKEY,me('BastionNear')),user('ReachBattery'))),
        iff(R,[
            put('FlightHold',True),put('QuietZone',True),*clampstill(),
            user('TraverseCradle'),user('BatteryCamera')]),
        # Don't let a held trigger empty a rifle as the pilot pushes off.
        iff(both(inv(R),gt(me('BastionRelease'),0.)),[put('HoldPulse',False),put('PressPulse',False),put('FireBuffer',0.)]))
def pilots():return [start(),finish(),steer(),camera(),interaction()]

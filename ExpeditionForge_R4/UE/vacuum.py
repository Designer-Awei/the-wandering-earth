"""Local attitude + inertial translation with swept hard contact on the character root."""
from sector import *
dt=me('StepSeconds');A=me('BodyFrame');VEL=me('Inertia')
ORBIT=me('OrbitActive')
def steer_eva():
    # Apply the change in local axes before the previous frame. Absolute pitch and yaw
    # never control translation. FRotator is only the storage representation.
    return fn('Gimbal',
        bind('scale',mul(me('LookScale'),mix(1.,.68,me('Zoom')))),
        iff(ORBIT,[
            put('OrbitYaw',angle(plus(me('OrbitYaw'),mul(me('MouseDX'),me('LookScale'),1.485)))),
            put('OrbitTilt',clamp(plus(me('OrbitTilt'),mul(me('MouseDY'),me('LookScale'))),-82.,82.))
        ],[
            sm('OrbitYaw',0.,17.),sm('OrbitTilt',0.,17.),
            iff(inv(me('FreezePose')),[
                iff(me('PressResetRoll'),put('Recapture',True)),
                iff(gt(ab(me('GoRoll')),.1),put('Recapture',False)),
                sm('SpinRate',mul(me('GoRoll'),me('TurnRate')),7.8),
                put('BodyFrame',compose(A,rot(plus(mul(me('MouseDY'),'scale'),me('SightDY')),plus(mul(me('MouseDX'),'scale'),me('SightDX')),mul(me('SpinRate'),dt)))),
                iff(me('Recapture'),[
                    bind('(oldRoll oldPitch oldYaw)',m('BreakRotator',A)),
                    put('BodyFrame',m('RInterpTo',A,rot(0.,'oldYaw',0.),dt,5.6)),
                    iff(lt(plus(ab('oldRoll'),ab('oldPitch')),.6),[put('Recapture',False),put('BodyFrame',rot(0.,'oldYaw',0.))])])
            ])
        ]),
        bind('(bank angle heading)',m('BreakRotator',A)),put('SuitBank','bank'),put('FlightTilt','angle'),put('LookHeading','heading'),put('LookAngle',0.),
        user('K2_SetActorRotation',A,False),
        bind('shock',mul(me('BumpLevel'),m('Sin',mul(me('ImpactAge'),24.)),1.54,me('CameraSway'))),
        put('FlightLook',rot(plus(me('OrbitTilt'),'shock'),me('OrbitYaw'),mul('shock',.69))),
        component('Orbit','K2_SetRelativeRotation',me('FlightLook'),False,True))
def contact():
    # Hitting a glancing surface removes only a fraction of the tangential drift.
    # The secondary sweep resolves any distance remaining in the step, including corners.
    return fn('SweepHull',
        bind('swept',user('K2_AddActorWorldOffset',mul(VEL,dt),True,False)),
        bind('(blocked encroached fraction length centre spot normal against)',g('BreakHitResult','swept')),
        iff('blocked',[
            put('SlideNormal','normal'),
            bind('impact',dot(VEL,'normal')),
            iff(lt('impact',0.),[
                put('ForwardRate',minus(0.,'impact')),
                put('SmackAxis',scale('normal','impact')),
                put('Inertia',minus(scale(minus(VEL,me('SmackAxis')),minus(1.,me('WallDrag'))),scale(me('SmackAxis'),choose(gt(me('ForwardRate'),75.),me('Restitution'),0.)))),
                iff(both(ge(me('ForwardRate'),78.),gt(me('ImpactAge'),.21)),[
                    increment('BumpCount'),put('ImpactAge',0.),put('BumpLevel',clamp(div(me('ForwardRate'),745.))),
                    play('SuitKnock',mix(.28,.72,me('BumpLevel')),mix(.96,.63,me('BumpLevel')))
                ]),
                user('K2_AddActorWorldOffset',scale(VEL,mul(dt,minus(1.,clamp('fraction')))),True,False)
            ])
        ]))
def flying():
    return fn('InertialFlight',
        increment('DriftTime',dt),increment('ImpactAge',dt),
        sm('BumpLevel',0.,3.5,True),
        put('Braking',me('HoldBrake')),
        bind('rise',minus(select(me('HoldRise')),select(me('HoldLow')))),
        put('DesiredAxis',unit(plus(scale(forward(A),me('GoForward')),scale(right(A),me('GoRight')),scale(up(A),'rise')))),
        put('Coasting',both(lt(vsize(me('DesiredAxis')),.01),inv(me('Braking')))),
        put('Sprinting',both(me('HoldRun'),inv(me('Braking')),inv(me('HoldAim')),inv(me('Coasting')))),
        sm('BrakeAlpha',select(me('Braking')),8.2),
        sm('ThrustAlpha',choose(either(me('Coasting'),me('Braking')),0.,choose(me('Sprinting'),1.,.628)),8.1),
        bind('force',mul(me('ThrustLimit'),choose(me('Sprinting'),2.34,mix(1.,.56,me('Zoom'))),choose(me('Braking'),.45,1.))),
        bind('cap',choose(me('Sprinting'),me('BoostCap'),peak(vsize(VEL),552.))),
        bind('acc',scale(me('DesiredAxis'),mul(dt,'force'))),
        put('Inertia',unit(plus(VEL,'acc'),least('cap',me('BoostCap')))),
        bind('decay',m('Exp',mul(-1.,dt,choose(me('Braking'),me('BrakeGain'),me('CoastGain'))))),
        put('Inertia',scale(VEL,'decay')),
        iff(both(lt(vsize(VEL),2.3),lt(vsize(me('DesiredAxis')),.01)),put('Inertia',vector())),
        user('SweepHull'),put('DriftSpeed',vsize(VEL)),put('PlanarSpeed',me('DriftSpeed')),
        put('SideRate',clamp(div(dot(VEL,right(A)),me('BoostCap')),-1.,1.)),
        put('RiseRate',clamp(div(dot(VEL,up(A)),me('BoostCap')),-1.,1.)),
        put('Air',1.),put('IsAirborne',True),put('GroundedLow',False),put('LandingAge',5.),
        put('Breath',roll(plus(me('Breath'),div(dt,3.4)))),
        put('LiftPhase',clamp(plus(.472,mul(.104,m('Sin',mul(me('DriftTime'),1.747))),mul(.084,me('SideRate')),mul(.12,me('RiseRate'))),.19,.76)),
        put('Landing',mul(me('BumpLevel'),.58)),put('LandPhase',clamp(div(me('ImpactAge'),.40))),
        sm('RunAlpha',mul(me('ThrustAlpha'),.48),6.),put('TravelAlpha',0.))
def impulse():
    return iff(me('InSpace'),put('Inertia',unit(minus(VEL,scale(forward(A),mul(choose(me('IsIon'),me('MassB'),me('MassA')),choose(eq(me('Chapter'),4),choose(me('HoldBrake'),.212,.446),1.)))),me('BoostCap'))))
def all_flight():return [steer_eva(),contact(),flying()]


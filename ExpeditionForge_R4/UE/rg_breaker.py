"""One physically occluded shot at the freight interlock.

Only the loading-aisle guard can attempt this. The same marked piece of
switchgear can be hit directly by the pilot. The trigger is the impact, not
elapsed level time, a queue, a hidden button, or a change of camera.
"""
from sector import *

BOX=(-6250.,190.,393.)
SIZE=(54.,96.,75.)
BUS='PS_TransferCut'
SLOT=4
D=me('StepSeconds');CL=me('BusFocus')
def fields(p):
    vars0(p,'BusAiming BusAttempt BusSpent BusReleased','R4   Loading interlock',FLAG,False)
    vars0(p,'BusFocus','R4   Loading interlock')
def eligible():
    # Being hit during the wind-up cancels this opportunity. Do not lock
    # the pilot out of shooting or hold the gate for a missed shot.
    return fn('CheckLiftLine',
        bind('(x y z)',m('BreakVector',actorpos(me('Unit')))),
        iff(both(inv(me('BusAttempt')),inv(me('BusSpent')),ge(sattr('DockZone'),2),
            ge(sattr('Losses'),2),me('PostOrder'),inv(me('Focusing')),le(me('BurstLeft'),0),
            gt(me('DamageClock'),.29),gt('x',-7625.),lt('x',-6571.),
            gt('y',-304.),lt('y',483.),lt(me('FoldWeight'),.41)),[
            bind('(query exist)',sysop('LineTraceSingle',me('AttackOrigin'),vector(*BOX),q('TraceTypeQuery1'),False,'_',q('None'),True)),
            bind('(block0 inline0 rate0 dist0 contact0 spot0 normal0 axis0 surface0 obj0)',g('BreakHitResult','query')),
            iff(both('exist',isvalid('obj0')),iff(call('Actor.ActorHasTag','obj0',q(BUS)),[
                put('BusAttempt',True),put('BusAiming',True),put('Focusing',True),
                put('LockTime',0.),put('FocusLevel',0.),put('BusFocus',0.)
            ]))
        ]),
        iff(me('BusAiming'),[
            iff(either(inv(me('PostOrder')),lt(me('DamageClock'),.207),me('BusSpent'),
                       me('Dormant'),inv(sattr('Alarm'))),[
                put('BusAiming',False),put('Focusing',False),put('FocusLevel',0.),
                put('Delay',.429)
            ],[
                put('Destination',vector(*BOX)),put('LockPoint',vector(*BOX)),
                increment('BusFocus',D),put('FocusLevel',clamp(div(CL,.616)))
            ])
        ]))
def release():
    return fn('CutPowerFeed',
        iff(ge(CL,.616),[
            # ReleaseDockPulse handles the actual world trace. A second
            # blocker crossing this line can intercept the pulse.
            put('Focusing',False),put('FocusLevel',0.),
            put('BusAiming',False),put('BusReleased',True),put('BurstLeft',0),
            user('ReleaseDockPulse'),
            put('Delay',peak(.492,me('Delay'))),put('PostRest',.152)]))
def impact():
    return iff(isvalid('touched'),iff(call('Actor.ActorHasTag','touched',q(BUS)),put('BusSpent',True)))


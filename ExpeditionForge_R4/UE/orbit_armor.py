"""Station 07 target armour. Only the two handheld pulses use this table.
The turret's splash, shield chain and direct strikes keep their native values.
Raw totals are in LUX hits so hull meters use the existing normalized display.
"""
from sector import *

PATROL=33.75
PROW=55.75
BEAM=71.75
FEED=13.75
REACTOR=47.75
ION_PLATE=1.36
MAGAZINE=1.78

def handheld():
    return either(lt(ab(minus('Damage',1.)),.002),lt(ab(minus('Damage',2.39)),.002))

def resolve(armored,weak=False):
    # The 2.39 flesh damage of the sidearm can't bypass plate. A direct
    # shot into the luminous magazine still beats indiscriminate hull fire.
    return choose(both(armored,handheld()),
        mul(choose(gt('Damage',1.5),ION_PLATE,1.),choose(weak,MAGAZINE,1.)),'Damage')

def apply(armored,weak=False,threshold=.49):
    # A DSL bind is a pure pin, not a snapshot. Retain the pre-hit value
    # so the armour fracture is emitted exactly once even at 120 Hz.
    return [
        put('BeforeStrike',me('Integrity')),
        put('Integrity',peak(0.,minus(me('BeforeStrike'),resolve(armored,weak)))),
        bind('breakpoint',mul(me('FullStrength'),threshold)),
        put('ArcBreak',both(gt(me('BeforeStrike'),'breakpoint'),le(me('Integrity'),'breakpoint')))]

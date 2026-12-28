"""Short, world-space ground contacts for the loaded part of each step."""
from sector import *
def setup(p):
    cat='19   Foot contact'
    vars0(p,'PreviousMotion GroundOrigin LockedL LockedR ErrorL ErrorR OffsetL OffsetR',cat,VEC,None)
    vars0(p,'GroundHeading PreviousSpan PreviousCycle PlantActivity PlantL PlantR',cat)
    vars0(p,'HasLockL HasLockR',cat,FLAG,False)
def plant(side):
    s=side.upper()
    live='HasLock'+s; fixed='Locked'+s; err='Error'+s; offset='Offset'+s;weight='Plant'+s
    gap=.5 if side=='r'else 0.
    # IK targets are untouched by the previous solve. Reconstruct their pre-move
    # world positions to avoid treating the actor's translation as a sliding shoe.
    return fn('AnchorSole'+s,
        bind('locator',component('Mesh','GetSocketTransform',q('foot_ik_'+side),q('RTS_World'))),
        bind('relative',minus(m('TransformLocation','locator',vector()),actorpos())),
        bind('angle',minus(me('GroundHeading'),plus(me('LookHeading'),me('PivotLag')))),
        bind('prior',plus(me('GroundOrigin'),m('RotateAngleAxis','relative','angle',vector(0.,0.,1.)))),
        bind('span',peak(.28,me('PreviousSpan'))),
        bind('progress',div(roll(plus(me('PreviousCycle'),gap,mul(.5,'span'))),'span')),
        bind('duration',mix(mix(.54,.28,me('RunAlpha')),.602,me('LowAlpha'))),
        bind('stance',div(roll(plus(me('TravelCycle'),gap,mul(.5,'duration'))),'duration')),
        bind('loaded',both(gt(me('PlantActivity'),.025),gt(me('TravelAlpha'),.856),lt(me('Air'),.02),lt(me('Landing'),.07),gt('progress',mix(.18,.237,me('ReverseAlpha'))),lt('progress',.785),lt('stance',.883),lt(vsize(minus(actorpos(),me('GroundOrigin'))),30.))),
        # Mark at heel settle. Predict one step from the last delta while allowing
        # a small amount of roll from heel to toe. Never feed the corrected pose back.
        iff('loaded',[
            iff(inv(me(live)),[put(fixed,'prior'),put(err,vector()),put(live,True)]),
            bind('(dx dy dz)',m('BreakVector',minus(me(fixed),'prior'))),
            bind('planar',vector('dx','dy',0.)),
            bind('delta',minus('planar',me(err))),
            put(offset,unit(plus('planar',mul(unit('delta',mul(me('StepSeconds'),109.)),.85)),10.5)),
            put(err,'planar'),put(weight,1.)],
            [put(live,False),sm(weight,0.,10.3,True)]),
        bind('settle',mul(4.,me('TravelAlpha'),minus(1.,me('TravelAlpha')))),
        bind('exchange',mul(4.,me('RunAlpha'),minus(1.,me('RunAlpha')))),
        bind('transition',mul('settle',mix(1.023,2.389,me('LowAlpha')))),
        bind('edge',clamp(div(minus(ab(minus('stance',.5)),.25),.214))),
        bind('height',mul(plus('transition',mul(.897,'exchange'),mul(.242,me('RunAlpha'),'edge')),minus(1.,me('Air')),minus(1.,me('Landing')))),
        bind('request',plus(mul(me(offset),me(weight)),vector(0.,0.,'height'))),
        bind('(ax ay az)',m('BreakVector',m('InverseTransformDirection','locator','request'))),
        *(put('Anchor'+s+d,'a'+d.lower()) for d in 'XYZ'))
def evaluate():
    return fn('Soles',iff(me('InSpace'),
        [*(put('Anchor'+d,0.)for d in 'LX LY LZ RX RY RZ'.split()),put('HasLockL',False),put('HasLockR',False),put('PlantL',0.),put('PlantR',0.)],
        [bind('change',m('VSizeXY',minus(user('GetVelocity'),me('PreviousMotion')))),
         bind('angular',ab(angle(minus(plus(me('LookHeading'),me('PivotLag')),me('GroundHeading'))))),
         bind('active',either(gt('change',mul(me('StepSeconds'),41.)),gt('angular',mul(me('StepSeconds'),9.)))),
         iff('active',put('PlantActivity',1.),sm('PlantActivity',0.,8.47,True)),
         user('AnchorSoleL'),user('AnchorSoleR'),put('PreviousMotion',user('GetVelocity')),put('GroundOrigin',actorpos()),put('GroundHeading',plus(me('LookHeading'),me('PivotLag'))),
         put('PreviousSpan',mix(mix(.54,.28,me('RunAlpha')),.602,me('LowAlpha'))),put('PreviousCycle',me('TravelCycle'))]))
def funcs():return [plant('l'),plant('r'),evaluate()]
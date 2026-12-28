"""The same watchstander is visible on the broken bridge, follows the pilot
with an automatic suit link to the airlock and boards the descending car in Chapter 5.
"""
from rv_stage import WRECK,RESCUE,CATCH
from rider_motion import *
from rv_fx import *
from story import ramp,lerp
import relief_link
GATE=sattr('Phase');LAT=sattr('LinkAge')
SIGHT=me('HabPoint');ALERT=me('Bearing');REEF=me('TetherSpot')
CREW=me('RecoveryBody');LOC=actorpos(CREW)
BODYLOC=minus(SIGHT,scale(up(ALERT),99.))
def props0(bp):
    configure(bp,False)
    props(sub(bp,BODY,u.SkeletalMeshComponent),relative_location=V(0.,0.,-99.))
    flare(bp,'TetherLamp','Flash')
    flare(bp,'GuideEL',mesh0='Filament')
    gleam(bp,'EscortBeacon',(.062,.686,1.),389.)
def await_link():
    return fn('AwaitEscort',
        bind('progress',sattr('FleetClock')),
        bind('osc',m('Sin',mul('progress',1.28))),
        bind('drift',vector(mul(8.,'osc'),mul(13.,m('Sin',mul('progress',1.09))),mul(9.,m('Cos',mul('progress',.77))))),
        put('HabPoint',plus(me('Mooring'),'drift')),
        put('Bearing',rot(mul(2.,'osc'),minus(-146.,mul(12.,'osc')),mul(-7.,'osc'))))
def display():
    return fn('PressureGear',
        *advance('OfficerAge',4.8),*playleg('Drift',1,AGE),
        at(BODY,BODYLOC,ALERT,True),setattr0('WatchPoint',SIGHT),setattr0('OutriderVisible',True),
        # Auto-follow uses the suit relays. Suppress the legacy rigid line,
        # which could intersect a visor, teammate or bulkhead around corners.
        visible('GuideEL',False),
        bind('brief',plus(.423,mul(.383,m('Sin',mul(sattr('SequenceTime'),5.73))))),
        bind('shoulder',plus(SIGHT,scale(right(ALERT),26.),scale(up(ALERT),46.6))),
        *halo('TetherLamp','shoulder',.94,.138,plus(2.53,mul(3.1,'brief')),both(eq(GATE,7),inv(sattr('SignalAttached')),gt(vsize(minus(LOC,SIGHT)),172.))),
        at('EscortBeacon','shoulder',rot(),True),
        intensity('EscortBeacon',choose(inv(sattr('SignalAttached')),plus(3.27,mul(15.42,'brief')),1.58)))
def run():
    p={'RouteNode':(sceneclass(NODE),None,'01   Dispatch'),'RecoveryBody':(BL.get_object_reference_type(u.Character),None,'01   Dispatch')}
    vars0(p,'StepSeconds','09   Watch')
    vars0(p,'Mooring HabPoint TetherSpot','09   Watch',VEC,None)
    vars0(p,'Bearing','09   Watch',ROT,None)
    declare(p)
    relief_link.schema(p)
    funcs=[await_link(),*relief_link.functions0(),display()]
    bp=setupbp(WRECK,u.Actor,p,graphlabels(funcs))
    props0(bp);build(bp)
    out=graph(bp,form([*funcs,
        ev('self.ReceiveBeginPlay',*routequery(),*attachgear(False),put('Mooring',actorpos()),put('HabPoint',actorpos()),
            put('RecoveryBody',g('GetPlayerCharacter',0)),tint('TetherLamp',vector(.026,.74,1.)),
            call('MeshComponent.SetOverlayMaterial',me(BODY),ref(MAT+'/M_PS_EscortEdge'),False,0),
            call('MeshComponent.SetOverlayMaterialMaxDrawDistance',me(BODY),11200.),
            show(True,False)),
        ev('self.ReceiveTick',put('StepSeconds','DeltaSeconds'),
            iff(both(isvalid(me('RouteNode')),isvalid(CREW)),[
                iff(inv(sattr('Paused')),[
                    iff(sattr('SignalAttached'),user('EscortToCollar'),user('AwaitEscort')),
                    user('PressureGear')])],put('RecoveryBody',g('GetPlayerCharacter',0))))]))
    props0(bp);defaults(bp,p);save(bp)
    return dict(crew=WRECK,size=len(out))


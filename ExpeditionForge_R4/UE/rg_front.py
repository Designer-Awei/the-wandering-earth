"""Ground mission functions consumed by the pilot, separate from the exterior encounter."""
from story import *
from rg_contact import cue
from rg_layout import ENEMIES,TERMINALS,EXIT,SWITCH_RANGE,WAVE_ENDS
N=len(ENEMIES)
def declare(p):
    cat='R4   Cargo interlock'
    vars0(p,'FrontZone BypassStep FrontRemaining FrontSwitch PrioritySlot',cat,INT,0)
    vars0(p,'AtSwitch NearThreat FrameMoving',cat,FLAG,False)
    vars0(p,'FrontPriority FrontSearchAge',cat)
    vars0(p,'FrontAnchor',cat,VEC,None)

def nearest():
    # The route remains completable even when an alerted patrol is behind the
    # pilot. Floor signage leads to the bypass independently of this hint.
    rows=[]
    for i in range(1,N+1):
        key='crew'+str(i)
        metric='score'+str(i)
        xy='pos'+str(i)
        rows.extend([
            bind(key,cast(FOE,sattr('DockGuard'+str(i)))),
            iff(isvalid(key),iff(inv(call(FOE+'.Dormant',key)),[
                bind(xy,plus(actorpos(key),vector(0.,0.,36.))),
                bind(metric,plus(dist(xy),choose(call(FOE+'.MarkVisible',key),0.,1382.))),
                iff(lt(metric,me('FrontPriority')),[
                    put('FrontPriority',metric),put('FrontAnchor',xy),put('PrioritySlot',i)])
            ]))])
    return fn('FrontPriorityTarget',put('FrontPriority',100000.),put('PrioritySlot',0),
        put('FrontSearchAge',0.),*rows,
        put('NearThreat',both(gt(me('PrioritySlot'),0),lt(dist(me('FrontAnchor')),1410.))))

def zones():
    # A group can hear the preceding fight. Hostiles are already present when
    # their group is alerted and can always respond to a hit from farther away.
    return fn('FrontSignals',
        bind('(px py pz)',m('BreakVector',POS)),
        bind('newZone',m('SelectInt',3,m('SelectInt',2,1,either(gt('px',-6960.),ge(me('OfflineCount'),WAVE_ENDS[0]))),
                             either(gt('px',-3630.),ge(me('OfflineCount'),WAVE_ENDS[1])))),
        iff(gt('newZone',me('FrontZone')),put('FrontZone','newZone')),
        setattr0('DockZone',me('FrontZone')),
        put('FrontRemaining',minus(N,me('OfflineCount'))),
        put('FrontSwitch',m('SelectInt',2,1,ge(me('BypassStep'),1))),
        put('InSidePath',both(gt('px',-7160.),lt('px',-2465.),
            either(lt('py',-848.),both(eq(me('BypassStep'),1),lt('py',-554.))))),
        increment('FrontSearchAge',D),
        iff(either(gt(me('FrontSearchAge'),.088),eq(me('PrioritySlot'),0)),user('FrontPriorityTarget')))

def accepted():
    return [
        put('FrontRemaining',0),put('NearThreat',False),put('AtSwitch',False),
        put('FrontZone',3),setattr0('DockZone',3),
        *step(2),*alarm(False),setattr0('ReleaseLock',True),
        setattr0('Cleared',True),*cue('GateLatch',vector(-750.,0.,116.),.73,.964),play('Clear',.56,.88)]
def funcs():
    return [zones(),nearest()]

def front():
    a,b=TERMINALS
    path=cvec(eq(me('BypassStep'),1),vector(*b),vector(*a))
    terminal=[
        *goal(path,SWITCH_RANGE),put('AtSwitch',NEAR),
        iff(both(NEAR,EKEY),iff(eq(me('BypassStep'),0),[
            put('BypassStep',1),setattr0('DockBypass',1),put('FrontSwitch',2),
            put('AtSwitch',False),put('InReach',False),put('CanSync',False),
            put('AltGoal',vector(*b)),*goal(b,SWITCH_RANGE),play('Seat',.58,1.103)
        ],[put('BypassStep',2),setattr0('DockBypass',2),put('SideRoute',True)]))]
    # The last rack and the turnstile both hide the elevator. Lead the player
    # through the dogleg using points on the same walkable route as the map.
    aisleExit=cvec(lt('ax',-2677.),vector(-2608.,-1224.,105.),vector(-2592.,-480.,111.))
    # A pilot can circle the parked lorry before returning to the lift. Aim
    # along the narrow far edge first, then cut back through its open rear.
    farSide=cvec(lt('ax',-3830.),vector(-3768.,1664.,104.),vector(-3762.,571.,112.))
    serviceExit=cvec(lt('ax',-6100.),vector(-6571.,62.,103.),
        cvec(lt('ax',-3840.),vector(-3776.,590.,103.),vector(-3760.,-45.,106.)))
    upperExit=cvec(both(gt('ay',1560.),lt('ax',-3670.)),farSide,serviceExit)
    midExit=cvec(lt('ax',-3940.),vector(-3730.,-25.,105.),vector(-951.,0.,102.))
    toGate=cvec(both(lt('ay',-536.),lt('ax',-2440.)),aisleExit,
        cvec(both(gt('ay',460.),lt('ax',-3520.)),upperExit,
            cvec(either(gt(ab('ay'),225.),lt('ax',-1320.)),midExit,vector(*EXIT))))
    return fn('FrontHall',
        bind('(ax ay az)',m('BreakVector',POS)),put('AtSwitch',False),
        iff(isstep(1),[
            user('FrontSignals'),put('AltGoal',path),
            iff(me('InSidePath'),terminal,[
                *goal(cvec(gt(me('PrioritySlot'),0),me('FrontAnchor'),vector(-985.,0.,123.)),155.,False)]),
            iff(ge(me('OfflineCount'),N),put('ClearedFront',True)),
            iff(either(me('ClearedFront'),me('SideRoute')),accepted())]),
        iff(ge(S,2),[
            put('InSidePath',both(lt('ay',-840.),lt('ax',-2460.))),put('PrioritySlot',0)]),
        iff(isstep(2),[
            iff(both(inv(me('FrameMoving')),gt(sattr('GateAlpha'),.003)),[
                put('FrameMoving',True),*cue('GateMotor',vector(-750.,0.,148.),.588,1.01)]),
            *goal(toGate,144.,False),
            iff(sattr('GateClear'),step(3,False))]),
        iff(isstep(3),[
            # Hands clear as the pilot enters the short marked safe bay.
            # Backing into the yard before confirming re-equips the same
            # weapon. The actual handoff still requires both CanSync and E.
            put('QuietZone',both(gt('ax',-1130.),lt(ab('ay'),269.))),
            iff(me('QuietZone'),user('StowEquipment')),
            *goal(toGate,205.),
            put('CanSync',both(NEAR,gt('ax',-757.),lt(ab('ay'),146.))),
            iff(both(me('CanSync'),EKEY),[
                put('CanSync',False),put('InReach',False),*clampstill(),*cut(22,7.8)])]),
        put('StageRatio',choose(ge(S,2),1.,peak(
            choose(eq(me('BypassStep'),1),.5,0.),
            div(m('Conv_IntToDouble',me('OfflineCount')),float(N))))))


def transfer_reel():
    """A passenger-height dolly through the released latch, a rising exterior
    with the 02 pressure hull, and the line of the boarding bridge to 07A."""
    import bodycams
    def follow(tag,a,b,start,midpoint,finish,look,aim,fov0,fov1,bank):
        raw='phase'+tag
        t='travel'+tag
        return [bind(raw,ramp(T,a,b,False)),bind(t,mix(raw,curve(raw),.492)),
                *sho(lerp(lerp(v(start),v(midpoint),t),lerp(v(midpoint),v(finish),t),t),
                    lerp(v(look),v(aim),t),mix(fov0,fov1,t),mul(bank,minus(1.,t)))]
    return fn('B4TransferReel',bodycams.rim(2.117,5.231),
        iff(lt(T,2.117),follow('Bay',0.,2.117,(-1306.,87.,103.),(-1107.,78.,140.),(-836.,14.,163.),
                (-810.,-85.,161.),(-513.,-11.,175.),66.,75.,-2.07),
            # Rise from below the sunward cluster. Keep the near vertical at
            # the right edge of the picture and the 02 doors on the open sky.
            iff(lt(T,5.231),follow('Lift',2.117,5.231,(603.,3367.,-197.),(1369.,2716.,99.),(1087.,2209.,428.),
                (169.,731.,297.),(225.,763.,443.),69.,72.,-1.62),
                follow('Board',5.231,7.8,(-704.,-46.,132.),(-593.,-16.,174.),(-466.,.7,166.),
                (-476.,3.,211.),(119.,-15.,128.),77.,80.,.97))))

def apron_shot():
    """Close crew case -> goods route and vehicle -> guard close-up.
    This block uses absolute world coordinates. Do not apply OFFSET again.
    """
    t=ramp(T,3.43,5.57,False)
    blend='apronT'
    return [bind(blend,mix(t,curve(t),.5)),
        *sho(lerp(vector(-7425.,-353.,267.),vector(-7115.,-424.,315.),blend),
             lerp(vector(-5850.,573.,158.),vector(-5628.,734.,127.),blend),
             mix(76.,69.,blend),mix(-1.6,-.84,blend))]


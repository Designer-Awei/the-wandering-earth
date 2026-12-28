"""EVA rendezvous, cover shifts, visible thrusters and explicit-time animation.

Wingmen follow the approach clock just long enough to clear the boarding deck.
After separation their own offset drives roll, vertical spacing and evasion.
Late wave changes always blend from the actual position reached last frame.
"""
from rv_fx import *
from ps_cutanim import D17
from story import lerp,ramp
S=me('StepSeconds');P=actorpos();U=me('Unit');A=me('Allied')
ID=me('TacticalId');F=sattr('FleetClock');W=sattr('RaidWave');T=sattr('RaidAge')
X=me('Egress');Q=me('Offset');Y=me('MotionT');L=me('Takeoff')
P0=me('Origin');W0=me('WaveBase');MID=me('Approach');FAR=me('Patrol');NEXT=me('Flank')
DN=me('Dormant');HIT=me('StrikeAge');AGE=me('DamageClock');K=me('Adversary')
UP=user('GetActorUpVector');R=user('GetActorRightVector');H=user('GetActorForwardVector')
def viable(target):return call('Actor.GetActorEnableCollision',target)
def location(a):return plus(actorpos(a),scale(call('Actor.GetActorUpVector',a),28.))
def formation():
    # The pilot-controlled battery occupies x=1370, y=1044. Leave both forward
    # lanes clear. The cable drum at (6280,-4780) stays outboard of these arcs.
    first=both(inv(A),le(ID,4))
    initial=plus(P0,vector(6393.,-2020.,173.))
    phase=minus(T,L)
    # Follow the launch bay until release, then slide forward as two pairs.
    clear=mul(-688.,ramp(phase,-.21,.931),minus(1.,ramp(phase,.933,2.13)))
    first_lane=plus(P0,scale(vector(6730.,-2020.,670.),minus(1.,ramp(T,0.,3.4))),
                    vector(-337.,0.,plus(-497.,clear,mul(186.,m('Sin',mul(T,.329))))))
    # The second section recovers to a higher escort before cutting inward.
    second_lane=plus(vector(9434.,2150.,964.),scale(minus(P0,vector(10420.,2390.,930.)),.498))
    first_pick=lerp(first_lane,MID,ramp(phase,-.319,2.13))
    second_pick=lerp(lerp(W0,second_lane,ramp(T,0.,3.57)),MID,ramp(phase,2.73,5.44))
    return fn('Formation',
        put('MotionT',plus(mul(F,plus(.584,mul(.036,Q))),Q)),
        iff(ne(W,me('WaveSeen')),[put('WaveBase',me('Course')),put('WaveSeen',W)]),
        iff(both(inv(me('Engaged')),inv(X),ge(W,1),le(W,3),either(gt(W,1),gt(T,choose(first,2.62,.114)))),[
            put('Engaged',True),put('Attackable',inv(A)),user('SetActorEnableCollision',True)]),
        iff(X,[increment('EgressAge',S),
            bind('out',cvec(A,plus(FAR,vector(-1100.,-1610.,1610.)),
                vector(13900.,mul(me('Banking'),181.),plus(3050.,mul(560.,Q))))),
            put('Course',lerp(W0,'out',ramp(me('EgressAge'),0.,6.48))),
            iff(ge(me('EgressAge'),6.51),[user('SetActorHiddenInGame',True),user('SetActorTickEnabled',False),
                call('ActorComponent.SetComponentTickEnabled',me('RigBody'),False)])],
            iff(eq(W,0),put('Course',cvec(first,initial,P0)),
                iff(eq(W,1),[
                    iff(A,put('Course',lerp(lerp(P0,MID,ramp(phase,0.,3.13)),FAR,ramp(phase,4.71,10.01))),
                        iff(first,put('Course',lerp(first_pick,FAR,ramp(phase,3.33,7.89))),put('Course',P0)))],
                    iff(eq(W,2),
                        iff(either(A,first),put('Course',lerp(W0,NEXT,ramp(T,0.,5.76))),
                            put('Course',lerp(second_pick,NEXT,ramp(phase,6.48,10.14)))),
                        put('Course',lerp(W0,FAR,ramp(T,0.,6.02))))))),
        # Two defenders vault over opposite shoulders of the fixed emplacement
        # and rejoin their patrol. Preserve world time and the player clearance
        # correction, even if a wave ends in the middle of a pass.
        iff(both(A,inv(X),eq(W,1),ist(ID,[3,5])),[
            bind('port',eq(ID,3)),bind('pass',minus(T,choose('port',0.,1.213))),
            bind('upstage',mul(ramp('pass',.184,2.697),minus(1.,ramp('pass',3.072,5.694)))),
            bind('overhead',cvec('port',vector(2259.,-103.,1745.),vector(2741.,1376.,1681.))),
            bind('dash',scale(cvec('port',vector(193.,-131.,-72.),vector(119.,207.,163.)),minus('pass',2.674))),
            put('Course',lerp(me('Course'),plus('overhead','dash'),'upstage'))]),
        iff(both(A,inv(X),eq(W,2),eq(ID,6)),[
            bind('over',mul(ramp(T,.379,3.138),minus(1.,ramp(T,3.476,6.597)))),
            put('Course',lerp(me('Course'),plus(vector(2950.,762.,1567.),scale(vector(134.,-258.,63.),minus(T,3.108))),'over'))]),
        # The inside pair leaves under the keel. Split vertically only
        # once clear, preserving both the convoy release and the next wave's
        # captured starting position even on a very early wave change.
        iff(both(inv(A),eq(W,1),ist(ID,[3,4])),
            put('Course',plus(me('Course'),vector(0.,0.,mul(choose(eq(ID,3),-225.,225.),ramp(T,5.24,6.64)))))),
        bind('hold',either(both(first,eq(W,1),lt(phase,3.29)),
                 both(inv(A),gt(ID,4),either(eq(W,1),both(eq(W,2),lt(phase,6.41)))))),
        sm('Dodge',choose(X,0.,choose('hold',.19,choose(A,.54,.91))),3.88),
        bind('arc',vector(mul(156.,m('Sin',plus(Y,2.18))),mul(266.,m('Sin',mul(Y,1.361))),
                          mul(207.,m('Cos',plus(mul(Y,.942),Q))))),
        bind('avoid',minus(me('Course'),actorpos(U))),
        bind('buffer',scale(normalize('avoid'),peak(0.,minus(456.,vsize('avoid'))))),
        bind('shock',scale(me('MotionAxis'),mul(66.,ramp(HIT,0.,.124),minus(1.,ramp(HIT,.13,.618))))),
        put('Travel',plus(me('Course'),scale('arc',me('Dodge')),'buffer','shock')),
        put('Velocity',scale(minus(me('Travel'),me('LastPosition')),div(1.,peak(.004,S)))),
        user('K2_SetActorLocation',me('Travel'),False,False),put('LastPosition',P),
        put('Distance',vsize(minus(P,cam()))))
def check():
    # Three persisted facing references give each pair a stable counterpart.
    # Only search the remainder on loss of all three. No GetAllActors per tick.
    scan=[]
    for side in ('Blue','Red'):
        group=[me('Rival'),me('Backup'),me('Overwatch')]+[sattr('Eva'+side+str(i))for i in range(1,9)]
        act=[]
        for k in reversed(group):act=[iff(viable(k),put('Adversary',k),act if act else None)]
        scan.append(act)
    return fn('CrossCheck',
        increment('SightAge',S),
        iff(ge(me('SightAge'),.157),[
            put('SightAge',0.),
            iff(me('Engaged'),[
                # Reacquire the intended counterpart after their launch. This
                # prevents all first-section cover teams from fixing on one
                # already-detached target while their own opponents deploy.
                iff(inv(viable(K)),iff(A,scan[1],scan[0]),
                    iff(both(viable(me('Rival')),inv(me('Focusing')),inv(me('LivePulse')),eq(me('Followups'),0)),
                        put('Adversary',me('Rival')))),
                bind('(query found)',sysop('LineTraceSingle',P,cam(),q('TraceTypeQuery1'),False,'_',q('None'),True)),
                bind('(block init tc dist loc hit norm face material who)',g('BreakHitResult','query')),
                put('MarkVisible',either(inv('found'),m('EqualEqual_ObjectObject','who',U)))],
                put('MarkVisible',False))]),
        iff(X,put('AimPoint',plus(P,me('Velocity'))),
            iff(me('AimPilot'),put('AimPoint',actorpos(U)),put('AimPoint',location(K)))))
def turn():
    return fn('BankAndTurn',
        bind('tilt',plus(me('Banking'),mul(12.2,m('Sin',Y)),
            mul(13.,m('Sin',mul(HIT,15.7)),minus(1.,ramp(HIT,.07,.39))))),
        bind('attitude',m('FindLookAtRotation',P,me('AimPoint'))),
        bind('turn',compose('attitude',rot(0.,0.,'tilt'))),
        user('K2_SetActorRotation',m('RInterpTo',user('K2_GetActorRotation'),'turn',S,choose(X,2.34,6.91)),False),
        put('Indicator',plus(P,scale(UP,99.))),
        sm('DriftSide',select(lt(dot(me('Velocity'),R),0.)),5.73))
def jets():
    # Pulse for a change of direction. No billboard on idle suits.
    jet=[]
    for side,k in [(-1.,'PortJet'),(1.,'StarJet')]:
        a=plus(P,scale(H,-35.),scale(R,side*15.6),scale(UP,22.4))
        b=plus(a,scale(H,mul(-49.,me('Thrust'))),scale(R,4.7*side),scale(UP,-7.5))
        jet+=beam(k,a,b,2.76,3.78,True)
    return fn('ColdJets',
        bind('burn',both(inv(DN),gt(vsize(me('Velocity')),105.),
                  either(X,gt(m('Cos',plus(mul(Y,3.71),Q)),.452),gt(vsize(me('Velocity')),565.)))),
        iff(either('burn',gt(me('Thrust'),0.)),[
            sm('Thrust',select('burn'),9.32,True),
            iff(gt(me('Thrust'),.08),jet,[visible('PortJet',False),visible('StarJet',False)])]))
def pose():
    # Explicit-time evaluator. The legs coast through upper-body cue, reaction,
    # release and return. The hand socket follows the exact D17 glove motion.
    t=me('DownTime');cue=me('Focusing');a=me('FlashAge')
    weights=dict(WatchPhase=roll(plus(mul(F,.269),Q)),FloatMix=1.,
        FloatT=roll(plus(mul(F,.231),Q)), DriftSide=me('DriftSide'),
        SignalT=me('HeldFocus'),SignalMix=me('SignalMix'),LetGoT=clamp(div(a,.8)),LetGoMix=me('FireMix'),
        StaggerT=clamp(mul(HIT,1.5)),OverloadT=clamp(div(HIT,.9)),LeftSide=select(me('FromLeft')),
        IsHeavy=select(me('HeavyHit')),StaggerMix=alpha(div(HIT,choose(me('HeavyHit'),.9,.667)),.06,.25),
        CoastT=clamp(div(t,34./30.)),DefeatMix=choose(DN,ramp(t,0.,.179),0.))
    return fn('CoastPose',
        iff(cue,put('HeldFocus',me('FocusLevel'))),
        sm('SignalMix',select(cue),11.64,True),
        sm('FireMix',select(both(lt(a,.721),gt(HIT,.27),inv(DN))),12.6,True),
        bind('rig',cast(D17,animate('RigBody'))),
        iff(isvalid('rig'),[seton(D17,'rig',k,v)for k,v in weights.items()]))
def graphs():return [formation(),check(),turn(),jets(),pose()]


"""Visible EVA volleys. Only traced or proximity-checked impacts cause harm.
The short-lived trail uses the same direction and position as the damage query.
"""
from rv_fx import *
from story import ramp,lerp
from eva_flight import viable,location
D=me('StepSeconds');P=actorpos();U=me('Unit');A=me('Allied');K=me('Adversary');I=me('TacticalId')
F=sattr('FleetClock');T=sattr('RaidAge');W=sattr('RaidWave');H=me('Integrity')
DN=me('Dormant');HIT=me('StrikeAge');AGE=me('DamageClock');BANK=me('Banking')
WIND=me('Focusing');LOCK=me('AimPilot');Q=me('Offset');FI=me('FlashAge');BOLT=me('LivePulse')
MUZZLE=m('TransformLocation',component('Tool','K2_GetComponentToWorld'),vector(23.54,0.,13.5))
SELF=call('ActorComponent.GetOwner',me('RigBody'))
TIP=me('Tip');LAST=me('LastTip');DIR=me('PulseDirection');SPEED=me('PulseSpeed')
HIT0=me('LastContact');UP=user('GetActorUpVector');PORT=user('GetActorRightVector')
SFX=BASE+'/Audio/Bastion/S_BS_'
def declare(p):
    cat='03   Crossfire'
    vars0(p,'Dormant Focusing AimPilot ArcBreak PreviousCue FromLeft HeavyHit LivePulse OnTarget FocusEnded TrailShown BrokenSeal BelowHalf SeenCue HasFired',cat,FLAG,False)
    vars0(p,'Discharges Confirmed Strikes NearHits Followups Volleys',cat,INT,0)
    vars0(p,'Integrity DamageClock StrikeAge ImpactAge FlashAge DownTime Delay LockAge CueLength FocusLevel HeldFocus SignalMix FireMix PulseAge PulseSpeed LaunchRange SealAge',cat)
    vars0(p,'PulseDirection LastTip Tip Launch LastContact ContactPoint MotionExit Committed PreviousAim',cat,VEC,None)
    vars0(p,'Intended',cat,BL.get_object_reference_type(u.Actor),None)
def count(key):
    return setattr0(key,plus(sattr(key),1))
def available():
    return all(AS.does_asset_exist(SFX+role+str(j))for role in ('Hostile','Friend')for j in (1,2))
def sound(att):
    if not available():return []
    def sample(role,j,gain):
        spread=plus(.972,mul(.044,m('Sin',plus(F,Q))))
        return g('PlaySoundAtLocation',ref(SFX+role+str(j)),me('Launch'),rot(),gain,spread,0.,ref(att))
    def pair(role,gain):
        return iff(eq(m('Percent_IntInt',me('Volleys'),2),0),sample(role,1,gain),sample(role,2,gain))
    return [iff(both(gt(minus(F,sattr('EvaVoiceClock')),.115),lt(me('Distance'),6880.)),
                  [setattr0('EvaVoiceClock',F),iff(A,pair('Friend',.226),pair('Hostile',.249))])]
def stop():
    return fn('StandDown',
        put('Focusing',False),put('FocusLevel',0.),put('AimPilot',False),
        put('MarkVisible',False),put('Attackable',False),put('Engaged',False),
        put('LivePulse',False),put('Followups',0),user('SetActorEnableCollision',False))
def volley(att):
    # A second packet follows the first impact. The head of each streak is
    # swept, so the separation and direction read the same at 30 and 60 Hz.
    return fn('CutLoose',
        put('Launch',MUZZLE),put('LastTip',me('Launch')),put('Tip',me('Launch')),
        put('PulseAge',0.),put('FlashAge',0.),
        put('LivePulse',True),put('OnTarget',LOCK),put('HasFired',True),
        put('Intended',K),put('PulseSpeed',choose(LOCK,9350.,18700.)),
        iff(WIND,[
            increment('Volleys'),count('EvaSalvos'),
            put('Focusing',False),put('FocusLevel',0.),put('Followups',m('SelectInt',0,1,LOCK)),
            put('Delay',plus(me('Period'),mul(.378,m('Sin',plus(F,Q))))),*sound(att)],
            [put('Followups',0),put('AimPilot',False)]),
        bind('delta',minus(me('Committed'),me('Launch'))),
        put('LaunchRange',vsize('delta')),put('PulseDirection',normalize('delta')),
        increment('Discharges'),put('AimPilot',False))
def trigger():
    # The two suits are both adrift. Blend a fraction of the target's observed
    # travel into the first packet. The follow-up tracks centre without lead.
    follow=unit(scale(minus(location(K),me('PreviousAim')),div(1.,peak(D,.006))),434.)
    ahead=plus(location(K),scale(follow,least(.15,div(vsize(minus(P,location(K))),45600.))))
    ready=both(inv(A),sattr('PilotInVacuum'),inv(sattr('BastionCrewed')),me('MarkVisible'),
        either(gt(W,1),gt(T,8.)),lt(me('Distance'),6870.),gt(me('Distance'),420.),
        gt(minus(F,sattr('EvaLockTime')),5.13),
        gt(minus(sattr('SequenceTime'),sattr('LastStrikeTime')),.368))
    # Lock is an observable cue, not a direct health timer. Until the release
    # the pilot can interrupt it by scoring a real contact on the firing suit.
    return fn('CoverFire',
        increment('Delay',mul(-1.,D)),
        iff(BOLT,user('SweepPulse')),
        iff(both(inv(BOLT),gt(me('Followups'),0),ge(FI,.146)),[
            iff(viable(K),[put('Committed',location(K)),user('CutLoose')],put('Followups',0))]),
        iff(both(inv(BOLT),eq(me('Followups'),0),gt(HIT,.397)),[
            iff(WIND,[
                increment('LockAge',D),put('FocusLevel',clamp(div(me('LockAge'),me('CueLength')))),
                iff(LOCK,[
                    iff(lt(me('FocusLevel'),.52),put('Committed',actorpos(U)))],
                    [put('Committed',ahead)]),
                iff(either(both(LOCK,sattr('BastionCrewed')),both(inv(LOCK),inv(viable(K)))),[
                    put('AimPilot',False),put('Focusing',False),put('FocusLevel',0.),put('Delay',.41)],
                    iff(ge(me('FocusLevel'),1.),user('CutLoose')))],
                iff(both(le(me('Delay'),0.),sattr('Alarm'),either(viable(K),ready)),[
                    put('AimPilot',ready),put('Focusing',True),put('LockAge',0.),put('FocusLevel',0.),
                    put('CueLength',choose(LOCK,.957,plus(.44,mul(.03,Q)))),
                    put('Committed',cvec(LOCK,actorpos(U),location(K))),
                    iff(LOCK,[setattr0('EvaLockTime',F),play('D17WindVac',.217,1.117)])]))]),
        put('PreviousAim',location(K)))
def sweep():
    foe=me('Intended')
    def land(spot):
        return [put('LivePulse',False),put('ImpactAge',0.),put('ContactPoint',spot),put('Tip',spot)]
    def score(target,damage):
        return [increment('Confirmed'),count('EvaCrossHits'),g('ApplyDamage',target,damage,pc(),SELF,'_')]
    # A friendly's geometry does not block the player. Red checks the nearest
    # point on the *unoccluded* part of the swept segment against that suit.
    # Blue's sweep contacts the same bone volumes as handheld and cannon shots.
    return fn('SweepPulse',
        put('LastTip',TIP),increment('PulseAge',D),
        put('Tip',plus(LAST,scale(DIR,mul(SPEED,D)))),
        bind('(test swept)',sysop('SphereTraceSingle',LAST,TIP,choose(me('OnTarget'),6.,8.5),
            q('TraceTypeQuery1'),False,'_',q('None'),True)),
        bind('(block overlap t0 span point impact norm surface phys who)',g('BreakHitResult','test')),
        iff('swept',[
            *land('impact'),
            iff(A,[
                iff(call('Actor.ActorHasTag','who',q('PS_EVAFoe')),score('who',.119))],
                iff(both(me('OnTarget'),m('EqualEqual_ObjectObject','who',U),inv(sattr('BastionCrewed')),
                         sattr('PilotInVacuum'),inv(sattr('Severed'))),[
                    increment('Confirmed'),count('EvaPilotHits'),setattr0('LastHostile',me('Launch')),
                    setattr0('ThreatTime',sattr('SequenceTime')),g('ApplyDamage',U,3.12,pc(),SELF,'_')]))]),
        iff(both(inv(A),inv(me('OnTarget')),viable(foe)),[
            bind('armature',location(foe)),
            bind('pass',m('FindClosestPointOnSegment','armature',LAST,TIP)),
            iff(lt(vsize(minus('pass','armature')),32.61),[*land('pass'),*score(foe,.208)])]),
        iff(either(ge(me('PulseAge'),1.548),
                  gt(vsize(minus(TIP,me('Launch'))),plus(me('LaunchRange'),860.))),put('LivePulse',False)))
def incoming():
    pilot=m('EqualEqual_ObjectObject','DamageCauser',U)
    half=mul(me('FullStrength'),.48)
    return ev('self.ReceiveAnyDamage',
        iff(both(me('Engaged'),inv(DN),gt('Damage',.001),either(inv(A),inv(pilot))),[
            put('PreviousCue',both(WIND,pilot)),put('DamageClock',0.),increment('Strikes'),
            iff(pilot,[count('EvaMarks')],put('LastContact',plus(P,scale(UP,24.)))),
            put('BelowHalf',le(H,half)),put('Integrity',peak(0.,minus(H,'Damage'))),
            put('ArcBreak',both(inv(me('BelowHalf')),le(H,half))),
            iff(either(pilot,me('ArcBreak'),ge(HIT,2.79)),[
                put('StrikeAge',0.),put('HeavyHit',either(me('ArcBreak'),gt('Damage',1.24))),
                put('FromLeft',lt(dot(minus(HIT0,P),PORT),0.)),
                put('MotionAxis',normalize(minus(P,actorpos('DamageCauser')))),
                iff(either(pilot,me('ArcBreak')),[
                    put('AimPilot',False),put('Focusing',False),put('FocusLevel',0.),
                    put('Followups',0),put('Delay',plus(.75,mul(.11,Q)))])]),
            iff(le(H,0.),[
                put('Dormant',True),put('DownTime',0.),user('StandDown'),
                put('MotionExit',plus(unit(me('Velocity'),271.),scale(me('MotionAxis'),167.),scale(UP,79.))),
                iff(A,count('EvaBlueDown'),count('EvaRedDown')),
                # The battery already owns one impact mix for all recipients.
                # Keep the tally but suppress the stacked suit-off calls.
                iff(pilot,[count('EvaPilotKills'),
                    iff(le('Damage',5.),quiet('D17Off3Vac','D17OffVac',.482,plus(.91,mul(.026,Q))))]),
                *(mat(k,'Power',0.)for k in ('FlightPack','Comms','Harness','Tool'))],
                iff(both(pilot,le('Damage',5.),me('ArcBreak')),quiet('D17Tear2Vac','D17TearVac',.523,1.07)))]))
def drift():
    t=me('DownTime')
    return fn('Untethered',
        increment('DownTime',D),
        user('K2_AddActorWorldOffset',scale(me('MotionExit'),D),False,False),
        user('K2_AddActorLocalRotation',rot(mul(-34.,D),mul(1.37,BANK,D),mul(2.41,BANK,D)),False,False),
        iff(ge(t,6.317),[user('SetActorHiddenInGame',True),user('SetActorTickEnabled',False),
                        call('ActorComponent.SetComponentTickEnabled',me('RigBody'),False)]))
def fx():
    a=me('ImpactAge');t=me('DownTime')
    # Store visible states; when inactive do not recreate MIDs or chase camera
    # transforms. Two flashes are spatially separate and last under .2 seconds.
    return fn('FlashAndTracer',
        increment('FlashAge',D),increment('StrikeAge',D),increment('DamageClock',D),increment('ImpactAge',D),
        # Even at 30 Hz a close hit can begin and end between two frames.
        # The short residual contracts into the actual end point.
        iff(either(BOLT,lt(a,.083),me('TrailShown')),[
            bind('tailFade',choose(BOLT,1.,minus(1.,ramp(a,.029,.083)))),
            bind('tail',minus(TIP,scale(DIR,mul('tailFade',least(vsize(minus(TIP,me('Launch'))),choose(me('OnTarget'),201.,312.)))))),
            put('TrailShown',gt('tailFade',.016)),
            *beam('Pulse','tail',TIP,choose(me('OnTarget'),6.32,4.62),mul(7.89,'tailFade'),me('TrailShown'))]),
        iff(either(WIND,me('SeenCue')),[
            *halo('Tell',MUZZLE,choose(LOCK,3.67,1.37),.169,plus(1.5,mul(6.61,me('FocusLevel'))),WIND),
            mat('Comms','Power',choose(DN,0.,plus(2.18,mul(5.82,me('FocusLevel'))))),
            put('SeenCue',WIND)]),
        iff(me('HasFired'),[
            *halo('Discharge',MUZZLE,2.61,ramp(FI,0.,.138,False),10.81,lt(FI,.138),.77,Q),
            iff(ge(FI,.138),put('HasFired',False))]),
        iff(either(lt(a,.213),lt(AGE,.213),me('BrokenSeal')),[
            bind('close',lt(AGE,a)),bind('age',least(a,AGE)),put('BrokenSeal',lt('age',.213)),
            *halo('Spark',cvec('close',HIT0,me('ContactPoint')),choose('close',3.21,1.85),
                  ramp('age',0.,.213,False),7.1,me('BrokenSeal'),.83,Q)]),
        iff(both(DN,inv(me('FocusEnded'))),[
            *halo('Leak',plus(P,scale(UP,19.)),3.71,ramp(t,0.,.847,False),1.19,lt(t,.847),.44,Q),
            iff(ge(t,.847),put('FocusEnded',True))]))
def graphs(att):return [stop(),volley(att),trigger(),sweep(),drift(),fx()]


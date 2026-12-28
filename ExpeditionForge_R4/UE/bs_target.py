"""World-space fire control. Acquisition is a narrow cone plus a direct trace.
Only hostile actors participate. Targets have to be present again on release.
The round never redirects to another actor once committed."""
from sector import *
import bastion_plan as plan
from ps_signalbank import clipkey,CUES,FAR
from story import ramp,lerp
FRIG=plan.FRIGATE;AUX=plan.OUTRIDER;SQ=plan.SQUAD
TARGET=me('Tracked');K=me('TrackClass');Q=me('ShotClass');C=me('Candidate')
EYE=sattr('BastionEye');AXIS=forward(sattr('BastionView'));D=me('StepSeconds')
CH=me('Winding');INFLIGHT=me('InTransit');STROKE=me('PressureAge');L=me('Elapsed')
TIP=me('Destination');W=sattr('RaidWave');POS=me('Epicentre');DELAY=me('ContactAge')
PILOT=g('GetPlayerCharacter',0)
def score(ref,kind,pt,gate,bias,key):
    v='toward'+key;d='len'+key;a='angle'+key;r='weight'+key
    return [bind(v,minus(pt,EYE)),bind(d,vsize(v)),bind(a,dot(AXIS,normalize(v))),
        bind(r,plus(a,bias)),
        iff(both(gt(d,2020.),gt(a,gate),gt(r,me('BestDot'))),[
            put('BestDot',r),put('Candidate',ref),put('CandidateType',kind),put('Cursor',pt)])]
def find():
    team=[]
    for j in range(1,8):
        k='mark'+str(j)
        target=sattr('Contact'+str(j))
        def at(n):return call(RAIDER+'.'+n,k)
        kind=2 if j<=3 else 5 if j==7 else m('SelectInt',4,2,eq(at('Design'),4))
        team += [iff(isvalid(target),[
            bind(k,cast(RAIDER,target)),iff(both(at('Targetable'),inv(at('Dormant')),eq(at('Squadron'),W)),[
                *score(target,kind,actorpos(target),.9967 if j<4 else .9961,0.,str(j))])])]
    return fn('SearchScope',
        put('CandidateType',0),put('BestDot',.94),put('Cursor',plus(EYE,scale(AXIS,12250.))),
        iff(both(sattr('VanguardOpen'),eq(W,sattr('VanguardWave')),isvalid(sattr('Vanguard'))),[
            *score(sattr('Vanguard'),1,sattr('VanguardHotspot'),.9831,.0011,'Boss')]),
        *team,
        bind('(query collided)',sysop('LineTraceSingle',EYE,plus(EYE,scale(AXIS,59980.)),q('TraceTypeQuery1'),False,'_',q('None'),True)),
        bind('(block pen alpha distance at spot n face surface other)',g('BreakHitResult','query')),
        iff(both('collided',isvalid('other')),[
            put('TraceKind',0),
            iff(call('Actor.ActorHasTag','other',q('PS_Raider')),[
                bind('raider',cast(RAIDER,'other')),bind('design',call(RAIDER+'.Design','raider')),
                put('TraceKind',m('SelectInt','design',2,ge('design',4)))]),
            iff(call('Actor.ActorHasTag','other',q('PS_Vanguard')),put('TraceKind',1)),
            iff(call('Actor.ActorHasTag','other',q('PS_EVAFoe')),put('TraceKind',3)),
            iff(call('Actor.ActorHasTag','other',q('PS_Outrider')),[
                bind('wing',cast(AUX,'other')),
                iff(inv(call(AUX+'.Relief','wing')),put('TraceKind',m('SelectInt',6,7,call(AUX+'.Capital','wing'))))]),
            iff(both(gt(me('TraceKind'),0),gt('distance',1586.)),[
                put('CandidateType',me('TraceKind')),put('Candidate','other'),put('Cursor','spot')],
                iff(lt('distance',vsize(minus(me('Cursor'),EYE))),put('CandidateType',0)))]),
        # A gunner looking through tower struts cannot score a magnetic lock.
        iff(gt(me('CandidateType'),0),[
            bind('(ray occluded)',sysop('LineTraceSingle',plus(EYE,scale(AXIS,88.)),me('Cursor'),q('TraceTypeQuery1'),False,'_',q('None'),True)),
            bind('(h p t d x y v norm mat object)',g('BreakHitResult','ray')),
            iff(both('occluded',inv(m('EqualEqual_ObjectObject','object',C))),put('CandidateType',0))]))
def eligibility():
    return fn('UpdateTrack',
        put('ValidLock',False),
        iff(isvalid(TARGET),[
            iff(eq(K,1),[bind('cap',cast(FRIG,TARGET)),put('ValidLock',call(FRIG+'.Attackable','cap'))]),
            iff(ist(K,[2,4,5]),[bind('drone',cast(RAIDER,TARGET)),
                put('ValidLock',both(call(RAIDER+'.Targetable','drone'),inv(call(RAIDER+'.Dormant','drone')),eq(call(RAIDER+'.Squadron','drone'),W)))]),
            iff(eq(K,3),[bind('unit',cast(SQ,TARGET)),put('ValidLock',call(SQ+'.Attackable','unit'))]) if AS.does_asset_exist(SQ)else '',
            iff(ist(K,[6,7]),[bind('wing',cast(AUX,TARGET)),put('ValidLock',both(call(AUX+'.Attackable','wing'),inv(call(AUX+'.Dormant','wing'))))]),
            iff(me('ValidLock'),[
                put('Cursor',plus(actorpos(TARGET),me('HitOffset'))),
                iff(eq(K,1),put('Cursor',sattr('VanguardHotspot'))),
                bind('(r pitch yaw)',m('BreakRotator',m('FindLookAtRotation',vector(*plan.PIVOT),me('Cursor')))),
                # Traverse stops apply to the gun, not to a round already in flight.
                iff(both(inv(INFLIGHT),either(gt(ab('pitch'),24.7),gt(ab('yaw'),55.75),lt(vsize(minus(me('Cursor'),EYE)),1520.))),put('ValidLock',False))])]))
def ticklock():
    return fn('TargetDesignator',
        iff(either(CH,INFLIGHT),[
            user('UpdateTrack'),put('CandidateType',K)],
            iff(both(sattr('BastionCrewed'),sattr('BastionPermit'),ist(W,[1,2,3]),gt(me('Remaining'),0)),user('SearchScope'),
                put('CandidateType',0))),
        setattr0('BastionTracked',gt(me('CandidateType'),0)),
        setattr0('BastionClass',me('CandidateType')),setattr0('BastionMark',me('Cursor')),
        setattr0('BastionDistance',vsize(minus(me('Cursor'),EYE))))
def hit(ref,kind,point,amount,local,score,allow=None):
    def get0(n):return call(kind+'.'+n,local)
    hitkey='StrikePosition'if kind==AUX else 'LastContact'
    return [bind(local,cast(kind,ref)),
        iff(both(inv(get0('Dormant')),allow if allow else True),[
            seton(kind,local,hitkey,point),
            g('ApplyDamage',ref,amount,pc(),PILOT,'_'),
            iff(get0('Dormant'),[increment('ImpactTally'),increment('Points'),increment(score)])])]
def troops():
    hits=[]
    if not AS.does_asset_exist(SQ):return fn('Shrapnel',put('SquadHits',0))
    for i in range(1,9):
        k='red'+str(i);a=sattr('EvaRed'+str(i))
        hits.append(iff(isvalid(a),[
            bind(k,cast(SQ,a)),
            iff(both(call(SQ+'.Attackable',k),inv(call(SQ+'.Dormant',k)),
                either(both(me('ValidLock'),m('EqualEqual_ObjectObject',a,TARGET)),le(vsize(minus(POS,actorpos(a))),me('InfantryRadius')))),[
                seton(SQ,k,'LastContact',actorpos(a)),
                g('ApplyDamage',a,8.4,pc(),PILOT,'_'),
                iff(call(SQ+'.Dormant',k),[increment('ImpactTally'),increment('Points'),increment('SquadHits')])])]))
    return fn('Shrapnel',put('InfantryRadius',choose(eq(Q,3),1540.,choose(eq(Q,1),3210.,2060.))),*hits)
def collar():
    transport=sattr('Vanguard')
    return fn('RunningGear',
        iff(both(isvalid(transport),sattr('VanguardOpen'),eq(W,sattr('VanguardWave'))),[
            iff(either(m('EqualEqual_ObjectObject',transport,TARGET),lt(vsize(minus(POS,sattr('VanguardHotspot'))),1726.)),
                hit(transport,FRIG,sattr('VanguardHotspot'),121.,'magazine','FlagHits'))]),
        iff(both(ist(Q,[6,7]),isvalid(TARGET),me('ValidLock')),
            hit(TARGET,AUX,TIP,83.,'back','AuxHits',inv(call(AUX+'.Relief','back')))))
def group():
    rows=[]
    for i in range(1,8):
        a=sattr('Contact'+str(i));k='drone'+str(i)
        def get0(n):return call(RAIDER+'.'+n,k)
        rows += [iff(isvalid(a),[
            bind(k,cast(RAIDER,a)),
            iff(both(eq(get0('Squadron'),W),get0('Targetable'),inv(get0('Dormant')),
                     either(lt(get0('Design'),4),both(eq(Q,5),inv(me('Overload')),eq(get0('Design'),5))),
                     either(both(me('ValidLock'),m('EqualEqual_ObjectObject',a,TARGET)),lt(vsize(minus(POS,actorpos(a))),me('Radius')))),[
                seton(RAIDER,k,'LastContact',actorpos(a)),g('ApplyDamage',a,99.,pc(),PILOT,'_'),
                iff(get0('Dormant'),[increment('ImpactTally'),increment('Points'),iff(eq(get0('Design'),5),increment('CoreHits'),increment('MachineHits'))])])])]
    return fn('SplashGroup',put('Radius',choose(eq(Q,1),plan.CONVOY_RADIUS,choose(ist(Q,[4,5,6]),3560.,2540.))),*rows)
def surge():
    links=[]
    for j in range(3):
        a=sattr('Contact'+str(j+4));k='feed'+str(j);trigger='Relayed'+str(j);pt='Jumper'+str(j)
        tm=.097+.163*j
        links += [iff(both(ge(DELAY,tm),inv(me(trigger)),isvalid(a)),[
            put(trigger,True),bind(k,cast(RAIDER,a)),
            iff(both(eq(call(RAIDER+'.Design',k),4),call(RAIDER+'.Targetable',k),inv(call(RAIDER+'.Dormant',k))),[
                put(pt,actorpos(a)),seton(RAIDER,k,'LastContact',actorpos(a)),
                g('ApplyDamage',a,81.,pc(),PILOT,'_'),
                g('PlaySoundAtLocation',ref(clipkey('Surge')),me(pt),rot(),CUES['Surge']['gain'],.873+.148*j,0.,ref(FAR)),
                iff(call(RAIDER+'.Dormant',k),[increment('ImpactTally'),increment('Points'),increment('NodeHits')])])])]
    return fn('Waveguide',*links)
def burst():
    return fn('Terminus',
        put('InTransit',False),put('ContactAge',0.),put('ImpactTally',0),
        put('Epicentre',TIP),put('Overload',False),put('CoreShot',False),
        *(put('Relayed'+str(i),False)for i in range(3)),
        *(put('Jumper'+str(i),TIP)for i in range(3)),
        iff(both(isvalid(TARGET),me('ValidLock'),eq(Q,1)),put('Epicentre',actorpos(TARGET))),
        iff(both(ist(Q,[4,5]),eq(W,3)),[
            put('Overload',lt(sattr('NodeLoss'),3)),put('CoreShot',both(eq(Q,5),ge(sattr('NodeLoss'),3)))]),
        user('RunningGear'),user('Shrapnel'),user('SplashGroup'),
        increment('Strikes'),user('ReportShock'))
def funcs():return [find(),eligibility(),ticklock(),troops(),collar(),group(),surge(),burst()]

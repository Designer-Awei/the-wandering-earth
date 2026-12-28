"""Real-time 3D attack runs. Motion, committed shot, occlusion and hit
reactions are native Blueprint graphs. The controller never chooses a victim.
"""
from story import curve,ramp,lerp
from rv_fx import *
import rv_plan
import orbit_armor as armor
import fleet_audio as audio
D=me('StepSeconds');T=me('Elapsed')
P=actorpos();U=me('Unit');LOC=me('Destination');MD=me('Design')
SLOT=me('WingSlot');ROOT=me('Origin');FOC=me('Focusing')
CAP=ge(MD,4);CORE=eq(MD,5);NODEPART=eq(MD,4)
LOST=me('Dormant');LIVE=me('Deployed');RDY=me('Targetable')
FIRE=me('ShotLive');LIFE=me('Integrity');SECS=me('DownTime')
START=me('AttackOrigin');FOCUS=me('FocusLevel');DIST=me('Distance')
SHIELD=me('BlockedCore');FOIL=me('Frame');POS0=me('PathPoint')
DAMAGE=me('DamageClock');FLASH=me('FlashAge')
CAM=cam();AGE=sattr('RaidAge');WAVE=sattr('RaidWave')
SELF=call('ActorComponent.GetOwner',me('Frame'))
VARIANT={1:'RVNeedle',2:'RVPiercer',3:'RVHook',4:'RVCoil',5:'RVHeart'}
FX={'Ignition':'Flash','Scarring':'Sparks','Scatter':'Sparks','Warning':'Flash','Bloom':'Flash','Ember':'Outgas','Booster':'Flash'}
def shift(t):
    return scale(vector(24680.,4210.,6235.),minus(1.,ramp(t,0.,5.61)))
def record(p):
    name='01   Formation'
    vars0(p,'BeforeStrike',name)
    vars0(p,'Design Squadron WingSlot',name,INT,0,True)
    vars0(p,'InitialBearing TravelSpan',name,VEC,None,True)
    vars0(p,'StartDelay PathOffset AngularRate FullStrength Force WarningTime Period',name,REAL,0.,True)
    name='02   Interception'
    p['RouteNode']=(sceneclass(NODE),None,name)
    p['Unit']=(BL.get_object_reference_type(u.Character),None,name)
    vars0(p,'HeavyContact Deployed Targetable Dormant MarkVisible ClearSight Focusing ArcBreak PreviousCue ShotLive Touched Deflected BlockedCore ArmorCrack Exhausting PassedRotor',name,FLAG,False)
    vars0(p,'Confirmed Discharges Strikes Glances',name,INT,0)
    vars0(p,'Origin AttackOrigin Destination LastTarget PathPoint LastContact LockPoint Erupt Direction Missile Tip Scorch Separation Toss Lash',name,VEC,None)
    vars0(p,'StepSeconds Elapsed SlideAge DownTime Shock Integrity ForceRatio Delay LockTime FocusLevel Distance RangeFocus DamageClock FlashAge MarkAge LaunchAge ImpactAge EvadeTime Thrust BarrelLength ShotSpeed GlanceAge SlipRate ArmorAge',name)
    for suffix in ('L','R'):
        vars0(p,'DartLive'+suffix,name,FLAG,False)
        vars0(p,'DartTip'+suffix+' DartVector'+suffix,name,VEC,None)
    return p
def config(b):
    # Colliders cover the equipment bay and drive pods. The shape is set per
    # model at activation. Static geometry outside these volumes is grazable.
    o=prop(b,'Frame','RVNeedle');props(o,cast_hidden_shadow=False)
    for k in ('LaunchBody','Port','Starboard'):
        hit=sub(b,k,u.BoxComponent)
        hit.set_box_extent(V(46.,32.,26.),False)
        hit.set_collision_profile_name('BlockAllDynamic')
        props(hit,can_ever_affect_navigation=False,hidden_in_game=True,generate_overlap_events=False)
    for k,v0 in FX.items():flare(b,k,v0)
    for k in ('Trace','LockRay','FlankL','FlankR'):flare(b,k,mesh0='Filament')
    for i,k in enumerate(('RVFoil','RVBurntPod','RVFoil')):flare(b,'Part'+str(i),mesh0=k)
    flare(b,'Swarf',mesh0='RVCinders')
    flare(b,'Corona','Shear')
    gleam(b,'HeatLamp',(1.,.246,.05),964.)
def install():
    def bounds(name,extent,offset):
        return [call('BoxComponent.SetBoxExtent',me(name),vector(*extent),False),move(name,vector(*offset))]
    def model(j,x,y,z,wx,wy,wz,dx,dy,dz,span):
        return iff(eq(MD,j),[mesh('Frame',VARIANT[j]),put('BarrelLength',float(span)),
            *bounds('LaunchBody',(x,y,z),(0.,0.,0.)),
            *bounds('Port',(wx,wy,wz),(dx,-dy,dz)),
            *bounds('Starboard',(wx,wy,wz),(dx,dy,dz))])
    return ev('self.ReceiveBeginPlay',*routequery(),
        put('Origin',P),put('Unit',g('GetPlayerCharacter',0)),
        iff(CAP,put('FullStrength',choose(CORE,armor.REACTOR,armor.FEED))),
        put('Integrity',me('FullStrength')),put('Targetable',False),
        put('FlashAge',10.),put('DamageClock',10.),put('GlanceAge',9.),put('ImpactAge',10.),
        # The arriving strike group can already see the preceding fight.
        # It arms during ingress, with a readable lock before each first volley.
        put('Delay',choose(eq(me('Squadron'),1),
            plus(.982,mul(.139,m('Conv_IntToDouble',SLOT)),mul(.078,me('PathOffset'))),
            plus(.091,mul(.051,m('Conv_IntToDouble',SLOT)),mul(.061,me('PathOffset'))))),
        put('ShotSpeed',choose(CORE,18940.,choose(eq(MD,2),10284.,12731.))),
        model(1,136.,72.,47.,112.,49.,38.,-11.,110.,2.,154.),
        model(2,208.,91.,106.,196.,67.,91.,-13.,146.,-3.,219.),
        model(3,182.,77.,53.,125.,71.,49.,-29.,131.,14.,191.),
        model(4,141.,262.,261.,129.,31.,134.,11.,271.,5.,206.),
        model(5,266.,427.,424.,158.,41.,202.,13.,431.,8.,326.),
        tint('Frame',vector(1.,.037,.009)),mat('Frame','Power',7.12),
        *[tint(k,vector(1.,.203,.033)if k not in ('LockRay','Warning')else vector(1.,.047,.009))for k in [*FX,'Trace','LockRay','FlankL','FlankR']],
        tint('Swarf',vector(1.,.233,.042)),tint('Corona',vector(.21,.581,1.)),
        tint('Ember',vector(1.,.839,.716)),user('SetActorHiddenInGame',True),user('SetActorEnableCollision',False))
def deployment():
    return fn('CloseFormation',
        put('Deployed',True),user('SetActorHiddenInGame',False),
        *(iff(eq(SLOT,i),setattr0('Contact'+str(i),SELF))for i in range(1,8)),
        put('LastTarget',actorpos(U)),put('PathPoint',me('InitialBearing')),
        put('Elapsed',0.),put('DownTime',0.),
        iff(CAP,put('Delay',1.134)))
def trajectory():
    a=me('SlideAge')
    def swing(sp,phase,amt):
        return mul(amt,m('Sin',plus(mul(a,sp),phase)))
    alpha=ramp(T,0.,2.176)
    return fn('AttackRun',
        put('SlideAge',plus(mul(T,me('AngularRate')),me('PathOffset'))),
        bind('leap',alpha),
        bind('(rx ry rz)',m('BreakVector',me('TravelSpan'))),
        # Each axis has a distinct frequency. A hard push follows a scored hit,
        # then the frame recovers to its orbital arc under a damped roll.
        bind('arc',plus(ROOT,vector(swing(.902,1.23,'rx'),swing(1.107,.288,'ry'),swing(1.453,1.703,'rz')))),
        bind('(ax ay az)',m('BreakVector',LOC)),
        bind('drift',vector(clamp(mul(.322,minus('ax',3150.)),-314.,2744.),
                            clamp(mul(.58,'ay'),-3830.,4180.),clamp(mul(.481,minus('az',300.)),-3617.,3450.))),
        bind('corridor',plus('arc','drift')),
        bind('avoid',minus('corridor',LOC)),
        bind('nearby',clamp(div(minus(1485.,vsize('avoid')),1485.))),
        bind('clearance',scale(normalize('avoid'),mul('nearby',1059.))),
        bind('catchup',plus('corridor','clearance',scale(me('Lash'),me('EvadeTime')))),
        sm('EvadeTime',0.,1.362,True),
        # Escorts fan out on both sides of the boarding frigate. Each is
        # independently hittable. There is a finite convoy salvo window,
        # followed by a free intercept even if the frigate survives.
        bind('convoy',both(le(WAVE,2),eq(WAVE,sattr('VanguardWave')),either(sattr('VanguardOpen'),sattr('VanguardWreck')),lt(AGE,19.1),le(SLOT,5))),
        bind('lane',cvec(eq(SLOT,1),vector(-2230.,1123.,606.),cvec(eq(SLOT,2),vector(-1647.,-1592.,-733.),
            cvec(eq(SLOT,3),vector(-836.,1788.,1328.),cvec(eq(SLOT,4),vector(-904.,-1875.,1153.),vector(-2273.,122.,-1421.)))))),
        bind('screen',plus(sattr('VanguardSpot'),'lane',scale(minus('arc',ROOT),.202))),
        bind('cover',mul(select('convoy'),minus(1.,ramp(AGE,13.27,19.1)),minus(1.,ramp(minus(AGE,sattr('VanguardAge')),.08,2.16)))),
        put('PathPoint',lerp(me('InitialBearing'),lerp('catchup','screen','cover'),'leap')),
        bind('pitch',m('FindLookAtRotation',POS0,LOC)),
        bind('pose',compose('pitch',rot(plus(swing(1.149,.567,5.361),mul(me('Shock'),16.)),
                    mul(swing(1.81,.123,11.82),minus(1.,FOCUS)),plus(swing(1.146,1.538,21.3),mul(21.,me('Shock')))))),
        user('K2_SetActorLocationAndRotation',POS0,'pose',False,False),
        put('Thrust',plus(1.3,mul(2.36,minus(1.,'leap')),swing(2.135,1.3,.267))))
def manifold():
    return fn('PowerTrain',
        put('BlockedCore',both(CORE,lt(sattr('NodeLoss'),3))),
        put('PathPoint',plus(ROOT,shift(AGE))),
        bind('speed',choose(CORE,choose(SHIELD,21.,-66.),39.)),
        user('K2_SetActorLocationAndRotation',POS0,rot(0.,180.,mul('speed',T)),False,False))
def position():
    return fn('ReadSignature',
        put('Destination',actorpos(U)),
        iff(CAP,user('PowerTrain'),user('AttackRun')),
        put('Distance',vsize(minus(P,LOC))),
        put('ForceRatio',plus(.26,mul(.74,ramp(DIST,14770.,940.,False)))),
        put('AttackOrigin',plus(P,scale(user('GetActorForwardVector'),me('BarrelLength')))),
        iff(both(inv(RDY),ge(T,choose(CAP,4.88,.873))),[
            put('Targetable',True),user('SetActorEnableCollision',True),put('MarkAge',.48)]),
        increment('MarkAge',D),
        iff(both(RDY,ge(me('MarkAge'),.074)),[
            put('MarkAge',0.),
            bind('(query found)',sysop('LineTraceSingle',P,CAM,q('TraceTypeQuery1'),False,'_',q('None'),True)),
            bind('(blocking initial time span loc target normal face field owner)',g('BreakHitResult','query')),
            put('MarkVisible',either(inv('found'),m('EqualEqual_ObjectObject','owner',U))),
            bind('(test hit)',sysop('LineTraceSingle',START,LOC,q('TraceTypeQuery1'),False,'_',q('None'),True)),
            bind('(bound touching fraction length centre spot norm surface phys touched)',g('BreakHitResult','test')),
            put('ClearSight',either(inv('hit'),m('EqualEqual_ObjectObject','touched',U)))]))

def fire():
    return fn('Discharge',
        put('Erupt',START),put('Missile',START),put('Tip',START),put('LaunchAge',0.),
        put('Direction',normalize(minus(me('LockPoint'),START))),
        put('ShotLive',True),put('FlashAge',0.),put('Focusing',False),put('FocusLevel',0.),
        put('Delay',me('Period')),increment('Discharges'),
        setattr0('LastStrikeTime',sattr('SequenceTime')),setattr0('LastShooter',SLOT),
        setattr0('LastHostile',START),setattr0('ThreatTime',sattr('SequenceTime')),
        iff(eq(m('Percent_IntInt',me('Discharges'),2),0),
            quiet('RaiderV1','IonV3',mul(.469,me('ForceRatio')),choose(CORE,.762,1.025)),
            quiet('RaiderV2','IonV3',mul(.382,me('ForceRatio')),choose(CORE,.718,.913))))
def aim():
    # The flight computer predicts part of the pilot's speed. Commitment
    # precedes impact by half a second even when on top of the target.
    return fn('TakeBearing',
        bind('valid',both(RDY,inv(NODEPART),inv(LOST),sattr('Alarm'),gt(T,choose(CAP,5.438,choose(eq(me('Squadron'),1),2.025,1.178))),
                  me('ClearSight'),lt(me('Shock'),.188),lt(DIST,23850.))),
        iff('valid',[
            increment('Delay',mul(-1.,D)),
            iff(FOC,[
                increment('LockTime',D),put('FocusLevel',clamp(div(me('LockTime'),me('WarningTime')))),
                iff(lt(FOCUS,.56),[
                    bind('speed',unit(scale(minus(LOC,me('LastTarget')),div(1.,peak(D,.005))),837.)),
                    bind('advance',clamp(mul(.532,plus(div(DIST,me('ShotSpeed')),mul(.4,me('WarningTime')))),.094,.573)),
                    put('LockPoint',plus(LOC,scale('speed','advance')))]),
                iff(ge(FOCUS,1.),user('Discharge'))
            ],iff(both(le(me('Delay'),0.),inv(FIRE),
                    gt(minus(sattr('SequenceTime'),sattr('LastStrikeTime')),.173)),[
                put('LockPoint',LOC),put('Focusing',True),put('FocusLevel',0.),put('LockTime',0.),
                iff(CORE,play('D17WindVac',.471,.612),play('D17WindVac',mul(.231,me('ForceRatio')),plus(.872,mul(.043,me('PathOffset'))))) ]))],
            [iff(FOC,put('Delay',.688)),put('Focusing',False),put('FocusLevel',0.)]),
        put('LastTarget',LOC))
def shot():
    tip=me('Tip')
    return fn('Interception',
        increment('LaunchAge',D),put('Missile',tip),
        put('Tip',plus(tip,scale(me('Direction'),mul(me('ShotSpeed'),D)))),
        bind('(trace hit)',sysop('SphereTraceSingle',me('Missile'),tip,choose(CORE,41.,choose(eq(MD,2),24.,11.)),
            q('TraceTypeQuery1'),False,'_',q('None'),True)),
        bind('(solid start t span contact spot normal face material touched)',g('BreakHitResult','trace')),
        iff('hit',[
            put('ShotLive',False),put('Scorch','spot'),put('ImpactAge',0.),
            iff(m('EqualEqual_ObjectObject','touched',U),[
                increment('Confirmed'),put('Touched',True),
                g('ApplyDamage','touched',me('Force'),pc(),SELF,'_')
            ],put('Touched',False))
        ],[
            bind('dot0',dot(me('Direction'),minus(LOC,me('Missile')))),
            bind('gap',dot(me('Direction'),minus(LOC,tip))),
            iff(both(ge('dot0',0.),lt('gap',0.),lt(vsize(minus(LOC,tip)),1016.)),[
                increment('Glances'),
                bind('nearest',plus(me('Missile'),scale(me('Direction'),'dot0'))),
                audio.played('Shear','nearest',choose(CORE,.742,plus(.962,mul(.086,m('Sin',T)))),choose(CORE,1.13,.84),audio.NEAR)]),
            iff(ge(me('LaunchAge'),2.623),put('ShotLive',False))]))
def companion():
    def port(k,side,start,aim0,rise):
        active=me('DartLive'+k);tip=me('DartTip'+k);bearing=me('DartVector'+k)
        lo=choose(CORE,start*2.62,start)
        wp=plus(START,scale(user('GetActorRightVector'),mul(side,choose(CORE,268.,choose(eq(MD,2),121.,91.)))))
        mark=plus(me('LockPoint'),scale(user('GetActorRightVector'),mul(aim0,choose(CORE,193.,89.))),
                  scale(user('GetActorUpVector'),mul(rise,m('Sin',plus(T,me('PathOffset'))))))
        bolt='Flank'+k
        lead=least(plus(28.,mul(me('ShotSpeed'),peak(0.,minus(FLASH,lo)))),choose(CORE,486.,226.))
        def p(s):return k+'Foil'+s
        return fn('Volley'+k,
            iff(both(lt(minus(FLASH,D),lo),ge(FLASH,lo),lt(FLASH,1.28),inv(LOST)),[
                put('DartLive'+k,True),put('DartTip'+k,wp),
                put('DartVector'+k,normalize(minus(mark,wp))),increment('Discharges'),
                quiet('RaiderV2' if side<0. else 'RaiderV1','IonV3',mul(.198,me('ForceRatio')),choose(CORE,.744,.935 if side<0. else 1.085))]),
            iff(active,[
                bind('stepTo',plus(tip,scale(bearing,mul(me('ShotSpeed'),1.081,D)))),
                bind('(path covered)',sysop('SphereTraceSingle',tip,'stepTo',choose(CORE,25.,9.),
                    q('TraceTypeQuery1'),False,'_',q('None'),True)),
                bind('(solid start fraction length loc contact normal face material target)',g('BreakHitResult','path')),
                iff('covered',[
                    put('DartLive'+k,False),put('Scorch','contact'),put('ImpactAge',0.),
                    put('Touched',m('EqualEqual_ObjectObject','target',U)),
                    iff(me('Touched'),[increment('Confirmed'),g('ApplyDamage','target',mul(.623,me('Force')),pc(),SELF,'_')])],
                    [put('DartTip'+k,'stepTo'),
                     iff(gt(FLASH,2.56),put('DartLive'+k,False))])]),
            *beam(bolt,minus(tip,scale(bearing,lead)),tip,choose(CORE,11.,4.38),12.18,active))
    return [port('L',-1.,.103,.81,76.),port('R',1.,.231,-1.02,95.)]
def livefx():
    threat=both(FOC,gt(FOCUS,.08))
    bore=choose(CORE,18.42,choose(eq(MD,2),8.16,6.6))
    return fn('VectorDisplay',
        bind('heat',choose(CORE,4.42,choose(eq(MD,2),2.47,1.91))),
        # The bright segment advances with the actual swept projectile.
        bind('lead',least(mul(me('LaunchAge'),me('ShotSpeed')),choose(CORE,634.,283.))),
        bind('tail',minus(me('Tip'),scale(me('Direction'),'lead'))),
        *beam('Trace','tail',me('Tip'),bore,choose(CORE,28.,16.),FIRE),
        *beam('LockRay',START,lerp(START,me('LockPoint'),mix(.138,.884,FOCUS)),choose(CORE,3.2,1.56),plus(.83,mul(1.971,FOCUS)),threat),
        *halo('Warning',START,mul('heat',plus(.62,mul(1.162,FOCUS))),.117,plus(1.2,mul(6.8,FOCUS)),threat),
        *halo('Ignition',me('Erupt'),mul(1.61,'heat'),clamp(div(FLASH,.173)),12.61,lt(FLASH,.173)),
        *halo('Scatter',me('Scorch'),2.879,clamp(div(me('ImpactAge'),.342)),6.173,both(lt(me('ImpactAge'),.342),inv(me('Touched')))),
        bind('tailpipe',minus(P,scale(user('GetActorForwardVector'),mul(me('BarrelLength'),1.193)))),
        *halo('Booster','tailpipe',mul(1.78,me('Thrust')),.176,4.24,both(inv(CAP),inv(LOST)),.651),
        *halo('Corona',plus(P,scale(user('GetActorForwardVector'),427.)),19.4,
            ramp(me('GlanceAge'),0.,.506,False),3.765,both(CORE,SHIELD,lt(me('GlanceAge'),.5)),.94),
        *halo('Scarring',me('LastContact'),mul('heat',1.284),clamp(div(DAMAGE,.35)),7.21,lt(DAMAGE,.35)),
        mat('Frame','Power',plus(choose(CAP,9.6,6.35),mul(31.,me('Shock')),mul(11.2,FOCUS))),
        iff(SHIELD,tint('Frame',vector(.342,.467,1.)),tint('Frame',vector(1.,.076,.018))),
        intensity('HeatLamp',plus(mul(FOCUS,131.),mul(me('Shock'),435.))))
def fracturecue():
    k=m('Percent_IntInt',SLOT,3)
    def p(i):
        return quiet('D17Tear'+(str(i)if i>1 else '')+'Vac','D17TearVac',.58,1.02)
    return iff(eq(k,0),p(1),iff(eq(k,1),p(2),p(3)))
def hit():
    return ev('self.ReceiveAnyDamage',
        iff(both(RDY,inv(LOST),LIVE,gt('Damage',0.)),[
            put('HeavyContact',ge('Damage',20.)),put('DamageClock',0.),put('PreviousCue',False),put('ArcBreak',False),
            iff(both(CORE,lt(sattr('NodeLoss'),3)),[
                put('BlockedCore',True),put('GlanceAge',0.),put('Shock',.14),
                quiet('ShieldHit','D17Contact1Vac',.386,.894)],
            [put('BlockedCore',False),put('Shock',choose(CAP,.19,.417)),
                increment('Strikes'),*armor.apply(CAP),
                iff(both(inv(CORE),me('ArcBreak'),gt(LIFE,0.)),fracturecue()),
                iff(both(inv(CAP),FOC),[
                    put('PreviousCue',True),put('Focusing',False),put('LockTime',0.),put('FocusLevel',0.),put('Delay',1.08)]),
                iff(both(inv(CAP),gt(LIFE,0.)),[
                    put('Lash',scale(normalize(minus(P,me('LastContact'))),choose(me('ArcBreak'),259.,87.))),
                    put('EvadeTime',1.)]),
                iff(le(LIFE,0.),user('HullBreach'))])]))
def offline():
    return fn('HullBreach',
        put('Dormant',True),put('MarkVisible',False),put('Targetable',False),put('Focusing',False),
        put('FocusLevel',0.),put('DownTime',0.),put('Toss',scale(normalize(minus(P,LOC)),361.)),
        user('SetActorEnableCollision',False),put('Separation',P),
        *(visible(k,False)for k in ['Warning','LockRay','Ignition','Booster','FlankL','FlankR']),
        setattr0('Losses',plus(sattr('Losses'),1)),setattr0('WaveKills',plus(sattr('WaveKills'),1)),
        iff(NODEPART,[setattr0('NodeLoss',plus(sattr('NodeLoss'),1)),quiet('ShieldBreak','Shell',choose(me('HeavyContact'),.166,.564),.957)],
            iff(CORE,[setattr0('Severed',True),quiet('CoreBreak','Shell',choose(me('HeavyContact'),.156,.673),.962)],quiet('HullShock','Shell',choose(me('HeavyContact'),.089,.427),plus(.867,mul(.039,me('PathOffset')))))))
def debris():
    # World-space fragments inherit the velocity and continue past the short
    # pressure flash. The rotating shards and the hot tips are separate.
    spin=me('PathOffset')
    bits=[]
    for j,(dp,spin0,base)in enumerate([
        ((-158.,364.,167.),(71.,-29.,45.),.773),((37.,-139.,274.),(-18.,63.,-53.),.952),
        ((46.,-241.,-96.),(42.,-57.,127.),1.08)]):
        k='Part'+str(j);v='off'+str(j);scale0='scale'+str(j)
        rate=mul(.914,me('PathOffset'))
        bits.extend([visible(k,'ends'),iff('ends',[
            bind(v,plus('cloud',scale(vector(*dp),mul(SECS,'radius',plus(.89,mul(.21,m('Sin',rate))))))),
            bind(scale0,mul(base,'radius')),
            at(k,v,rot(*(plus(mul(SECS,r),'radians')for r in spin0)),True),
            mot(k,vector(scale0,scale0,scale0))])])
    return fn('ExposeInnerHull',
        bind('ripple',both(NODEPART,lt(SECS,.867))),
        bind('radius',choose(CAP,3.616,choose(eq(MD,2),1.388,1.))),
        bind('amount',plus(.19,mul(SECS,6.74))),
        bind('breaking',mul('radius','amount')),
        bind('radians',mul(spin,83.527)),
        bind('velocity',scale(me('Toss'),mul(SECS,.644))),
        bind('cloud',plus(me('Separation'),'velocity')),
        visible('Swarf',lt(SECS,.938)),
        iff(lt(SECS,.938),[
            at('Swarf','cloud',rot(mul(spin,12.7),'radians',mul(spin,31.6)),True),
            mot('Swarf',vector('breaking','breaking',mul(.61,'breaking'))),
            mat('Swarf','Power',mul(7.118,minus(1.,ramp(SECS,.217,.931))))]),
        *halo('Corona',me('Separation'),mix(8.,25.,ramp(SECS,0.,.87,False)),ramp(SECS,0.,.873,False),3.121,'ripple'),
        bind('ends',lt(SECS,3.821)),*bits)
def breakup():
    return fn('Decompress',
        increment('DownTime',D),user('ExposeInnerHull'),put('ShotLive',False),visible('Trace',False),visible('Scatter',False),visible('Scarring',False),
        iff(inv(CAP),[
            user('K2_AddActorWorldOffset',scale(me('Toss'),mul(D,m('Exp',mul(-.397,SECS)))),False,False),
            user('K2_AddActorLocalRotation',rot(mul(D,16.),mul(D,21.),mul(D,61.)),False,False)]),
        bind('power',choose(CORE,5.82,choose(CAP,2.33,1.))),
        bind('phase',ramp(SECS,0.,.898,False)),
        bind('echo',ramp(SECS,.13,1.642,False)),
        *halo('Bloom',me('Separation'),mul('power',plus(5.13,mul(6.1,'phase'))),'phase',10.24,lt('phase',.994)),
        *halo('Ember',P,mul('power',plus(8.37,mul(6.36,'echo'))),'echo',3.45,both(gt(SECS,.13),lt('echo',.994)),1.03,mul(me('PathOffset'),205.4)),
        *halo('Scarring',me('LastContact'),mul('power',9.378),ramp(SECS,0.,1.394,False),9.81,lt(SECS,1.394)),
        mat('Frame','Power',.013),
        intensity('HeatLamp',mul(3684.,minus(1.,ramp(SECS,.033,.655)))),
        iff(ge(SECS,.292),visible('Frame',False)),
        iff(gt(SECS,3.85),[user('SetActorHiddenInGame',True),user('SetActorTickEnabled',False)]))
def flee():
    return fn('Flee',
        iff(inv(me('Exhausting')),[
            user('SetActorEnableCollision',False),put('Targetable',False),put('Exhausting',True),put('MarkVisible',False),
            *(visible(k,False)for k in ['Warning','LockRay','Ignition','Trace','Scatter','Scarring','FlankL','FlankR']),
            intensity('HeatLamp',0.)]),
        increment('DownTime',D),
        bind('starboard',choose(eq(m('Percent_IntInt',SLOT,2),0),1.,-1.)),
        bind('drift',vector(1578.,mul('starboard',6329.),3441.)),
        user('K2_SetActorLocationAndRotation',plus(P,scale('drift',D)),m('MakeRotFromX','drift'),False,False),
        iff(gt(SECS,6.67),[user('SetActorHiddenInGame',True),user('SetActorTickEnabled',False)]))
def tick():
    play0=[increment('Elapsed',D),increment('FlashAge',D),increment('DamageClock',D),
           increment('ImpactAge',D),increment('GlanceAge',D),sm('Shock',0.,1.93,True),
           user('ReadSignature'),user('TakeBearing'),iff(FIRE,user('Interception')),iff(lt(FLASH,3.),[user('VolleyL'),user('VolleyR')]),user('VectorDisplay')]
    return ev('self.ReceiveTick',put('StepSeconds','DeltaSeconds'),
        iff(both(isvalid(me('RouteNode')),isvalid(U)),[
            iff(inv(either(sattr('Paused'),sattr('Broken'))),[
                iff(both(inv(LIVE),eq(WAVE,me('Squadron')),ge(AGE,me('StartDelay'))),user('CloseFormation')),
                iff(LIVE,iff(LOST,user('Decompress'),iff(sattr('Severed'),user('Flee'),play0)))])],
            put('Unit',g('GetPlayerCharacter',0))))
def run():
    p=record({})
    funcs=[deployment(),trajectory(),manifold(),position(),fire(),aim(),shot(),*companion(),livefx(),offline(),debris(),breakup(),flee()]
    bp=setupbp(RAIDER,u.Actor,p,graphlabels(funcs));config(bp);build(bp)
    result=graph(bp,form(funcs+[install(),hit(),tick()]))
    config(bp);defaults(bp,p);props(cdo(bp),tags=[u.Name('PS_Raider')]);save(bp)
    return dict(path=RAIDER,count=len(result),variables=len(p))


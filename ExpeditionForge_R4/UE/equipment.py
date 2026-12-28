"""Arcade pulse, energy-cell swap, rig refresh and optional time trial."""
from actions import *
import cadence
from vacuum import impulse
from sector import FOE, RAIDER
from rv_fx import quiet
from feedback import program_gain
from ps_models import MAT
BLUE=(.024,.793,1.)
AMBER=(1.,.301,.038)
C=me('Changing');RLD=me('Reloading');ION=me('IsIon')
THIRD=me('ThirdPerson')
T=me('StepSeconds')
FREE=both(inv(C),inv(RLD))
def choosei(flag,yes,no):return m('SelectInt',yes,no,flag)
def visual():
    def setshape(n,c):
        # Mesh components retain their last dynamic overrides when changing the
        # asset. Restore each by imported slot before writing the live meter.
        slots=read(B/'Data/Geo/Models.json')['SM_PS_'+n]['slots']
        # Restore every dynamic override on a mesh change. Expedition's
        # handheld finishes are isolated from the workshop / practice rigs.
        overrides={'PS_Meter':'Insert','PS_Enamel':'FieldKit','PS_Flux':'Pump'}
        assign=[]
        for k in ('Emitter','Pack'):
            for i,slot in enumerate(slots):
                def material(path):
                    return call('PrimitiveComponent.SetMaterial',me(k),i,ref(path))
                prior=material(MAT+'/M_'+slot)
                if slot in overrides:
                    assign.append(iff(me('InStory'),material('/Game/Polar/Foundry/M_FD_'+overrides[slot]),prior))
                else:assign.append(prior)
        return [mesh('Emitter',n),mesh('Pack',n),*assign]+[tint(k,vector(*c))for k in ['Emitter','Pack','Cartridge','Core','Beam','Echo']]
    return fn('Install',iff(ION,setshape('Ion',AMBER),setshape('Lux',BLUE)),user('Meter'),user('Perspective'))
def meter():
    return fn('Meter',
        put('ActiveCharge',choosei(ION,me('IonCharge'),me('LuxCharge'))),
        put('Capacity',choosei(ION,me('MaxIon'),me('MaxLux'))),
        put('CellRatio',clamp(div(m('Conv_IntToDouble',me('ActiveCharge')),peak(1.,me('Capacity'))))),
        *(mat(k,'Level',me('CellRatio'))for k in ['Emitter','Pack']),
        *(mat(k,'Power',mix(1.2,3.4,me('CellRatio')))for k in ['Emitter','Pack','Cartridge','Core']))
def choose_model():
    return fn('SwapTools',
        iff(either(me('PressSelect'),both(me('PressLux'),ION),both(me('PressIon'),inv(ION))),put('ChangeQueued',True)),
        iff(both(me('ChangeQueued'),FREE),[
            put('ChangeQueued',False),put('Changing',True),put('SelectClock',0.),put('ReloadQueued',False),play('Swap',.63)]),
        iff(C,[
            bind('middle',mul(me('TimeSelect'),.50)),
            iff(both(lt(me('SelectClock'),'middle'),ge(plus(me('SelectClock'),T),'middle')),[
                put('IsIon',inv(ION)),user('Install'),play('Latch',.52,choose(ION,.91,1.17))]),
            increment('SelectClock',T),
            iff(ge(me('SelectClock'),me('TimeSelect')),put('Changing',False))]))
def recharge():
    allowed=either(lt(me('ActiveCharge'),me('Capacity')),inv(me('InTrial')))
    def crossed(p):return both(lt(me('CellClock'),mul(me('TimeExchange'),p)),ge(plus(me('CellClock'),T),mul(me('TimeExchange'),p)))
    return fn('ChangeCell',
        iff(both(me('PressReload'),inv(RLD),allowed),put('ReloadQueued',True)),
        iff(both(FREE,either(me('ReloadQueued'),both(le(me('ActiveCharge'),0),gt(me('PulseAge'),.238)))),[
            put('ReloadQueued',False),
            iff(allowed,[put('CellClock',0.),put('Reloading',True),play('Swap',.32,.92)])]),
        iff(RLD,[
            iff(crossed(.158),[play('Free',.7),mat('Emitter','Level',0.),mat('Pack','Level',0.)]),
            iff(crossed(choose(ION,.536,.481)),[play('Latch',choose(ION,.49,.39),choose(ION,1.22,1.11)),mat('Cartridge','Power',choose(ION,6.45,4.4)),mat('Core','Power',choose(ION,6.45,4.4))]),
            iff(both(ION,ge(me('CellClock'),mul(me('TimeExchange'),.536)),lt(me('CellClock'),mul(me('TimeExchange'),.677))),[
                bind('induction',clamp(div(minus(div(me('CellClock'),peak(.2,me('TimeExchange'))),.536),.141))),
                mat('Emitter','Level','induction'),mat('Pack','Level','induction'),
                mat('Emitter','Power',mix(1.73,4.10,'induction')),mat('Pack','Power',mix(1.73,4.10,'induction'))]),
            iff(crossed(choose(ION,.677,.761)),[play('Seat',choose(ION,.63,.76),choose(ION,1.12,1.)),iff(ION,put('IonCharge',me('MaxIon')),put('LuxCharge',me('MaxLux'))),user('Meter')]),
            increment('CellClock',T),
            iff(ge(me('CellClock'),me('TimeExchange')),put('Reloading',False))]))
def resolve():
    def note(i):
        k='D17Contact'+str(i)
        tone=mix(.961,1.115,clamp(div(m('Conv_IntToDouble',me('Combo')),7.)))
        return iff(me('InSpace'),play(k+'Vac',program_gain(.566,.612),tone),play(k,program_gain(.477,.612),tone))
    idx=m('Percent_IntInt',me('Combo'),3)
    field_response=[
        bind('guard',cast(FOE,'part')),seton(FOE,'guard','LastContact',me('RayEnd')),
        g('ApplyDamage','part',choose(ION,2.39,1.),pc(),g('GetPlayerCharacter',0),'_'),
        put('MarkTier',1),
        iff(call(FOE+'.Dormant','guard'),put('MarkTier',3),
            iff(call(FOE+'.ArcBreak','guard'),put('MarkTier',2))),
        put('CutInterrupted',call(FOE+'.PreviousCue','guard')),
        iff(me('CutInterrupted'),put('CutAgeFx',0.)),
        iff(eq(me('MarkTier'),2),put('TearAge',0.)),iff(eq(me('MarkTier'),3),put('DropAge',0.)),
        iff(eq(me('MarkTier'),1),iff(eq(idx,0),note(0),iff(eq(idx,1),note(1),note(2))))]
    contact=call('Actor.ActorHasTag','part',q('PS_Raider'))
    distant=call('Actor.ActorHasTag','part',q('PS_Outrider'))
    import eva_plan,bastion_plan
    eva=eva_plan.target('part')
    fighter=eva_plan.hit('part',me('RayEnd'),choose(ION,2.39,1.))
    frigate=call('Actor.ActorHasTag','part',q('PS_Vanguard'))
    large=bastion_plan.FRIGATE
    frigate_hit=[
        bind('frigate',cast(large,'part')),seton(large,'frigate','LastContact',me('RayEnd')),
        g('ApplyDamage','part',choose(ION,2.39,1.),pc(),g('GetPlayerCharacter',0),'_'),
        put('MarkTier',1),put('CutInterrupted',False),
        iff(call(large+'.Dormant','frigate'),[
            put('DropAge',0.),put('MarkTier',3),increment('ReliefScore')],
            iff(call(large+'.ArcBreak','frigate'),[put('TearAge',0.),put('MarkTier',2)],
                iff(eq(idx,0),note(0),iff(eq(idx,1),note(1),note(2)))))]
    shipref=GAME+'/BP_PS_Interchange'
    distant_hit=[
        bind('outrider',cast(shipref,'part')),
        seton(shipref,'outrider','StrikePosition',me('RayEnd')),
        g('ApplyDamage','part',choose(ION,2.39,1.),pc(),g('GetPlayerCharacter',0),'_'),
        put('MarkTier',1),put('CutInterrupted',False),
        iff(call(shipref+'.Dormant','outrider'),[
                put('DropAge',0.),put('MarkTier',3),increment('ReliefScore')],
            iff(call(shipref+'.ArcBreak','outrider'),[put('TearAge',0.),put('MarkTier',2)],
                iff(eq(idx,0),note(0),iff(eq(idx,1),note(1),note(2)))))]
    def ship(k):return call(RAIDER+'.'+k,'craft')
    flight=[
        bind('craft',cast(RAIDER,'part')),
        seton(RAIDER,'craft','LastContact',me('RayEnd')),
        g('ApplyDamage','part',choose(ION,2.39,1.),pc(),g('GetPlayerCharacter',0),'_'),
        put('CutInterrupted',ship('PreviousCue')),
        put('FireBlocked',ship('BlockedCore')),
        iff(me('FireBlocked'),[
            put('MarkTier',4),put('ShieldAge',0.),increment('BarrierHits')],
          [
            put('MarkTier',1),
            iff(ship('Dormant'),[
                put('DropAge',0.),put('MarkTier',3),increment('FleetScore'),
                put('Life',least(100.,plus(me('Life'),5.84)))],
                iff(ship('ArcBreak'),[put('TearAge',0.),put('MarkTier',2)])),
            iff(me('CutInterrupted'),put('CutAgeFx',0.)),
            iff(both(eq(ship('Design'),5),inv(ship('Dormant'))),quiet('CoreHit','D17Contact1Vac',program_gain(.524,.612),1.03),
                iff(eq(me('MarkTier'),1),iff(eq(idx,0),note(0),iff(eq(idx,1),note(1),note(2)))))
        ])]
    return fn('RegisterMark',
        put('FireBlocked',False),
        bind('(testHit success)',sysop('LineTraceSingle',me('RayOrigin'),me('RayEnd'),q('TraceTypeQuery1'),False,'_',q('None'),True)),
        bind('(block initial t distance contact spot normal face material part)',g('BreakHitResult','testHit')),
        put('SurfaceFound','success'),
        iff('success',[
            put('SurfaceAxis','face'),put('RayEnd',plus('spot',mul('face',1.2))),


            iff(both(inv(me('InGallery')),either(inv(me('InField')),call('Actor.ActorHasTag','part',q('PS_Warden')),contact,distant,eva,frigate)),[
                iff(inv(me('InField')),[bind('gate',cast(TARGET,'part')),call(TARGET+'.Score','gate'),put('MarkTier',1),put('CutInterrupted',False)],iff(contact,flight,iff(distant,distant_hit,iff(eva,fighter,iff(frigate,frigate_hit,field_response))))),
                iff(inv(me('FireBlocked')),[increment('TotalHits'),increment('Combo')]),
                iff(gt(me('Combo'),me('BestCombo')),put('BestCombo',me('Combo'))),
                put('HitAge',0.),
                iff(inv(me('InField')),iff(eq(m('Percent_IntInt',me('Combo'),5),0),play('Clear',.57),play('Tick',.50,mix(.95,1.23,clamp(div(m('Conv_IntToDouble',me('Combo')),10.))))))
            ],put('Combo',0))],put('Combo',0)))
def fire():
    cam=g('GetPlayerCameraManager',0)
    def tip(n):
        mat=component(n,'K2_GetComponentToWorld')
        return m('TransformLocation',mat,vector(choose(ION,23.54,47.8),0.,choose(ION,13.5,15.5)))
    return fn('SendPulse',
        put('PulseAge',0.),put('FireBuffer',0.),
        *cadence.ignite(),
        iff(ION,increment('IonCharge',-1),increment('LuxCharge',-1)),
        user('Meter'),increment('TotalPulses'),
        bind('look',m('GetForwardVector',call('PlayerCameraManager.GetCameraRotation',cam))),
        put('RayOrigin',call('PlayerCameraManager.GetCameraLocation',cam)),
        put('RayEnd',plus(me('RayOrigin'),mul('look',choose(eq(me('Chapter'),4),36300.,10000.)))),
        put('SurfaceAxis',mul('look',-1.)),
        iff(both(THIRD,inv(me('CameraClose'))),put('RayStart',tip('Pack')),put('RayStart',tip('Emitter'))),
        iff(both(me('InField'),THIRD,inv(me('CameraClose'))),[
            bind('(focus got)',sysop('LineTraceSingle',me('RayOrigin'),me('RayEnd'),q('TraceTypeQuery1'),False,'_',q('None'),True)),
            bind('(blocked initial frac span local point)',g('BreakHitResult','focus')),
            iff('got',put('RayEnd',plus('point',mul('look',4.)))),
            put('RayOrigin',plus(user('K2_GetActorLocation'),mul(user('GetActorUpVector'),choose(me('InSpace'),39.,mix(53.,30.,me('LowAlpha'))))))]),
        user('RegisterMark'),impulse(),user('NewGlint'))
def emit():
    return cadence.controller(FREE)
def clearcount():
    return fn('ClearCounters',user('Settle'),*(put(k,0) for k in ('TotalHits','TotalPulses','Combo','BestCombo')),
        put('HasResult',False),put('TimeLeft',0.),put('InTrial',False),put('HitAge',5.),
        put('Reloading',False),put('Changing',False),put('ReloadQueued',False),put('ChangeQueued',False),
        put('LuxCharge',me('MaxLux')),put('IonCharge',me('MaxIon')),put('PulseAge',5.),user('Meter'))
def reset():
    return fn('ReturnToStart',user('ClearCounters'),
        call('MovementComponent.StopMovementImmediately',me('CharacterMovement')),
        put('LowLatched',False),put('JumpBuffer',0.),user('UnCrouch'),
        user('K2_SetActorLocationAndRotation',vector(0.,0.,94.),rot(),False,True),
        put('LookAngle',0.),put('LookHeading',0.),put('OrbitYaw',0.),put('OrbitTilt',0.),put('LandingAge',5.),put('Air',0.),put('LastAir',False),put('LowAlpha',0.),
        put('IsSlow',False),g('SetGlobalTimeDilation',1.),play('Start',.33,1.04))
def trial():
    return fn('TimeTrial',
        iff(either(me('PressReset'),lt(m('Dot_VectorVector',user('K2_GetActorLocation'),vector(0.,0.,1.)),-210.)),user('ReturnToStart')),
        iff(me('PressTrial'),[
            user('ClearCounters'),put('TimeLeft',me('TrialDuration')),put('InTrial',True),put('IsSlow',False),g('SetGlobalTimeDilation',1.),play('Start',.64)]),
        iff(me('InTrial'),[
            put('TimeLeft',peak(minus(me('TimeLeft'),T),0.)),
            iff(le(me('TimeLeft'),0.),[
                put('PreviousResult',me('TotalHits')),put('LastCount',me('TotalPulses')),put('LastStreak',me('BestCombo')),
                iff(gt(me('TotalHits'),me('PersonalBest')),put('PersonalBest',me('TotalHits'))),
                put('ResultClock',5.2),put('HasResult',True),put('InTrial',False),play('End',.72)
            ])]),
        iff(me('HasResult'),[put('ResultClock',minus(me('ResultClock'),T)),iff(le(me('ResultClock'),0.),put('HasResult',False))]))


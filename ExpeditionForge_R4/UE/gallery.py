"""Four non-mission scene studies. Share the real pilot, camera, collision and equipment."""
from sector import *
from locations import NAMES,POINTS,dest,air
G=me('InGallery');K=me('SiteId');I=me('SitePoint')
def decl(p):
    vars0(p,'InGallery SiteDrift PressIce PressLift PressPort PressCore','14   Scenes',FLAG,False)
    vars0(p,'ShowCameras PressCameraDeck','14   Scenes',FLAG,False)
    vars0(p,'FrameIndex','14   Scenes',INT,0)
    vars0(p,'SiteId SitePoint','14   Scenes',INT,0)
    vars0(p,'SiteAge','14   Scenes')
    vars0(p,'LastSafe','14   Scenes',VEC,None)
def keyset():
    # Dedicated site cameras are accessible when a developer opens that map.
    return [put('PressCameraDeck',tap('F4'))]
def evaluate():
    # UE strips the PIE world prefix. Map names are local, fixed constants.
    return fn('FindSite',
        bind('where',g('GetCurrentLevelName',True)),
        *(iff(call('KismetStringLibrary.EqualEqual_StrStr','where',q('L_Site'+k)),[put('SiteId',i),put('InGallery',True)])for i,k in enumerate(NAMES,1)),
        iff(G,[put('ThirdPerson',True),put('SitePoint',0),user('SetSite')]))
def station(k,j):
    pos=POINTS[k][j]
    out=[put('LastSafe',vector(*pos[:3])),put('LookHeading',pos[3]),put('LookAngle',pos[4]),put('InSpace',air(k,j))]
    return out
def setscene():
    cm=me('CharacterMovement')
    stages=[iff(eq(K,n),[iff(eq(I,j),station(k,j))for j in range(len(POINTS[k]))])for n,k in enumerate(NAMES,1)]
    return fn('SetSite',*stages,user('Settle'),
        put('SiteAge',0.),put('Exposure',0.),put('OrbitYaw',0.),put('OrbitTilt',0.),put('OrbitHold',0.),put('OrbitAlpha',0.),put('OrbitDistance',246.),
        put('FreezePose',False),put('IsSlow',False),g('SetGlobalTimeDilation',1.),
        put('PulseAge',6.),put('BumpLevel',0.),put('ImpactAge',8.),put('HitAge',8.),
        put('LowLatched',False),user('UnCrouch'),put('LowAlpha',0.),put('GroundedLow',False),
        put('JumpBuffer',0.),put('LandingAge',5.),put('Landing',0.),put('Air',select(me('InSpace'))),
        put('RunAlpha',0.),put('TravelAlpha',0.),put('ArmTravel',0.),put('SprintArm',0.),
        at('Mesh',vector(0.,0.,-93.93),rot()),put('PivotLag',0.),put('LongPrev',0.),put('SidePrev',0.),
        *(put(k,0.) for k in 'GlideSuit BoostSuit BankSuitL BankSuitR UpSuit DownSuit ArrestSuit ImpactEase BrakeAlpha SideRate RiseRate'.split()),
        put('StepLeft',False),put('TravelCycle',0.),put('AirClock',0.),put('FallStrength',0.),
        put('Inertia',vector()),put('DriftSpeed',0.),put('SpinRate',0.),put('Recapture',False),
        put('ThrustAlpha',0.),put('IsAirborne',me('InSpace')),put('LastAir',False),
        call('MovementComponent.StopMovementImmediately',cm),
        bind('rotation',rot(me('LookAngle'),me('LookHeading'))),
        put('BodyFrame','rotation'),put('FlightLook',rot()),
        call('Controller.SetControlRotation',user('GetController'),'rotation'),
        seton('SpringArmComponent',me('Orbit'),'bUsePawnControlRotation',inv(me('InSpace'))),
        component('Orbit','K2_SetRelativeRotation',rot(),False,True),
        iff(me('InSpace'),[
            call('CharacterMovementComponent.DisableMovement',cm),
            call('ActorComponent.SetComponentTickEnabled',cm,False),
            call('CapsuleComponent.SetCapsuleSize',me('CapsuleComponent'),35.,89.,True),
            user('K2_SetActorLocationAndRotation',me('LastSafe'),'rotation',False,True)
        ],[
            call('CapsuleComponent.SetCapsuleSize',me('CapsuleComponent'),37.,92.,True),
            user('K2_SetActorLocationAndRotation',me('LastSafe'),rot(0.,me('LookHeading')),False,True),
            call('ActorComponent.SetComponentTickEnabled',cm,True),
            call('CharacterMovementComponent.SetMovementMode',cm,q('MOVE_Walking'),0)]),
        put('Equipped',True),user('Perspective'))
def fixed_lens():
    from env_views import load as films
    def focal(q):
        roll,pitch,yaw=q['rot']
        return [at('Sight',vector(*q['loc']),rot(pitch,yaw,roll),True),
            call('CameraComponent.SetFieldOfView',me('Sight'),q['fov'])]
    return fn('OriginalLens',*(iff(eq(K,n),[iff(eq(me('FrameIndex'),j),focal(v))for j,v in enumerate(films(k))])for n,k in enumerate(NAMES,1)))
def access():
    cm=me('CharacterMovement');index=me('FrameIndex')
    return fn('AccessLens',
        iff(me('PressCameraDeck'),[
            user('Settle'),put('ShowCameras',inv(me('ShowCameras'))),put('FrameIndex',0),
            user('SetActorHiddenInGame',me('ShowCameras')),
            component('Sight','SetAbsolute',me('ShowCameras'),me('ShowCameras'),False),
            iff(me('ShowCameras'),[
                call('MovementComponent.StopMovementImmediately',cm),
                put('Inertia',vector()),put('DriftSpeed',0.),put('DrawRig',False),
                put('HintsHidden',False),put('InBriefing',False),put('CleanView',False)
            ],[
                at('Sight',vector(),rot()),user('Perspective')])]),
        iff(me('ShowCameras'),[
            iff(me('PressWait'),put('FrameIndex',m('Percent_IntInt',plus(index,1),8))),
            iff(me('PressSelect'),put('FrameIndex',m('Percent_IntInt',plus(index,7),8))),
            iff(me('PressClean'),put('CleanView',inv(me('CleanView')))),
            iff(me('PressExit'),sysop('QuitGame',pc(),q('Quit'),False)),user('OriginalLens')]))
def loop():
    return fn('ReviewSite',user('AccessLens'),iff(inv(me('ShowCameras')),[
        increment('SiteAge',me('StepSeconds')),
        iff(me('PressWait'),[put('SitePoint',m('Percent_IntInt',plus(I,1),4)),user('SetSite')]),
        bind('altitude',dot(minus(actorpos(),me('LastSafe')),vector(0.,0.,1.))),
        iff(either(me('PressReset'),both(inv(me('InSpace')),lt('altitude',-390.)),gt(vsize(minus(actorpos(),me('LastSafe'))),17250.)),user('SetSite'))]))
def funcs():return [evaluate(),setscene(),fixed_lens(),access(),loop()]
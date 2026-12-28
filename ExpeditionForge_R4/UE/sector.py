"""Shared names and map settings for one continuous set of pilot controls."""
from actions import *
CARGO=BASE+'/Maps/L_Transfer';EVA=BASE+'/Maps/L_Drift';TRAIN=BASE+'/Maps/L_Station07'
BOOK=GAME+'/BP_PS_Itinerary';TRUCK=GAME+'/BP_PS_Convoy'
NODE=GAME+'/BP_PS_Relay';FOE=GAME+'/BP_PS_Warden';LINK=GAME+'/BP_PS_Synchronizer'
VEC=BL.get_struct_type(u.Vector.static_struct())
ROT=BL.get_struct_type(u.Rotator.static_struct())
def angle(x):return m('NormalizeAxis',x)
def classpath(x):return q(x+'.'+x.rsplit('/',1)[-1]+'_C')
def flag(k):return me(k)
def normalize(v):return m('Normal',v,.00001)
def dot(a,b):return m('Dot_VectorVector',a,b)
def forward(r):return m('GetForwardVector',r)
def right(r):return m('GetRightVector',r)
def up(r):return m('GetUpVector',r)
def scale(v,x):return mul(v,x)
def cvec(s,x,y):return m('SelectVector',x,y,s)
def unit(v,maxlen=1.):return m('ClampVectorSize',v,0.,maxlen)
def compose(base,local):return m('ComposeRotators',local,base)
def actorpos(a=None):return call('Actor.K2_GetActorLocation',a)if a else user('K2_GetActorLocation')
def worldpos(c):return component(c,'K2_GetComponentLocation')
def attachat(s,base,k,v,angles):
    return [attach(s,base,k),at(s,vector(*v),rot(*angles))]
def isvalid(a):return sysop('IsValid',a)
def sattr(k,a=None):return call(NODE+'.'+k,a or me('RouteNode'))
def setattr0(k,val,a=None):return seton(NODE,a or me('RouteNode'),k,val)
def sceneclass(k):return BL.get_object_reference_type(cl(k))
def warp(path):return g('OpenLevel',q(path),True,q(''))
def next_map():return iff(me('InSpace'),warp(TRAIN),warp(EVA))
def routequery():
    return [bind('point',g('GetActorOfClass',classpath(NODE))),put('RouteNode',cast(NODE,'point'))]
RAIDER=GAME+'/BP_PS_Raider'

def initialize(b):
    P={'IsVacuum':(FLAG,False,'Location','Outside the gravity well',True)}
    P['Chapter']=(INT,0,'Location','Story stage. Zero for previous practice worlds.',True)
    vars0(P,'Cutscene Cleared ReleaseLock Landing HatchOpen GateClear Boarded OnRoad Starboard Ignited DriveDoor HoldDoors','Sequence',FLAG,False)
    vars0(P,'SequenceTime CutTime LiftTime Signal GateAlpha LaunchTime ExposureAge Progress RouteSpeed ParkOffset','Sequence')
    vars0(P,'CameraID ActiveRoute ContactsNeeded','Sequence',INT,0)
    vars0(P,'DriveGear BurnStep','Travel',INT,0)
    vars0(P,'LoadAngle Grade RollCab TravelOdo Steer Chop BrakeEff LockLoad ArmTime BurnTime CoreTemp Hinge LatchFraction','Travel')
    vars0(P,'Crab InPark OnDeck AtBench AtStarter ChartOpen ViewGlobe OutsideLight ReturnedFromCore','Travel',FLAG,False)
    vars0(P,'ControlEye','Travel',VEC,None)
    vars0(P,'GoalSpot CabinOrigin','Sequence',VEC,None)
    vars0(P,'Alarm Completed Paused Broken','Public',FLAG,False)
    vars0(P,'Phase Losses','Public',INT,0)
    vars0(P,'JamClock LockClock','Public')
    vars0(P,'Position','Public',VEC,None)
    import rg_layout,rv_plan
    rg_layout.relay(P);rv_plan.relay(P)
    import bastion_plan,eva_plan
    bastion_plan.relay(P);eva_plan.relay(P)
    return P
def graphlabels(generated):return [row.split('`')[1]for row in generated]
def debug_mesh(bp,key,asset,loc,d):
    c=prop(bp,key,asset)
    props(c,relative_location=V(*loc),relative_scale3d=V(*d),cast_hidden_shadow=False)
    return c
MAIN=['','Road','Breach','Ascent','Orbit','Descent','Return','Core']
def storyworld(i):
    if i==3:return '/Game/TWE/B5/Maps/Levels/L_LFT'
    return BASE+'/Maps/L_'+MAIN[i]
def replay():return fn('ReplayChapter',*(iff(eq(me('Chapter'),i),warp(storyworld(i)))for i in range(1,len(MAIN))))
def decl(P):
    vars0(P,'InSpace InField Equipped FlightHold HoldBrake HoldRise HoldUse PressUse PressResetRoll PressNext PressDepot PressSpace PressSchool PressWait','09   Mission',FLAG,False)
    vars0(P,'ShortcutSampled RoadShortcutReady BaseShortcutReady','09   Mission',FLAG,False)
    vars0(P,'GoRoll','09   Mission')
    vars0(P,'RouteNode','09   Mission',sceneclass(NODE),None)
    vars0(P,'BodyFrame FlightLook','10   EVA',ROT,None)
    vars0(P,'Inertia DesiredAxis SlideNormal SmackAxis','10   EVA',VEC,None)
    vars0(P,'DriftSpeed ForwardRate SideRate RiseRate SpinRate ThrustAlpha BrakeAlpha DriftTime ImpactAge BumpLevel PhotoSpin FlightTilt SuitBank LevelAmount AngularSlack RollOffset','10   EVA')
    vars0(P,'BumpCount','10   EVA',INT,0)
    vars0(P,'Recapture Braking Coasting Stabilizing','10   EVA',FLAG,False)
    P['ImpactAge']=(REAL,7.,'10   EVA')
    for k,x,info in [('BoostCap',965.,'Maximum boost speed, cm/s'),('ThrustLimit',386.,'Cruise acceleration, cm/s2'),('BrakeGain',3.35,'Active damping coefficient'),('CoastGain',.064,'Idle damping coefficient'),('TurnRate',92.,'Roll speed, degrees/s'),('MassA',33.,'Blue impulse, cm/s'),('MassB',70.,'Amber impulse, cm/s'),('Restitution',.33,'Fraction of impact speed returned'),('WallDrag',.117,'Tangential velocity loss')]:
        P[k]=(REAL,x,'01   EVA',info,True)
def route_init():
    return fn('FindStation',*routequery(),
        put('InField',isvalid(me('RouteNode'))),
        iff(me('InField'),[put('Chapter',sattr('Chapter')),put('InStory',gt(me('Chapter'),0)),put('InSpace',sattr('IsVacuum')),put('Equipped',True)]),
        iff(me('InSpace'),[
            call('CharacterMovementComponent.DisableMovement',me('CharacterMovement')),
            call('ActorComponent.SetComponentTickEnabled',me('CharacterMovement'),False),
            call('CapsuleComponent.SetCapsuleSize',me('CapsuleComponent'),42.,89.,True),
            seton('SpringArmComponent',me('Orbit'),'bUsePawnControlRotation',False),
            put('BodyFrame',user('K2_GetActorRotation')),put('Air',1.),put('LiftPhase',.5),put('IsAirborne',True),
            put('ImpactAge',6.),put('OrbitTilt',0.),put('OrbitYaw',0.)]))
def shortcuts():
    return fn('Locations',
        # A button held through travel can register as a fresh press on the new controller.
        # The new controller reports no keys on the first tick. A release counts after that tick.
        iff(both(tap('F8'),inv(pressed('F9')),either(ne(me('Chapter'),1),me('RoadShortcutReady'))),warp(storyworld(1))),
        iff(both(tap('F9'),inv(pressed('F8')),either(ne(me('Chapter'),2),me('BaseShortcutReady'))),warp(storyworld(2))),
        put('RoadShortcutReady',both(me('ShortcutSampled'),inv(pressed('F8')))),
        put('BaseShortcutReady',both(me('ShortcutSampled'),inv(pressed('F9')))),
        put('ShortcutSampled',True),
        iff(both(me('PressSchool'),either(me('InField'),me('InGallery'))),warp(TRAIN)),
        iff(both(me('PressReset'),me('InField'),inv(pressed('Home'))),iff(me('InStory'),user('ReplayChapter'),iff(me('InSpace'),warp(EVA),warp(CARGO)))))
def bindings():
    out=[put('HoldRise',pressed('SpaceBar')),put('HoldBrake',pressed('F')),put('HoldUse',pressed('E')),
        put('GoRoll',minus(select(pressed('X')),select(pressed('Z'))))]
    for n,k in [('Use','E'),('ResetRoll','B'),('Next','Enter'),('School','F7'),('Wait','Tab')]:
        if n in ('Use','Next','ResetRoll'):
            out += [put('Press'+n,both(tap(k),inv(me('Held'+n)))),put('Held'+n,pressed(k))]
        else:out.append(put('Press'+n,tap(k)))
    return out


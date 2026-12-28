"""A linear journey with reversible local choices, real movement and optional sequences.
Chapter is the source world, Checkpoint the objective within this visit. Only a
player request at a real exit advances the world, never the HUD or a timeout.
"""
from sector import *
import b4_contract as b4
C=me('Chapter');S=me('Checkpoint');D=me('StepSeconds')
T=me('CutAge');K=me('CutID');A=me('OpTime');EL=me('StatusAge')
EKEY=me('PressUse');DO=me('HoldUse');NEAR=me('InReach');W=me('ObjectiveRange')
CUT=me('InCut');BIND=me('ObserverCamera');WAIT=me('JumpQueued');POS=actorpos()
PAUSED=either(me('Downed'),me('Delivered'),me('FreezePose'),me('InBriefing'))
def declare(p):
    import rg_front
    rg_front.declare(p)
    import storyorbit
    storyorbit.declare0(p)
    import storylift
    storylift.setup(p)
    import storylog
    storylog.declare1(p)
    import storyroad
    storyroad.setup(p)
    import storycore
    storycore.properties(p)
    vars0(p,'Chapter MarkTier CutID Passage SupplyCount','15   Journey',INT,0)
    for kk in ['TearAge','DropAge','CutAgeFx']:p[kk]=(REAL,6.,'15   Journey')
    vars0(p,'InStory CutInterrupted InCut HadCamera ObserverCamera JumpQueued HasControl InSidePath SideRoute ClearedFront PressSkip EnteredMap ReadyToJump QuietZone','15   Journey',FLAG,False)
    vars0(p,'CutAge CutLength Focal Fading JumpAge PostAge SafeTime ReturnAngle ReturnPitch FadeTime IntensityOfFlash','15   Journey')
    p['Fading']=(REAL,1.,'15   Journey')
    vars0(p,'Dolly AimPoint AltGoal','15   Journey',VEC,None)
    vars0(p,'DollyView','15   Journey',ROT,None)
def ismap(i):return eq(C,i)
def isstep(i):return eq(S,i)
def lerp(a,b,t):return plus(a,scale(minus(b,a),t))
def curve(t):return mul(t,t,minus(3.,mul(2.,t)))
def ramp(x,a,b,soft=True):
    t=clamp(div(minus(x,float(a)),float(b-a)))
    return curve(t)if soft else t
def v(p):return vector(*p)if isinstance(p,(list,tuple))else p
def dist(p):return vsize(minus(v(p),POS))
def sho(p,target,lens=60.,bank=0.):
    return [put('Dolly',v(p)),put('AimPoint',v(target)),
        put('Focal',lens),put('DollyView',compose(m('FindLookAtRotation',me('Dolly'),me('AimPoint')),rot(0.,0.,bank)))]
def slide(a,b,start,end,to,finish,lens=60.,roll0=0.):
    p='pan'+str(round(a*1000)).replace('-','n')
    return [bind(p,ramp(T,a,b)),*sho(lerp(v(start),v(end),p),lerp(v(to),v(finish),p),lens,roll0)]
def step(i,notify=True):
    out=[put('Checkpoint',i),setattr0('Phase',i),put('Interact',0.),put('HoldingLink',False),put('StatusAge',0.),put('InReach',False),put('CanSync',False)]
    if notify:out+=[play('Seat',.405,1.126)]
    return out
def goal(p,limit=200.,enable=True):
    return [put('TargetSpot',v(p)),put('ObjectiveRange',dist(me('TargetSpot'))),put('InReach',lt(W,limit)),put('CanSync',both(NEAR,enable)),setattr0('GoalSpot',me('TargetSpot'))]
def alarm(v0):
    return [put('Alerted',v0),setattr0('Alarm',v0)]
def jump(i):
    return [put('JumpQueued',True),put('JumpAge',0.),put('Passage',i),*alarm(False),play('Latch',.458,.812)]
def cut(i,duration):
    return [iff(me('IsSlow'),[put('IsSlow',False),g('SetGlobalTimeDilation',1.)]),put('CutAge',0.),put('CutID',i),put('CutLength',duration),put('InCut',True),setattr0('Cutscene',True),setattr0('CameraID',i),setattr0('CutTime',0.),put('ObserverCamera',True)]
def focus(heading,tilt=0.):
    return [put('LookHeading',heading),put('LookAngle',tilt),
        call('Controller.SetControlRotation',user('GetController'),rot(tilt,heading)),user('K2_SetActorRotation',rot(0.,heading),False)]
def clampstill():
    return [call('MovementComponent.StopMovementImmediately',me('CharacterMovement')),put('Inertia',vector()),put('DriftSpeed',0.),put('PlanarSpeed',0.),put('Sprinting',False),put('RunAlpha',0.),put('TravelAlpha',0.),put('Zoom',0.)]
def start():
    return fn('StartChapter',
        iff(me('InStory'),[
            put('EnteredMap',True),put('Fading',1.),put('Focal',74.),put('PostAge',12.),
            put('CutAge',0.),put('SafeTime',1.65),put('OpTime',0.),put('StatusAge',0.),
            put('Downed',False),put('Delivered',False),put('Life',100.),put('Energy',100.),
            *step(0,False),*alarm(False),
            bind('(roll0 pitch0 yaw0)',m('BreakRotator',user('K2_GetActorRotation'))),
            put('LookHeading','yaw0'),put('LookAngle','pitch0'),
            *b4.prep(),user('GetItinerary'),*b4.accept(),put('QuietZone',ist(C,[1,3,4,5,6,7])),
            iff(ist(C,[1,6]),user('StartTransport')),
            iff(ismap(7),user('CatchTheShaft')),
            iff(ismap(2),[*focus(0.,-1.6),*cut(21,8.64)])]))
def post():
    import storylift,storycore
    return fn('LeaveSequence',
        put('InCut',False),setattr0('Cutscene',False),setattr0('CutTime',me('CutLength')),put('PostAge',0.),put('SafeTime',.62),
        iff(eq(K,11),user('DashView')),
        iff(eq(K,22),jump(3)),
        iff(eq(K,31),storylift.settle()),
        iff(eq(K,71),user('OpenPromenade')),
        iff(eq(K,72),storycore.cutout()),
        iff(eq(K,21),[*step(1,False),*alarm(True),play('Warning',.338,.818)]))
def edits():
    import storyfilm
    return fn('Intertitles',
        iff(storyfilm.PENDING,user('ScreenDeparture'),increment('CutAge',D)),setattr0('CutTime',T),
        iff(eq(K,71),user('EngineImpulse')),
        iff(either(ge(T,me('CutLength')),both(me('PressSkip'),either(gt(T,.119),
            both(storyfilm.PENDING,gt(storyfilm.AGE,.119))))),user('LeaveSequence')))
def vision():
    import rg_front
    import storycore,bodycams
    mid=fn('StoryCamera',
        iff(ne(BIND,me('HadCamera')),[
            put('HadCamera',BIND),bodycams.cutnow(),
            component('Sight','SetAbsolute',BIND,BIND,False),
            user('SetActorHiddenInGame',BIND),
            iff(BIND,[*clampstill()],[
                at('Sight',vector(),rot()),user('Perspective')])
        ]),
        iff(BIND,[
            *storycore.paint(),
            iff(both(CUT,eq(K,31)),user('Weightlessness')),
            iff(both(CUT,eq(K,21)),user('DockReel')),
            iff(both(CUT,eq(K,22)),user('B4TransferReel')),
            iff(both(CUT,eq(K,11)),user('IceReel')),
            at('Sight',me('Dolly'),me('DollyView'),True),
            call('CameraComponent.SetFieldOfView',me('Sight'),me('Focal'))]))
    intro=fn('DockReel',bodycams.rim(3.43,5.57),
        iff(lt(T,3.43),bodycams.take('Unload',delta=vector(-5600.,0.,0.)),
            iff(lt(T,5.57),rg_front.apron_shot(),
                bodycams.take('X03',ramp(T,5.57,8.64,False),delta=vector(-5600.,0.,0.)))))
    return [mid,intro,rg_front.transfer_reel()]
def expedition():
    import storycore
    return fn('Expedition',
        iff(both(me('Downed'),me('PressNext')),user('ReplayChapter')),
        setattr0('Paused',PAUSED),put('PressSkip',either(me('PressNext'),me('PressExit'))),
        iff(inv(PAUSED),[
            iff(me('ArrivalNeedsSave'),user('ConfirmOrbit')),
            put('EntryWarning',peak(0.,minus(me('EntryWarning'),D))),
            user('ContinueJourney'),increment('OpTime',D),increment('OpAge',D),increment('PostAge',D),
            setattr0('SequenceTime',A),put('SafeTime',peak(0.,minus(me('SafeTime'),D))),
            put('OfflineCount',sattr('Losses')),user('VitalSigns'),
            iff(WAIT,[
                increment('JumpAge',D),iff(ge(me('JumpAge'),.726),user('ChangeLocation'))
            ],iff(CUT,user('Intertitles'),[
                iff(ismap(1),user('Haulage')),iff(ismap(6),user('ReleaseBay')),iff(ismap(7),user('ReactorVisit')),
                iff(ismap(2),user('FrontHall')),iff(ismap(4),user('StationVisit')),iff(ist(C,[3,5]),user('Rendezvous'))
            ])),
            put('ObserverCamera',either(CUT,both(WAIT,eq(K,22)),me('OnBastion'),me('Seated'),me('Driving'),storycore.chartcamera())),
            put('Fading',peak(choose(WAIT,ramp(me('JumpAge'),0.,.57),0.),peak(minus(1.,ramp(A,0.,.39)),mul(.576,minus(1.,ramp(me('PostAge'),0.,.289)))))),
            iff(CUT,put('Fading',peak(me('Fading'),minus(1.,ramp(minus(me('CutLength'),T),0.,.224))))),
            iff(both(WAIT,eq(K,22)),put('Fading',1.)),
            setattr0('Progress',me('StageRatio'))]))
def script():
    import storyorbit,storylift,storylog,storyroad,storycore,rg_front
    switch=b4.firelock()
    return [start(),replay(),post(),edits(),*vision(),rg_front.front(),*rg_front.funcs(),*storyorbit.orbit_functions(),*storylift.ride(),*storylog.funcs(),*storyroad.funcs(),*storycore.funcs(),expedition(),switch]

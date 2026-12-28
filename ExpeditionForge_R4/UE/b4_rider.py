"""Campaign adapter for the existing 07A passenger.

The baseline is the 5.9 asset-tool export, after namespace repair. The trip
player, work offsets, timing, sound cues and look/door/harness math remain in
that Blueprint. Exactly one Character ticks on behalf of the player.
"""
from b4_contract import *
from berth_rows import curvepath as baycurve
import calibration
from ps_b4_config import BRIDGE
import re
BASELINE=B/'LiftIntake/Proof/ArrivedB5_BP_LFT_Traveller.dsl'
SEQUENCE=RACK+'/Environment/LFT/LS_LFT_Ascent'
PARENT='B4   Local references'
STAGE=me('RideStage')
LINK=me('B4Linked')
OFF=me('B4Paused')
PENDING=me('B4Leaving')
GRIP=me('B4Gate')
SESSION=me('B4Ticket')
dt=me('StepTime')
MOVE=me('CharacterMovement')
USE=['E','Gamepad_FaceButton_Bottom']
RESTART=['R','Gamepad_Special_Left']
MENU=['F1','H','Escape','Gamepad_Special_Right']

def parts(src=BASELINE):
    s=src.read_text(encoding='utf-8-sig')
    return {k.split('`')[1]:k.strip()for k in re.split(r'(?m)(?=^\((?:event|fn) `)',s)if k.strip()}
def adapt(body,reps):
    for a,b in reps:
        assert body.count(a)==1,(body[:40],a,body.count(a))
        body=body.replace(a,b)
    return body

def columns(p):
    selected(p)
    vars0(p,'TransferLife TransferEnergy',TEAM,REAL,100.)
    calibration.declare(p)
    p['Journal']=(sceneclass(BOOK),None,PARENT)
    p['B4Gate']=(BL.get_object_reference_type(u.BoxComponent),None,PARENT)
    p['B4Announced']=(INT,-1,TEAM)
    p['B4HipDelta']=(VEC,None,TEAM)
    vars0(p,'B4Linked B4Ticket B4Local B4Paused B4MuteHUD B4UseReady B4RestartReady B4Held B4Leaving B4Retry B4Inside B4Issued B4Test B4Running B4Away B4PausedHere B4ReleaseKeys',TEAM,FLAG,False)
    vars0(p,'B4Transfers B4Messages B4Errors B4Run',TEAM,INT,0)
    vars0(p,'B4Time B4ExitTime B4PauseTime B4Warning B4Sync B4WaitTime B4Distance B4GainIdle B4LensIdle B4TailAge',TEAM)
def controlled():
    return both(user('IsLocallyControlled'),m('EqualEqual_ObjectObject',g('GetPlayerPawn',0),call('ActorComponent.GetOwner',MOVE)))
def fade(a,b,s,mix=False):
    return call('PlayerCameraManager.StartCameraFade',g('GetPlayerCameraManager',0),a,b,s,color(.0012,.0025,.005),mix,b>0.)
def init():
    from storylog import retrieve,test,live
    return fn('B4ReadTicket',
        user('ScreenPolicy'),
        bind('cmd',sysop('GetCommandLine')),
        put('B4Test',sysop('ParseParam','cmd',q('PSQuality'))),
        iff(me('B4Test'),retrieve(test),retrieve(live)),
        put('OperatorID',47),put('SuitRecord',1),put('PilotGain',.105),
        iff(both(isvalid(CAP),isvalid(DASH)),[
            put('B4Ticket',validbook()),
            iff(both(SESSION,eq(mark('OperatorID'),47)),[
                iff(mark('TransferVitals'),[put('TransferLife',mark('TransferLife')),put('TransferEnergy',mark('TransferEnergy'))]),
                *(put(k,mark(k))for k in 'GearPrimary GearSecondary GearSidearm GearLeft'.split()),
                put('PilotGain',clamp(mark('PilotGain'),.0175,.485))])]),
        iff(isvalid(DASH),[
            putg('LiftHandoff',False),putg('LiftTravelFailed',False),
            putg('LiftAuthorized',SESSION),putg('LiftActive',False),putg('LiftDriftWindow',False),
            putg('LiftStageChanges',0),putg('LiftStage',-1),putg('LiftElapsed',0.),
            putg('LiftPitch',0.),putg('LiftHeading',0.),putg('LiftMomentum',vector()),
            putg('LiftSerial',plus(gl('LiftSerial'),1)),put('B4Run',gl('LiftSerial'))]))
def bindset():
    body=[]
    for i,k in enumerate(BRIDGE+['B5_PortTransfer']):
        a='list'+str(i)
        body.extend([bind(a,g('GetAllActorsWithTag',q(k))),
            iff(eq(call('KismetArrayLibrary.Array_Length',a),1),[
                iff(inv(isvalid(call('|GetArrayItem',a))),increment('B4Errors'))
            ],increment('B4Errors'))])
    body.append(iff(eq(me('B4Errors'),0),[
        bind('show',cast('LevelSequenceActor',call('|GetArrayItem','list0'))),
        put('B4Gate',cast('BoxComponent',call('Actor.K2_GetRootComponent',call('|GetArrayItem','list'+str(len(BRIDGE)))))),
        iff(both(isvalid('show'),isvalid(GRIP)),[
            put('B4Linked',both(m('EqualEqual_ObjectObject',call('LevelSequenceActor.GetSequence','show'),ref(SEQUENCE)),
                    isvalid(call('LevelSequenceActor.GetSequencePlayer','show'))))
        ],increment('B4Errors'))]))
    return fn('B4Validate',*body)
def ready(src):
    # Body unchanged apart from an explicit LevelSequenceActor and rising
    # edge detection for one-frame seat inputs.
    lines=src['self.ReceiveBeginPlay'].splitlines()
    assert 'GetActorOfClass'in lines[3]and 'ReadyToRide'in lines[-1]
    return fn('B4OpenPlatform',*lines[1:3],
        bind('ascent',g('GetAllActorsWithTag',q('ENV_Ascent'))),
        bind('_returnvalue',call('|GetArrayItem','ascent')),
        *lines[4:-1],lines[-1][:-1])
def begin(suit):
    return ev('self.ReceiveBeginPlay',
        user('SetTickableWhenPaused',True),user('B4ReadTicket'),user('B4Validate'),
        iff(LINK,[user('B4OpenPlatform'),
            *suit,
            iff(isvalid(DASH),putg('LiftActive',True)),
            user('B4Notify'),fade(1.,0.,.618)]))
def notify():
    # No clock interpolation or level-height guesses. Do not repeat this
    # notification when e.g. a header is re-rendered, or the game is paused.
    return fn('B4Notify',iff(ne(STAGE,me('B4Announced')),[
        put('B4Announced',STAGE),increment('B4Messages'),
        iff(isvalid(DASH),[
            putg('LiftStage',STAGE),call(BOX+'.OnLiftStageChanged',DASH)])]))
def soundpause(on):
    return [iff(isvalid(me(k)),call('AudioComponent.SetPaused',me(k),on))for k in ['Bed','CabinTone']]
def resume():
    return [put('B4Paused',False),put('B4PauseTime',0.),*soundpause(False),
        iff(me('B4PausedHere'),[put('B4PausedHere',False),g('SetGamePaused',False),fade(.975,0.,.157,True)]),
        put('B4UseReady',False),put('B4RestartReady',False)]
def tail():
    # Silence the last fraction of a confirmed, held retry. The transfer
    # keeps the native timing. A release restores it, including short taps.
    age=me('B4TailAge')
    return fn('B4RetryMix',
        iff(gt(me('B4PauseTime'),0.),put('B4TailAge',0.),
            iff(both(me('B4RestartReady'),down(*RESTART),ge(me('RestartHold'),.863)),[
                    iff(le(age,0.),fade(0.,1.,.104,True)),increment('B4TailAge',dt)
                ],iff(gt(age,0.),[
                    fade(clamp(div(age,.104)),0.,.111,True),put('B4TailAge',0.)]))))
def leave(short):
    stop=call('PlayerCameraManager.StopCameraFade',g('GetPlayerCameraManager',0))
    reset=iff(le(me('B4TailAge'),0.),stop) if short==ASCENT else stop
    return [*resume(),reset,put('B4Away',True),put('B4WaitTime',0.),warp(short)]
def restart():
    return fn('B4Restart',iff(both(inv(PENDING),inv(me('B4Away'))),[
        *checkmap(ASCENT,'Repeat'),
        iff('mapokRepeat',leave(ASCENT),[put('RestartHold',0.),put('B4RestartReady',False),put('B4Warning',5.)])]))
def menu():
    ask=either(tap(*MENU),down(*MENU))
    return fn('B4Options',
        iff(both(gt(me('B4PauseTime'),0.),inv(OFF)),[
            increment('B4PauseTime',dt),
            iff(ge(me('B4PauseTime'),.104),[
                *soundpause(True),put('B4Paused',True),put('B4PausedHere',True),put('B4PauseTime',0.),
                g('SetGamePaused',True)])]),
        bind('asking',ask),
        iff(both('asking',inv(me('B4Held'))),[
            iff(OFF,resume(),
                iff(both(tap('Escape'),me('B4MuteHUD')),put('B4MuteHUD',False),[
                    put('B4PauseTime',.0001),fade(0.,.975,.065,True)]))]),
        put('B4Held','asking'),
        iff(OFF,[
            iff(tap('End'),sysop('QuitGame',pc(),q('Quit'),False))
        ],iff(tap('F2'),put('B4MuteHUD',inv(me('B4MuteHUD'))))),
        iff(tap('F8'),leave(storyworld(1)),
            iff(tap('F9'),leave(storyworld(2)),iff(tap('Home'),user('B4Restart')))))
def recover():
    return fn('B4Recover',
        iff(isvalid(DASH),[
            putg('LiftTravelFailed',False),putg('LiftHandoff',False),
            putg('LiftActive',True),putg('LiftMomentum',vector())]),
        put('B4Retry',True),put('B4Issued',False),put('B4Leaving',False),
        put('B4ExitTime',0.),put('B4Warning',5.),put('B4UseReady',False),
        fade(1.,0.,.225))
def handshake():
    return fn('B4Departure',
        *checkmap(ARRIVAL,'Orbit'),
        iff(both('mapokOrbit',validbook(),gl('LiftAuthorized'),eq(gl('LiftSerial'),me('B4Run')),eq(gl('LiftStage'),7)),[
            putg('LiftPitch',me('EyePitch')),putg('LiftHeading',angle(minus(me('EyeYaw'),180.))),
            putg('LiftMomentum',m('RotateAngleAxis',user('GetVelocity'),180.,vector(0.,0.,1.))),
            putg('LiftElapsed',me('B4Time')),putg('LiftTravelFailed',False),putg('LiftHandoff',True),
            iff(gt(me('B4PauseTime'),0.),[call('PlayerCameraManager.StopCameraFade',g('GetPlayerCameraManager',0)),put('B4PauseTime',0.)]),
            put('B4Leaving',True),put('B4Retry',False),put('B4Issued',False),put('B4ExitTime',0.),
            call('MovementComponent.StopMovementImmediately',MOVE),fade(0.,1.,.419)
        ],user('B4Recover')))
def onexit():
    return fn('B4Handoff',
        increment('B4ExitTime',dt),
        iff(both(isvalid(DASH),me('B4Local')),[
            iff(either(gt(me('B4ExitTime'),3.955),gl('LiftTravelFailed')),
                user('B4Recover'),
                iff(both(ge(me('B4ExitTime'),.465),inv(me('B4Issued'))),[
                    put('B4Issued',True),increment('B4Transfers'),warp(ARRIVAL)]))
        ],user('B4Recover')))
def port():
    # Query once per active frame in the editable box's unscaled local space,
    # even if the last frame was spent inside with an unmet prerequisite.
    local=m('InverseTransformLocation',call('SceneComponent.K2_GetComponentToWorld',GRIP),actorpos())
    return fn('B4AtPort',
        iff(both(eq(STAGE,7),isvalid(GRIP)),[
            bind('pGate',local),bind('eGate',call('BoxComponent.GetUnscaledBoxExtent',GRIP)),
            put('B4Inside',both(*(le(ab(sx('.'+k,'pGate')),sx('.'+k,'eGate'))for k in 'xyz'))),
            put('B4Distance',peak(0.,minus(sx('.x','pGate'),sx('.x','eGate')))),
            iff(both(ge(me('ArrivalDoor'),.9999),me('B4Inside'),SESSION,me('B4Local'),
                     isvalid(DASH),isvalid(CAP),inv(me('B4Away')),inv(PENDING),inv(me('B4Issued')),
                     either(inv(me('B4Retry')),both(me('B4UseReady'),tap(*USE)))),
                user('B4Departure'))
        ],put('B4Inside',False)))
def released():
    # Leave the numeric receipt alive through the successful world change.
    # Everything else either ends with this world or gets reset explicitly.
    return ev('self.ReceiveEndPlay',
        iff(isvalid(g('GetPlayerCameraManager',0)),call('PlayerCameraManager.StopCameraFade',g('GetPlayerCameraManager',0))),
        put('ReadyToRide',False),put('B4UseReady',False),put('B4Inside',False),
        *(iff(isvalid(me(k)),call('AudioComponent.Stop',me(k)))for k in ('Bed','CabinTone')),
        iff(isvalid(DASH),iff(eq(gl('LiftSerial'),me('B4Run')),[
            putg('LiftActive',False),putg('LiftDriftWindow',False),
            iff(inv(both(me('B4Issued'),gl('LiftHandoff'))),[
                putg('LiftStage',-1),putg('LiftAuthorized',False),putg('LiftHandoff',False),
                putg('LiftTravelFailed',False),putg('LiftMomentum',vector()),putg('LiftElapsed',0.)])])))

def adjust(src):
    # Coalesce a transient input flush when changing camera. This preserves
    # key taps at low FPS while a held +/- only advances one step.
    raw=src['AdjustLook'].splitlines()
    assert 'BackSpace'in raw[1]and 'AdjustTap'in raw[6]
    restore=['BackSpace','Zero']
    more=['Equals','Add']
    less=['Hyphen','Subtract']
    instant=lambda keys:either(tap(*keys),down(*keys))
    released=inv(either('_returnvalue','_returnvalue_2','_returnvalue_3'))
    return '\n'.join([raw[0],
        bind('_returnvalue',instant(restore)),
        bind('_returnvalue_2',instant(more)),
        bind('_returnvalue_3',either('_returnvalue','_returnvalue_2',instant(less))),
        raw[4],raw[5],
        put('B4GainIdle',choose(released,plus(me('B4GainIdle'),dt),0.)),
        put('AdjustTap',both('_returnvalue_3',inv(me('AdjustHeld')))),
        put('AdjustHeld',either('_returnvalue_3',both(me('AdjustHeld'),le(me('B4GainIdle'),.061)))),
        *raw[8:]])
def aisle(src,out=False):
    # Follow the shoulder around 07B before sitting. Continue to run the
    # vendor's gimbal, audible latch, 07A buckle and pressure equalisation.
    k='Unfasten' if out else 'Settle'
    route='Out' if out else 'In'
    rows=src[k].splitlines()
    ix=next(j for j,line in enumerate(rows)if line.strip().startswith('(`self.K2_SetActorLocation` '))
    base=rows[ix].strip().removeprefix('(`self.K2_SetActorLocation` ')[:-1]
    time='_output_get'
    def ease(a,b):
        r=m('MapRangeClamped',time,a,b,0.,1.)
        return mul(r,r,minus(3.,mul(2.,r)))
    def lane(name):return call('CurveVector.GetVectorValue',ref(baycurve(name)),time)
    if out:
        # The native pose is leaned back. Restore it on its own gimbal
        # until the harness has actually cleared both hips.
        target=m('VLerp','nativeEye',lane(route),ease(1.806,2.008))
        w=ease(2.454,3.804)
    else:
        target=plus(lane(route),scale(minus(me('StepIn'),vector(-55.,0.,88.)),minus(1.,ease(0.,.26))))
        w=minus(1.,ease(.29,.745))
    rows[ix:ix+1]=[bind('nativeEye',base),bind('pathEye',target),
        put('B4HipDelta',plus(lane('Suit'+route),scale(minus('nativeEye','pathEye'),w))),
        user('K2_SetActorLocation','pathEye',False,False)]
    body='\n'.join(rows)
    # Both the game ABP and the aisle curve consume normalized Settling, so use the B5 rate.
    return body
def fit_aisle(fs):
    # Board and rise clips share their source pivots with the body. Apply
    # the correction once, upstream of the wrist and headset attachments.
    j=next(j for j,f in enumerate(fs)if f.startswith('(fn `SH07Anchor`'))
    def ease(t,a,b):
        q=m('MapRangeClamped',t,a,b,0.,1.)
        return mul(q,q,minus(3.,mul(2.,q)))
    a=actorpos(me('Gimbal'))
    start=m('VLerp',minus(actorpos(),tuple3(0.,0.,82.)),a,ease(me('Settling'),.29,.745))
    end=m('VLerp',a,minus(actorpos(),tuple3(0.,0.,97.)),ease(me('StandAge'),2.454,3.804))
    fs[j]=adapt(fs[j],[(v,plus(v,me('B4HipDelta')))for v in (start,end)])
    return fs
def eye_point(pivot):
    return call('SceneComponent.GetSocketLocation',call('Actor.K2_GetRootComponent',pivot),q('Eye'))
def controls(src):
    # Existing source polls C at a different input boundary from 1/2/3,
    # so a single frame tap was being lost. Coalesce down + pressed.
    camera=src['ManualCamera'].splitlines()
    assert 'KeyName` C)'in camera[4]
    camera[4]=bind('_returnvalue_3',either(down('C','Gamepad_RightShoulder'),tap('C','Gamepad_RightShoulder')))
    assert 'CycleHeld'in camera[7]
    camera[7]=put('B4LensIdle',choose('_returnvalue_3',0.,plus(me('B4LensIdle'),dt)))+'\n'+put('CycleHeld',either('_returnvalue_3',both(me('CycleHeld'),le(me('B4LensIdle'),.052))))
    controls=src['ReadControls'].splitlines()
    # Source TWE axis sensitivity is 0.07, Polar Shift has 1.0.
    # UPlayerInput already applied it before GetInputMouseDelta. Bring the
    # car to 0.0924 deg/count at its native level 3, at the team's default
    # pilot setting of 0.105. Keyboard/analog turn rates are unchanged.
    for idx,k in ((2,'_deltax'),(3,'_deltay')):
        assert controls[idx].count(k)==1
        controls[idx]=controls[idx].replace(k,mul(k,mul(.07,div(me('PilotGain'),.105))))
    assert 'RestartHold'in controls[-3]
    controls[-3:]=[iff(inv(down(*RESTART)),put('B4RestartReady',True)),
            put('RestartHold',clamp(plus(me('RestartHold'),mul(dt,choose(both(me('B4RestartReady'),down(*RESTART)),.83,-2.9))))),
            user('B4RetryMix'),iff(ge(me('RestartHold'),.9999),user('B4Restart'))+')']
    # Gimbal is the actual Seat_07A actor captured by the original rig.
    # Eye moves with the pivot. Retain the authored compression and gimbal path during tilt.
    seat=call('Actor.K2_GetActorLocation',me('Gimbal'))
    focus=eye_point(me('Gimbal'))
    src['WalkPier']=adapt(src['WalkPier'],[('(111.4 -31.2 53.6)',seat)])
    src['Settle']=adapt(src['Settle'],[('(111.4 -18.4 76.0)',minus(focus,vector(0.,0.,64.)))])
    def guard(fn,cond):
        return adapt(src[fn],[(cond,'(and '+me('B4UseReady')+' '+cond+')')])
    return [adjust(src),'\n'.join(controls),'\n'.join(camera),aisle(src),aisle(src,True),
        guard('WalkPier','(`self.Reachable`)'),
        guard('Equalize','(and _returnvalue (or (`PlayerController.WasInputKeyJustPressed` (`GameplayStatics.GetPlayerController` 0) (struct :`KeyName` E)) (`PlayerController.WasInputKeyJustPressed` (`GameplayStatics.GetPlayerController` 0) (struct :`KeyName` Gamepad_FaceButton_Bottom))))')]
def tick(src,suit):
    run=re.findall(r'\(`self\.(\w+)`\)',src['self.ReceiveTick'])[1:]
    assert run[0]=='AdjustLook'and run[-1]=='ManualCamera',run
    normal=[increment('B4Time',dt),
        *(user(k)for k in run),*suit,user('B4Notify'),user('B4AtPort'),
        # Only a released input re-arms E. UE's repeated Pressed packet on
        # a held key must not auto-buckle or auto-release as the door opens.
        put('B4UseReady',inv(either(down(*USE),tap(*USE))))]
    return ev('self.ReceiveTick','(params (DeltaSeconds :type "Float (single-precision)"))',
        put('StepTime',clamp('DeltaSeconds',0.,.099)),put('B4Local',controlled()),
        iff(me('B4Away'),[
            increment('B4WaitTime',dt),
            iff(gt(me('B4WaitTime'),3.9),[put('B4Away',False),put('B4Warning',5.),put('B4TailAge',0.),fade(1.,0.,.197,True)])],
            iff(PENDING,user('B4Handoff'),
              iff(me('B4Local'),[
                user('B4Options'),iff(me('AllowDisplay'),user('ReviewPicture')),
                iff(both(inv(OFF),inv(me('B4Away'))),[
                    put('B4Warning',peak(0.,minus(me('B4Warning'),dt))),
                    iff(both(LINK,me('ReadyToRide')),normal,user('ReadControls'))])]))))
def methods(suit=False):
    s=parts()
    sh=[user('SH07Pose')]if suit else []
    picture=calibration.tick().replace(me('InBriefing'),OFF).replace(me('StepSeconds'),dt).replace(play('Seat',.221,1.368),'')
    return [calibration.start(),calibration.apply(),picture,init(),bindset(),ready(s),begin(sh),notify(),tail(),restart(),menu(),recover(),handshake(),onexit(),port(),released(),*controls(s),tick(s,sh)]


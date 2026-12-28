"""Native player, stage gates, body rig and diegetic controls for L_LFT. UE 5.9."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ue_nodes import *
from ue_assets import make,save,MAT,TEX,texture
import ride_spec as spec
import os
from math import radians,sin,cos

BUS=asset(PATH+'MPC_LFT_Cabin')
SKY=asset(MAT+'/MPC_LFT_Altitude')
SOUND=os.getenv('TWE_SOUND_BANK','1')=='1'
SUIT=os.getenv('TWE_SUIT','1')=='1'

def collection():
    m=make('MPC_LFT_Cabin',PATH.rstrip('/'),u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew)
    entries=list(m.get_editor_property('scalar_parameters'))
    have={str(v.get_editor_property('parameter_name')) for v in entries}
    for key in 'Hint Pull Meter Page Reset SeatLock Seated Response'.split():
        if key in have:continue
        v=u.CollectionScalarParameter()
        v.set_editor_properties(dict(parameter_name=key,default_value=0.))
        entries.append(v)
    if len(entries)>len(have):
        m.set_editor_property('scalar_parameters',entries)
        save(m)
    return m

def read(g,key,bus=BUS):
    return g.do(KML+'GetScalarParameterValue',Collection=bus,ParameterName=key)
def update(g,key,value):
    g.do(KML+'SetScalarParameterValue',Collection=BUS,ParameterName=key,ParameterValue=value)
def audible(g,name,value=1.,pitch=1.):
    if SOUND:g.play('S_LFT_'+name,value,pitch)
def cue(g,k):g.put('Prompt',k)
def stage(g,k):return g.eq(g.get('RideStage'),k)
def go(g,k):g.put('RideStage',k)
def key(g,k,alt=None,tap=False):
    a=g.down(k,tap)
    return g.either(a,g.down(alt,tap)) if alt else a
def rotate(g,target,p=0.,y=0.,r=0.):
    g.do('Actor.K2_SetActorRelativeRotation',self=g.get(target),NewRelativeRotation=g.rot(p,y,r))
def reposition(g,target,p):
    g.do('Actor.K2_SetActorRelativeLocation',self=g.get(target),NewRelativeLocation=p)
def step(g):return g.get('StepTime')
def advance(g,name,amount=1.):
    return g.put(name,g.add(g.get(name),g.mul(step(g),amount)))
def clock(g):return g.get('FlightTime')

def begin(g,rig):
    g.event('ReceiveBeginPlay')
    g.do('set CharacterMovementComponent.MaxWalkSpeed',self=g.get('CharacterMovement'),MaxWalkSpeed=284.)
    g.do('WidgetBlueprintLibrary.SetInputMode_GameOnly',PlayerController=g.pc(),bFlushInput=False)
    # One sequence animates the scene and passive mounts. No camera cuts.
    a=g.do(GS+'GetActorOfClass',ActorClass='/Script/LevelSequence.LevelSequenceActor')
    cast=g.do('cast LevelSequenceActor',Object=a).at('AsLevel Sequence Actor')
    player=g.put('TripPlayer',g.node('LevelSequenceActor.GetSequencePlayer',self=cast))
    g.do('MovieSceneSequencePlayer.SetPlayRate',self=player,PlayRate=spec.PLAY_RATE)
    for var,tag in rig.items():g.put(var,g.actor(tag))
    g.put('LookIndex',spec.DEFAULT_LOOK)
    g.put('LookGain',spec.LOOK_GAINS[spec.DEFAULT_LOOK])
    g.put('EyePitch',-2.1)
    g.put('EyeYaw',0.)
    cue(g,8)
    if SOUND:
        ambient=g.do(GS+'SpawnSound2D',Sound=asset(PATH+'Audio/S_LFT_Quay'),VolumeMultiplier=.81)
        g.put('Bed',ambient)
    g.put('ReadyToRide',True)

def tune(g):
    # Keep the whole adjustment local to the traveller. MouseX/Y are pixel
    # DELTAS after UE axis sensitivity. No application of dt or second Y flip.
    g.put('NoticeAge',g.saturate(g.sub(g.get('NoticeAge'),step(g)),0.,2.))
    minus=key(g,'Hyphen','Subtract')
    plus=key(g,'Equals','Add')
    reset=g.down('BackSpace')
    pressed=g.either(reset,g.either(minus,plus))
    g.put('AdjustTap',g.both(pressed,g.no(g.get('AdjustHeld'))))
    g.put('AdjustHeld',pressed)
    g.guard(g.get('AdjustTap'))
    now=g.get('LookIndex')
    top=len(spec.LOOK_GAINS)-1
    up=g.choose(g.eq(now,top),top,g.op('Add_IntInt',now,1))
    down=g.choose(g.eq(now,0),0,g.op('Subtract_IntInt',now,1))
    g.put('LookIndex',g.choose(reset,spec.DEFAULT_LOOK,g.choose(plus,up,down)))
    gain=spec.LOOK_GAINS[-1]
    for k,scale in enumerate(spec.LOOK_GAINS[:-1]):
        gain=g.select(g.eq(g.get('LookIndex'),k),scale,gain)
    g.put('LookGain',gain)
    g.put('NoticeAge',1.57)

def controls(g):
    md=g.node('PlayerController.GetInputMouseDelta',self=g.pc())
    for name,axis,p,n in (('PanX','DeltaX','Right','Left'),('PanY','DeltaY','Up','Down')):
        manual=g.mul(g.axis(p,n),g.mul(step(g),84.))
        g.put(name,g.add(g.mul(md.at(axis),g.get('LookGain')),manual))
    # Any intentional look cancels the remaining V recenter, including arrow keys.
    moving=g.ge(g.add(g.k('Abs',A=g.get('PanX')),g.k('Abs',A=g.get('PanY'))),.018)
    g.put('LookBack',g.select(moving,0.,g.get('LookBack')))
    g.put('Tighten',g.either(key(g,'SpaceBar','LeftMouseButton'),g.down('Gamepad_RightTrigger')))
    r=g.saturate(g.add(g.get('RestartHold'),g.mul(step(g),g.select(key(g,'R','Gamepad_Special_Left'),.83,-2.9))))
    r=g.put('RestartHold',r)
    g.guard(g.ge(r,.9999))
    g.do(GS+'OpenLevel',LevelName=spec.MAP)

def walk(g):
    g.guard(stage(g,0))
    y=g.put('EyeYaw',g.k('NormalizeAxis',Angle=g.add(g.get('EyeYaw'),g.get('PanX'))))
    p=g.put('EyePitch',g.saturate(g.add(g.get('EyePitch'),g.get('PanY')),-81.,81.))
    g.look(g.rot(p,y))
    for direction,pos,neg in (('Forward','W','S'),('Right','D','A')):
        world=g.k('Get'+direction+'Vector',InRot=g.rot(0.,g.get('EyeYaw')))
        g.do('self.AddMovementInput',WorldDirection=world,ScaleValue=g.axis(pos,neg))
    delta=g.k('Vector_Distance2D',V1=g.here(),V2=spec.unreal(spec.SEAT))
    near=g.put('Reachable',g.lt(delta,spec.INTERACT_RADIUS))
    crossed=g.ge(g.k('BreakVector',InVec=g.here()).at('X'),-545.)
    cue(g,g.choose(near,1,g.choose(crossed,0,8)))
    g.guard(g.both(g.get('Reachable'),key(g,'E','Gamepad_FaceButton_Bottom',True)))
    g.put('StepIn',g.here())
    g.put('FirstLook',g.eye())
    g.do('CharacterMovementComponent.StopMovementImmediately',self=g.get('CharacterMovement'))
    g.do('CharacterMovementComponent.DisableMovement',self=g.get('CharacterMovement'))
    g.do('self.SetActorEnableCollision',bNewActorEnableCollision=False)
    g.put('Settling',0.)
    go(g,1)
    cue(g,15)
    audible(g,'Settle')
    if SOUND:
        g.guard(g.node('KismetSystemLibrary.IsValid',Object=g.get('Bed')))
        g.do('AudioComponent.FadeOut',self=g.get('Bed'),FadeOutDuration=2.31,FadeVolumeLevel=0.)

def sit(g):
    g.guard(stage(g,1))
    t=advance(g,'Settling',1./spec.SIT_TIME)
    # Turn past the air-side armrest before lowering the eye onto the back pad.
    end=spec.seated()
    start=g.get('StepIn')
    arc=g.vec(91.4,29.,100.6)
    s=g.ease(t,0.,1.)
    v=g.vmix(g.vmix(start,arc,s),g.vmix(arc,end,s),s)
    v=g.op('Add_VectorVector',v,g.vec(0.,0.,g.mul(g.k('Sin',A=g.mul(g.saturate(t),3.141593)),5.7)))
    g.locate(v)
    head=g.turn(g.get('FirstLook'),g.rot(-12.7,84.2),g.ease(g.get('Settling'),.04,.669))
    g.look(g.turn(head,g.rot(-69.4,90.),g.ease(g.get('Settling'),.484,1.)))
    g.guard(g.ge(g.get('Settling'),1.))
    g.put('PullReady',g.no(g.get('Tighten')))
    g.put('Harness',0.)
    g.put('StaringTime',0.)
    go(g,2)

def fasten(g):
    g.guard(stage(g,2))
    ready=g.put('PullReady',g.either(g.get('PullReady'),g.no(g.get('Tighten'))))
    cue(g,g.choose(ready,2,6))
    g.guard(g.get('PullReady'))
    pulled=g.get('Tighten')
    if SOUND:g.call('Ratchet')
    delta=g.mul(step(g),g.select(pulled,1./spec.BELT_TIME,-1.246))
    amount=g.put('Harness',g.saturate(g.add(g.get('Harness'),delta)))
    g.guard(g.ge(amount,.99999))
    go(g,3)
    g.put('LockAge',0.)
    cue(g,3)
    update(g,'SeatLock',1.)
    audible(g,'Buckle')

def launch(g):
    g.guard(stage(g,3))
    t=g.put('LockAge',g.saturate(g.add(g.get('LockAge'),step(g)),0.,spec.LOCK_TIME))
    # A quiet look at 07B. The sky can't go by while the passenger
    # is still studying the rose. V requests the same turn without a mouse.
    g.put('AskedWindow',g.either(g.get('AskedWindow'),key(g,'V','Gamepad_FaceButton_Top',True)))
    hold=g.ge(t,2.431)
    cue(g,g.choose(hold,g.choose(g.get('FacingOut'),15,4),3))
    g.guard(hold)
    looking=g.lt(g.get('TurnHead'),-66.)
    for head,var in (('TurnHead','FromTurn'),('NodHead','FromPitch')):
        g.put(var,g.select(g.get('FacingOut'),g.get(var),g.get(head)))
    requested=g.either(g.get('AskedWindow'),looking)
    g.put('FacingOut',g.either(g.get('FacingOut'),requested))
    g.guard(g.get('FacingOut'))
    rate=g.select(g.lt(g.get('FromTurn'),-61.),1.531,.683)
    g.put('WindowTurn',g.saturate(g.add(g.get('WindowTurn'),g.mul(step(g),rate))))
    g.guard(g.ge(g.get('WindowTurn'),.9999))
    g.guard(g.ge(t,spec.LOCK_TIME))
    g.do('MovieSceneSequencePlayer.Play',self=g.get('TripPlayer'))
    g.put('LockAge',spec.LOCK_TIME)
    go(g,4)
    cue(g,15)
    audible(g,'Departure')
def flight(g):
    g.guard(stage(g,4))
    t=g.put('FlightTime',read(g,'Seconds',SKY))
    # The seconds channel follows the actually evaluated sequence, including stalls.
    cue(g,g.choose(g.both(g.ge(t,.27),g.lt(t,2.724)),9,15))
    g.guard(g.ge(g.get('FlightTime'),41.96))
    go(g,5)
    g.put('DockAge',0.)
    cue(g,5)
def riding(g):
    # Avoid repeating any search or timeline operation during the flight.
    g.guard(g.both(g.ge(g.get('RideStage'),2),g.lt(g.get('RideStage'),6)))
    a=advance(g,'StaringTime')
    g.put('LookBack',g.select(key(g,'V','Gamepad_FaceButton_Top',True),.74,g.saturate(g.sub(g.get('LookBack'),step(g)))))
    damp=g.ge(g.get('LookBack'),.014)
    for var,delta,lo,hi in (('TurnHead','PanX',-255.,255.),('NodHead','PanY',-166.,166.)):
        pan=g.saturate(g.add(g.get(var),g.select(g.eq(g.get("LensIndex"),0),g.get(delta),0.)),lo,hi)
        locked=g.both(stage(g,3),g.either(g.lt(g.get('LockAge'),2.04),g.get('FacingOut')))
        return_to_view=g.either(g.both(damp,g.no(stage(g,3))),locked)
        g.put(var,g.select(return_to_view,g.follow(g.get(var),0.,7.8),pan))
    strength=g.put('Tilt',g.ease(g.get('LockAge'),1.04,2.68))
    rotate(g,'Gimbal',r=g.mul(strength,spec.RECLINE))
    arch=g.ease(g.get('LockAge'),.18,1.136)
    rotate(g,'LiftBar',r=g.mix(-94.,0.,arch))
    g.put('Attention',g.add(g.get('LockAge'),g.mul(clock(g),1./spec.PLAY_RATE)))
    g.call('RideMotion','FollowWindow')
def motion(g):
    t=clock(g)
    # Damped, band-limited head motion. A small inertial lag accompanies the pressure pulse.
    sun=g.mul(g.ease(t,2.58,3.72),g.sub(1.,g.ease(t,10.75,16.9)))
    kick=g.mul(g.ease(t,2.52,2.87),g.sub(1.,g.ease(t,3.12,3.6)))
    release=g.mul(g.ease(t,19.83,20.21),g.sub(1.,g.ease(t,20.37,21.48)))
    # Same induction pulse as the clamp, single acceleration and decay.
    # No input gain or sign changes, including while switching cameras.
    pull=g.mul(read(g,'Induction',SKY),1.134)
    g.put('Load',g.add(g.add(sun,g.mul(kick,1.361)),g.add(release,pull)))
    x=g.mul(g.k('Sin',A=g.mul(t,21.964)),.15)
    h=g.mul(g.k('Sin',A=g.mul(t,51.84)),.24)
    breathing=g.mul(g.k('Sin',A=g.mul(g.get('StaringTime'),1.553)),.19)
    jitter=g.mul(g.add(x,h),g.get('Load'))
    v=g.vmix(spec.seated(),spec.seated(spec.RECLINE),g.get('Tilt'))
    v=g.op('Add_VectorVector',v,g.vec(g.mul(x,g.get('Load')),g.mul(g.get('Load'),-.61),g.add(g.sub(breathing,g.mul(g.get('Load'),1.27)),jitter)))
    # Turn and lean over the outboard armrest. Blend back over the seat
    # if the player turns to inspect the cabin or looks down at the buckle.
    side=g.ease(g.get('WindowTurn'),.063,1.)
    side=g.mul(side,g.sub(1.,g.ease(g.get('TurnHead'),23.,76.)))
    side=g.mul(side,g.ease(g.get('NodHead'),-59.,-17.))
    v=g.op('Add_VectorVector',v,g.vmix((0.,0.,0.),(20.8,14.37,9.31),side))
    g.locate(v)
def follow(g):
    t=clock(g)
    gaze=g.get('Attention')
    # Keep the head moving with the local passenger even in an exterior view.
    viewing=g.both(stage(g,3),g.get('FacingOut'))
    swing=g.ease(g.get('WindowTurn'))
    base_y=g.mix(90.,113.6,g.ease(gaze,1.042,2.726))
    base_y=g.mix(base_y,7.1,swing)
    base_y=g.add(base_y,g.mix(0.,-9.3,g.ease(t,3.12,10.61)))
    base_y=g.add(base_y,g.mix(0.,8.782,g.ease(t,12.6,18.634)))
    base_y=g.add(base_y,g.mix(0.,-6.6,g.ease(t,28.46,35.172)))
    sway=g.mul(g.k('Sin',A=g.mul(t,27.719)),g.mul(g.get('Load'),.171))
    # Clamp the accumulated input itself, not just the rendered head. In
    # particular the latch animation starts almost at the lower pitch stop.
    # A one-count change away from either stop has to work immediately.
    def bounded(actual,stored,anchor,minimum,maximum):
        clamped=g.saturate(g.get(actual),g.sub(minimum,anchor),g.sub(maximum,anchor))
        raw=g.put(actual,g.select(viewing,g.get(actual),clamped))
        delta=g.select(viewing,g.mul(g.get(stored),g.sub(1.,swing)),raw)
        return g.saturate(g.add(anchor,delta),minimum,maximum)
    yaw=bounded('TurnHead','FromTurn',g.add(base_y,sway),-106.,169.)
    pitch=g.mix(g.mix(-69.4,-9.1,g.ease(gaze,.419,2.296)),-4.4,swing)
    for start,end,delta in ((2.01,5.41,-7.2),(5.46,10.61,16.1),(10.964,15.624,-7.782),(16.29,23.76,-4.64),(28.187,35.69,19.13),(36.12,41.466,-10.67)):
        pitch=g.add(pitch,g.mul(g.ease(t,start,end),delta))
    vibration=g.mul(g.get('Load'),g.add(g.mul(g.k('Sin',A=g.mul(t,38.117)),.282),-.861))
    pitch=bounded('NodHead','FromPitch',g.add(pitch,vibration),-81.,72.)
    # Slight acceleration roll as the passenger turns through the shoulder
    # hoop. Return to a level view as the cabin reaches its berth.
    lean=g.mul(g.ease(g.get('WindowTurn'),.02,1.),g.sub(1.,g.ease(t,7.3,11.77)))
    surge=g.mul(g.ease(t,2.25,4.69),g.sub(1.,g.ease(t,5.34,9.03)))
    passBy=g.mul(g.ease(t,14.071,15.866),g.sub(1.,g.ease(t,16.02,18.56)))
    settle=g.mul(g.ease(t,26.66,35.261),g.sub(1.,g.ease(t,35.61,41.23)))
    roll=g.add(g.add(g.mul(lean,2.236),g.mul(surge,-12.451)),g.add(g.mul(passBy,-2.26),g.mul(settle,-3.37)))
    g.look(g.rot(pitch,yaw,roll))
    if SUIT:
        g.guard(g.no(g.eq(g.get('LensIndex'),0)))
        # The external helmet sits on the reclined shoulder ring. Its turning
        # range is shorter than that of the player's view through the glass.
        horizontal=g.saturate(g.mul(g.sub(yaw,90.),.813),-76.,55.)
        vertical=g.saturate(g.mul(pitch,-.749),-16.,21.)
        rotate(g,'Helmet07A',p=g.add(g.mul(vertical,-.768),-.513),y=horizontal,r=g.mul(vertical,.43))

def feedback(g):
    update(g,'Page',g.k('Conv_IntToDouble',InInt=g.get('Prompt')))
    update(g,'Hint',g.k('Conv_IntToDouble',InInt=g.get('RideStage')))
    update(g,'Meter',g.get('Harness'))
    update(g,'Reset',g.get('RestartHold'))
    response=g.add(1.,g.k('Conv_IntToDouble',InInt=g.get('LookIndex')))
    update(g,'Response',g.select(g.ge(g.get('NoticeAge'),.001),response,0.))

def hud():
    tex=texture('T_LFT_Seat_HUD.png')
    w=Writer('BP_LFT_CabinHUD',u.HUD)
    g=w.graph()
    event=g.event('ReceiveDrawHUD')
    sx=g.k('Conv_IntToDouble',InInt=event.at('SizeX'))
    sy=g.k('Conv_IntToDouble',InInt=event.at('SizeY'))
    ratio=g.k('FMin',A=g.mul(sx,1./1660.),B=g.mul(sy,1./998.))
    w0=g.mul(ratio,471.)
    h0=g.mul(ratio,58.875)
    y=g.sub(sy,g.mul(h0,2.64))
    progress=read(g,'Meter')
    restart=read(g,'Reset')
    back=g.ge(restart,.058)
    response=read(g,'Response')
    ordinary=read(g,'Page')
    # One temporary line replaces the hint. It clears without a menu.
    tip=g.add(15.,response)
    row=g.select(back,7.,g.select(g.ge(response,.5),tip,ordinary))
    g.guard(g.either(g.lt(row,15.),g.ge(row,16.)))
    g.do('self.DrawTexture',Texture=tex.get_path_name(),ScreenX=g.mul(g.sub(sx,w0),.5),ScreenY=y,
         ScreenW=w0,ScreenH=h0,TextureU=0.,TextureV=g.mul(row,1./32.),TextureUWidth=1.,TextureVHeight=1./32.)
    g.guard(g.either(back,g.both(g.ge(row,1.9),g.lt(row,2.1))))
    wbar=g.mul(w0,.491)
    l=g.mul(g.sub(sx,wbar),.5)
    for u0,col in ((wbar,'(R=0.028,G=0.033,B=0.04,A=0.8)'),(g.mul(wbar,g.select(back,restart,progress)),'(R=1.0,G=0.562,B=0.192,A=0.993)')):
        g.do('self.DrawRect',RectColor=col,ScreenX=l,ScreenY=g.add(y,h0),ScreenW=u0,ScreenH=g.mul(ratio,2.7))
    return w.save()

def build():
    collection()
    funcs=dict(AdjustLook=tune,ReadControls=controls,WalkPier=walk,Settle=sit,Fasten=fasten,LockRelease=launch,
               TrackFlight=flight,SeatRig=riding,RideMotion=motion,FollowWindow=follow,StatusLight=feedback)
    flow=[k for k in funcs if k not in ('RideMotion','FollowWindow')]
    rig=dict(Gimbal='Seat_07A',LiftBar='Bar_07A')
    variables={'float':'LookGain NoticeAge StepTime EyeYaw EyePitch PanX PanY Harness LockAge FlightTime DockAge Settling RestartHold StaringTime NodHead TurnHead LookBack Tilt Load Attention FromTurn FromPitch WindowTurn',
               'int':'RideStage Prompt LookIndex','bool':'AdjustTap AdjustHeld ReadyToRide PullReady Tighten Reachable AskedWindow FacingOut',
               'rotator':'FirstLook','vector':'StepIn',u.LevelSequencePlayer:'TripPlayer'}
    if SUIT:
        from ue_fit import fit
        fit(variables,rig,funcs,flow)
        from ue_arrival import arrival
        arrival(variables,rig,funcs,flow)
    if SOUND:
        from ue_sound import cues
        cues(variables,funcs,flow)
    from ue_pov import bind
    bind(variables,rig,funcs,flow)
    variables[u.Actor]=' '.join(rig)
    char=Writer('BP_LFT_Traveller',u.Character,list(funcs),variables)
    for name,fn in funcs.items():fn(char.graph(name))
    g=char.graph()
    begin(g,rig)
    delta=g.event('ReceiveTick',846).at('DeltaSeconds')
    g.guard(g.get('ReadyToRide'))
    g.put('StepTime',g.saturate(delta,0.,.099))
    g.call(*flow)
    rider=char.save()
    status=hud()
    Writer('BP_LFT_Mode',u.GameModeBase).save(dict(default_pawn_class=rider,hud_class=status))
    u.log('TWE_BOARDING_BLUEPRINTS_OK')

if __name__=='__main__':build()

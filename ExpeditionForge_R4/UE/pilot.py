import rs_presence
from actions import *
import keeper,calibration
import story,sector,kit,operation,feedback,storymix,gallery,cadence,plumes,impetus,bounce,footwork,particles
from ps_anim import KEYS,OUTER
P={}
import suit_cues
suit_cues.declare(P)
def field(k,kind,default,helptext):
    P[k]=(kind,default,'01   Feel',helptext,True)
for k,v,txt in [
    ('TravelSpeed',181.,'Walking speed, cm/s'),('DashSpeed',424.,'Sprint speed, cm/s'),('DuckSpeed',112.,'Crouch speed, cm/s'),
    ('LaunchSpeed',438.,'Jump velocity, cm/s'),('LookScale',.105,'Mouse sensitivity, degrees per count'),('FieldWide',90.,'Horizontal field of view'),('FieldTight',64.,'Focused field of view'),
    ('HandSwing',1.,'Motion scale, 0 to 1'),('CameraSway',.66,'Camera motion scale, 0 to 1'),
    ('TimeExchange',1.70,'Energy core animation duration'),('TimeSelect',.80,'Equipment change duration'),
    ('IntervalLux',.100,'Blue pulse cadence'),('IntervalIon',.150,'Amber pulse cadence'),('TrialDuration',30.,'Countdown duration in seconds')]:field(k,REAL,v,txt)
field('MaxLux',INT,24,'LUX cell size');field('MaxIon',INT,12,'ION cell size')
vars0(P,'GoForward GoRight MouseDX MouseDY','02   Controls')
vars0(P,'HoldRun HoldLow HoldAim HoldPulse PressPulse PressJump PressView PressReload PressSelect PressLux PressIon PressReset PressHint PressTrial PressInspect PressClean PressLow PressResetLook PressFaster PressSlower PressSide PressRig HoldOrbit ZoomIn ZoomOut PressPhoto PressExit','02   Controls',FLAG,False)
vars0(P,'UseFrameInput HeldView HeldSelect HeldLux HeldIon HeldReload HeldPhoto HeldHint HeldInspect HeldClean HeldRig HeldExit HeldLow HeldSide HeldJump HeldTrial HeldUse HeldNext HeldResetRoll','02   Controls',FLAG,False)
vars0(P,'StepSeconds LookHeading LookAngle BodyLift LandingAge PlanarSpeed LocalAhead LocalSide TravelCycle PreviousStep FallStrength MoveSum SurfaceDash LastCrouch FootTimer AirClock GraceTime JumpBuffer','03   Motor')
vars0(P,'GroundedLow LowLatched LastAir PrevLow IsAirborne Sprinting GoLow StepLeft BlockRelease','03   Motor',FLAG,False)
vars0(P,'ThirdPerson ShoulderFlip HintsHidden CleanView IsSlow DrawRig FreezePose OrbitActive CameraClose','04   Camera',FLAG,False)
vars0(P,'EyeFov OrbitYaw OrbitTilt OrbitAlpha OrbitDistance OrbitHold SuitBounceMix','04   Camera')
vars0(P,' '.join(KEYS),'05   Animation')
vars0(P,'IsIon Changing Reloading ChangeQueued ReloadQueued FXEnabled','06   Equipment',FLAG,False)
vars0(P,'SelectClock CellClock PulseAge HitAge CellRatio FireBuffer','06   Equipment')
vars0(P,'LuxCharge IonCharge ActiveCharge Capacity','06   Equipment',INT,0)
vars0(P,'RayOrigin RayEnd RayStart SurfaceAxis','07   Pulse',BL.get_struct_type(u.Vector.static_struct()),None)
vars0(P,'StrideSlot','03   Motor',INT,0)
vars0(P,'TotalPulses TotalHits Combo PersonalBest PreviousResult BestCombo LastCount LastStreak','08   Test',INT,0)
vars0(P,'TimeLeft ResultClock','08   Test')
vars0(P,'InTrial HasResult','08   Test',FLAG,False)
for k,v in dict(LandingAge=5.,HitAge=5.,PulseAge=5.,FootTimer=1.,OrbitDistance=246.,ShoulderFlip=False,EyeFov=90.,CellRatio=1.,LuxCharge=24,IonCharge=12,ActiveCharge=24,Capacity=24).items():P[k]=(P[k][0],v,*P[k][2:])
sector.decl(P);story.declare(P);gallery.decl(P);operation.declare(P);feedback.declare_sounds(P);storymix.declare(P);cadence.declare(P);plumes.declare(P);impetus.rigvars(P);footwork.setup(P)
keeper.declare(P);calibration.declare(P)
def rig(b):
    keeper.install(b);feedback.mount(b);storymix.mount(b);plumes.mount(b);bounce.install(b);particles.install(b)
    sub(b,'Orbit',u.SpringArmComponent)
    sub(b,'Sight',u.CameraComponent,'Orbit')
    sub(b,'Sleeves',u.SkeletalMeshComponent,'Sight')
    for k,asset,fp in [('Emitter','Lux',True),('Pack','Lux',False),('Cartridge','Cell',True),('Core','Cell',False),('Beam','Filament',False),('Echo','Wave',False)]:
        sub(b,k,u.StaticMeshComponent)
    build(b)
    kit.pieces(b)
    boom=sub(b,'Orbit',u.SpringArmComponent)
    props(boom,target_arm_length=0.,relative_location=V(3.,0.,70.4),use_pawn_control_rotation=True,do_collision_test=False,probe_size=12.,enable_camera_lag=False,enable_camera_rotation_lag=False)
    cam=sub(b,'Sight',u.CameraComponent,'Orbit')
    props(cam,auto_activate=True,field_of_view=90.,enable_first_person_scale=True,first_person_scale=.30,use_pawn_control_rotation=False)
    c=skeletal(sub(b,'Sleeves',u.SkeletalMeshComponent,'Sight'),True)
    props(c,relative_location=V(-3.,0.,-162.4))
    for k,asset,fp in [('Emitter','Lux',True),('Pack','Lux',False),('Cartridge','Cell',True),('Core','Cell',False),('Beam','Filament',False),('Echo','Wave',False)]:
        prop(b,k,asset,fp,k in ('Beam','Echo'))
    h=defaults(b,P)
    props(h,use_controller_rotation_yaw=False,use_controller_rotation_pitch=False,use_controller_rotation_roll=False,base_eye_height=70.4,crouched_eye_height=49.5,jump_max_count=1,jump_max_hold_time=0.)
    h.capsule_component.set_capsule_size(38.,92.)
    h.capsule_component.set_collision_response_to_channel(u.CollisionChannel.ECC_VISIBILITY,h.capsule_component.get_collision_response_to_channel(u.CollisionChannel.ECC_WORLD_STATIC))
    c=h.character_movement
    props(c,nav_agent_props=props(get(c,'nav_agent_props'),can_crouch=True),crouched_half_height=68.,max_step_height=30.,max_walk_speed=181.,max_walk_speed_crouched=112.,jump_z_velocity=438.,gravity_scale=1.15,max_acceleration=1760.,braking_deceleration_walking=1380.,ground_friction=5.3,air_control=.43,orient_rotation_to_movement=False)
    body=skeletal(h.mesh,False);kit.fit(body);bounce.rig(b,body);rs_presence.install(b,body)
    props(body,relative_location=V(0.,0.,-93.93),relative_rotation=R())
    return propertyset(c,'crouched_half_height max_walk_speed jump_z_velocity')|propertyset(body,'relative_location skeletal_mesh_asset anim_class')
def raw_input():
    out=[bind('(dx dy)',call('PlayerController.GetInputMouseDelta',pc())),put('MouseDX','dx'),put('MouseDY','dy')]
    for n,a,b in [('GoForward','W','S'),('GoRight','D','A')]:
        out.append(put(n,minus(select(down(a)),select(down(b)))))
    for n,keys in [('Run','LeftShift RightShift'),('Low','LeftControl RightControl'),('Aim','RightMouseButton'),('Pulse','LeftMouseButton'),('Orbit','LeftAlt MiddleMouseButton')]:
        out.append(put('Hold'+n,down(*keys.split())))
    for k,keys in [('Pulse','LeftMouseButton'),('Jump','SpaceBar'),('View','V'),('Reload','R'),('Select','Q MouseScrollUp MouseScrollDown'),('Lux','One'),('Ion','Two'),('Reset','Home'),('Hint','F1 H'),('Trial','G'),('Inspect','T'),('Clean','F2'),('Low','C'),('ResetLook','Zero'),('Faster','Equals Add'),('Slower','Hyphen Subtract'),('Side','X'),('Rig','F3'),('Photo','P'),('Exit','Escape')]:
        event=call('PlayerController.WasInputKeyJustReleased',pc(),key('Home')) if k=='Reset' else tap(*keys.split())
        if k in ('View','Select','Lux','Ion','Reload','Photo','Hint','Inspect','Clean','Rig','Exit','Low','Side','Jump','Trial'):
            out.extend([put('Press'+k,both(event,inv(me('Held'+k)))),put('Held'+k,down(*keys.split()))])
        else:out.append(put('Press'+k,event))
    out.extend([put('ZoomIn',eventkey('MouseScrollUp')),put('ZoomOut',eventkey('MouseScrollDown'))])
    return fn('GatherInput',*out,*sector.bindings(),*gallery.keyset())
def connect():
    return fn('Mount',*(call('ActorComponent.AddTickPrerequisiteActor',me(c),g('GetPlayerCharacter',0))for c in ('Mesh','Sleeves','Orbit')),
        attach('Sight','Orbit','SpringEndpoint'),*attach_tools(),*kit.connections(),*plumes.connect(),user('Perspective'))
def perspective():
    shoulder=me('ThirdPerson');near=inv(shoulder)
    return fn('Perspective',put('CameraClose',False),*kit.show(shoulder),*(visible(n,near) for n in ['Sleeves','Emitter']),visible('Cartridge',near),*(visible(n,shoulder) for n in ['Mesh','Pack']),visible('Core',shoulder),
        seton('SpringArmComponent',me('Orbit'),'bDoCollisionTest',shoulder),seton('SpringArmComponent',me('Orbit'),'TargetArmLength',choose(shoulder,256.,0.)),
        seton('SpringArmComponent',me('Orbit'),'SocketOffset',vector(0.,choose(shoulder,choose(me('ShoulderFlip'),-53.,53.),0.),choose(shoulder,15.,0.))))

def prefs():
    return fn('PilotSettings',
        # The manual consumes the escape event. It must not also skip a
        # sequence or exit a course on the frame that gameplay resumes.
        iff(both(me('InStory'),me('InBriefing'),tap('End')),sysop('QuitGame',pc(),q('Quit'),False)),
        iff(me('PressExit'),iff(me('HintsHidden'),[
            put('HintsHidden',False),put('PressExit',False),put('PressHint',False)],
            iff(both(me('InStory'),me('FreezePose')),[put('FreezePose',False),put('PressExit',False)],
                iff(inv(either(me('InCut'),both(eq(me('Chapter'),7),ge(me('Checkpoint'),3)))),
                    iff(me('InStory'),[put('PressHint',True),put('PressExit',False)],sysop('QuitGame',pc(),q('Quit'),False)))))),
        iff(me('PressHint'),[put('HintsHidden',inv(me('HintsHidden'))),iff(either(me('InField'),me('InGallery')),put('CleanView',False))]),
        put('InBriefing',both(either(me('InField'),me('InGallery')),me('HintsHidden'))),
        iff(me('PressRig'),put('DrawRig',inv(me('DrawRig')))),
        iff(both(me('PressClean'),inv(me('InBriefing'))),put('CleanView',inv(me('CleanView')))),
        iff(both(me('PressInspect'),inv(me('InTrial')),inv(me('InCut'))),[put('IsSlow',inv(me('IsSlow'))),g('SetGlobalTimeDilation',choose(me('IsSlow'),.32,1.)),play('View',.32,.84)]),
        iff(both(me('PressView'),inv(me('ObserverCamera'))),[put('ThirdPerson',inv(me('ThirdPerson'))),user('Perspective'),play('View',.36)]),
        iff(both(me('PressSide'),inv(me('InSpace')),inv(me('Driving')),inv(me('Seated'))),[put('ShoulderFlip',inv(me('ShoulderFlip'))),user('Perspective')]),
        iff(me('PressFaster'),put('LookScale',least(.485,plus(me('LookScale'),.0125)))),
        iff(me('PressSlower'),put('LookScale',peak(.0175,minus(me('LookScale'),.0125)))),
        iff(me('PressResetLook'),put('LookScale',.105)))
def steer():
    return fn('Look',
        iff(inv(me('ThirdPerson')),[put('OrbitYaw',0.),put('OrbitTilt',0.),put('OrbitAlpha',0.)]),
        bind('response',mul(me('LookScale'),mix(1.,.68,me('Zoom')))),
        iff(me('OrbitActive'),[
            put('OrbitYaw',m('NormalizeAxis',plus(me('OrbitYaw'),mul(me('MouseDX'),me('LookScale'),1.485)))),
            put('OrbitTilt',clamp(plus(me('OrbitTilt'),mul(me('MouseDY'),me('LookScale'))),minus(-64.,me('LookAngle')),minus(63.,me('LookAngle'))))
        ],[
            sm('OrbitYaw',0.,17.),sm('OrbitTilt',0.,17.),
            put('LookHeading',m('NormalizeAxis',plus(me('LookHeading'),mul(me('MouseDX'),'response'),me('SightDX')))),
        put('LookAngle',clamp(plus(me('LookAngle'),mul(me('MouseDY'),'response'),me('SightDY')),-82.,84.))]),
        call('Controller.SetControlRotation',user('GetController'),rot(plus(me('LookAngle'),me('OrbitTilt')),plus(me('LookHeading'),me('OrbitYaw')))),
        user('K2_SetActorRotation',rot(0.,me('LookHeading')),False))
def motor():
    cm=me('CharacterMovement');active=both(inv(me('Changing')),inv(me('Reloading')))
    # Read the actual crouch state: collision can prevent the capsule from standing.
    return fn('Motor',
        put('IsAirborne',call('NavMovementComponent.IsFalling',cm)),
        put('GroundedLow',me('bIsCrouched')),
        iff(me('PressLow'),put('LowLatched',inv(me('LowLatched')))),
        iff(me('PressJump'),[put('JumpBuffer',.16),put('LowLatched',False)]),
        put('GoLow',either(me('HoldLow'),me('LowLatched'))),
        iff(me('GoLow'),user('Crouch'),user('UnCrouch')),
        iff(both(gt(me('JumpBuffer'),0.),inv(me('IsAirborne')),inv(me('GoLow')),inv(me('GroundedLow'))),
            [user('Jump'),put('JumpBuffer',0.)],user('StopJumping')),
        put('JumpBuffer',peak(0.,minus(me('JumpBuffer'),me('StepSeconds')))),
        put('Sprinting',both(me('HoldRun'),inv(me('HoldAim')),inv(me('HoldPulse')),inv(me('GroundedLow')),active,gt(me('PulseAge'),.24))),
        bind('across',gt(ab(me('GoRight')),.40)),bind('reverse',lt(me('GoForward'),-.40)),
        bind('oblique',both('across',gt(ab(me('GoForward')),.40))),
        bind('factor',choose('oblique',choose('reverse',.84,.95),choose(either('across','reverse'),.85,1.))),
        put('SurfaceDash',mul(me('DashSpeed'),'factor')),
        seton('CharacterMovementComponent',cm,'MaxWalkSpeed',choose(me('Sprinting'),me('SurfaceDash'),mul(me('TravelSpeed'),mix(1.,.65,me('Zoom'))))),
        seton('CharacterMovementComponent',cm,'MaxWalkSpeedCrouched',mul(me('DuckSpeed'),mix(1.,.8,me('Zoom')))),
        seton('CharacterMovementComponent',cm,'JumpZVelocity',me('LaunchSpeed')),
        user('AddMovementInput',user('GetActorForwardVector'),me('GoForward'),False),
        user('AddMovementInput',user('GetActorRightVector'),me('GoRight'),False),
        iff(ne(me('GroundedLow'),me('PrevLow')),[play('SuitFold',.341,choose(me('GroundedLow'),.92,1.07)),put('PrevLow',me('GroundedLow'))]))
def altitude():
    dt=me('StepSeconds')
    return fn('Flight',
        bind('(vx vy vz)',m('BreakVector',user('GetVelocity'))),
        increment('LandingAge',dt),
        iff(me('IsAirborne'),[
            iff(both(inv(me('LastAir')),gt('vz',90.)),play('Lift',.49)),
            increment('AirClock',dt),
            put('FallStrength',peak(me('FallStrength'),clamp(div(minus(0.,'vz'),398.)))),
            put('LiftPhase',clamp(minus(.5,div('vz',mul(2.,me('LaunchSpeed'))))))
        ],[
            iff(both(me('LastAir'),gt(me('FallStrength'),.26)),[play('Land',mix(.21,.72,me('FallStrength')),m('RandomFloatInRange',.96,1.04)),put('LandingAge',0.),put('BodyLift',me('FallStrength'))]),
            put('AirClock',0.),put('FallStrength',0.)]),
        put('LastAir',me('IsAirborne')),
        sm('Air',select(me('IsAirborne')),9.,True),
        put('LandPhase',clamp(div(me('LandingAge'),.4666667))),
        put('Landing',mul(me('BodyLift'),alpha(me('LandPhase'),.115,.67),minus(1.,me('Air')),minus(1.,me('LowAlpha')))))
def gait():
    dt=me('StepSeconds')
    return fn('Footwork',
        bind('vel',user('GetVelocity')),
        put('PlanarSpeed',m('VSizeXY','vel')),
        put('LocalAhead',m('Dot_VectorVector','vel',user('GetActorForwardVector'))),
        put('LocalSide',m('Dot_VectorVector','vel',user('GetActorRightVector'))),
        bind('ahead',ab(me('LocalAhead'))),bind('side',ab(me('LocalSide'))),
        put('MoveSum',plus('ahead','side')),
        sm('TravelAlpha',clamp(div(me('PlanarSpeed'),101.)),18.),
        sm('RunAlpha',clamp(div(minus(me('PlanarSpeed'),me('TravelSpeed')),peak(1.,minus(me('SurfaceDash'),me('TravelSpeed'))))),14.5),
        sm('LowAlpha',select(me('GroundedLow')),5.5,True),
        # Split the actual velocity into one cardinal direction and its nearest diagonal.
        # At 45 degrees the diagonal action carries the entire pose.
        bind('primary',peak('side','ahead')),bind('aux',least('side','ahead')),
        bind('corner',mul(1.41421356,'aux')),bind('along',minus('primary','aux')),

        iff(gt(me('MoveSum'),6.),[
            bind('damp',choose(lt(me('TravelAlpha'),.253),144.,22.)),

            sm('LateralAlpha',select(gt('side','ahead')),'damp'),
            iff(gt('ahead',2.),sm('ReverseAlpha',select(lt(me('LocalAhead'),0.)),'damp')),
            iff(gt('side',2.),sm('LeftAlpha',select(lt(me('LocalSide'),0.)),'damp'))]),
        bind('longstride',mix(mix(mix(147.,127.,me('ReverseAlpha')),mix(268.,219.,me('ReverseAlpha')),me('RunAlpha')),mix(106.,92.3,me('ReverseAlpha')),me('LowAlpha'))),
        bind('shortstride',mix(mix(124.,216.,me('RunAlpha')),96.,me('LowAlpha'))),
        bind('crossstride',mix(mix(mix(141.,122.,me('ReverseAlpha')),mix(247.,214.,me('ReverseAlpha')),me('RunAlpha')),mix(101.,91.1,me('ReverseAlpha')),me('LowAlpha'))),
        bind('cardinal',mix('longstride','shortstride',me('LateralAlpha'))),
        # The chord joining the two clip velocities is shorter than the angular arc.
        # Blend cycle counts to reproduce the actual ground speed at intermediate angles.
        bind('crossRate',div('corner',peak(84.,'crossstride'))),
        bind('directRate',div('along',peak(84.,'cardinal'))),
        bind('rate',plus('crossRate','directRate')),
        iff(gt(me('MoveSum'),6.),sm('DiagonalAlpha',div('crossRate',peak(.0001,'rate')),choose(lt(me('TravelAlpha'),.253),144.,34.))),
        put('TravelCycle',roll(plus(me('TravelCycle'),mul('rate',dt,minus(1.,me('Air')))))),
        put('StrideForward',me('TravelCycle')),put('StrideSide',me('TravelCycle')),put('SwingPhase',me('TravelCycle')),
        put('Breath',roll(plus(me('Breath'),div(dt,mix(3.2,2.,me('Zoom')))))),
        put('ArmTravel',mul(me('TravelAlpha'),me('HandSwing'))),put('SprintArm',mul(me('RunAlpha'),me('HandSwing'))))
def footfall():
    def stepping(variant):
        fx=play(variant+'5','volume','pitch')
        for i in (4,3,2,1):fx=iff(eq(me('StrideSlot'),i-1),play(variant+str(i),'volume','pitch'),fx)
        return fx
    def tread(variant):
        return iff(gt(me('RunAlpha'),.53),stepping(variant+'Surge'),stepping(variant+'Tread'))
    return fn('Foley',
        increment('FootTimer',me('StepSeconds')),
        bind('stance',roll(plus(me('TravelCycle'),mix(mix(.270,.140,me('RunAlpha')),.301,me('LowAlpha'))))),
        bind('leftNow',ge('stance',.5)),
        iff(both(ne('leftNow',me('StepLeft')),gt(me('PlanarSpeed'),31.),inv(me('IsAirborne')),gt(me('FootTimer'),.114),gt(me('LandingAge'),.18)),[
            bind('volume',mul(mix(mix(.343,.506,me('RunAlpha')),.186,me('LowAlpha')),choose(gt(me('VoiceCode'),0),.714,1.),choose(both(eq(me('Chapter'),1),inv(me('RoadClosed'))),.853,1.))),
            bind('pitch',mul(m('RandomFloatInRange',.954,1.057),choose('leftNow',.988,1.019))),
            iff(both(me('InStory'),eq(me('Chapter'),1),inv(me('RoadClosed'))),tread('Snow'),
                iff(both(me('InStory'),either(eq(me('Chapter'),3),eq(me('Chapter'),5),eq(me('Chapter'),4))),
                    tread('Deck'),tread(''))),
            put('StrideSlot',m('Percent_IntInt',plus(me('StrideSlot'),m('RandomIntegerInRange',1,3)),5)),
            put('FootTimer',0.)]),
        put('StepLeft','leftNow'))

def visibility():
    full=both(me('ThirdPerson'),inv(me('CameraClose')))
    return fn('WallClearance',
        bind('gap',vsize(minus(component('Sight','K2_GetComponentLocation'),component('Orbit','K2_GetComponentLocation')))),
        bind('clipped',both(me('ThirdPerson'),lt('gap',choose(me('CameraClose'),87.,69.)))),
        iff(ne(me('CameraClose'),'clipped'),[
            put('CameraClose','clipped'),*kit.show(full),*(visible(n,inv(full)) for n in ['Sleeves','Emitter']),visible('Cartridge',inv(full)),*(visible(n,full) for n in ['Mesh','Pack']),visible('Core',full)]))
def cam():
    return fn('Optics',
        bind('strength',mul(me('CameraSway'),minus(1.,me('Zoom')),minus(1.,me('Air')),me('TravelAlpha'))),
        bind('angle',mul(me('TravelCycle'),6.2831853)),
        bind('rock',mul(m('Sin','angle'),'strength',mix(.52,1.2,me('RunAlpha')))),
        bind('bounce',mul(m('Cos',plus(mul('angle',2.),.355)),'strength',mix(.74,1.81,me('RunAlpha')))),
        bind('absorb',mul(3.2,me('Landing'),m('Sin',mul(me('LandPhase'),4.12)),me('CameraSway'))),
        bind('height',minus(plus(70.4,choose(me('GroundedLow'),24.,0.),'bounce'),plus(mul(43.,me('LowAlpha')),'absorb'))),
        bind('swingFactor',mul(minus(1.,me('OrbitAlpha')),mix(1.,.173,me('Zoom')))),
        bind('back',plus(mix(309.,162.,me('Zoom')),mul(me('SpeedKick'),'swingFactor'))),
        bind('correction',choose(me('ThirdPerson'),mix(mix(23.,-5.,me('Zoom')),mix(65.,27.,clamp(div(minus(246.,me('OrbitDistance')),144.))),me('OrbitAlpha')),0.)),
        move('Orbit',vector(3.,'rock',plus(minus('height','correction'),mul(me('DragDrop'),'swingFactor',select(me('ThirdPerson')))))),
        seton('SpringArmComponent',me('Orbit'),'TargetArmLength',choose(me('ThirdPerson'),mix('back',me('OrbitDistance'),me('OrbitAlpha')),0.)),
        seton('SpringArmComponent',me('Orbit'),'SocketOffset',vector(0.,choose(me('ThirdPerson'),mul(choose(me('ShoulderFlip'),-1.,1.),plus(mix(61.,51.,me('Zoom')),mul('swingFactor',me('Trail'))),minus(1.,me('OrbitAlpha'))),0.),0.)),
        put('EyeFov',mix(plus(me('FieldWide'),mul(choose(me('InSpace'),10.1,5.618),me('CameraSway'),choose(me('InSpace'),clamp(div(me('DriftSpeed'),916.)),me('RunAlpha'))),mul(me('SoftKick'),.16,me('CameraSway'))),me('FieldTight'),mul(me('Zoom'),minus(1.,me('OrbitAlpha'))))),
        call('CameraComponent.SetFieldOfView',me('Sight'),me('EyeFov')))
def poses():
    permit=both(inv(me('Reloading')),inv(me('Changing')))
    return fn('UpperBody',
        # Native input can briefly drop the held mouse value when a separate axis
        # is released. Keep exactly one previous sample for the camera, never the pulse.
        sm('FocusRail',select(both(either(me('HoldAim'),me('HadFocus')),permit)),6.92,True),
        put('HadFocus',me('HoldAim')),
        bind('rail',me('FocusRail')),
        put('Zoom',mix('rail',mul('rail','rail',minus(3.,mul(2.,'rail'))),.72)),
        put('KickPhase',mul(.117,clamp(me('StrikeLift')))),
        put('Pulse',clamp(plus(mul(me('StrikeLift'),.663),mul(me('DrawTension'),.383)))),
        put('EquipPhase',clamp(div(me('SelectClock'),peak(.2,me('TimeSelect'))))),
        put('ExtractPhase',clamp(div(me('CellClock'),peak(.2,me('TimeExchange'))))),
        put('Switch',mul(select(me('Changing')),alpha(me('EquipPhase'),.18,.18))),
        put('Exchange',mul(select(me('Reloading')),alpha(me('ExtractPhase'),.135,.156))),
        bind('aim',mul(div(me('LookAngle'),30.),minus(1.,mul(me('Zoom'),.23)))),
        sm('PitchUp',clamp('aim'),18.),sm('PitchDown',clamp(minus(0.,'aim')),18.),
        put('Compact',select(me('IsIon'))),
        bind('special',peak(peak(me('Zoom'),me('Pulse')),peak(me('Exchange'),me('Switch')))),
        bind('bodyPose',peak(peak(me('PitchUp'),me('PitchDown')),'special')),
        put('CarryLayer',peak(choose(me('InSpace'),0.,mul(minus(1.,me('TravelAlpha')),minus(1.,me('Air')))),mix('bodyPose',peak(mul(.76,me('DrawTension')),peak(me('Zoom'),peak(me('Switch'),me('Exchange')))),me('Outside')))))
def sync(fp):
    target='Sleeves' if fp else 'Mesh'
    params=[k for k in KEYS if not fp or k not in OUTER and k not in 'StrideForward StrideSide TravelAlpha RunAlpha LowAlpha ReverseAlpha LeftAlpha LateralAlpha DiagonalAlpha CarryLayer PitchUp PitchDown'.split()]
    animtype=GLOVE if fp else ABP
    def drive(k):
        if fp:
            if k=='KickPhase':return mul(.109,clamp(me('SoftKick')),mix(1.,.732,me('Zoom')))
            if k=='Pulse':return mul(clamp(plus(mul(me('SoftKick'),.482),mul(me('DrawTension'),.276))),mix(1.,.478,me('Zoom')))
        return me(k)
    return fn('GlovePose'if fp else 'PilotPose',
        bind('inst',cast(animtype,animate(target))),*(seton(animtype,'inst',k,drive(k))for k in params))

def inspect():
    return fn('ReviewPose',
        iff(both(me('PressPhoto'),inv(me('InTrial')),inv(me('InBriefing')),inv(me('JumpQueued'))),[put('FreezePose',inv(me('FreezePose'))),play('View',.39,1.12)]),
        iff(either(me('PressReset'),both(me('PressTrial'),inv(me('InField')))),put('FreezePose',False)),
        call('ActorComponent.SetComponentTickEnabled',me('CharacterMovement'),both(inv(me('FreezePose')),inv(me('InBriefing')),inv(me('InSpace')),inv(me('ObserverCamera')),inv(operation.LOCKED))),
        # Filter one-frame key gaps between physically separate mouse axes.
        put('OrbitHold',choose(me('HoldOrbit'),peak(.044,mul(2.18,least(me('StepSeconds'),.042))),peak(0.,minus(me('OrbitHold'),me('StepSeconds'))))),
        put('OrbitActive',both(me('ThirdPerson'),either(gt(me('OrbitHold'),0.),me('FreezePose')))),
        sm('OrbitAlpha',select(me('OrbitActive')),6.1,True),
        iff(me('OrbitActive'),[
            iff(me('ZoomIn'),put('OrbitDistance',peak(98.,minus(me('OrbitDistance'),23.)))),
            iff(me('ZoomOut'),put('OrbitDistance',least(432.,plus(me('OrbitDistance'),23.)))),
            iff(either(me('ZoomIn'),me('ZoomOut')),put('PressSelect',False))],
            put('OrbitDistance',246.)))


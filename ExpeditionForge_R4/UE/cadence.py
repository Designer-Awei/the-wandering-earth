"""Keep the simulation clock, pose, optics and audio independent between presses."""
from actions import *
dt=me('StepSeconds')
am=me('IsIon')
def declare(p):
    vars0(p,'IsRepeating SurfaceFound PreviousTrigger HadFocus','16   Response',FLAG,False)
    vars0(p,'SeriesCount','16   Response',INT,0)
    vars0(p,'FocusRail SoftKick SoftHeat TriggerSilence RepeatWait StrikeRate StrikeLift StrikeSwing StrikeBias HeatLevel DrawTension ShoulderSway LookLagX LookLagY BraceLean BrakeLean Trail SpeedKick WindRoll WindPitch WindYaw DriftTurn DriftPitch DriftBank DragDrop','16   Response')
def reset():
    return fn('Settle',put('Zoom',0.),put('HadFocus',False),put('PreviousTrigger',False),put('IsRepeating',False),put('SurfaceFound',False),put('SeriesCount',0),put('FireBuffer',0.),
        *(put(k,0.) for k in 'FocusRail SoftKick SoftHeat TriggerSilence RepeatWait StrikeRate StrikeLift StrikeSwing StrikeBias HeatLevel DrawTension ShoulderSway LookLagX LookLagY BraceLean BrakeLean Trail SpeedKick WindRoll WindPitch WindYaw DriftTurn DriftPitch DriftBank DragDrop'.split()),
        put('CarrierGain',0.),put('ThrumWasOn',False),call('AudioComponent.Stop',me('Carrier')),
        visible('Beam',False),visible('Echo',False),put('FXEnabled',False),user('ClearPlumes'))
def recoil():
    # Critically damped impulse integrated exactly over a complete tick. Preserve both
    # position and velocity on the following event, even on a 30 Hz camera.
    k=choose(am,29.6,39.5)
    return fn('ElasticReturn',
        bind('omega',k),bind('decay',m('Exp',mul(-1.,'omega',dt))),
        # bind is pure in Blueprint, so use a member as a register across assignments.
        put('StrikeBias',plus(me('StrikeRate'),mul('omega',me('StrikeLift')))),
        put('StrikeLift',clamp(mul(plus(me('StrikeLift'),mul(dt,me('StrikeBias'))),'decay'),0.,1.34)),
        put('StrikeRate',mul(minus(me('StrikeRate'),mul(dt,'omega',me('StrikeBias'))),'decay')),
        sm('StrikeSwing',0.,15.),
        sm('HeatLevel',0.,choose(me('IsRepeating'),1.85,7.)),
        sm('DrawTension',select(either(me('IsRepeating'),lt(me('PulseAge'),.076))),choose(me('IsRepeating'),23.,10.1)),
        sm('ShoulderSway',mul(me('StrikeSwing'),mix(.296,.087,me('Zoom'))),14.),
        # A separate low-pass response drives the image of the hands. The original
        # fast pulse remains available to the body pose, sound, and the flash.
        put('SoftKick',mix(me('SoftKick'),me('StrikeLift'),minus(1.,m('Exp',mul(-33.,dt))))),
        put('SoftHeat',mix(me('SoftHeat'),me('HeatLevel'),minus(1.,m('Exp',mul(-21.,dt))))),
        bind('turn',choose(me('OrbitActive'),0.,div(me('LookScale'),peak(.004,dt)))),
        sm('LookLagX',clamp(div(mul(me('MouseDX'),'turn'),245.),-1.,1.),10.9),
        sm('LookLagY',clamp(div(mul(me('MouseDY'),'turn'),223.),-1.,1.),13.4))
def ignite():
    return [increment('SeriesCount'),
        put('RepeatWait',plus(choose(am,me('IntervalIon'),me('IntervalLux')),
           choose(me('IsRepeating'),clamp(me('RepeatWait'),-.081,.0),0.))),
        put('IsRepeating',True),user('ImpulseSound'),
        increment('StrikeRate',mul(choose(am,84.1,100.7),m('RandomFloatInRange',.91,1.06))),
        put('StrikeSwing',clamp(plus(mul(me('StrikeSwing'),.44),m('RandomFloatInRange',-.91,1.)),-1.,1.)),
        put('HeatLevel',clamp(plus(me('HeatLevel'),choose(am,.41,.284))))]
def controller(ready):
    return fn('PulseControl',
        increment('PulseAge',dt),increment('HitAge',dt),increment('TearAge',dt),increment('DropAge',dt),increment('CutAgeFx',dt),put('RepeatWait',peak(-.092,minus(me('RepeatWait'),dt))),
        put('FireBuffer',peak(0.,minus(me('FireBuffer'),dt))),
        iff(both(me('PressPulse'),inv(me('PreviousTrigger')),inv(me('IsRepeating'))),put('FireBuffer',.095)),
        put('PreviousTrigger',me('HoldPulse')),
        bind('want',both(ready,either(me('HoldPulse'),gt(me('FireBuffer'),0.)),gt(me('ActiveCharge'),0))),
        # Never schedule a shot during a gap. A brief debounce only keeps the
        # voice and sequence id alive when another axis releases for one tick.
        iff('want',[put('TriggerSilence',0.),iff(le(me('RepeatWait'),.00001),user('SendPulse'))],[
            increment('TriggerSilence',dt),
            iff(both(me('IsRepeating'),either(inv(ready),gt(me('TriggerSilence'),.041),le(me('ActiveCharge'),0))),user('ReleaseTone'))]),
        user('ElasticReturn'))
def camera():
    # The impulse never edits the input heading. Rotation is local to the current
    # camera (including the orbital roll). The FP rig moves around the eye, not feet.
    return fn('ShoulderCamera',
        bind('steady',minus(1.,me('OrbitAlpha'))),
        bind('fp',inv(both(me('ThirdPerson'),inv(me('CameraClose'))))),
        bind('c',mul('steady',me('CameraSway'),choose('fp',1.,.61))),
        bind('amplitude',mul('c',choose(am,1.28,1.),mix(.715,.437,me('Zoom')))),
        # Damped visor and shoulder reaction, local only. The controller heading never changes.
        bind('elapsed',clamp(div(me('WoundAge'),.318))),
        bind('settle',minus(1.,'elapsed')),
        bind('dent',mul('c',mix(.71,1.28,me('ImpactAmount')),mix(1.,.49,me('Zoom')),
            'settle','settle',m('Sin',mul('elapsed',10.17)))),
        bind('up',mul(plus(mul(.57,me('SoftKick')),mul(.337,me('SoftHeat'))),'amplitude')),
        bind('roll',plus(mul('amplitude',me('ShoulderSway'),.83),mul('c',me('WindRoll')),mul('c',me('BraceLean'),.62))),
        bind('side',mul(me('ShoulderSway'),'amplitude')),
        at('Sight',vector(minus(mul(-.644,me('SoftKick'),'c'),mul(1.73,'dent')),mul(-.45,'dent',me('ImpactSide')),0.),
            rot(plus('up',mul('c',me('WindPitch')),mul('dent',minus(.453,mul(.25,me('ImpactUp'))))),
                plus('side',mul('c',me('WindYaw'))),plus('roll',mul(1.12,'dent',me('ImpactSide'))))),
        bind('sway',mul(me('HandSwing'),mix(.74,.098,me('Zoom')))),
        bind('lift',mul(me('SoftKick'),mix(.889,.65,me('Zoom')))),
        bind('twist',rot(mul(-2.3,me('LookLagY'),'sway'),mul(-2.9,me('LookLagX'),'sway'),plus(mul(.612,me('ShoulderSway')),mul(-3.65,me('LookLagX'),'sway'),mul(-2.61,me('BraceLean'),'sway')))),
        bind('rest',m('GreaterGreater_VectorRotator',vector(-3.,0.,-162.4),'twist')),
        at('Sleeves',plus('rest',vector(plus(mul(-1.19,'lift'),mul(-.49,me('SoftHeat'))),plus(mul(.231,me('ShoulderSway')),mul(.112,'lift',me('Zoom'))),minus(mul(-.123,me('SoftHeat')),mul(98.1,me('Stowed'))))),'twist'))

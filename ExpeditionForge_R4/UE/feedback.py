"""Inside helmet sound, filtered motor beds and contact feedback. No world audio is required for play."""
from sector import *
def declare_sounds(p):
    p['BoostInterval']=(REAL,4.,'12   Sound')
    vars0(p,'BedLevel BedPitch TravelBed Onset CoolOff LeverTone Sustain RiseLevel CarrierGain','12   Sound')
    vars0(p,'WasBraking WasPushing WasBoosting ThrumWasOn IsVacuumBed','12   Sound',FLAG,False)
def mount(b):
    for n in ['PressureBed','MotorBed','Carrier']:
        audio=sub(b,n,u.AudioComponent)
        props(audio,auto_activate=False,volume_multiplier=.001,allow_spatialization=False,override_attenuation=False)
def act(component,op,*a):return call('AudioComponent.'+op,me(component),*a)
def begin():
    def start(k,v,s):
        return [act(k,'SetSound',ref(tone(s))),act(k,'SetVolumeMultiplier',v),act(k,'Play',0.)]
    return [put('IsVacuumBed',me('InSpace')),act('MotorBed','Stop'),act('PressureBed','Stop'),iff(me('InSpace'),[
        *start('PressureBed',.162,'Pressure'),*start('MotorBed',.001,'JetBed')],
        [*start('PressureBed',.121,'Hangar'),iff(me('InField'),start('MotorBed',.001,'Rail'))])]
def bykit(gen):
    def row(mode):return iff(me('IsIon'),gen('Ion'+mode),gen('Lux'+mode))
    return iff(me('InSpace'),row('V'),row('D'))
def program_gain(gain,ratio=.8715):
    # A pulse can be voiced in training worlds with no story bus.
    # Duck only close, competing transients. Keep the spatial bed intact.
    return mul(gain,choose(both(me('InStory'),me('StemReady')),minus(1.,mul(minus(1.,me('LocalDuck')),ratio)),1.))
def ticknote():
    def stem(prefix):
        mini=prefix[:3]=='Ion'
        amount=(.65 if mini else .58)if prefix[-1]=='V'else(.68 if mini else .60)
        def hit(j):return play(prefix+str(j),program_gain(amount),m('RandomFloatInRange',.986,1.014))
        return iff(eq(me('SeriesCount'),1),[
            act('Carrier','Stop'),act('Carrier','SetSound',ref(tone(prefix+'Bed'))),put('CarrierGain',.004),
            act('Carrier','SetVolumeMultiplier',.004),act('Carrier','Play',0.),hit(1)],
            iff(eq('kind',2),hit(2),iff(eq('kind',0),hit(3),hit(4))))
    return fn('ImpulseSound',bind('kind',m('Percent_IntInt',me('SeriesCount'),3)),bykit(stem))
def impact():
    def group(k,v):
        def noise(j):return play('Spark'+k+str(j),program_gain(mul(v,'rangeGain'),.612),m('RandomFloatInRange',.91,1.073))
        return iff(eq('note',1),noise(1),iff(eq('note',2),noise(2),noise(3)))
    return fn('SurfaceSound',
        bind('note',m('Percent_IntInt',me('TotalPulses'),3)),
        bind('rangeGain',clamp(div(1250.,plus(vsize(minus(me('RayEnd'),me('RayOrigin'))),445.)),.10,1.)),
        iff(me('InSpace'),group('V',.22),group('D',.32)))
def endnote():
    return fn('ReleaseTone',bykit(lambda k:play(k+'Off',program_gain(mul(choose(gt(me('SeriesCount'),1),1.,.51),.40 if k[-1]=='V' else .46)),m('RandomFloatInRange',.976,1.012))),
        put('SeriesCount',0),put('IsRepeating',False))
def sound():
    a=me('InSpace');v=me('BedLevel')
    mute=either(me('Delivered'),me('Downed'),me('FreezePose'),me('InBriefing'),me('ShowCameras'))
    on=both(me('IsRepeating'),inv(mute))
    return fn('Headset',
        iff(ne(me('IsVacuumBed'),a),begin()),
        sm('CarrierGain',choose(on,choose(me('IsIon'),.39,.33),0.),choose(on,10.,35.)),
        act('Carrier','SetVolumeMultiplier',program_gain(me('CarrierGain'))),
        iff(both(inv(me('IsRepeating')),lt(me('CarrierGain'),.001),me('ThrumWasOn')),[act('Carrier','Stop'),put('ThrumWasOn',False)]),
        iff(on,put('ThrumWasOn',True)),
        iff(either(me('InField'),a),[
            increment('CoolOff',me('StepSeconds')),
            iff(a,[
                put('LeverTone',clamp(div(me('DriftSpeed'),704.))),
                put('Sustain',clamp(plus(mul(me('ThrustAlpha'),.247),mul(me('BrakeAlpha'),me('LeverTone'),.238),mul(ab(me('SpinRate')),.00117)),.0,.298)),
                iff(both(inv(mute),me('Braking'),inv(me('WasBraking')),gt(me('DriftSpeed'),72.)),play('JetBrake',mix(.213,.454,me('LeverTone')),.937)),
                bind('push',both(inv(me('Braking')),inv(me('Coasting')))),
                bind('boost',both('push',me('Sprinting'))),
                increment('BoostInterval',me('StepSeconds')),
                iff(both(inv(mute),'boost',inv(me('WasBoosting')),gt(me('BoostInterval'),.45)),[
                    play('JetBoost',.41,1.02),put('BoostInterval',0.),put('CoolOff',0.)],
                    iff(both(inv(mute),'push',inv(me('WasPushing')),gt(me('CoolOff'),.30)),[
                        play('JetOn',choose(me('Sprinting'),.354,.254),choose(me('Sprinting'),1.112,.884)),put('CoolOff',0.)])),
                iff(both(inv(mute),inv('push'),me('WasPushing'),inv(me('Braking')),gt(me('CoolOff'),.115)),play('JetOff',.268,m('RandomFloatInRange',.912,1.059))),
                put('WasBoosting','boost'),
                put('WasBraking',me('Braking')),put('WasPushing','push'),
                put('RiseLevel',plus(.792,mul(me('LeverTone'),.199),mul(me('ThrustAlpha'),.12),mul(me('BrakeAlpha'),.3))),
            ],[
                put('LeverTone',clamp(div(me('RailPace'),peak(1.,me('EscortRate'))))),
                put('Sustain',mul(.257,me('LeverTone'),clamp(minus(1.,div(me('ObjectiveRange'),844.)),.0,1.))),
                put('RiseLevel',mix(.636,1.016,me('LeverTone')))
            ]),
            sm('BedLevel',choose(mute,.001,me('Sustain')),10.3),
            sm('BedPitch',me('RiseLevel'),6.7),
            act('MotorBed','SetVolumeMultiplier',v),
            act('MotorBed','SetPitchMultiplier',clamp(me('BedPitch'),.61,1.357))
        ]))


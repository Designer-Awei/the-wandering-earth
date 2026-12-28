"""Contact mix. Trigger, induction, departure and impact are separate real events."""
from rv_fx import *
from story import ramp
from feedback import act
from ps_bastionsound import AUD,SOURCE
from ps_signalbank import CUES,clipkey
import ps_apbank as heavy
import bastion_plan as plan
D=me('StepSeconds');A=me('Elapsed');H=me('ContactAge');K=me('ShotClass')
sounds={r['key']:r for r in read(SOURCE/'Cues.json')+read(SOURCE/'RadioCues.json')}
sounds.update(CUES)
sounds.update(heavy.CUES)
def path(k):return ref(heavy.clipkey(k) if k in heavy.CUES else clipkey(k) if k in CUES else AUD+'/'+sounds[k]['name'])
def under_voice(x):
    return choose(both(sattr('BastionFreeBand'),eq(sattr('BastionComms'),0)),1.,x)
def blast(k,scale0=1.,pitch=1.):
    if k in ('Last','Dry'):scale0=mul(scale0,under_voice(.57))
    return g('PlaySound2D',path(k),mul(scale0,sounds[k]['gain']),pitch)
stems=('Pulse','March','Crest','Horizon')
salvos=tuple('Fire'+str(j+1)for j in range(plan.LIMIT))
oneoffs=(*salvos,'Impact1','Impact2','Heavy','Cycle','ClearSky')
tracks=['ServoBed','FriendBed','HostileBed','Charge','RadioReady','RadioCount',*stems,*oneoffs]
def declare(p):
    vars0(p,'Scoring ResolvedScore','Flight mix',FLAG,False)
    vars0(p,'OrchestralGain RhythmGain HornGain ChoirGain ScoreEnvelope MusicSpace VoiceSpace','Flight mix')
    vars0(p,'ScoreEntrances','Flight mix',INT,0)
def trigger(k,amp=1.,p=1.):
    # Short tracks are owned by the mount, even when a shot lands after dismount.
    slot='Track'+k
    return [act(slot,'SetVolumeMultiplier',mul(sounds[k]['gain'],amp)),
            act(slot,'SetPitchMultiplier',p),act(slot,'Play',0.)]
def config(bp):
    for n in tracks:
        c=sub(bp,'Track'+n,u.AudioComponent)
        props(c,auto_activate=False,volume_multiplier=.002,allow_spatialization=False,override_attenuation=False)
def charge(on):
    if on:return [act('TrackCharge','SetVolumeMultiplier',mul(sounds['Charge']['gain'],under_voice(.66))),act('TrackCharge','Play',0.)]
    return [act('TrackCharge','FadeOut',.035,0.,q('Linear')),blast('Abort')]
def boot():
    seq=[]
    for k in tracks:
        seq.append(act('Track'+k,'SetSound',path(k)))
        if k in ('ServoBed','FriendBed','HostileBed'):seq.append(act('Track'+k,'Play',0.))
    return seq
def dispatch():
    active=sattr('BastionFreeBand')
    def line(key,tag,len0):
        return [put('Said'+key,True),setattr0('BastionComms',tag),put('WordGap',len0),
            act('Track'+key,'SetVolumeMultiplier',sounds[key]['gain']*(1.192 if tag==2 else 1.046)),act('Track'+key,'Play',0.)]
    return fn('CabinChannel',bind('channel',both(active,sattr('BastionCrewed'),inv(sattr('Severed')))),
        put('WordGap',peak(0.,minus(me('WordGap'),D))),
        iff(both(gt(sattr('BastionComms'),0),either(inv('channel'),le(me('WordGap'),0.))),[
            act('TrackRadioReady','FadeOut',.044,0.,q('Linear')),act('TrackRadioCount','FadeOut',.044,0.,q('Linear')),
            setattr0('BastionComms',0)]),
        iff(both('channel',inv(me('Winding')),le(me('WordGap'),.0)),[
            iff(both(eq(me('Remaining'),plan.LIMIT),gt(sattr('BastionPhase'),.025),inv(me('SaidRadioReady'))),line('RadioReady',1,1.707)),
            iff(both(eq(me('Remaining'),1),gt(A,1.47),lt(A,6.73),inv(me('SaidRadioCount'))),line('RadioCount',2,1.255))]))
def score():
    # Open the four synchronized stems once, on depressurisation. Never restart at
    # a wave transition. Wave 3 sustains until the flagship actually collapses.
    phase=sattr('Phase');wave=sattr('RaidWave');over=sattr('Severed')
    out=eq(phase,7)
    return fn('OrbitalScore',
        bind('hot',both(ist(phase,[6,7]),inv(over))),
        iff(both('hot',inv(me('Scoring'))),[
            put('Scoring',True),put('ResolvedScore',False),increment('ScoreEntrances'),
            *(act('Track'+k,'SetVolumeMultiplier',.001)for k in stems),
            *(act('Track'+k,'Play',0.)for k in stems)]),
        sm('VoiceSpace',under_voice(.279),choose(both(sattr('BastionFreeBand'),eq(sattr('BastionComms'),0)),4.2,29.)),
        bind('dip',peak(sattr('BastionPressure'),ramp(me('Voltage'),.59,.883))),
        sm('MusicSpace',minus(1.,mul(.925,'dip')),choose(gt('dip',.25),33.,2.717)),
        sm('ScoreEnvelope',choose('hot',choose(out,1.,mul(.516,sattr('LaunchTime'))),0.),choose('hot',1.741,2.26)),
        bind('volume',mul(me('MusicSpace'),me('VoiceSpace'),me('ScoreEnvelope'),mix(.971,1.259,me('VoiceSpace')))),
        sm('OrchestralGain',choose(ge(wave,3),.89,1.),2.5),
        sm('RhythmGain',choose(ge(wave,2),1.153,choose(eq(wave,1),mix(.32,.944,ramp(sattr('RaidAge'),.65,7.)),.142)),2.3),
        sm('HornGain',choose(ge(wave,3),1.243,choose(eq(wave,2),.844,.349)),1.8),
        sm('ChoirGain',choose(ge(wave,3),1.469,choose(eq(wave,2),1.215,choose(eq(wave,1),.961,.577))),1.514),
        iff(me('Scoring'),[
            *(act('Track'+k,'SetVolumeMultiplier',mul('volume',me(n),sounds[k]['gain'])) for k,n in
              zip(stems,('OrchestralGain','RhythmGain','HornGain','ChoirGain'))),
            iff(both(inv('hot'),lt(me('ScoreEnvelope'),.001)),[
                *(act('Track'+k,'Stop')for k in stems),put('Scoring',False)])]),
        iff(both(over,inv(me('ResolvedScore')),gt(sattr('CollapseAge'),.66)),[
            put('ResolvedScore',True),*trigger('ClearSky',under_voice(.72))]),
        iff(me('ResolvedScore'),act('TrackClearSky','SetVolumeMultiplier',mul(sounds['ClearSky']['gain'],me('VoiceSpace')))),
        iff(both(lt(H,4.9),ist(K,[1,4,5,6])),[
            bind('level',choose(me('CoreShot'),1.,choose(me('Overload'),.702,choose(both(eq(K,1),eq(sattr('VanguardWave'),2)),.978,.934)))),
            # Let the impact transient and the later deck detonation occupy
            # different pulses. New radio calls also duck an existing tail.
            bind('body',mix(.414,.976,ramp(H,.158,.306))),
            act('TrackHeavy','SetVolumeMultiplier',mul(sounds['Heavy']['gain'],'level','body',mix(.052,1.,me('VoiceSpace'))))]),
        iff(lt(A,3.34),[
            bind('trim',mix(1.,.472,ramp(A,.246,.376))),
            *(iff(eq(me('Spent'),j),act('TrackFire'+str(j),'SetVolumeMultiplier',
                mul(sounds['Fire'+str(j)]['gain'],'trim',mix(.466,1.,me('VoiceSpace')))))for j in range(1,plan.LIMIT+1)),
            act('TrackCycle','SetVolumeMultiplier',mul(sounds['Cycle']['gain'],.794,me('VoiceSpace')))]))
def duck():
    return fn('ContactMix',
        bind('inbattle',both(eq(sattr('Phase'),7),inv(sattr('Severed')))),
        bind('contact',choose(me('WasCrewed'),.74,1.)),
        sm('BusWeight',mul(choose('inbattle',1.,0.),'contact'),3.8),
        bind('bed',mul(1.21,me('BusWeight'),me('MusicSpace'),me('VoiceSpace'))),
        act('TrackFriendBed','SetVolumeMultiplier',mul('bed',sounds['FriendBed']['gain'])),
        act('TrackHostileBed','SetVolumeMultiplier',mul('bed',sounds['HostileBed']['gain'])),
        bind('wheel',sattr('BastionServo')),
        act('TrackServoBed','SetVolumeMultiplier',mul(select(me('WasCrewed')),plus(.065,mul(.89,'wheel')),sounds['ServoBed']['gain'])),
        act('TrackServoBed','SetPitchMultiplier',mix(.761,1.331,'wheel')),
        iff(both(ge(A,.74),inv(me('Cycled'))),[put('Cycled',True),*trigger('Cycle',mul(.749,me('VoiceSpace')))]),
        iff(both(ge(A,1.2),eq(me('Remaining'),0),inv(me('EmptyCue'))),[put('EmptyCue',True),blast('Last')]))
def pause():
    mute=either(sattr('Paused'),sattr('Broken'))
    return iff(ne(me('BusPaused'),mute),[put('BusPaused',mute),
        *(act('Track'+k,'SetPaused',me('BusPaused')) for k in tracks)])
def impact():
    return fn('ReportShock',
        bind('massive',ist(K,[1,4,5,6])),
        iff('massive',[
            *trigger('Impact1',mul(.736,under_voice(.61)),.967),
            *trigger('Heavy',mul(.468,under_voice(.35)),choose(me('Overload'),1.071,choose(me('CoreShot'),.956,choose(eq(sattr('VanguardWave'),2),.971,1.023))))],
            trigger('Impact2',mul(.855,under_voice(.66)),1.024)))
def fire():
    outcome=trigger(salvos[-1],under_voice(.71))
    for j in reversed(range(1,plan.LIMIT)):
        outcome=iff(eq(me('Spent'),j),trigger(salvos[j-1],under_voice(.71)),outcome)
    return outcome

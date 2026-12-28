"""Narrative sound sources. All story loops live and die on the current pawn.
Keep cues deterministic on input replays even with the Null audio device.
"""
from story import *
from feedback import act
from rg_layout import WAVE_ENDS

GROUP='22   Soundstage'
STEMS=('TrackAudio','LocalRadio','DriveLoop','WindowLoop','TreadLoop')
AUX=('PressureBed','MotorBed','Carrier')
DURATIONS=read(B/'SoundLab/Dialogue.json')
VOICES=tuple(k for k,w in sorted(DURATIONS.items(),key=lambda z:z[1]['voice_code']) if w['voice_code'])
assert [DURATIONS[k]['voice_code']for k in VOICES]==list(range(1,32))
SAFETY=read(B/'SoundLab/Cockpit/Safety.json')
DURATIONS['Safety']=dict(voice_code=32,seconds=SAFETY['seconds'],gain=.461)
VOICES+=('Safety',)
# The station map owns its radio events. Do not consume the orbital WaveTwo
# flag or duplicate the voice and subtitle clocks on replays.
DURATIONS['FrontReady']=dict(voice_code=33,seconds=1.88,gain=.592)
DURATIONS['FrontFlank']=dict(voice_code=34,seconds=1.72,gain=.579)
DURATIONS['Takeover']['gain']=.590
DURATIONS['BaseAlert']['gain']=.490
VOICES+=('FrontReady','FrontFlank')
DURATIONS['HaulIn']=dict(voice_code=35,seconds=4.12,gain=.566)
DURATIONS['HaulDone']=dict(voice_code=36,seconds=3.44,gain=.558)
VOICES+=('HaulIn','HaulDone')
VC=me('VoiceCode')
INTERVAL=me('RadioRest')
def current(*keys):
    a=[eq(VC,DURATIONS[k]['voice_code'])for k in keys]
    return either(*a)if len(a)>1 else a[0]
def declare(p):
    vars0(p,'VoiceCode PlayingReel LastRadio','22   Soundstage',INT,0)
    vars0(p,'MixPaused StemReady RadioHandover','22   Soundstage',FLAG,False)
    vars0(p,'FrontScoreLive',GROUP,FLAG,False)
    vars0(p,'FrontScoreGain',GROUP)
    vars0(p,' '.join('Heard'+s for s in VOICES),GROUP,FLAG,False)
    p['RadioRest']=(REAL,5.,GROUP)
    p['HeavyGap']=(REAL,0.,GROUP)
    vars0(p,'BattleBedGain VoiceAge VoiceLength MotorLoad MotorPitch TyreGain GustLevel ShaftGain RideGain LocalDuck Ambience VolumeWheel','22   Soundstage')
def mount(b):
    for n in STEMS:
        audio=sub(b,n,u.AudioComponent)
        props(audio,auto_activate=False,volume_multiplier=.001,allow_spatialization=False,override_attenuation=False)
def gain(k,g):return act(k,'SetVolumeMultiplier',g)
def pitch(k,v):return act(k,'SetPitchMultiplier',v)
def play0(k,s,value,at=0.):
    return [act(k,'SetSound',ref(tone(s))),gain(k,value),act(k,'Play',at)]
def route():
    return fn('PrimeSound',
        put('StemReady',True),put('LocalDuck',1.),put('MotorPitch',.844),
        iff(ismap(1),[*play0('DriveLoop','HaulerBed',.001),
            *play0('WindowLoop','WhiteoutBed',.001),
            *play0('TreadLoop','RumbleBed',.001)]),
        iff(ismap(2),play0('DriveLoop','RaiderBed',.001)),
        iff(ismap(4),play0('DriveLoop','FightBed',.001)),
        iff(ist(C,[3,5]),play0('DriveLoop','AscentBed',.001)),
        iff(ismap(7),play0('DriveLoop','ReactorBed',.001)))
def message(k,c,gap=.243,edition=None):
    v=DURATIONS[k]
    name=edition or k
    duration=read(B/'LiftIntake/Audit/LockNear.json')['seconds'] if edition=='LockNear'else v['seconds']
    wave=E/'Content'/Path(tone('Voice'+name).removeprefix('/Game/')+'.uasset')
    assert wave.is_file(),(k,wave,'Import the full R4 voice bank before building the pilot')
    value=v['voice_code']
    return iff(both(eq(VC,0),inv(me('Heard'+k)),ge(INTERVAL,gap),c),[
        put('VoiceAge',0.),put('VoiceLength',float(duration)+.036),put('VoiceCode',value),
        put('Heard'+k,True),put('LastRadio',value),put('RadioRest',0.),
        *play0('LocalRadio','Voice'+name,float(v['gain'])*(1.132 if k in ('Heavy','HeavyOpen','ShieldHint') else 1.))])
def clearvoice():
    return [put('VoiceCode',0),put('VoiceAge',0.),put('VoiceLength',0.),put('RadioRest',0.)]
def coms():
    rw=me('RaidWave');released=me('EvacClear');linked=me('Rescued')
    inside=lt(S,4);run=both(isstep(7),inv(released));breached=ge(me('ShieldLoss'),3)
    x=me('TruckX')
    # A depleted station can only hand control back. Queue the existing
    # contact line until the character can act. Leave all mission events,
    # damage, priority, crew calls and recordings on their original clocks.
    can_answer=inv(me('RadioHandover'))
    # New lines are eligible only in their originating phase. The next high
    # priority warning pre-empts a now incorrect line. Half time and F1 also
    # affect the subtitle clock in exactly the same way as the radio channel.
    stale=either(
        both(current('Takeover','FrontReady','FrontFlank'),gt(S,1)),
        both(current('FrontReady','FrontFlank'),either(me('InSidePath'),me('SideRoute'))),
        both(current('Follow','PassGate'),me('CanSync')),
        both(current('Move','HaulIn','BaseAlert','Safety'),inv(me('Driving'))),
        both(current('HaulDone'),me('Driving')),
        both(current('Safety'),gt(x,-15132.)),
        both(current('Guide'),ge(S,5)),both(current('LockAlert'),ge(S,6)),
        both(current('Door','Outside'),gt(rw,0)),
        both(current('WaveOne'),ge(rw,2)),both(current('WaveTwo'),ge(rw,3)),
        both(current('Heavy','ShieldHint'),either(breached,gt(rw,3))),
        both(current('HeavyOpen'),me('FleetOver')),
        both(current('Heavy','HeavyOpen','ShieldHint'),me('RadioHandover')),
        both(current('Crew','ClearRescue'),linked),
        both(current('Photo','Exfil'),ge(S,8)),both(current('Course'),ne(S,4)))
    def issue(*cues):
        out=[row for row in cues if row]
        return out or [put('RadioRest',INTERVAL)]
    return fn('OperatorRadio',
        put('RadioHandover',both(ismap(4),gt(me('BastionRelease'),0.))),
        iff(both(ismap(4),me('OnBastion'),isvalid(me('RouteNode'))),
            put('RadioHandover',either(me('BastionLeaving'),eq(sattr('BastionCount'),0)))),
        bind('advance',mul(D,choose(me('IsSlow'),3.125,1.))),
        iff(gt(VC,0),[
            increment('VoiceAge','advance'),
            iff(ge(me('VoiceAge'),me('VoiceLength')),clearvoice(),
                iff(stale,[act('LocalRadio','FadeOut',.077,0.,q('Linear')),*clearvoice()]))],increment('RadioRest','advance')),
        iff(both(me('HeardHeavy'),inv(current('Heavy'))),increment('HeavyGap','advance')),
        iff(eq(VC,0),[
            iff(ismap(1),issue(
                message('Safety',both(le(S,1),me('Driving'),gt(me('RoadSpeed'),127.),gt(me('Odometer'),271.),lt(x,-40213.)),.18),
                message('HaulIn',both(isstep(2),gt(x,-14310.),inv(me('PowerDocked')),me('Driving'))),
                message('HaulDone',both(isstep(5),me('PowerDocked'),inv(me('Driving'))),.135),
                message('BaseAlert',both(ge(S,2),gt(x,-1552.),lt(x,9024.),inv(me('PowerDocked')),me('Driving')),.5))),
            iff(ismap(2),issue(
                message('Takeover',both(isstep(1),gt(EL,.537),lt(EL,7.44))),
                message('FrontReady',both(isstep(1),eq(me('FrontZone'),1),lt(me('OfflineCount'),WAVE_ENDS[0]),
                    inv(me('InSidePath')),gt(EL,3.30),lt(EL,10.40)),.58),
                message('FrontFlank',both(isstep(1),eq(me('FrontZone'),2),lt(me('OfflineCount'),WAVE_ENDS[1]),
                    inv(me('InSidePath')),gt(EL,3.31)),.78),
                message('Follow',both(ge(S,2),inv(me('SideRoute')),gt(me('ObjectiveRange'),1154.),lt(sattr('GuideStep'),5))),
                message('PassGate',both(isstep(3),gt(me('ObjectiveRange'),667.),gt(EL,.296),inv(me('HeardLift'))),.354))),
            iff(ismap(3),issue(
                message('Cabin',both(lt(S,2),gt(A,.837))),
                message('Orbit',both(ge(S,2),gt(me('PostAge'),.316))))),
            iff(ismap(4),issue(
                message('Distress',both(inside,gt(A,.626))),
                message('Bridge',both(me('HeardDistress'),lt(S,5)),.224),
                message('Guide',both(inside,me('HeardBridge'),inv(me('NearHatch'))),.67),
                # A player waiting outside needs the complete instruction.
                # If dispatch is busy until the player has requested access,
                # use a short recording that ends before the lock confirms.
                message('LockAlert',both(isstep(4),ge(EL,.45),inv(me('PassedAft'))),edition='LockNear'),
                message('LockAlert',both(either(both(isstep(4),lt(EL,.45)),both(isstep(2),me('NearHatch'))),inv(me('PassedAft')))),
                message('Door',both(isstep(5),gt(me('SealAge'),.031)),.136),
                message('Ready',both(isstep(6),gt(me('OuterClear'),.127)),.196),
                message('Outside',both(either(isstep(6),isstep(7)),me('HeardReady'),eq(rw,0)),.465),
                message('WaveOne',both(run,eq(rw,1),me('ThreatActive'),gt(me('RaidAge'),.319)),.136),
                message('WaveTwo',both(run,eq(rw,2),me('ThreatActive'),gt(me('RaidAge'),.247)),.136),
                message('HeavyOpen',both(run,eq(rw,3),breached,can_answer),.118),
                message('Heavy',both(run,eq(rw,3),can_answer,inv(breached),gt(me('RaidAge'),2.20)),.169),
                message('ShieldHint',both(run,eq(rw,3),can_answer,inv(breached),ge(me('BarrierHits'),2),
                    gt(me('HeavyGap'),2.39),lt(me('ShieldAge'),1.943)),.234),
                message('ClearRescue',both(isstep(7),released,inv(linked)),.269),
                message('Crew',both(isstep(7),released,inv(linked),lt(me('RescueRange'),1764.)),.31),
                message('Linked',both(isstep(7),released,linked,gt(me('HandoffAge'),.168)),.116),
                message('Exfil',both(isstep(7),linked,me('HeardLinked'),gt(me('ExitRange'),965.)),.589),
                message('Photo',both(isstep(7),linked,me('HeardExfil'),inv(me('PrintsHere')),
                    gt(me('ExitRange'),2500.),me('PhotoSteady'),inv(me('PhotoBusy')),gt(me('HandoffAge'),10.)),1.177),
                message('Inside',both(isstep(10),gt(me('InnerClear'),.118),lt(me('OuterClear'),.02)),.185),
                message('Homeway',both(isstep(11),linked,me('Reentered'),gt(EL,.277)),.393))),
            iff(ismap(5),issue(
                message('Passenger',both(me('IsPassenger'),isstep(1),gt(me('TransitTime'),.328))),
                message('Descend',both(me('IsPassenger'),isstep(1),me('HeardPassenger'),gt(me('TransitTime'),2.42)),.426))),
            iff(ismap(7),issue(
                message('Course',both(isstep(4),gt(EL,.25),lt(me('CourseStable'),.841))),
                message('Arc',isstep(5),.165)))]))
def battlefield():
    # An exterior battle couples only through the suit contact channel.
    # The transport audio stem is free on both combat maps.
    front=both(ismap(2),isstep(1))
    drift=both(ismap(4),isstep(7),inv(me('FleetOver')))
    return fn('BattlefieldMix',
        bind('playing',both(inv(either(WAIT,CUT,me('Downed'))),either(front,drift))),
        bind('value',mul(me('LocalDuck'),choose('playing',choose(ismap(2),.159,mul(.051,minus(1.,mul(.926,sattr('BastionPressure'))))),0.))),
        sm('BattleBedGain','value',choose('playing',2.933,choose(ismap(2),3.63,1.762))),
        gain('DriveLoop',me('BattleBedGain')),
        # WindowLoop is otherwise bound only on the road map. Reusing a pawn
        # stem keeps pause, teardown and map retries in the common mix bus.
        iff(ismap(2),[
            iff(both('playing',inv(me('FrontScoreLive'))),[
                put('FrontScoreLive',True),*play0('WindowLoop','FrontPulseBed',.001)]),
            sm('FrontScoreGain',choose('playing',mul(me('LocalDuck'),
                choose(me('InSidePath'),.093,choose(ge(me('FrontZone'),2),.154,.181))),0.),
                choose('playing',5.38,3.19)),
            gain('WindowLoop',me('FrontScoreGain')),
            iff(both(me('FrontScoreLive'),inv('playing'),lt(me('FrontScoreGain'),.0008)),[
                act('WindowLoop','Stop'),put('FrontScoreLive',False)])]))
def bed():
    # Road speed is signed cm/s. Wind follows exposed terrain and the sealed
    # threshold. Loose ice is carried by the tyres, not by the cabin tone.
    fs=ab(me('RoadSpeed'));x=me('TruckX')
    return fn('TransportBed',
        bind('velocity',clamp(div(fs,1828.))),
        bind('cabin',both(me('Driving'),eq(me('VehicleView'),0))),
        bind('exposed',minus(1.,ramp(x,6230.,9570.))),
        bind('loaded',mul(clamp(ab(me('GoForward'))),select(me('Driving')),minus(1.,me('BrakeLevel')))),
        bind('surge',mul(clamp(ab(me('CrossWind')),0.,1.),.142)),
        bind('gain',mul(me('LocalDuck'),select(inv(CUT)),select(inv(WAIT)))),
        sm('MotorPitch',plus(.78,mul(.652,'velocity'),mul(.195,'loaded')),3.817),
        sm('MotorLoad',mul('gain',choose(me('Driving'),plus(.121,mul(.081,'velocity'),mul(.064,'loaded')),choose(me('RoadClosed'),.023,.068))),4.269),
        sm('TyreGain',mul('gain','velocity',plus(.109,mul(.087,me('TreadSlip')),.015),mix(.546,1.,'exposed')),6.9),
        sm('GustLevel',mul('gain','exposed',choose('cabin',.267,.409),plus(.673,mul(.354,'velocity'),'surge')),6.16),
        gain('DriveLoop',me('MotorLoad')),pitch('DriveLoop',clamp(me('MotorPitch'),.76,1.71)),
        gain('TreadLoop',me('TyreGain')),pitch('TreadLoop',mix(.71,1.29,'velocity')),
        gain('WindowLoop',me('GustLevel')),pitch('WindowLoop',plus(.856,mul(.19,'velocity'),'surge')))
def ride():
    return fn('CarriageBed',
        bind('load',mul(ramp(me('TransitTime'),1.102,2.146),minus(1.,ramp(me('RideRatio'),.724,.997)))),
        bind('power',mul(me('LocalDuck'),select(both(isstep(1),me('Seated'),inv(CUT),inv(WAIT))),'load')),
        sm('RideGain',mul('power',choose(ismap(3),.298,.226)),4.74),
        gain('DriveLoop',me('RideGain')),
        pitch('DriveLoop',plus(choose(ismap(3),.803,.733),mul(.408,'load'),mul(.081,me('RideRatio')))))
def active():
    import storyfilm
    return fn('SoundStage',
        iff(either(CUT,WAIT),[
            iff(gt(VC,0),[act('LocalRadio','Stop'),*clearvoice()]),
            iff(both(CUT,inv(WAIT),ne(K,me('PlayingReel')),either(inv(storyfilm.PENDING),storyfilm.RUNNING)),[
                put('PlayingReel',K),
                iff(eq(K,72),iff(storyfilm.RUNNING,[act('TrackAudio','SetSound',ref(storyfilm.SOUND)),
                     gain('TrackAudio',.882),act('TrackAudio','Play',T)],play0('TrackAudio','Reel72',.824,least(.199,T)))),
                *(iff(eq(K,i),play0('TrackAudio','Reel'+str(i),v,least(.199,T)))for i,v in [(11,.851),(21,.814),(22,.752),(31,1.037),(71,.816)])
            ])],user('OperatorRadio')),
        iff(both(gt(me('PlayingReel'),0),either(WAIT,inv(CUT))),[act('TrackAudio','Stop'),put('PlayingReel',0)]),
        sm('LocalDuck',choose(gt(VC,0),choose(both(ismap(4),isstep(7)),.375,choose(ismap(2),.39,.502)),1.),choose(gt(VC,0),24.18,4.471)),
        sm('Ambience',mul(me('LocalDuck'),choose(either(CUT,WAIT),.003,choose(me('InSpace'),.142,choose(ismap(1),.035,.112)))),5.38),
        gain('PressureBed',me('Ambience')),
        iff(ismap(1),user('TransportBed')),
        iff(ist(C,[2,4]),user('BattlefieldMix')),
        iff(ist(C,[3,5]),user('CarriageBed')),
        iff(ismap(7),[
            sm('ShaftGain',mul(me('LocalDuck'),choose(either(CUT,WAIT),.003,choose(me('HasBurn'),choose(ge(S,3),.079,.237),.047))),4.728),
            gain('DriveLoop',me('ShaftGain'))]))
def mixbus():
    return fn('ExpeditionSound',
        iff(inv(me('StemReady')),user('PrimeSound')),
        bind('muted',either(PAUSED,me('ShowCameras'))),
        iff(ne('muted',me('MixPaused')),[put('MixPaused','muted'),*(act(k,'SetPaused','muted')for k in STEMS+AUX)]),
        iff(inv('muted'),user('SoundStage')))
def funcs():
    return [route(),coms(),bed(),ride(),battlefield(),active(),mixbus()]


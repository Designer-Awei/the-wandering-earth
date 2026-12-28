"""R4 helmet receiver. Every spatial cue has a world-space cause."""
from rv_fx import *
from story import ramp
from feedback import act
from ps_signalbank import FAR,NEAR,PASS,CUES,clipkey
F=sattr('FleetClock');G=sattr('Phase');END=sattr('Severed')
A=me('Relief');C=me('Capital');O=me('Offset');D=me('StepSeconds')
P=actorpos();CAM=cam()
def speech():
    return both(sattr('BastionFreeBand'),eq(sattr('BastionComms'),0))
def headroom():
    return mul(choose(speech(),1.,.377),minus(1.,mul(.925,sattr('BastionPressure'))))
def played(k,where,tune=1.,level=1.,zone=FAR):
    return g('PlaySoundAtLocation',ref(clipkey(k)),where,rot(),
             mul(CUES[k]['gain'],level,headroom()),tune,0.,ref(zone))
def config(bp):
    a=sub(bp,'Flypast',u.AudioComponent)
    props(a,auto_activate=False,volume_multiplier=.001,relative_location=V(0.,0.,0.),
          override_attenuation=False,allow_spatialization=True,attenuation_settings=load(PASS,u.SoundAttenuation))
def declare(p):
    vars0(p,'LeadShip CloseFlight WakeOpen WakePaused','04   Flight audio',FLAG,False)
    vars0(p,'WakeLevel WakePitch DistanceToEar','04   Flight audio')
    vars0(p,'Passes SalvoCues RipCues','04   Flight audio',INT,0)
def prepare(phases):
    def cutoff(values):
        return either(*(lt(ab(minus(O,x)),.00065)for x in values))
    return [
        # The map stores the formation leader's initial phase, and followers have
        # an authored stagger. Re-use that phase instead of matching actor names.
        put('LeadShip',either(C,cutoff(phases))),
        put('CloseFlight',both(inv(C),cutoff(phases[:3]+[phases[4]]))),
        put('WakePitch',1.),
        iff(me('CloseFlight'),iff(lt(O,2.),
            act('Flypast','SetSound',ref(clipkey('Drive2'))),act('Flypast','SetSound',ref(clipkey('Drive1')))))]
def pause():
    silence=either(sattr('Paused'),sattr('Broken'))
    return iff(both(me('CloseFlight'),ne(silence,me('WakePaused'))),[
        put('WakePaused',silence),act('Flypast','SetPaused',me('WakePaused'))])
def pass_by():
    # The listener is the actual view, including the seat camera, roll and third-person boom.
    # A time derivative of separation covers BOTH pilot motion and fighter velocity.
    return fn('FlypastMix',
        bind('range',vsize(minus(P,CAM))),
        bind('audible',both(ist(G,[6,7]),inv(END),lt('range',9120.))),
        iff(both('audible',inv(me('WakeOpen'))),[
            put('WakeOpen',True),increment('Passes'),put('DistanceToEar','range'),
            put('WakeLevel',0.),put('WakePitch',1.),
            act('Flypast','SetVolumeMultiplier',.001),
            act('Flypast','Play',m('Percent_FloatFloat',F,2.916))]),
        iff(me('WakeOpen'),[
            bind('velocity',clamp(div(minus(me('DistanceToEar'),'range'),peak(.004,D)),-4850.,4850.)),
            sm('WakePitch',mul(choose(lt(O,2.),1.034,.982),plus(1.,mul(.000076,'velocity'))),10.5),
            put('DistanceToEar','range'),
            bind('gain',mul(CUES['Drive1']['gain'],1.358,choose(eq(G,6),mul(.74,sattr('LaunchTime')),1.),
                           ramp('range',9150.,2940.),headroom())),
            sm('WakeLevel',choose('audible','gain',0.),choose('audible',15.8,8.217)),
            act('Flypast','SetPitchMultiplier',me('WakePitch')),
            act('Flypast','SetVolumeMultiplier',me('WakeLevel')),
            iff(both(inv('audible'),lt(me('WakeLevel'),.002)),[act('Flypast','Stop'),put('WakeOpen',False)])]))
def callout():
    # Only the first frame of a visible volley creates an emitter. Never fire a
    # second gun cue for each of the two to four aircraft following that leader.
    def role(k,volume):
        tune=plus(1.,mul(.096,m('Sin',plus(mul(O,3.53),F))))
        return iff(A,played(k+'1',me('Muzzle'),tune,volume),played(k+'2',me('Muzzle'),tune,volume))
    gate=both(me('LeadShip'),ist(G,[6,7]),inv(END))
    return iff(gate,[
        increment('SalvoCues'),
        bind('door',choose(eq(G,6),mul(.55,sattr('LaunchTime')),1.)),
        iff(C,role('Volley',mul(1.097,'door')),role('Burst',mul(.884,'door')))])
def arrival():
    return iff(both(eq(G,7),inv(END),C,me('InSalvo'),inv('hot'),
                    lt(vsize(minus(CAM,me('Reach'))),9290.)),[
        increment('RipCues'),
        played('Spall',me('Reach'),plus(.951,mul(.119,m('Sin',O))),.837,NEAR)])
def weak():
    return g('PlaySound2D',ref(clipkey('Expose')),mul(CUES['Expose']['gain'],headroom()),
             plus(.989,mul(.067,m('Cos',F))))

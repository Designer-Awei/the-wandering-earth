"""Only the independent QA copy contains this temporary input track. Native game viewport, real HUD."""
from actions import *
def execute(cmd):
    return sysop('ExecuteConsoleCommand',q(cmd),pc())
def meters():
    def slot(k):
        if isinstance(k,str):
            val=call(HERO+'.'+k,'pilot')
            if k in ('BumpCount','Checkpoint','TotalPulses','Dings','OfflineCount','TotalHits','SeriesCount'):return m('Conv_IntToDouble',val)
            if k in ('Braking','IsIon','Changing','Reloading','GroundedLow','IsAirborne','FreezePose','InBriefing','ThirdPerson','IsSlow','Coasting','HoldPulse','SurfaceFound','Sprinting','StepLeft','IsRepeating','HoldOrbit','OrbitActive','CameraClose','ZoomIn','PressSelect'):return select(val)
            return val
        return k
    rows=[['TotalPulses','IsIon','TotalHits'],['Changing','Reloading','ExtractPhase'],['InBriefing','FreezePose','IsSlow'],['Checkpoint','Interact','RailPace'],['GroundedLow','IsAirborne','ThirdPerson'],['TravelCycle','PlanarSpeed','RunAlpha'],['Dings','BumpCount','OfflineCount'],['Braking','ThrustAlpha','BedLevel'],['BedPitch','PulseAge','Life'],['LookHeading','FlightTilt','SuitBank'],['SeriesCount','SurfaceFound','CarrierGain'],['IsRepeating','HoldPulse','Zoom'],['Coasting','Sprinting','StepLeft'],['SoftKick','DriftPitch','DriftBank']]
    rows.extend([['OrbitYaw','OrbitTilt','OrbitDistance'],['HoldOrbit','OrbitActive','OrbitAlpha'],['CameraClose','ZoomIn','PressSelect'],['OrbitHold','MouseDX','StepSeconds']])
    text=call('KismetStringLibrary.Concat_StrStr',q('TAKES='),call('KismetStringLibrary.Conv_IntToString',me('FilmFrame')))
    for row in rows:
        text=call('KismetStringLibrary.BuildString_Vector',text,q('|'),vector(*(slot(k)for k in row)),q(''))
    return fn('Sample',bind('pilot',cast(HERO,g('GetPlayerCharacter',0))),sysop('PrintString',text,False,True))
def run():
    assert E==B/'QA/Studio/PolarShift'
    obj=BASE+'/_QA/BP_ScreenTests_'+hashlib.sha256((B/'QA/track.json').read_bytes()).hexdigest()[:10]
    deck=read(B/'QA/track.json')
    assert LEVEL.load_level(MAP)
    for a in ACTORS.get_all_level_actors():
        if a.get_actor_label()=='QA_Capture':assert ACTORS.destroy_actor(a)
    p={'FilmFrame':('int',0)}
    keys={}
    def add(n,cmd):keys.setdefault(n,[]).append(execute(cmd))
    for name,start,end,val in deck['keys']:
        add(start,'Input.+key '+name+' '+str(val))
        add(end,'Input.-key '+name)
    for n in deck['snap']:
        add(n,'Shot -nosuffix filename=Test%04d'%n)
    for n,cmd in deck['console']:add(n,cmd)
    if deck.get('audio_end',0)>0:
        add(1,'au.nrt.RenderEveryTick 1')
        keys[1].append(call('AudioMixerBlueprintLibrary.StartRecordingOutput',float(deck['audio_end']/deck.get('hz',30.)+1.5)))
        keys.setdefault(deck['audio_end'],[]).append(call('AudioMixerBlueprintLibrary.StopRecordingOutput',q('WavFile'),q('PS_'+deck['name']),q('')))
    # Duration in display frames. Time dilation remains part of the physical shot.
    frames=sorted(keys.items());a=[]
    for j in range(0,len(frames),23):
        a.append(fn('Sequence'+str(j//23),*(iff(eq(me('FilmFrame'),n),v) for n,v in frames[j:j+23])))
    if deck.get('meter'):a.append(meters())
    names=[v.split('`')[1]for v in a]
    bp=setupbp(obj,u.Actor,p,names)
    src=form(a+[ev('self.ReceiveBeginPlay',put('FilmFrame',0)),ev('self.ReceiveTick',increment('FilmFrame',1),*(user(k)for k in names))])
    graph(bp,src);defaults(bp,p);save(bp)
    actor=create(bp.generated_class(),(341.,-138.,34.));actor.set_actor_label('QA_Capture')
    assert LEVEL.save_current_level()
    return dict(events=len(keys),frames=frames[-1][0],shots=len(deck['snap']))

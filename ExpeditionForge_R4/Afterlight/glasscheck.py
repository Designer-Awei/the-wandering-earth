"""Decode sampled UE visibility and mission state from the isolated input tests."""
from cabin import *
import collections, gzip, itertools, sys, math
G=B/'Ground/B4/Game'
def sequence(a):
    return [k for k,_ in itertools.groupby(a)]
def rows(folder):
    with gzip.open(folder/'trace.jsonl.gz','rt',encoding='utf-8')as fp:return [json.loads(s)for s in fp]
def inspect(rev,run):
    f=G/rev/run
    res=read(f/'result.json');ctrl=read(f/'control.json')
    idx=key(rev)/B.name/'Art/Flight/engraved.json'
    names=['-']+(list(read(idx)) if idx.exists()else[])
    movie=rows(f)
    starts=res['starts'];off=ctrl.get('offsets',{})
    takes={}
    for d in movie:
        w=d.get('map',None)
        if not w:continue
        n=d['frame']
        d['at']=n-starts[w]-off.get(w,ctrl.get('offset',0))
        shot=res['shots'].get(str(n))
        d['still']=False
        if shot:
            assert shot['world']==w and shot['local']==d['at']
            d['shot']=shot['label'];d['still']=True
            takes[shot['label']]=d
        d['choice']=names[d.get('GlassChoice',0)]
    return f,res,ctrl,movie,takes
def images(root):
    dirs=list((root/'User/Saved/Screenshots').glob('Windows*'))
    assert len(dirs)==1,dirs
    return dirs[0]
def report(rev,run):
    f,res,ctrl,movie,takes=inspect(rev,run)
    proc=read(f/'process.json')
    pics=images(f);seen=[s.stem for s in pics.glob('*.png')]
    sampled=[r for r in movie if 'GlassChoice'in r]
    board=ctrl.get('type')in ('Board','SeatTurn')
    assert sampled or board,run
    proof={}
    def check(k,t):proof[k]=bool(t)
    check('native exit',not proc['rc'] and proc['project_markers_preserved'] and read(f/'TemporaryCleanup.json')['empty'])
    check('no runtime errors',not any(v for k,v in proc['issues'].items()if k in ('script','failure','missing')))
    check('every key delivered',not res['missed'] and not res['order_errors'])
    personal=[i for i in seen if re.fullmatch(r'Expedition_[a-fA-F0-9-]{32,41}',i)] if ctrl.get('type')=='Photo' else []
    check('expected images',set(seen)-set(personal)==set(takes))
    if board:
        assert not sampled
        people=[r for r in movie if 'B4Paused' in r]
        check('passenger in control',len(people)>=len(takes)>0 and all(r.get('B4Linked')for r in people))
        if ctrl.get('type')=='Board':
            check('ascent book opened and closed',sequence(r['B4Paused'] for r in people)==[False,True,False])
            check('stationary at gate',all(r.get('RideStage',0)==0 for r in people))
        else:
            check('seat within reach',any(r.get('Reachable')and r.get('B4UseReady') for r in people))
            check('seated once',any(r.get('RideStage',0)>0 for r in people)and not any(r.get('B4Paused')for r in people))
    if ctrl.get('type')=='Access':
        visible=[r for r in takes.values() if r['choice']=='Access']
        check('focused panel before and after',any(539<=r['at']<586 for r in visible)and any(659<=r['at']<691 for r in visible))
        check('facing away',not any(599<=r['at']<649 for r in visible))
        check('interaction still allowed',any(r.get('BypassStep')==1 for r in sampled))
    if not board:check('prompt exclusivity',all(r['GlassOccupied']==(r['choice']!='-')or r['map']in ('Transfer','Drift') for r in sampled))
    if not board:check('stow and takeover',not any(r.get('GlassShown')and(r.get('OnBastion')or r.get('BastionLeaving'))for r in sampled))
    if not board:check('modal cleanup',not any(r['choice']!='-'and (r.get('InBriefing')or r.get('FreezePose')or r.get('PostcardOpen'))for r in sampled))
    def saved(n,v):return sequence(r[n]for r in sampled if n in r and (not v or r['map']==v))
    reg=[r for r in sampled if r.get('GlassRegister')in (1,2)]
    states={k:saved(k,'')for k in ['choice','GlassAlarm','GlassPinned','GlassShown','GlassRegister','GlassLock','BastionCount','BastionLeaving','RaidWave','ShieldLoss','Rescued','Reentered','Downed','BypassStep','SavedArc','PhotoBusy','PhotoResult','PostcardOpen','InBriefing','FreezePose']}
    if reg:
        check('register is local to the mount',all(r.get('OnBastion',True) for r in reg))
        check('no handoff under power',not any(r['choice']=='Dismount'and r.get('BastionCount',0)>0 for r in reg))
        check('no handoff during replenishment',not any(r['choice']=='Dismount'and r.get('BastionCharging')for r in reg))
        check('stroke range',all(0<=r['GlassStroke']<=1.00001 for r in reg))
    if ctrl.get('guide') in ('drycore','dryshield'):
        core=ctrl['guide']=='drycore'
        ref=read(C/'Playtests/OrbitalKeys'/(ctrl['guide']+'.json'))['data']
        s=[r for r in sampled if r['at']>=ref['dry']+6 and r['at']<=ref['dry']+47]
        transit=[r for r in sampled if r['at']>ref['dry']+64 and r['at']<ref['dismounted']]
        free=[r for r in sampled if r['at']>ref['dismounted']+24 and r['at']<ref['dismounted']+46]
        def correct(r):
            exposed=r['ShieldLoss']==3
            return (r.get('GlassLock')==7 if exposed else r.get('GlassLock') in (4,5,6)) and r.get('GlassSignal')==(19 if exposed else 18)
        # The live magazine is sampled throughout the flight. Relay telemetry
        # and the HUD are sampled together on captured frames.
        states['Remaining']=sequence(r['Remaining']for r in movie if 'Remaining'in r)
        check('native count 5 to 0',states['Remaining']==list(range(5,-1,-1)))
        check('register agrees with magazine',all(r.get('Remaining')==r.get('BastionCount') for r in sampled))
        check('flight working on wave three',all(r.get('RaidWave')==3 and not r.get('FleetOver',False) for r in s+transit+free))
        # The final impact starts three separate link failures. Each of the
        # first two still leaves a valid node. The third exposes the core.
        check('actual shield outcome',states['ShieldLoss']==([0,1,2,3]if core else[0])and
            all(r.get('ShieldLoss')==(3 if core else 0)for r in transit+free))
        check('only E while empty and eligible',len(s)>=3 and all(r['choice']=='Dismount'for r in s))
        check('exiting without prompt',bool(transit)and all(r.get('BastionLeaving')and r['choice']=='-' for r in transit))
        check('incoming handheld',bool(free)and any(r.get('GlassShown')for r in free)and all(not r.get('OnBastion')for r in free))
        check('target consistency across exit',all(correct(r)for r in s+transit+free))
        check('no competing radio during handoff',not any(r.get('VoiceCode')in [23,24,25] for r in s+transit))
        if core:
            cues=[r for r in sampled if r['at']>=ref['dry']and r.get('VoiceCode')==24]
            check('delayed call after character resumes',bool(cues)and all(not r.get('OnBastion')and not r.get('BastionLeaving')and r.get('GlassShown')for r in cues[:2]))
    if (f/'audit.json').exists():
        audit=read(f/'audit.json');m=read(f/'Alignment.json')
        check('campaign',audit['summary']['passed']>=25 and not audit['summary']['failed']and not audit['summary']['untested'])
        check('campaign inputs',m['all_maps']and not m['late']and all(not r['differing_issued_edges']for r in m['sections']))
        check('both locations',set(r['GlassRegister']for r in reg)=={1,2})
        check('three banks are independent',states['BastionCount']==list(range(5,-1,-1))and max(r['GlassStroke']for r in reg)>.9)
        check('return',True in states['Rescued']and True in states['Reentered'])
        check('safety',any(r.get('HeardSafety') for r in movie))
        check('film 22',any(r.get('CutID')==22 for r in movie))
        check('film 72',any(r.get('AfterlightRunning') for r in movie))
        check('functional UI',all(x in states['choice'] for x in ['Check','Mount','Pair','Return','Rider','Burn','Epilogue']))
    if ctrl.get('type')=='AccessB':
        visible=[r for r in takes.values() if r['choice']=='Access']
        check('second terminal before and after',any(911<=r['at']<945 for r in visible)and any(1015<=r['at']<1039 for r in visible))
        check('opposite wall',not any(960<=r['at']<1005 for r in visible))
        check('second terminal one use',any(r.get('BypassStep')==2 for r in sampled))
    if ctrl.get('type')=='Sightline':
        active={r['at']:r for r in takes.values()}
        check('near the inner leaf',all(active[i]['NearHatch'] for i in (176,205,254,311)))
        check('turn away and back',active[176]['choice']==active[311]['choice']=='Check')
        check('unfocused without request',all(active[i]['choice']=='-' for i in (192,205,238,254,285)))
        check('no prompts mid-turn',any(r['GlassTurn'] for r in sampled)and all(r['choice']=='-' for r in sampled if r['GlassTurn']))
    if ctrl.get('type')=='Loss':
        terminal=[r for r in sampled if r.get('Downed')and r['at']<1195]
        check('injury in play',any(0<r.get('Life',100)<55 and not r['Downed'] for r in sampled))
        check('retry owns failure view',len(terminal)>2 and all(r['choice']=='TryAgain'and not r['GlassShown']and not r['GlassPinned']for r in terminal[1:]))
        check('restarted chapter',any(r.get('InCut')and not r.get('Downed')and r.get('Life')==100 and r['choice']=='-'for r in sampled if r['at']>1220))
    if ctrl.get('type')=='Read':
        check('reduced and normal',saved('CleanView','')==[False,True,False,True,False])
        check('manual still usable',states['InBriefing']==[False,True,False] and any(r.get('CleanView')for r in sampled if 357<=r['at']<=374))
        check('no stale controls',not any((r['choice']!='-'or r['GlassShown']or r['GlassPinned'])and r['CleanView']for r in sampled if 'CleanView'in r))
        check('restored hand display',any(r.get('GlassShown') for r in sampled if r['at']>399))
    if ctrl.get('type')=='Hatch':
        check('hazard priority',True in states['GlassAlarm']and 'Brake'in states['choice']and 'Check'in states['choice'])
        check('braking alert clears once',states['GlassAlarm']==[False,True,False])
    if ctrl.get('type')=='Helm':
        check('course recorded',states['SavedArc']==[False,True])
        check('wait to lock',all(r.get('CourseStable',0)>=.999 and r['Checkpoint']==4 for r in sampled if r['choice']=='ConfirmTrim'))
    if ctrl.get('type')=='Bypass':
        check('two junctions',states['BypassStep']==[0,1,2]and states['choice'].count('Access')==2)
    if ctrl.get('type')=='Map':
        check('locator and modal',all(True in states[k] for k in ['GlassPinned','InBriefing','FreezePose']))
    if ctrl.get('type')=='Resume':
        post=[t for t in movie if t.get('map')=='Core'and t['still']]
        check('loaded compatibility slot',list(res['starts'])==['Road','Core'] and any(r.get('SavedVisit')==7 and r.get('TestVisit') for r in sampled))
        check('itinerary confirmed',any(t.get('Checkpoint')==2 and t.get('HasBurn') for t in post)and not any(r.get('LogFailed') for r in sampled))
        if (key(rev)/B.name/'UE/wayfinding.py').is_file():
            check('new route after load',len(post)>=5 and any(t.get('GlassPinned') for t in sampled if t['map']=='Road') and
                 all(not t.get('GlassShown') and t['GlassLocate']==0. and t['choice']=='-' and t['GlassSignal'] in (-1,16,33)
                      for t in post) and any(t.get('GlassPinned') and t.get('GlassSignal')==33 for t in post))
        else:
            check('old pins gone on load',len(post)>=5 and any(t.get('GlassPinned') for t in sampled if t['map']=='Road') and all(
                not t.get('GlassShown') and not t.get('GlassPinned') and t.get('GlassLocate')==0. and t.get('choice')=='-' for t in post))
    if ctrl.get('type')=='RouteMap':
        d={r['at']:r for r in takes.values()}
        is_a=run[0]=='A'
        on_road=[(630,37),(712,37),(888,37),(960,35 if is_a else 36),(1040,35 if is_a else 36),
                 (1192,42 if is_a else 43),(1355,42 if is_a else 43),(1701,44 if is_a else 45),
                 (1741,44 if is_a else 45),(2053,46),(2140,46),(2275,1 if is_a else 46)]
        check('right branch',d[1014]['SavedBranch']==(1 if is_a else 2))
        check('immediate road pin',all(d[i]['GlassPinned'] and d[i]['GlassSignal']==tag for i,tag in on_road))
        check('road map shares physical markers',all(not d[mid]['GlassPinned'] and d[mid]['GlassObjective']==d[end]['GlassTarget']
            for mid,end in [(675,712),(988,1014),(1139,1192),(1339,1355),(1713,1741),(2107,2140)]))
        check('no arrow behind the cab at fork',all(d[i]['GlassVisible'] for i in [838,888]))
        check('map hint only once',all(r['GlassMapTime']>=5.1 for r in d.values()if r['at']>=712))
        check('new landmark while map held',d[1139]['GlassObjective']!=d[1105]['GlassTarget'])
        if not is_a:check('service bay dismount',d[1572]['GlassSignal']==3 and d[1608]['Driving'])
    if ctrl.get('type')=='Controls':
        cmds=read(f/'inputs.json')['decks']['Orbit'][0]
        events=[s for line in cmds.values()for s in line]
        check('12 retired key taps',all(events.count('Input.+key '+x+' 1')==2 and events.count('Input.-key '+x)==2 for x in ['Three','Four','Five','Six','F5','F6']))
        check('hatch stays loaded',list(res['starts'])==['Orbit'] and {v['map'] for v in sampled}=={'Orbit'})
        check('guide intact during play',all(t.get('GlassPinned')and t.get('GlassSignal')==20 for t in takes.values() if 45<=t['at']<140))
        check('manual has focus',states['InBriefing']==[False,True,False] and all(not t['GlassPinned']for t in takes.values() if 154<t['at']<258))
        check('open and close route map',all(not t['GlassPinned']for t in takes.values() if 296<=t['at']<316)and any(t['GlassPinned']for t in takes.values() if t['at']>331))
    if ctrl.get('type')=='Bearing' and (key(rev)/B.name/'UE/wayfinding.py').is_file():
        route={d['at']:d for d in takes.values()if d.get('GlassDist')is not None}
        check('return pin on foot',all(route[t]['GlassPinned'] and route[t]['GlassSignal']==7 for t in (994,1008,1047,1110,1182,1374,1471,1534,1570,1602,1660)))
        check('seat clears while travelling',not any(d['GlassPinned']for d in route.values() if d['Checkpoint'] in (1,2)))
        check('pinned without requests',all(route[t]['GlassLocate']==0. for t in (994,1047,1110,1204,1335,1471)))
        check('edge then original bearing',route[1047]['GlassVisible'] and not route[1110]['GlassVisible'] and route[1182]['GlassVisible'])
        check('map owns the viewport',not route[1493]['GlassPinned'] and route[1511]['GlassPinned'])
        check('camera independent distance',max(route[t]['GlassDist']for t in (1081,1110,1182,1437,1553,1570,1602))-min(route[t]['GlassDist']for t in (1081,1110,1182,1437,1553,1570,1602))<1.)
        check('walking distance falls',route[1685]['GlassDist']<route[1660]['GlassDist']<route[1640]['GlassDist']<route[1620]['GlassDist'])
    if ctrl.get('type') in ['SeatMap','Portal','Relay','TrimBook']:
        check('manual opened and closed',states['InBriefing']==[False,True,False])
        check('neutral panel',any(r.get('InBriefing')and not r.get('GlassShown') and r.get('GlassRegister')==0 for r in sampled))
    if ctrl.get('type')=='Portal' and any('CleanView'in r for r in sampled):
        check('clean dialogue in progress',any(r.get('CleanView') and r.get('VoiceCode',0)>0 and not r['GlassPinned'] for r in sampled))
    if ctrl.get('type')=='Photo':
        check('saved and recalled',len(personal)==1 and 2 in states['PhotoResult']and True in states['PostcardOpen'])
        check('cancel before resuming',4 in states['PhotoResult']and states['PhotoResult'].index(4)<states['PhotoResult'].index(2) if 2 in states['PhotoResult']else False)
        check('saved as a world prop',any(t.get('PrintsHere')for t in sampled))
    data=dict(revision=rev,run=run,frames=res['frames'],shots=len(takes),samples=len(people) if board else len(sampled),
        controls=ctrl.get('command_hash',ctrl.get('source_hash')),trace=digest(f/'trace.jsonl.gz'),states=states,
        checks=proof,failed=[k for k,v in proof.items()if not v])
    dest=C/'Review/Evidence'/rev
    dest.mkdir(exist_ok=True,parents=True)
    (dest/(run+'.json')).write_text(json.dumps(data,indent=1,ensure_ascii=False),encoding='utf8')
    return data
if __name__=='__main__':
    for case in sys.argv[2:]:
        d=report(sys.argv[1],case)
        print(case,d['shots'],d['samples'],'failed',d['failed'],'commands',d['states']['choice'][:31],flush=True)

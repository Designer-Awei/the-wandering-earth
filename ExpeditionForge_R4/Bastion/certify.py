"""Read-only station and campaign acceptance. Reconstruct the installed file list
from transaction receipts. Does not touch the game or create a save."""
from apply import *
from collections import Counter
from consistency import compare
if not __debug__:raise RuntimeError('Acceptance requires Python assertion checks')
BASE=B/'Ground/B4'
BUNDLE='BatteryDeck6'
RECORDS=BASE/'Records'/BUNDLE
GAME=BASE/'Game'/BUNDLE
SQUADS=D/'Squads/Proof/evasquad-keys-geometryDeep60Final_1503e0a841'
def inventory():
    delta=read(LEDGER)
    assert digest(LOCK)==delta['origin']
    cut=read(LOCK); original=cut['files']; work=delta['assets']
    for x,v in work.items():
        assert guard(x)and original.get(x)==v['before'] and digest(E/x)==digest(S/x)==v['after']
        if x in original:assert digest(R/E.name/x)==original[x]
    critical={x:v for x,v in original.items()if x.startswith(('Content/','Config/')) or x.endswith('.uproject')}
    for x,v in critical.items():
        if x not in work:assert digest(E/x)==v,x
    for path in ('Play_UE59.cmd','Play_Base_Fullscreen.cmd'):assert digest(E/path)==original[path]
    suite=read(BASE/BUNDLE/'freeze.json')['inputs']
    for folder in (W,D/'Stage',D/'Tests',BASE/BUNDLE):
        assert all(digest(folder/f)==v for f,v in suite.items()),folder
    assert all((E.name+'/'+f) in suite for f in critical)
    assert all(E.name+'/'+n in suite for n in work if n.startswith('Content/'))
    oldslot=E/'Saved/SaveGames/PolarShiftR4_Visit.sav'
    marker=hash0(oldslot)==cut['save'][oldslot.name]
    shell=(E/'Play_Orbit_Fullscreen.cmd').read_bytes()
    assert shell.count(b'/Game/Polar/Maps/L_Orbit -game -PSQuality -fullscreen ')==1
    return dict(new=sum(v['before']is None for v in work.values()),replaced=[n for n in work if n in original],
       UnrealInputs=len(suite),preexisting_B4=sum('/B4/'in n for n in critical),preexisting_TWE=sum('/TWE/'in n for n in critical),
       source_slot_matches=marker,manifest=digest(LEDGER),extensions=Counter(Path(n).suffix for n in work))
def probe(tag):
    f=B/'Checks'/(tag+'.json');r=read(f);d=r['data']
    assert r['status']=='ok'and d['assertions'] and all(d['assertions'].values()),tag
    out={n:d[n] for n in ('frames','seconds','minLife','OfflineCount','FleetScore','AtReturn','BastionVisits','VanguardSalvos','BastionCredited','BastionSpent','BastionCount','BastionStrikes','BastionDrones','BastionSystems','BastionTroops','BastionFrigates','BastionTotal','AuxHits','CoreHits','NodeHits','suits','EvaCrossHits','EvaPilotHits','EvaSalvos','EvaRedDown','EvaBlueDown','sight','optional_impacts','handles','bore','activations','assertions')if n in d}
    out.update(log=tag,sha256=digest(f),simulatedHz=round(d['frames']/d['seconds']))
    if tag.startswith('bguide-'):
        rows=d['sight_samples']
        out['escort_readings']={}
        for frame,wave,age,num,inside,ids in rows:
            key=str(wave)
            spans=out['escort_readings'].setdefault(key,[])
            if not spans or spans[-1]['value']!=num:spans.append(dict(age=round(age,3),value=num))
        assert d['sight']['bad']==0
        if tag=='bguide-LateSight':
            assert d['activations'][0]['out']==1 and d['BastionDrones']==0 and d['BastionCount']==2
        if tag=='bguide-BroadsideFinal':
            assert [v['out'] for v in d['activations']]==[5,6,3] and d['BastionDrones']==9
    return out
def route(tag):
    p=RECORDS/tag
    q=read(p/'meta.json');r=read(p/'audit.json')
    assert q['complete'] and not q['exc'] and q['trace_sha256']==digest(p/'trace.jsonl.gz')
    assert not r['summary']['failed'] and not r['summary']['untested'] and r['summary']['passed']>=180
    assert [v['ch']for v in q['maps']]==list(range(1,8))
    final=q['final'];assert final['GotPassenger'] and final['IsIgnited']and final['Visit']==7 and final['LiftReceipts']==1
    deck=q['maps'][3]['station_battery']
    assert deck['FleetScore']>=13 and deck['VanguardSunk']==deck['BastionFrigates']==2
    assert [r['type']for r in deck['activations']]==[1,1,4 if tag.startswith('A')else 5]
    assert deck['BastionCount']==0 and deck['BastionSpent']==deck['BastionStrikes']==3
    return dict(name=tag,shots=deck,frames=q['frames'],hz=q['fps'],passed=r['summary']['passed'],final={k:final[k]for k in ('GotPassenger','IsIgnited','Visit','LiftReceipts')},trace=q['trace_sha256'])
def native(token,full=False):
    p=GAME/token
    q=read(p/'process.json')
    assert q['rc']==0 and q['project_markers_preserved'] and digest(p/'game.log')==q['log_sha256']
    assert all(not q['issues'][k] for k in ('script','failure','missing'))
    assert read(p/'TemporaryCleanup.json')['empty']
    live=p/'live.json'
    result=read(p/'result.json')
    assert not result['exc'] and not result['missed'] and not result['order_errors']
    if not full:
        report=read(p/'battery.json');assert all(report['passed'].values())
        assert live.exists() and Path(read(live)['project'])==E/'PolarShift.uproject'
        path=p/'User/Saved/Screenshots/WindowsEditor';shots=list(path.glob('Orb_*.png'))
        assert len(shots)>=40 and all(f.stat().st_size>45000 for f in shots)
        result_fields=report['observed']
        assert result_fields['ShotClass']==[0,1,4 if token.startswith('AStorm') else 5]
        assert result_fields['MachineHits']==[0,4,9] and result_fields['FlagHits']==[0,1,2]
        assert read(live)['snapshot_sha256']==digest(BASE/BUNDLE/'freeze.json')
        assert result_fields['NodeHits'][-1]==(3 if token.startswith('AStorm') else 0)
        assert result_fields['CoreHits'][-1]==(0 if token.startswith('AStorm') else 1)
        return dict(name=token,actualProject=True,frames=result['frames'],screens=len(shots),passed=len(report['passed']),history=report['observed'],log=q['log_sha256'])
    gun=read(p/'battery.json')
    assert len(gun['passed'])==11 and all(gun['passed'].values())
    high=token.startswith('B')
    signals=gun['observed']
    assert signals['ShotClass']==[0,1,5 if high else 4] and signals['Remaining']==[3,2,1,0]
    assert signals['FlagHits'][-1]==2 and signals['MachineHits'][-1]==9
    assert signals['CoreHits'][-1]==int(high) and signals['NodeHits'][-1]==(0 if high else 3)
    assert signals['BastionVisits'][-1]==(2 if high else 1)
    target=[3840,2160]if high else[1920,1080]
    flight=read(p/'launch.json')
    assert flight['size']==target and flight['graphics']=='D3D12'
    assert flight['sha256']==digest(BASE/BUNDLE/'freeze.json')
    align=read(p/'Alignment.json')['sections']
    assert len(align)==7 and all(v['differing_issued_edges']==0 for v in align)
    review=compare(p)
    if not review['exactAllSamples']:
        print(token,'sample correspondence: DIFFERENCES, retained in comparison',review['originalReport'],flush=True)
        # Treat divergences in firing, progress or after the final comparison as fatal.
        assert review['nextMatchedRead']is not None
        assert all(world=='Orbit' for world in review['originalReport'])
        for sample in review['observedDifferences']:
            assert not any(sample[k]for k in ('seated','winding','inFlight'))
            assert sample['fields'].keys() <= {'Life','FleetScore','OfflineCount'}
            assert sample['fields']['FleetScore']==sample['fields']['OfflineCount']
    else:assert all(v['observed_property_differences']==0 for v in align)
    assert all(v['handoff_delta_frames']==0 for v in align[1:-1])
    cost=read(p/'FrameCost.json')
    assert cost['size']==target and cost['frameLog']==digest(p/'FrameTimes.json') and cost['native']==token
    verify=read(p/'audit.json')['summary']
    assert verify['failed']==verify['untested']==0 and verify['passed']>20
    pictures=read(p/'PhotoIndex.json')
    assert pictures['expected']==pictures['received'] and not pictures['missing']
    assert pictures['expected']==19
    for shot in pictures['files']:assert digest(p/shot['file'])==shot['sha256']and shot['size']==target
    clock=read(p/'FrameTimes.json')
    obj=next(item for item in clock['per_level']if item['world']=='Orbit')
    return dict(name=token,size=target,comparison=review,alignment=digest(p/'Alignment.json'),cost=digest(p/'FrameCost.json'),
          batteryTime=cost['battery'],battery=gun['observed'],gun_checks=len(gun['passed']),orbitTiming=obj,notes=clock['interpretation'],frames=result['frames'],passed=verify['passed'],screens=pictures['received'],log=q['log_sha256'])
def sound():
    p=D/'Sound/Live/BroadsideFinal'
    pos=read(p/'Extract.json')
    a=read(p/'Analysis.json')
    cue=read(B/'Checks/bguide-BroadsideFinal.json')['data']['activations']
    assert all(digest(p/x['local'])==x['sha256']==digest(B/x['source']) for x in read(p/'Inputs.json'))
    assert pos['sha256']==digest(p/'Broadside24.wav')
    assert a['ledger_hash']==digest(B/'Checks/bguide-BroadsideFinal.json') and a['mix']['full_scale_count']==0
    assert len(cue)==len(a['shots'])==3
    for event,row in zip(cue,a['shots']):
        assert event['fired']==row['frame'] and event['arrived']==row['arrived'] and abs(row['error_ms'])<25.
    return dict(clip=pos,mix=a['mix'],event_error_ms=[s['error_ms']for s in a['shots']])
def gallery():
    index=read(D/'Gallery.json')
    assert len(index)>=8
    md=(E/'Docs/Station07.md').read_text('utf-8')
    for k,v in index.items():
        source=B/v['source'];repro=E/'Docs/Station07'/(k+'.jpg')
        assert source.is_relative_to(GAME) and digest(source)==v['sha256']
        assert digest(repro)==v['jpg'] and ('Station07/'+k+'.jpg') in md
    return dict(stills=len(index),sha256=digest(D/'Gallery.json'))
def run():
    summary=inventory()
    print(summary,flush=True)
    qa=[probe(n)for n in ('bguide-BroadsideFinal','bguide-LateSight','bwing-PatrolFinal','bwing-LateFinal','bedge-Rescue30','bguard-Final','bwatch-CoreScoutDuelFocus','bastion-CoreFocus60','bastion-Broadside60','bchoice-Mixed','bchoice-Trio')]
    squad=read(SQUADS/'Result.json')
    assert squad['status']=='pass'and squad['returned'] and squad['sampledSuits']==16
    road=[route(k) for k in ('AFrontCool','BDirectCoreCool')]
    live=native('AStorm6')
    scout=native('AScout6')
    journey=native('APassage6',True)
    high=native('BHighOrbit6',True)
    note=dict(largeScreen=high,revision=BUNDLE,inventory=summary,controls=qa,cast=squad,route=road,through=journey,live=live,scout=scout,gallery=gallery(),audio=sound())
    write(D/'Acceptance.json',note)
    print('Verified gameplay outcomes. Check timeline comparison separately.',[(v['name'],v['passed'])for v in road+[live,scout,journey,high]])
if __name__=='__main__':run()

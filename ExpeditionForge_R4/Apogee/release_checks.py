"""Release checks for the exact runtime files staged for this workstation."""
from stage import *
from brief import PAGES

def verify(rev,session,cost):
    build=B/'Ground/B4'/rev
    root=B/'Ground/B4/Game'/rev
    freeze=read(build/'freeze.json')['inputs']
    runmap={k.split('/',1)[1]:v for k,v in freeze.items()}
    runtime={k:digest(S/k)for k in files(S) if k.startswith(('Content/','Config/')) or k.endswith('.uproject')}
    assert len(runmap)==len(freeze)==len(runtime)and runmap==runtime
    qa=['apogee-Front60','apogee-CinemaC','bchoice-FiveMixedC','bguard-Five60C','bedge-RescueC','bastion-CoreFocusC']
    def case(tag):
        x=read(B/'Checks'/(tag+'.json'));d=x['data']
        assert x['status']=='ok'and d['assertions']and all(d['assertions'].values()),tag
        return d
    cases={tag:case(tag)for tag in qa}
    d=cases[qa[1]]
    audio=read(HERE/'Analysis'/f"{qa[1]}.json")
    stems=read(HERE/'Analysis'/f"{qa[1]}-score.json")
    stats=read(root/cost/'FrameTimes.json')
    perf=read(root/cost/'battery.json')
    raw=read(root/session/'battery.json')
    tv=read(root/session/'FramesRead.json')
    native=read(root/session/'process.json')
    mix=audio['mix'];shots=audio['shots'];sets=[stems[s]for s in ['Pulse','March','Crest','Horizon']]
    cues=read(HERE/'Cues.json')
    layers={'Charge','RadioReady','Heavy','Impact1','Horizon',*('Fire'+str(i)for i in range(1,6))}
    a0=read(B/'Checks/apbank-StationFive.json')['data']
    a0.update(read(B/'Checks/apbank-only_Charge.json')['data'])
    rig=read(B/'Checks/apyard-CarrierB.json')['data']
    guide=read(HERE/'Pages.json')
    txt=(S/'Docs/Station07.md').read_text('utf8')
    launch=read(root/session/'Range.json');movie=read(HERE/'Analysis/Movie.json')
    comparison=read(HERE/'Analysis/Comparison.json')
    tour=B/'Ground/B4/Records/BatteryApogeeTour2/AThroughD'
    through=read(tour/'audit.json')
    receipt={v['check']:v for v in through['checks']}
    credits=receipt['chapter4_station_credit']['evidence']
    assert launch['tag']==qa[1] and native['project_markers_preserved'] and movie['source']==launch
    scores=raw['observed']
    test=dict(
        matched_sources=runmap==runtime,
        fired=[a['remaining']for a in d['activations']]==[4,3,2,1,0] and [a['type'] for a in d['activations']]==[1,1,6,4,5],
        shields=d['CoreHits']==1 and d['NodeHits']==3 and d['VanguardSunk']==2 and d['AuxHits']==1,
        mainline=d['AtReturn'] and d['Rescued']and d['Reentered'] and not d['Downed'],
        real_lamps=all(r['witness']=={str(n):n for n in range(6)} for r in list(cases.values())[:3]),
        boundary=cases[qa[4]]['BastionCount']==4 and cases[qa[5]]['BastionCount']==2,
        no_sixth=cases[qa[2]]['BastionDry']>=1 and cases[qa[2]]['BastionStrikes']==5,
        registered={cue['key']for cue in cues}==layers and all(cue['sha256']==digest(HERE/'Wav'/cue['file'])==a0[cue['key']]['sha256'] for cue in cues),
        heard=not mix['full_scale_count']and mix['dBTP']<-.5 and all(s['fire']['corr']>.93 and s['impact']['corr']>.5 and abs(s['delay_error_ms'])<25. for s in shots),
        radio=all(any(v['key']==name and v['p50']>5. for v in audio['voices'])for name in ['RadioReady','RadioCount']),
        full_score=all(v['coherent']>=4 for v in sets) and max(v['median_offset_ms']for v in sets)-min(v['median_offset_ms']for v in sets)<.9,
        complete_frames=not tv['missing'] and tv['total']==launch['last']-launch['first']+1,
        recorded=all(raw['passed'].values())and scores['Remaining']==[5,4,3,2,1,0] and scores['Strikes']==[0,1,2,3,4,5],
        benchmark=all(perf['passed'].values())and len(stats['battery'])==5 and stats['size']==[1920,1080],
        mesh=rig['channels']==3 and rig['extent_mm']<.08,
        guide=all(guide[k]['jpg']==digest(S/'Docs/Station07'/(k+'.jpg')) and ('Station07/'+k+'.jpg')in txt for k in PAGES),
        movie=movie['sha256']==digest(HERE/'Preview/Apogee.mp4') and len(movie['fire'])==5 and movie['true_peak_db']<0 and
            movie['start']<d['activations'][0]['fired']-2*launch['hz'] and movie['start']+movie['frames']>d['activations'][-1]['arrived']+3*launch['hz'],
        comparison=comparison['sha256']==digest(HERE/'Preview/Impact_AB.mp4') and min(comparison['correlation'])>.988 and comparison['dBTP']<0,
        campaign=read(B/'Ground/B4/BatteryApogeeTour2/freeze.json')['inputs']==freeze and
            through['trace_sha256']==digest(tour/'trace.jsonl.gz') and all(v['status']=='passed'for v in through['checks']) and
            len(through['timeline'])==7 and credits==[[0,4,9,10,11,12,13],9,4] and receipt['chapter4_station_rounds']['evidence']==[5,16],
        unchanged_save=saves()==read(INDEX)['save'])
    report=dict(ok=all(test.values()),tests=test,revision=rev,suite=qa,checks={k:len(v['assertions'])for k,v in cases.items()},
                tested_runtime=digest(build/'freeze.json'),runtime=runtime)
    print(test)
    if not report['ok']:raise RuntimeError([k for k,v in test.items() if not v])
    write(HERE/'Approval.json',report)
if __name__=='__main__':verify(*sys.argv[1:])

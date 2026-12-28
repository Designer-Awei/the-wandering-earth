"""Audit the installed R4 name set, key routes and files handed to the team."""
from stage import *
def closeout():
    live=read(HERE/'Applied.json')
    matches=read(HERE/'Verification.json')
    assert matches['matches'] and matches['unchanged_save']
    rev='BatteryPerigee3'
    a=B/'Ground/B4/Records'/rev/'AFrontMix3'
    b=B/'Ground/B4/Game'/rev/'APerigee3'
    run=read(a/'audit.json')
    assert not (run['summary']['failed'] or run['summary']['untested'])
    meta=read(a/'meta.json')
    assert meta['complete'] and not meta['exc'] and len(meta['maps'])==7
    flight=read(b/'battery.json')
    assert all(flight['passed'].values())
    assert all(not read(b/'process.json')['issues'][s]for s in ('failure','missing','script'))
    assert not read(b/'FramesRead.json')['missing']
    assert read(b/'Range.json')['source']==str(E)
    backup=read(INDEX)
    assert backup['save']==live['save_before']=={q.name:digest(q) for q in (E/'Saved/SaveGames').glob('*.sav')}
    for key,x in live['diff'].items():
        assert digest(E/key)==x['new'] and x['old']==backup['files'].get(key)
    tests={}
    def case(tag):
        src=B/'Checks'/(tag+'.json')
        data=read(src)
        assert data['status']=='ok',tag
        d=data['data'];checks=d['assertions']
        assert checks and all(checks.values()),tag
        tests[tag]=dict(passed=len(checks),seconds=round(d['seconds'],3),source_sha=digest(src))
        return d
    for tag in ['bchoice-SpentFinal','bguard-AudioFinal','bguard-PauseFinal60']:case(tag)
    for name,expected in [('LuxPlate',(56,72,14,48)),('LuxBow',(32,41,14,48)),('IonPlate',(41,53,11,36)),('IonBow',(24,30,11,36)),('LuxPatrol',(34,)),('IonPatrol',(25,))]:
        for hz in (['','60'] if name in ('LuxBow','LuxPlate') else ['']):
            t='armor-'+name+'Final'+hz
            d=case(t);hits=d['armor']
            assert d['AtReturn'] and d['Rescued']
            keys=['patrol']if 'Patrol'in name else ['v1','v2','slot4','slot7']
            assert tuple(hits[k]['hits']for k in keys)==expected,(name,hits['v1']['hits'],hits['v2']['hits'])
            tests[t]['targets']={k:{q:hits[k][q]for q in ('hits','magazine','seconds')}for k in keys}
    for name in ['BroadsideMix3','CoreMix3','BroadsideFinal60']:
        t='soundcheck-'+name
        d=case(t)
        m=read(HERE/'Analysis'/(t+'.json'))
        v=read(HERE/'Analysis'/(t+'-score.json'))
        assert m['hash']==digest(Path(d['inspection']['soundPath']))
        assert d['AtReturn'] and d['Rescued'] and d['BastionSpent']==d['BastionStrikes']==3 and d['BastionCount']==0
        assert len({v[k]['median_offset_ms'] for k in ('Pulse','March','Crest')})==1 and not any(v['silence_after'])
        assert m['mix']['dBTP']<-1. and not m['mix']['full_scale_count']
        assert all(s['fire']['corr']>.96 and s['impact']['corr']>.78 and abs(s['delay_error_ms'])<19. for s in m['shots'])
        tests[t].update(true_peak_db=m['mix']['dBTP'],hits=[r['out']for r in d['activations']],
                    fire=[r['fire']['seconds']for r in m['shots']],impact_error_ms=[r['delay_error_ms']for r in m['shots']])
    take=read(HERE/'Analysis/Movie.json')
    assert take['frames']==1170 and all(abs(e['delta_ms'])<12 for e in take['fire'])
    outputs={'Perigee.mp4':take['sha256']}
    for z in [*read(HERE/'Analysis/Listen.json').values(),read(HERE/'Analysis/ScoreCut.json')]:
        outputs[z['file']]=z['sha256']
    for name,h in outputs.items():assert digest(HERE/'Preview'/name)==h
    team=read(HERE/'Delta.json')
    assert digest(HERE/team['file'])==team['hash']
    result=dict(verified=matches,changed=len(live['diff']),baseline_files=len(backup['files']),native=flight['passed'],
          story=run['summary'],story_frames=meta['frames'],tests=tests,preview=outputs,delta=team,
          constraints=['PIE mixer recorded at fixed time steps','D3D12 -game image sequence from the installed project, matched key log',
                       'No physical audio device, human listening or real-time frame-rate benchmark'])
    write(HERE/'Acceptance.json',result)
    print('Verified',len(tests),'routes,',sum(t['passed'] for t in tests.values()),'scenario assertions,',
          len(flight['passed']),'native checks and',run['summary']['passed'],'story checks')
if __name__=='__main__':closeout()

"""Local, read-only review of the game and native session evidence. No Unreal launch.
Write a separate audit record only after the input hashes and acceptance checks pass.
"""
from run_lift import *
import collections,datetime
GROUND=B/'Ground/B4'
REV='B4Final04'
SESSIONS=GROUND/'Game'/REV
def assert_group(v):
    assert v and all(val is True for val in v.values()),[k for k,t in v.items()if t is not True]
    return len(v)
def common():
    root=GROUND/REV
    a,b=(read(GROUND/('B4Final0'+ix)/'freeze.json')['inputs']for ix in ('3','4'))
    diff=[k for k in b if a.get(k)!=b[k]]
    assert set(a)==set(b) and diff==['PolarShift_R4/Content/Polar/B4/Gameplay/LFT/T_PS_Lift.uasset','ExpeditionForge_R4/UE/ps_liftpanel.py'],diff
    group={k:h for k,h in b.items()if k.startswith('PolarShift_R4/')}
    live=[f.relative_to(W).as_posix() for r in (E/'Config',E/'Content') for f in r.rglob('*') if f.is_file()]+[(E/'PolarShift.uproject').relative_to(W).as_posix()]
    assert set(live)==set(group),set(live)^set(group)
    assert len(group)==1800
    for k,h in group.items():
        assert digest(W/k)==digest(root/k)==h,k
    print('Live, native snapshot and UE assets match',len(group),flush=True)
    g=read(PROOF/'Verification04.json')
    assert g['status']=='ok' and not any(g[x]for x in ('unresolved','missingAll','redirectors'))
    assert len(g['compiled'])==36 and len(g['maps'])==14
    for k,z in g['compiled'].items():
        assert 'BS_UP_TO_DATE' in z['status'],k
        assert digest(E/'Content'/(k[6:]+'.uasset'))==z['sha256'],k
    pair=read(PROOF/'Bound04_comparison.json')
    assert pair['passed'] and len(pair['diff'])==0 and pair['bindings']==190
    assert pair['sourceCount']==923 and pair['integratedCount']==924
    s=read(PROOF/'Bound04.json')
    assert not s['redirect'] and not s['missing']
    return dict(matching=len(group),assets=s['packages'],frozenSource=digest(root/'freeze.json'),differences=diff,blueprints=len(g['compiled']),cookedEntries=len(g['maps']),sceneComparison={k:v for k,v in pair.items()if type(v)in(int,bool)})
def game(shot,expected):
    p=SESSIONS/shot
    cfg=read(p/'launch.json')
    assert cfg['entry']=='project setting' and cfg['mode']=='-game' and cfg['rendering' if 'rendering' in cfg else 'graphics']=='D3D12'
    assert cfg['sha256']==digest(GROUND/REV/'freeze.json')
    assert '-NonRealtimeAudio'in cfg['flags'] and '-NoSound'not in cfg['flags']
    a=read(p/'audit.json'); c=read(p/'GameEvidence.json')
    assert c['before'] and c['mixer'] and not c['delta'] and c['tests']=={'passed':expected,'failed':0,'untested':0}
    assert a['summary']==c['tests'] and len(a['checks'])==expected and all(t['status']=='passed' for t in a['checks'])
    g=read(p/'process.json')
    assert g['rc']==0 and digest(p/'game.log')==g['log_sha256']
    assert not any(g['issues'][k]for k in ('script','failure','missing'))
    result=read(p/'result.json')
    assert not result['missed'] and not result['order_errors'] and not result['rc']
    assert list(result['starts'])==['Road','Breach','LFT','Orbit','Descent','Return','Core']
    edges=read(p/'Alignment.json')['sections']
    assert len(edges)==7 and not any(v['differing_issued_edges'] or v['observed_property_differences'] or v['handoff_delta_frames'] for v in edges)
    return dict(summary=c['tests'],inputScheduleHz=a['hz'],frames=a['frames'],render=cfg['size'],worlds=result['starts'],hash=digest(p/'audit.json'),mixer=c['mixer'],reason='End checks on the default entry; input timing from preceding PIE. UE NonRealtime sink. No benchmark.')
def targeted(n):
    a=read(PROOF/(n+'.json'));b=read(PROOF/(n+'_process.json'))
    assert a['status']=='ok' and b['rc']==0
    checks=assert_group(a['assertions'])
    return dict(name=n,flags=b['args'],checks=checks,logMatches=b['total'],frames=a.get('frame',0)+1,samples=len(a.get('images',[])),hash=digest(PROOF/(n+'.json')))

def variable(n):
    path=SESSIONS/n
    z=read(path/'journey.json')
    assert z['rc']==0 and z['checks']['mixer']
    c=assert_group(z['checks'])
    cfg=read(path/'launch.json');assert cfg['sha256']==digest(GROUND/REV/'freeze.json')
    assert '-UseFixedTimeStep' not in cfg['flags'] and '-benchmark' not in cfg['flags']
    shots=z.get('visuals',{})
    summary=dict(checks=c,flags=[x for x in cfg['flags']if x.startswith(('-Res','-ini:Engine'))],states=z['states'],time=z['time'],boost=z['boost'],presses=z['deliveries']['exact'],captures=list(shots))
    if not shots:
        cost=read(path/'envelope.json')
        gate=read(PROOF/('Airlock_'+REV+'_'+n+'.json'))
        assert cost['flight']['n']==z['flight']['frames'] and not z.get('visuals')
        summary.update(loading=cost['loading'],flight=cost['flight'],airlock={k:gate[k] for k in ('flow','samples')})
    return summary
def assemble(args):
    audit=common()
    audit['native']={n:game(n,c)for n,c in [('AMix04',25),('BMix04',26)]}
    audit['exercises']={n:targeted(n)for n in ['Review30','Review60','Dwell2','Final30','Final60','SimG','SimH','SimI','SimJ']}
    assert all(not a['logMatches'] for a in audit['exercises'].values())
    limits=read(B/'Checks/airguard-B4Complete.json')['data']
    assert all(q[0] for q in limits['checks'].values()) and limits['maxOverlap']==0
    audit['airlockReturn']=dict(checks=len(limits['checks']),n=limits['frames'],penetration=limits['maxOverlap'])
    audit['variable']={n:variable(n)for n in args}
    exact=read(PROOF/'Review30_exact.json')
    assert exact['passed'] and exact['audioMatch'] and exact['inputsMatch'] and exact['seq']
    audit['sourceParity']=exact
    pic=read(PROOF/'Optical_Review30.json')['flight']
    assert pic['cmMax']==pic['degMax']==0 and pic['samples']>=23
    audit['imageAgreement']=pic
    sys.path.insert(0,str(GROUND/'Proof'))
    from recheck04 import decode_save
    checkpoint={}
    for n in ('ACabin04','AAgain04'):
        p=SESSIONS/n
        q=read(p/'journey.json')
        cfg=read(p/'launch.json')
        assert '-PSQuality' not in cfg['flags'] and q['rc']==0 and q['verificationSlot']==False
        assert '-SaveToUserDir' in cfg['flags'] and q['checks']['slot']
        assert q['after']==digest(p/'User/Saved/SaveGames/PolarShiftR4_Visit.sav')
        if n=='ACabin04':
            assert q['after']!=q['prior'] and q['checks']['ticket']
            delivered=q['after']
        else:
            assert q['after']==q['prior']==delivered and q['checks']['direct'] and q['checks']['control']
        receipt=decode_save(p/'User/Saved/SaveGames/PolarShiftR4_Visit.sav')
        assert [receipt[k] for k in ('Visit','LiftPass','LiftReceipts')]==[4,2,1] and receipt['ElevatorSeconds']>70
        checkpoint[n]=dict(save=receipt,assertions=assert_group(q['checks']),maps=q['visits'],before=q['prior'],after=q['after'])
    audit['privateNormalSlot']=checkpoint
    pictures=read(PROOF/'Stills.json')
    assert len(pictures)==27
    for item in pictures.values():
        assert item['sha256']==digest(E/'Docs'/item['file'])==digest(B/item['source'])
    audit['gallery']={'frames':len(pictures),'index':digest(E/'Docs/Review.html'),'source':'unmodified game views'}
    audit['utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    write(PROOF/'Handover04.json',audit)
    print('Passed',list(audit.keys()),sum(x['checks']for x in audit['exercises'].values()),len(pictures))
if __name__=='__main__':assemble(sys.argv[1:])

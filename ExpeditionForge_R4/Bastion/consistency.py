"""Separate exact replay correspondence from the gameplay outcome.
Keep every in-game to reference discrepancy with its original values.
"""
from pathlib import Path
import gzip,sys,hashlib,json
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'Ground/B4'
sys.path.insert(0,str(BASE/'Proof'))
from recheck04 import decode_save
def load(p):return json.loads(p.read_text('utf-8-sig'))
def rows(p):
    with gzip.open(p/'trace.jsonl.gz','rt',encoding='utf-8')as f:
        for line in f:yield json.loads(line)
def compare(p):
    meta=load(p/'result.json')
    chapter=meta['starts']['Orbit']+meta['offsets']['Orbit']
    rec=BASE/'Records'/meta['guide']
    src=load(rec/'meta.json')
    expected=src['maps'][3]['station_battery']
    events={q['label']:int(k)-chapter for k,q in meta['shots'].items()}
    observed={r['frame']-chapter:r for r in rows(p)if r.get('map')=='Orbit' and 'Spent'in r}
    original={r['chapter_frame']:r['obs'] for r in rows(rec)if r['level']==4}
    def inspect(n,k):
        return observed[events[f'B{n:02}_{k}']]
    points=0;salvos=[]
    for n,action in enumerate(expected['activations'],1):
        before=inspect(n,'Charged');after=inspect(n,'Burst')
        assert before['Winding'] and before['Spent']==n-1 and before['Remaining']==4-n
        assert after['ShotClass']==action['type'] and after['Spent']==after['Strikes']==n
        assert after['Remaining']==action['remaining']==3-n
        assert before['Points']==points and after['Points']-points==action['out']
        detail={k:after[k]-before[k]for k in ['MachineHits','SquadHits','FlagHits','CoreHits','NodeHits','AuxHits']}
        assert sum(detail.values())==action['out']
        points=after['Points']
        salvos.append(dict(wave=n,kind=action['type'],out=action['out'],categories=detail,before=before['Remaining'],after=after['Remaining']))
    assert points==expected['BastionTotal']
    saved,=(p/'User').rglob('*.sav')
    assert saved.name=='PolarShiftR4_Verification.sav'
    fields=decode_save(saved)
    state=src['final']
    assert fields['Visit']==7 and fields['LiftReceipts']==1 and fields['LiftPass']==2
    assert fields['GotPassenger'] and fields['IsIgnited'] and fields['WalkedOutside']
    for k in fields.keys() & state.keys():assert fields[k]==state[k],(k,fields[k],state[k])
    alt=meta['branch']=='B'
    if alt:assert fields['TookPhoto'] and fields['Arc']==3 and fields['ChartComplete'] and fields['OffMain']
    exact=load(p/'Alignment.json')['sections']
    drift=[]
    for i,r in observed.items():
        if i not in original:continue
        o=original[i]
        # Life may be logged with a six-digit decimal representation.
        delta={k:[o[k],r[k]]for k in ('OfflineCount','FleetScore','ShieldLoss','RaidWave','Checkpoint','Life','Rescued','Reentered') if k in o and k in r and abs(o[k]-r[k])>1.e-5}
        if delta:drift.append(dict(frame=i,fields=delta,seated=r['OnBastion'],spent=r['Spent'],strikes=r['Strikes'],winding=r['Winding'],inFlight=r['InTransit']))
    after_idx=max((r['frame']for r in drift),default=None)
    next_read=next((i for i in sorted(observed)if after_idx is not None and i>after_idx and i in original),None)
    # Always flag non-identical snapshots, even with a passed mission and matching shots.
    assert all(not a['differing_issued_edges']for a in exact)
    perfect=not drift and all(not a['observed_property_differences']for a in exact)
    return dict(exactAllSamples=perfect,observedDifferences=drift,nextMatchedRead=next_read,
            originalReport={w['world']:w['property_differences'] for w in exact if w['observed_property_differences']},
            shots=salvos,final={k:fields.get(k,False)for k in ('Visit','SelectedRoad','WalkedOutside','GotPassenger','TookPhoto','LiftReceipts','IsIgnited','Arc','ChartComplete')},
            slot_sha256=hashlib.sha256(saved.read_bytes()).hexdigest())
if __name__=='__main__':
    for name in ('APassage6','BHighOrbit6'):
        info=compare(BASE/'Game/BatteryDeck6'/name)
        print(name,'timeline exact:',info['exactAllSamples'],'history:',info['observedDifferences'],'rejoined:',info['nextMatchedRead'])
        print('salvos',[(x['kind'],x['out'])for x in info['shots']],info['final'])


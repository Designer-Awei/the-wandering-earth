"""Read an Unreal import ledger without opening the editor or changing any package.

The UE digest is of the source WAV, not of decoded SoundWave audio. Match duration, mode,
channels and source SHA-256, and record the package hashes separately to identify a later copy.
"""
from pathlib import Path
from carrier import ROOT,WORK,load_json,destination,hexsum,store_json
import argparse
def check(ledger,project,expected):
    proof=load_json(ledger)
    if 'status'in proof:
        assert proof['status']=='ok',proof['status']
        proof=proof['data']
    if 'bastionsound'in proof:proof=proof['bastionsound']
    pool=project/'Content/Polar/Audio/Bastion'
    checked=[];main=load_json(ROOT/'Cues.json');dispatch=load_json(ROOT/'RadioCues.json')
    keys={c['key']for c in main}|set(expected)
    active=main+[r for r in dispatch if r['key'] in keys]
    assert len(active)==len(keys) and set(proof.keys())==keys, ('different active set',set(proof.keys())^keys)
    for row in active:
        k=row['key'];stamp=proof[k]
        wave=destination(k)
        assert hexsum(wave)==row['sha256']==stamp['digest'], ('source mismatch',k)
        assert stamp['num_channels']==row['channels'] and stamp['looping']==row['loop'],k
        delta=round((stamp['duration']-row['seconds'])*48000,6)
        assert abs(delta)<1.,('time delta in samples',k,delta)
        file=pool/(row['name']+'.uasset')
        assert file.is_file() and file.stat().st_size>0,k
        checked.append(dict(key=k,frames=row['frames'],source_sha256=row['sha256'],
            duration_delta_frames=delta,channels=row['channels'],loop=row['loop'],
            uasset_sha256=hexsum(file),uasset_size=file.stat().st_size))
    return dict(mode='offline-ue-import-ledger',project=project.name,proof=ledger.name,
                proof_sha256=hexsum(ledger),matches=len(checked),active_radio=sorted(expected),
                loop_count=sum(1 for r in checked if r['loop']),
                unsigned_extra_files=sorted(a.name for a in pool.glob('S_BS_*.uasset')if a.stem[5:] not in keys),
                max_abs_time_error_frames=max(abs(v['duration_delta_frames'])for v in checked),
                checked=checked)
if __name__=='__main__':
    stage=WORK/'Bastion/Stage'
    parser=argparse.ArgumentParser()
    parser.add_argument('--ledger',type=Path,default=stage/'proof_bastionsound.json')
    parser.add_argument('--project',type=Path,default=stage/'PolarShift_R4')
    parser.add_argument('--radio',nargs='*',default=['RadioReady','RadioCount'])
    parser.add_argument('--stamp',action='store_true',help='Save only the reference stage ledger in Sound.')
    p=parser.parse_args()
    findings=check(p.ledger,p.project,p.radio)
    print({k:v for k,v in findings.items()if k!='checked'})
    if p.stamp:
        assert p.ledger.resolve()==(stage/'proof_bastionsound.json').resolve()
        assert p.project.resolve()==(stage/'PolarShift_R4').resolve()
        store_json(ROOT/'ImportAudit.json',findings)
    elif (ROOT/'ImportAudit.json').is_file():
        ref={r['key']:r['uasset_sha256']for r in load_json(ROOT/'ImportAudit.json')['checked']}
        changed=[r['key']for r in findings['checked']if ref.get(r['key'])!=r['uasset_sha256']]
        print('Changed package bytes vs. the saved Stage snapshot (re-saving a package can change the hash):',changed)


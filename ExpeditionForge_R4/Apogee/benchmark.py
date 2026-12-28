"""Measure the battery without recording frames. Fixed-step D3D12 native GPU timings."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Bastion'))
from prove_game import *
from play_native import read_rows
from desktop_report import profiles,sample
def run(rev,token,tag,width=1920,live=False):
    source=B.parent/'PolarShift_R4'if live else HERE/'Stage/PolarShift_R4'
    snapshot_from(rev,source)
    session=Battery(rev,token,tag,width)
    session.shots={'Orbit':{}}
    session.play()
    assert session.score()
    return audit(rev,token,tag)
def audit(rev,token,tag):
    p=B/'Ground/B4/Game'/rev/token
    r=read(p/'result.json')
    assert not r['exc']and not r['missed']and not r['shots']
    launch=read(p/'launch.json')
    record=read(B/'Checks'/(tag+'.json'))['data']
    rows=read_rows(p/'trace.jsonl.gz');times={}
    run=profiles(p,rows,r['shots'],r['hz'],launch['graphics'],r['observed'],times)
    start=r['starts']['Orbit']+r['offsets']['Orbit']
    def measure(a,b):
        indices=[i for i,k in enumerate(times['frames']) if a+start<=k<b+start and i not in times['removed']]
        return {key:sample([times['ms'][i][key] for i in indices])for key in ('FrameTime','GPUTime','GameThreadTime','RenderThreadTime')}
    windows=record['activations'];step=r['hz']
    run['size']=launch['size']
    run['battery']=[measure(e['fired']-int(1.71*step),e['arrived']+2*step)for e in windows]
    run['space']=measure(16*step,windows[-1]['arrived']+2*step)
    run['opening']=measure(17*step,windows[1]['arrived']+2*step)
    run['salvos']=[measure(e['fired']-3,e['arrived']+step)for e in windows]
    run['source']=tag
    print('Combat cost',run['space'])
    print('Individual GPU time',[(v['GPUTime']['mean'],v['GPUTime']['p95']) for v in run['salvos']])
    save(p/'FrameTimes.json',run)
    return run
if __name__=='__main__':
    if '--report' in sys.argv:audit(*sys.argv[1:4])
    else:run(*sys.argv[1:4],int(sys.argv[4]),'--live' in sys.argv)

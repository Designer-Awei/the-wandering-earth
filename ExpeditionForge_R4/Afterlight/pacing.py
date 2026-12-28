"""Measure the actual no-capture playback around the crane, against the decoder clock."""
from playtest import *
import numpy as np,csv
def check(tag):
    p=TESTS/tag
    cfg=read(p/'launch.json')
    v=read(p/'states.json')
    checks=read(p/'audit.json')['checks']
    assert cfg['spec']=='timing' and not cfg['shots']and not checks['images']
    assert checks['clean']and checks['playing']and checks['audio']and not checks['backup']
    assert checks['age']==54 and checks['isolated']and checks['reached'] == [2,6,2]
    file,=p.rglob('*.csv')
    csv.field_size_limit(1<<24)
    with file.open(encoding='utf-8-sig',newline='')as f:
        x=list(csv.reader(f))
    h=x[0]
    a=x[1:cfg['framecount']+1]
    assert len(a)==cfg['framecount']and x[len(a)+1][0]=='EVENTS'
    clock=np.array([float(r[h.index('FrameTime')])for r in a])
    assert np.isfinite(clock).all()
    records=np.array([j for j,r in enumerate(a) if 'getall BP_PS_Pilot_C AfterlightAge'in r[0]])
    assert len(v)==len(records)
    base=np.array([i['AfterlightPosition']for i in v])
    bounds=np.nonzero((base[:-1]<6.)&(base[1:]>9.))[0]
    assert len(bounds)==1
    lo=bounds[0]
    f1,f2=records[lo:lo+2];t1,t2=base[lo:lo+2]
    assert t2-t1>5. and all('CsvExecCommand'not in e[0]for e in a[f1+1:f2])
    elapsed=np.cumsum(clock)/1000.
    anchor=elapsed[f1]
    scale=(t2-t1)/(elapsed[f2]-anchor)
    assert abs(scale-1.)<.03,scale
    t=t1+(elapsed-anchor)*scale
    def report(start,end):
        indices=np.where((t>=start)&(t<end))[0]
        z=clock[indices]
        j=indices[z.argmax()]
        return dict(start=start,end=end,frames=len(z),mean_fps=round(1000./z.mean(),2),
            ms={'p50':round(float(np.median(z)),3),'p95':round(float(np.percentile(z,95)),3),'p99':round(float(np.percentile(z,99)),3),
                'max':round(float(max(z)),3),'longest_at_s':round(float(t[j]),3)},
            over25=int(np.sum(z>25.)),over33=int(np.sum(z>33.33)))
    out=dict(test=tag,revision=cfg['revision'],pack=cfg['pack'],profile=digest(file),clock_ratio=float(scale),
        sync=[[int(f1),float(t1)],[int(f2),float(t2)]],timing=report(6.,9.),margin=report(5.75,9.26),
        film=report(1.,53.5),checks=checks)
    write(p/'pacing.json',out)
    print(out['timing'],out['film'],flush=True)
if __name__=='__main__':check(sys.argv[1])

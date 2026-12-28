"""Compare GPU event times at matched MPC windows. Discard fixed time -
game captures, which include synchronous screenshot fences. Do not silently
remove long frames from the actual real-time report."""
from costs import *
from collections import Counter
import gzip
GAMES=B/'Ground/B4/Game'
OUT=B/'LiftIntake/Proof'
EVENTS=['FrameTime','GPUTime','GameThreadTime','RenderThreadTime','RHIThreadTime','GPU/Translucency','GPU/ShadowDepths','GPU/Lights','GPU/Basepass']
def data(name):
    directory=GAMES/name
    assert directory.resolve().is_relative_to(GAMES)
    summary=read(directory/'journey.json')
    assert all(summary['checks'].values()) and summary['rc']==0 and not summary.get('visuals')
    profile=next(directory.rglob('Profile*.csv'))
    csv.field_size_limit(67108864)
    with profile.open('r',encoding='utf8',errors='replace')as f:
        it=csv.reader(f); header=next(it)
        keys=[k for k in EVENTS if k in header]
        columns=[header.index(k) for k in keys]
        values={}
        for i,t in enumerate(it):
            try:q=[float(t[k]) for k in columns]
            except (IndexError,ValueError):continue
            if q[0]>0:values[i]=q
    tests=summary['cameraCuts'];points=[]
    def section(ix,n,title):
        rows=[values[i] for i in ix if i in values]
        assert rows
        fields={}
        for k,v in zip(keys,zip(*rows)):
            fields[k]=dict(med=pctl(v,.5),p95=pctl(v,.95),mean=round(statistics.mean(v),4))
        return dict(n=n,stage=title,count=len(rows),stats=fields)
    for j,((start,cam,mpc),(end,*_)) in enumerate(zip(tests,tests[1:]+[[summary['flight']['last']+1]])):
        points.append(section(range(start,end),j,dict(camera=cam,seconds=mpc)))
    with gzip.open(directory/'native.jsonl.gz','rt',encoding='utf8')as f:
        walk=[json.loads(r)for r in f]
    def flight(a,b):
        n=next(p['frame']for p in walk if p['world']=='LFT'and p.get('RideStage')==4 and p.get('FlightTime',0)>=a)
        m=next((p['frame']for p in walk if p['frame']>n and p.get('FlightTime',0)>=b),summary['flight']['last']+1)
        return section(range(n,m),-1,[a,b])
    groups=[flight(a,b)for a,b in [(0,11.),(11.,23.26),(23.26,33.72),(33.72,41.98),(0.,41.98)]]
    print(name,[(k['count'],*[k['stats'][m]['mean']for m in ('GPUTime','GPU/Translucency','GPU/ShadowDepths')if m in k['stats']])for k in groups])
    obj=dict(record=name,views=points,costs=groups,source=profile.name)
    (OUT/('GPU_'+name.replace('/','_')+'.json')).write_text(json.dumps(obj,indent=1),encoding='utf8')
    return obj
if __name__=='__main__':
    for name in sys.argv[1:]:data(name)


"""Align the short airlock approach with D3D, RHI and input observer costs."""
from costs import *
import gzip,collections
OUT=B/'LiftIntake/Proof'
def gate(name):
    p=B/'Ground/B4/Game'/name
    q=read(p/'journey.json')
    with gzip.open(p/'native.jsonl.gz','rt',encoding='utf8')as f:obs=[json.loads(r) for r in f]
    csv.field_size_limit(67108864)
    with next(p.rglob('Profile*.csv')).open('r',encoding='utf8',errors='replace')as f:
        t=csv.reader(f);header=next(t)
        wanted=['FrameTime','GPUTime','GameThreadTime','RHIThreadTime','RenderThreadTime','Exclusive/GameThread/EventWait','Exclusive/RenderThread/EventWait','DrawCall/ShadowDepths','DrawCall/Translucency','RHI/DrawCalls']
        ix=[(k,header.index(k))for k in wanted if k in header]
        start=q['states'][-1][0]
        end=q['visits'][-1][1]
        target={}
        for i,row in enumerate(t):
            if i<start-36:continue
            if i>end+2:break
            target[i]={k:float(row[j])for k,j in ix}
    interesting=[k for k in target if target[k]['FrameTime']>50.]
    control={r['frame'] for r in obs}
    load=min([i for i,v in target.items()if v['FrameTime']>600.]+[end])
    rich=[]
    for i in interesting:
        pre=max(r for r in control if r<=i)
        rich.append(dict(n=i,dtProbe=i-pre,dtTravel=load-i,**target[i]))
    quiet=[i for i in target if i>=start and i<=load-3 and min(abs(i-j)for j in control)>=4]
    def describe(samples):
        if not samples:return {}
        d=[target[i]['FrameTime']for i in samples]
        return dict(n=len(samples),p50=pctl(d,.5),p95=pctl(d,.95),max=max(d),over45=sum(v>45. for v in d))
    obj=dict(id=name,confirmed=q['checks'],trigger=start,travel=load,after=end,flow=describe([i for i in target if start<=i<load]),samples=describe(quiet),trace=rich)
    (OUT/('Airlock_'+name.replace('/','_')+'.json')).write_text(json.dumps(obj,indent=1),encoding='utf8')
    print(name,'before travel',load,'quiet',obj['samples'],'spikes',[(r['n'],round(r['FrameTime'],2),r['dtProbe'],round(r['RHIThreadTime'],2))for r in rich if r['dtProbe']>=4 and r['dtTravel']>=3])
    return obj
if __name__=='__main__':
    for name in sys.argv[1:]:gate(name)


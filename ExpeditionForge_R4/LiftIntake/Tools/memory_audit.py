"""Frame time and RHI memory budget for the original native 1080p test.
Separate the streamer budget from local video memory. Ignore empty RHI
memory samples; never treat zero budget records as real evictions.
"""
from costs import *
def audit(key):
    p=B/'Ground/B4/Game/B4Final04'/key
    x=read(p/'journey.json')
    assert x['rc']==0 and x['checks']['clock']
    q=read(p/'launch.json')['flags']
    assert '-UseFixedTimeStep' not in q
    times={i:v for i,v in fields(p) if x['flight']['first']<=i<=x['flight']['last']}
    window=[(i,v)for i,v in times.items()if v['GPUMem/LocalBudgetMB']>0 and v['GPUMem/LocalUsedMB']>0]
    assert window
    def sample(row):
        i,v=row
        return {k:round(v[k],3) for k in ('GPUMem/LocalUsedMB','GPUMem/LocalBudgetMB','GPUTime','RenderThreadTime','FrameTime')}|{'frame':i}
    over=[(i,v)for i,v in window if v['GPUMem/LocalUsedMB']>v['GPUMem/LocalBudgetMB']]
    low=min(window,key=lambda v:v[1]['GPUMem/LocalBudgetMB'])
    spikes=sorted(times.items(),key=lambda row:-row[1]['FrameTime'])[:10]
    data=dict(run=key,sampleCount=len(window),overBudget=len(over),nearby=[sample(v)for v in over[:2]+over[-2:]],low=sample(low),peak=[sample(row)for row in spikes],frameCount=len(times),photos=len(x.get('visuals',{})),resolution=[q0 for q0 in q if q0.startswith('-Res')],total=x['time'])
    (p/'VRAM.json').write_text(json.dumps(data,indent=1),encoding='utf8')
    print(key,'VRAM readings',len(window),'frames above reported budget',len(over),'min',data['low'],'peak',data['peak'][0]['FrameTime'])
if __name__=='__main__':
    for key in sys.argv[1:]:audit(key)


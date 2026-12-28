"""Offline summary of stand-alone UE CSV and actual -game handovers.
All presented rates use arithmetic mean frame time over the whole region.
Do not infer throughput from fixed-timestep PIE or framebuffer readback.
"""
import itertools,sys,csv,math,re,statistics,json
from pathlib import Path
B=Path(__file__).resolve().parents[2]
def read(p):return json.loads(p.read_text('utf-8-sig'))
def pctl(v,p):
    x=sorted(v)
    return round(x[min(len(x)-1,math.ceil(len(x)*p)-1)],3)
def fields(p):
    csv.field_size_limit(2**26)
    with next(p.rglob('Profile*.csv')).open(encoding='utf-8-sig',errors='replace')as f:
        reader=csv.reader(f)
        cols=next(reader)
        keys=['FrameTime','GPUTime','GameThreadTime','RenderThreadTime','GPUMem/LocalUsedMB','GPUMem/LocalBudgetMB',
              'RHI/PrimitivesDrawn','RHI/DrawCalls','DrawCall/ShadowDepths','DrawCall/Basepass','DrawCall/Prepass','DrawCall/Translucency','DrawCall/RenderVelocities',
              'TextureStreaming/StreamingPool','ShadowCacheUsageMB','PhysicalMB','UsedPhysicalMB']
        ix=[(k,cols.index(k))for k in keys if k in cols]
        for i,line in enumerate(reader):
            try:d={k:float(line[n])for k,n in ix}
            except (IndexError,ValueError):continue
            if d.get('FrameTime',0)>0:yield i,d
def profile(path,verbose=False):
    path=B/'Ground/B4/Game'/path
    summary=read(path/'journey.json')
    assert all(summary['checks'].values()) and not summary['rc']
    t=dict(fields(path))
    def segment(low,high):
        rows=[v for i,v in t.items() if low<=i<high]
        dt=[r['FrameTime']for r in rows]
        if not dt:return {}
        return dict(start=low,end=high-1,n=len(dt),fps=round(1000./statistics.mean(dt),3),s=round(sum(dt)/1000.,3),
            p50=pctl(dt,.5),p95=pctl(dt,.95),p99=pctl(dt,.99),max=round(max(dt),4),over33=sum(d>100/3. for d in dt),over50=sum(d>50 for d in dt),
            median={k:pctl([v[k]for v in rows],.5)for k in rows[0]},maxVRAMMB=round(max(r['GPUMem/LocalUsedMB']for r in rows),3))
    def parse():
        for row in (path/'game.log').read_text(encoding='utf8',errors='replace').splitlines():
            found=re.search(r'Took (\d+[.]\d+) seconds to LoadMap\((/Game/[^)]+)\)',row)
            if found:yield found[2],float(found[1])
    lo=summary['flight']['first'];hi=summary['flight']['last']+1
    obj=dict(info=path.name,loading=dict(parse()),flight=segment(lo,hi),views=[],stations=summary['boost'],clocks=summary['time'])
    cuts=summary['cameraCuts']
    for current,following in zip(cuts,cuts[1:]+[[hi,None,42]]):
        f,cam,mark=current
        s=segment(f,following[0])
        obj['views'].append(dict(cam=cam,at=mark,**s))
        if verbose:print('%5.1f %d | %d fps, %.1fms p95, %.1f GPU, %d shadows, %4.1fM tris'%(mark,cam,s['fps'],s['p95'],s['median']['GPUTime'],s['median']['DrawCall/ShadowDepths'],s['median']['RHI/PrimitivesDrawn']*1.e-6))
    assert sum(v['n']for v in obj['views'])==obj['flight']['n']
    for i,k in enumerate(('Road','LFT','Orbit')):
        assert list(obj['loading'])[i].endswith('L_'+k)
    print(path.name,list(obj['loading'].values()),*[obj['flight'][k]for k in ['n','fps','p95','max','over50','maxVRAMMB']])
    (path/'envelope.json').write_text(json.dumps(obj,indent=1,ensure_ascii=False),encoding='utf8')
    return obj
if __name__=='__main__':
    for x in sys.argv[1:]:profile(x,len(sys.argv)==2)


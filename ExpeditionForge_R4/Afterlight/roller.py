"""60 Hz temporal sampling. No resampling from the review MP4. Resume complete frames on interruption."""
from batch import *
import inspect
FPS=60
FRAMECOUNT=54*FPS
PARTS={'liftOff':(0,1299),'sprint':(1299,2124),'home':(2124,FRAMECOUNT)}
FACTORY={'liftOff':'rise','sprint':'climber','home':'umbilical'}
def source(name):
    a=[ROOT/s for s in ('roller.py','rise.py','Vector/corona.glsl','wire_shades.py')]
    if name=='liftOff':a+=[ROOT/'Vector/pressure.glsl']
    if name=='sprint':
        a.extend(ROOT/s for s in ['wire.py','climber.py','wire_air.glsl'])
        a.extend((ROOT/'Meshes/Rail').glob('*'))
    if name=='home':a.extend(ROOT/s for s in ('umbilical.py','Vector/anchors.glsl'))
    return {p.relative_to(ROOT).as_posix():fingerprint(p)for p in sorted(set(a+sourcefiles()))}
def program(name,t,quality):
    if name=='liftOff':
        n=16 if t<6.38 else 23 if t<8.6 else 12 if t<12.76 else 11 if t<17.72 else 14 if t<20.82 else 16
        span=.55 if t<6.72 else .57 if t<8.8 else .59 if t<16.4 else .67
    elif name=='sprint':
        n=22 if t<22.68 else 13 if t<24.4 else 17 if t<25.39 else 27 if t<26.6 else 14 if t<31.68 else 23 if t<32.7 else 14
        span=.64 if t<22.57 else .55 if t<24.56 else .64 if t<26.81 else .59 if t<31.59 else .65
    else:
        n=11 if t<42.71 else 17 if t<44.63 else 26 if t<47.59 else 16 if t<50.87 else 12
        span=.59 if t<43.92 else .64 if t<48.34 else .62
    if quality==1:n=round(n*.54)
    if quality<1:n=max(3,round(n*.275))
    return n,span
def directory(tag,name):
    assert re.fullmatch('[a-zA-Z][a-zA-Z0-9]*',tag)
    return ROOT/'Negative'/tag/name
def render(tag,name,w=3840,first=0,last=FRAMECOUNT,step=1):
    import importlib
    assert name in PARTS and w in (640,768,896,960,1024,1152,1280,1536,1920,2560,3072,3840)
    stage=importlib.import_module(FACTORY[name]).stage
    quality=2 if w>=3072 else 1 if w>=1536 else 0
    config={'scene':name,'fps':FPS,'width':w,'height':2*round(w*27/128),'src':source(name),'quality':quality}
    folder=directory(tag,name)
    folder.mkdir(parents=True,exist_ok=True)
    if (folder/'meta.json').exists():
        assert json.loads((folder/'meta.json').read_text('utf8'))==config,'new take required'
    else:dump(folder/'meta.json',config)
    a,b=PARTS[name]
    lst=[i for i in range(max(a,first),min(b,last),step)if not framefile(folder,i).exists()]
    if not lst:return
    if device.sessions():raise RuntimeError('UE active')
    r,stage=stage(w,quality)
    start=time.perf_counter()
    queue=[]
    with ThreadPoolExecutor(max_workers=3)as pool,(folder/'metadata.jsonl').open('a',encoding='utf8')as stream:
        for ix,j in enumerate(lst):
            if ix%4==0 and device.sessions():
                print('UE opened, finishing the current group of frames.',flush=True)
                raise SystemExit(19)
            t=j/FPS
            n,duration=program(name,t,quality)
            tic=time.perf_counter()
            # lens.Renderer expresses its exposure in 24 Hz time units.
            img=r.render(stage,t,samples=n,shutter=duration*24./FPS)
            assert r.ctx.error=='GL_NO_ERROR'
            queue.append(pool.submit(capture,img,folder,j))
            if len(queue)>3:queue.pop(0).result()
            y=np.asarray(img)[::9,::9].astype('f4')
            now=time.perf_counter()
            elapsed=now-start
            stream.write(json.dumps(dict(index=j,time=t,n=n,span=duration,mean=round(float(y.mean()),3),std=round(float(y.std()),3),cost=round(now-tic,4)))+'\n')
            if ix%10==0 or ix+1==len(lst):
                stream.flush()
                print('%s/%s j=%d t=%.2f   %d/%d   %.2fs/frame   elapsed %.2fs   remaining %.2f min'%(tag,name,j,t,ix+1,len(lst),elapsed/(ix+1),elapsed,elapsed/(ix+1)*(len(lst)-ix-1)/60),flush=True)
        for q in queue:q.result()
    r.ctx.release()
if __name__=='__main__':
    render(sys.argv[1],sys.argv[2],*map(int,sys.argv[3:]))

"""Separate, append-only exposure with the same camera and print pipeline. Run with no UE window active."""
from batch import *
from wire import frame,travelled,Wire,wire_shades,HOME
from scipy.spatial import cKDTree
INTERVAL=(521,852)
def audit():
    samples=np.arange(INTERVAL[0]/24-.012,INTERVAL[1]/24+.021,.002)
    pos=np.array([frame(t)[0].eye for t in samples])
    center=np.linalg.norm(pos[:,:2]-np.array([-.68,0.]),axis=-1)
    Z=pos[:,2]+travelled(samples)
    # Conservative bounds in the actual B4 coordinates. For the two large collars, use a point-to-finite-cylinder distance.
    def bound(z,k):
        v=np.load(HOME/(k+'.npz'))['v'][:,:3]
        rad=np.max(np.linalg.norm(v[:,:2],axis=1))
        margin=np.hypot(np.maximum(0.,center-rad),np.maximum(0.,abs(Z-z)-abs(v[:,2]).max()))
        print(k,'nearest outside bounding cylinder',np.round(margin.min(),2),'m at',round(samples[margin.argmin()],4))
        return float(margin.min())
    lines=[]
    for x in [-25.88,24.52]:
        for y in [-31.2,31.2]:
            lines.append(np.hypot(pos[:,0]-x,pos[:,1]-y).min()-.55)
    data=dict(samples=len(samples),step=.002,stay=float(min(lines)),cabin=float(np.min(-pos[:,0])-7.275),
        exchange=bound(520.478,'Exchange'),tier=bound(1530.52,'InductionTier'),ribbon=float(np.min(-pos[:,0])-5.5))
    dump(ROOT/'Review/WireClearance.json',data)
    print(data,flush=True)
    assert min(data[k]for k in ('exchange','tier','cabin','stay','ribbon'))>2.2
def shutter(t):
    if t<24.7:return 21,.35
    if t<25.43:return 27,.32
    if t<26.58:return 41,.312
    if t<31.86:return 22,.341
    if t<32.6:return 36,.31
    return 24,.338
def shoot(tag,w):
    assert re.fullmatch('[A-Za-z]+[A-Za-z0-9]*',tag)
    folder=ROOT/'Negative'/tag/'wire'
    folder.mkdir(exist_ok=True,parents=True)
    files=sourcefiles()+list(ROOT.glob('wire*.py'))+[ROOT/'wire_air.glsl',ROOT/'elevator_import.py']+list(HOME.glob('*'))
    quality=2 if w>=1920 else 0
    conf=dict(width=w,height=2*round(w*27/128),quality=quality,scene='wire',src={p.relative_to(ROOT).as_posix():fingerprint(p)for p in files})
    if (folder/'meta.json').exists():
        if conf!=json.loads((folder/'meta.json').read_text(encoding='utf8')):raise ValueError('The scene has changed. Choose a new take.')
    else:dump(folder/'meta.json',conf)
    a,b=INTERVAL
    order=[j for j in range(a,b)if not framefile(folder,j).exists()]
    if not order:return
    if device.sessions():raise RuntimeError('UE active')
    r=wire_shades.camera(w,quality)
    stage=Wire(r)
    print('Recording',tag,len(order),'frames',flush=True)
    st=time.perf_counter()
    with ThreadPoolExecutor(max_workers=3)as pool,(folder/'metadata.jsonl').open('a',encoding='utf8')as stream:
        todo=[]
        for i,j in enumerate(order):
            if i%3==0 and device.sessions():
                print('UE opened. Saved complete frames.',flush=True)
                raise SystemExit(19)
            n,s=shutter(j/24)
            if quality==0:n=2
            image=r.render(stage,j/24,n,s)
            assert r.ctx.error=='GL_NO_ERROR'
            todo.append(pool.submit(capture,image,folder,j))
            if len(todo)>3:todo.pop(0).result()
            raw=np.asarray(image)[::6,::6].astype('f')
            stream.write(json.dumps(dict(index=j,frame=round(j/24,6),n=n,shutter=s,light=round(float(raw.mean()),4),contrast=round(float(raw.std()),4)))+'\n')
            if j%10==0 or i==0 or i+1==len(order):
                stream.flush()
                cost=(time.perf_counter()-st)/(i+1)
                print(tag,j,i+1,'of',len(order),'elapsed %.2f, %.2fs/frame, ETA %.1f minutes'%(time.perf_counter()-st,cost,cost*(len(order)-1-i)/60.),flush=True)
        for job in todo:job.result()
    r.ctx.release()
if __name__=='__main__':
    if sys.argv[1]=='audit':audit()
    else:shoot(sys.argv[1],int(sys.argv[2]))

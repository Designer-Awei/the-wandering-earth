"""Afterlight negative and continuity checks. Resume a pass by supplying the same take name."""
from lens import *
import json,argparse,re,tempfile,hashlib,subprocess
import cv2
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
sys.path.insert(0,str(ROOT.parent/'Stability'))
import device
FRAMES=44*24
REGIONS={'ice':(0,224),'engine':(210,531),'orbit':(521,FRAMES)}
def sourcefiles():
    return sorted(p for ext in ('*.py','*.glsl','*.frag','*.vert')for p in ROOT.glob(ext) if p.name in (
        'azimuth.py','lens.py','blizzard.py','yard.py','cast.py','dock.py','works.py','kiln.py','batch.py',
        'print.glsl','scatter.glsl','shared.glsl','down.glsl','spatial.glsl','world.glsl','steel.glsl','snow.glsl','blend.glsl',
        'flakes.frag','flakes.vert','plumes.vert','plumes.frag'))
def fingerprint(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def shot(r,scene):
    if scene=='ice':from blizzard import Crossing as Unit
    elif scene=='engine':from kiln import Kiln as Unit
    elif scene=='orbit':from azimuth import Orbit as Unit
    return Unit(r)
def plan(mode,j):
    t=j/24.
    if mode=='ice':
        if 6.87<=t<7.81:return (38,.351)
        if t>7.81:return (21,.38)
        if t<2.54:return (28,.366)
        return (22,.386)
    if mode=='engine':
        if t<14.91:return (21,.318)
        if t<20:return (15,.426)
        return (12,.43)
    if t<32.:return (14,.403)
    if t<34.4:return (19,.423)
    if t<38.4:return (32,.357)
    return (21,.493)
def framefile(root,j):
    return root/('%05d.png'%j)
def dump(file,record):
    temp=file.with_suffix('.tmp.json')
    temp.write_text(json.dumps(record,indent=1,ensure_ascii=False,allow_nan=False),encoding='utf8')
    os.replace(temp,file)
def capture(pic,root,j):
    data=np.asarray(pic)
    file=framefile(root,j)
    tmp=file.with_suffix('.tmp.png')
    ok,binary=cv2.imencode('.png',data[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,1])
    if not ok:raise IOError(str(file))
    tmp.write_bytes(binary);os.replace(tmp,file)
    return len(binary)
def render(shotname,take,w=3840,dailies=False,first=0,last=FRAMES,step=1):
    if not re.fullmatch(r'[A-Za-z0-9]+',take):raise ValueError(take)
    folder=ROOT/'Negative'/take/shotname
    folder.mkdir(parents=True,exist_ok=True)
    quality=1 if dailies else 2
    conf=dict(width=w,height=2*round(w*27/128),quality=quality,scene=shotname,src={p.name:fingerprint(p)for p in sourcefiles()})
    if (folder/'meta.json').exists():
        if conf!=json.loads((folder/'meta.json').read_text(encoding='utf8')):raise ValueError('The scene has changed. Choose a new take.')
    else:
        dump(folder/'meta.json',conf)
    a,b=REGIONS[shotname]
    order=[j for j in range(max(first,a),min(last,b),step)if not framefile(folder,j).exists()]
    if not order:
        print(shotname,'complete');return
    while device.sessions():
        print('Pausing for UE',flush=True)
        time.sleep(15)
    r=Renderer(w,conf['height'],quality,shotname)
    stage=shot(r,shotname)
    if r.ctx.error!='GL_NO_ERROR':raise ValueError('OpenGL init')
    print('Recording',take,shotname,'frames',len(order),flush=True)
    start=time.perf_counter()
    pool=ThreadPoolExecutor(max_workers=3)
    pending=[]
    try:
        with (folder/'metadata.jsonl').open('a',encoding='utf8')as file:
            for count,j in enumerate(order,1):
                if (count%3==1) and device.sessions():
                    print('UE window opened. Finishing this chunk.',flush=True)
                    raise SystemExit(19)
                t0=time.perf_counter()
                n,s=plan(shotname,j)
                if dailies:n=2
                img=r.render(stage,j/24.,n,shutter=s)
                if r.ctx.error!='GL_NO_ERROR':raise ValueError(('OpenGL',j))
                pending.append(pool.submit(capture,img,folder,j))
                if len(pending)>3:pending.pop(0).result()
                stats=img.resize((64,27)).convert('L')
                mn,mx=stats.getextrema()
                item={'index':j,'t':round(j/24.,6),'shutter':s,'samples':n,'luma':round(float(np.mean(np.asarray(stats))),3),
                      'details':[mn,mx],'time':round(time.perf_counter()-t0,3)}
                if dailies:
                    dep=np.frombuffer(r.depth.read(),np.float32)
                    zn,zf=r.globals['nclip'],r.globals['fclip']
                    metric=zn*zf/(zf-dep*(zf-zn))
                    item.update(nearby=[round(float(z),3)for z in np.percentile(metric,[.01,1.,50])])
                file.write(json.dumps(item)+'\n')
                if j%12==0 or count in (1,len(order)):
                    file.flush()
                    seconds=time.perf_counter()-start
                    print(shotname,'frame',j,'total',count,'of',len(order),'avg %.2f s, eta %.1f min'%(seconds/count,seconds/count*(len(order)-count)/60),flush=True)
            for job in pending:job.result()
    finally:
        pool.shutdown(wait=True)
    r.ctx.release()
def go():
    a=argparse.ArgumentParser()
    a.add_argument('take')
    a.add_argument('shotname',choices=[*REGIONS,'all'])
    a.add_argument('-w',type=int,default=3840)
    a.add_argument('--dailies',action='store_true')
    a.add_argument('--first',type=int,default=0)
    a.add_argument('--last',type=int,default=FRAMES)
    a.add_argument('--step',type=int,default=1)
    opts=a.parse_args()
    if opts.shotname=='all':
        for sub in REGIONS:
            param=sys.argv[1:];param[1]=sub
            while True:
                p=subprocess.run([sys.executable,'-X','utf8','-B','-u',str(Path(__file__)),*param])
                if p.returncode==19:continue
                if p.returncode!=0:raise SystemExit(p.returncode)
                break
        print(opts.take,'completed.')
    else:render(**vars(opts))
if __name__=='__main__':go()

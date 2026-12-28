from lens import Renderer,ROOT
from pathlib import Path
import argparse,time,json
def render(mode,times,width,samples=1,quality=0,name='test',shutter=.46):
    w=width;h=round(w*27/128)*2
    if width==2560:h=1080
    if width==1920:h=810
    t0=time.perf_counter()
    r=Renderer(w,h,quality,mode)
    if mode=='engine':from kiln import Kiln as Scene
    elif mode=='orbit':from azimuth import Orbit as Scene
    elif mode=='ice':from blizzard import Crossing as Scene
    scene=Scene(r)
    print('setup',round(time.perf_counter()-t0,2),flush=True)
    dest=ROOT/'Review'/name
    dest.mkdir(parents=True,exist_ok=True)
    for t in times:
        start=time.perf_counter()
        img=r.render(scene,t,samples,shutter)
        path=dest/('%06.2f.png'%t)
        img.save(path,compress_level=1)
        print(path.name,round(time.perf_counter()-start,3),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('mode',choices=['ice','engine','orbit'])
    a.add_argument('times',type=float,nargs='+')
    a.add_argument('-w','--width',type=int,default=768)
    a.add_argument('-s','--samples',type=int,default=1)
    a.add_argument('-q','--quality',type=int,default=0)
    a.add_argument('-n','--name',default='test')
    a.add_argument('--shutter',type=float,default=.46)
    render(**vars(a.parse_args()))

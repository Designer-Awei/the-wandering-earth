"""Check readable labels on actual UE frames, including every frame of the return walk."""
from wayproof import *
import ast,math,functools
import cv2,numpy as np
from PIL import Image
cv2.setNumThreads(2)
class Optics:
    def __init__(self,tag):
        self.tag=tag
        root=key(tag)/B.name
        self.atlas=read(root/'Art/Flight/engraved.json')
        self.src=np.asarray(Image.open(root/'Art/Flight/T_PS_Instrument.png').convert('RGBA'))
        self.names=next(ast.literal_eval(v.value) for v in ast.parse((root/'UE/wayfinding.py').read_text('utf-8')).body
                  if isinstance(v,ast.Assign) and v.targets[0].id=='TAGS')
        self.samples={}
    @functools.lru_cache(maxsize=192)
    def tile(self,name,scale):
        a=self.atlas[name]
        x,y,w,h=[round(k*2048)for k in a['uv']]
        raw=self.src[y:y+h,x:x+w]
        gray=cv2.cvtColor(raw,cv2.COLOR_RGBA2GRAY).astype(np.float32)
        alpha=raw[:,:,3].astype(np.float32)/255.
        g=(gray*alpha+65.*(1.-alpha)).astype('uint8')
        return cv2.resize(g,tuple(round(v*scale*.99) for v in a['wh']),interpolation=cv2.INTER_AREA)
    def check(self,frame,name,xy=None,cabin=False):
        im=cv2.imdecode(np.fromfile(frame,dtype=np.uint8),cv2.IMREAD_GRAYSCALE)
        return self.locate(im,name,xy,cabin)
    def locate(self,im,name,xy=None,cabin=False):
        h,w=im.shape
        scale=min(w/1640,h/932) if cabin else min(w/1600,h/900)
        full=self.tile(name,scale)
        a,b=full.shape
        # Ignore transparent padding and use only the glyphs and their outline.
        dx=round(5*scale);dy=round(6*scale)
        ref=full[dy:-dy,dx:-dx]
        if xy:
            x0=max(0,round(xy[0]-215*scale))
            y0=max(0,round(xy[1]-174*scale))
            im=im[y0:round(xy[1]+159*scale),x0:round(xy[0]+215*scale)]
        else:x0=y0=0
        test=cv2.matchTemplate(im,ref,cv2.TM_CCOEFF_NORMED)
        lo,hi,_,(x,y)=cv2.minMaxLoc(test)
        return round(hi,4),round(x+x0-dx+.5*b,1),round(y+y0-dy+.5*a+29*scale,1)
    def checkrun(self,run):
        folder,_,_,stream,frames=qa.inspect(self.tag,run)
        out=[]
        for name,q in frames.items():
            if q['map']=='LFT':
                if run!='AShip':continue
                if q['at'] in [66,116,129]:n=6
                elif q['at'] in [2503,2583,2637]:n=7
                else:continue
                pos=None
            else:
                if not q.get('GlassPinned'):continue
                n=q['GlassSignal']
                pos=(q['GlassScreenX'],q['GlassScreenY'])
            target=self.names[n]
            c,x,y=self.check(qa.images(folder)/(name+'.png'),target,pos,cabin=q['map']=='LFT')
            # A fast turn can move a point from mid-screen to the other edge
            # between the input sample and the rendered frame.
            if pos and c<.60:
                resume=self.check(qa.images(folder)/(name+'.png'),target)
                if resume[0]>c:c,x,y=resume
            entry=dict(id=name,goal=target,match=c,x=x,y=y)
            if pos:
                entry.update(dx=round(x-pos[0],1),dy=round(y-pos[1],1))
            if c<.60 and pos is not None:
                # The game sample is read on the input tick, before the canvas.
                # A successful action can already have changed the label by render time.
                following=next((s for s in stream if s['frame']>q['frame'] and s['map']==q['map'] and 'GlassSignal' in s),None)
                if following and following['GlassSignal']!=n:
                    k=following['GlassSignal']
                    entry.update(after_action=q.get('choice'),next_at=following['at'],next_signal=k)
                    if k>=0:
                        fresh=self.check(qa.images(folder)/(name+'.png'),self.names[k])
                        entry.update(next_title=self.names[k],next_actual=fresh)
            out.append(entry)
        self.samples[run]=out
        print(run,len(out),'median',round(float(np.median([z['match']for z in out])),3)if out else '-', 'lowest',
              [(z['id'],z['goal'],z['match'])for z in sorted(out,key=lambda q:q['match'])[:4]],flush=True)
        return out
    def continuity(self,run):
        folder=G/self.tag/run
        snaps=qa.images(folder)
        meta=read(folder/'result.json')
        entries=[]
        for i in range(986,1686):
            frame=snaps/('Bearing_%04d.png'%i)
            c,x,y=self.check(frame,'Airbridge',(960.,550.))
            if c<.70:c,x,y=self.check(frame,'Airbridge')
            entries.append([i,c,x,y])
        self.samples[run]=entries
        silent=[i for i,c,x,y in entries if c<.60]
        print('sequence',len(entries),'suppressed',len(silent),silent[:4],silent[-4:],'outside map', [i for i in silent if not 1476<=i<=1506][:20],flush=True)
    def film(self):
        meta=read(REVIEW/'Airbridge.json')
        assert meta['build']==self.tag
        clip=cv2.VideoCapture(str(REVIEW/'Airbridge.mp4'))
        assert clip.isOpened()
        where=(960,550);matches=[]
        for index in range(meta['begin'],meta['until']):
            ok,im=clip.read()
            assert ok
            gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
            c,x,y=self.locate(gray,'Airbridge',where)
            if c<.67:c,x,y=self.locate(gray,'Airbridge')
            if c>.67:where=x,y
            matches.append([index,c,x,y])
        assert not clip.read()[0]
        clip.release()
        active=[i for i,c,x,y in matches if c>=.6]
        shown=set(active)
        hidden=[i for i,c,x,y in matches if i>=986 and i not in shown]
        # UE queues the press and release on input edges. A sampled frame
        # can differ from the scheduled edge by one rendered frame.
        assert hidden==list(range(min(hidden),max(hidden)+1))
        assert abs(min(hidden)-1477)<=1 and abs(max(hidden)-1503)<=1
        if 'AReplay' in self.samples:
            raw=[n for n,c,x,y in self.samples['AReplay'] if c<.6]
            assert raw==hidden,(raw,hidden)
        assert all(i in shown for i in (986,994,1047,1085,1110,1146,1437,1511,1570,1660,1685))
        print('Video',len(matches),'rendered,',len(hidden),'map frames,',len(shown),'pin frames',flush=True)
        self.samples['movie']=dict(count=len(matches),map=hidden,visible=len(shown),hash=meta['hash'],measurements=matches)
    def save(self):
        root=C/'Review/Evidence'/self.tag
        root.mkdir(exist_ok=True,parents=True)
        write(root/'WorldLabels.json',self.samples)
if __name__=='__main__':
    tool=Optics(sys.argv[1])
    for n in sys.argv[2:]:
        if n=='AReplay':tool.continuity(n)
        elif n=='movie':tool.film()
        else:tool.checkrun(n)
    tool.save()

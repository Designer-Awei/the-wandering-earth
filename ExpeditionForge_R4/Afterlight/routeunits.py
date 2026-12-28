"""Read the visible metre value and cyan icon directly from the rendered airbridge clip."""
from waypixels import *

class Meter:
    def __init__(self,o):
        self.o=o
        s=1.2
        self.digits=[o.tile('Digit%d'%i,s*.77/.99)[3:-3,1:-1]for i in range(10)]
        self.unit=o.tile('Unit',s*.98/.99)[7:22,17:35]
        self.pin=o.tile('Pin',s*.84/.99)[6:-6,3:-3]
    def score(self,im,x,y,t):
        h,w=t.shape
        u=round(x-.5*w)
        v=round(y-.5*h)
        search=im[v-3:v+h+4,u-3:u+w+4]
        return float(cv2.minMaxLoc(cv2.matchTemplate(search,t,cv2.TM_CCOEFF_NORMED))[1])
    def read(self,im,x,y):
        gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
        scores=sorted([(self.score(gray,x-9.6,y+30.,v),i) for i,v in enumerate(self.digits)],reverse=True)
        u=self.score(gray,x+9.7,y+31.8,self.unit)
        p=self.score(gray,x,y,self.pin)
        sample=im[int(y)-16:int(y)+16,int(x)-18:int(x)+18].astype(np.float32)
        b,g,r=cv2.split(sample)
        cyan=int(np.count_nonzero((b-r>38)&(g-r>35)&(g>126)))
        return [scores[0][1],round(scores[0][0],3),round(scores[0][0]-scores[1][0],3),round(u,3),round(p,3),cyan]
def inspect_film(tag):
    import itertools
    root=C/'Review/Evidence'/tag
    film=read(root/'WorldLabels.json')['movie']
    o=Optics(tag)
    m=Meter(o)
    path=REVIEW/'Airbridge.mp4'
    assert digest(path)==film['hash']
    cap=cv2.VideoCapture(str(path))
    measures=[]
    try:
        for frame,score,x,y in film['measurements']:
            ok,im=cap.read()
            assert ok and im.shape==(1080,1920,3)
            if score>.60:measures.append([frame,x,y]+m.read(im,x,y))
        assert not cap.read()[0]
    finally:cap.release()
    assert len(measures)==film['visible']
    groups=[(k,len(list(v))) for k,v in itertools.groupby(measures,key=lambda r:r[3])]
    print('Reading in metres and consecutive frames',groups[:30])
    for i,key in enumerate(('digit','margin','unit','diamond','cyan-pixels'),4):
        q=sorted(measures,key=lambda r:r[i])
        print(key,[(r[0],r[i])for r in q[:3]],'median',q[len(q)//2][i])
    edge=[n for n,x,y,m,d,mgn,u,p,cn in measures if p<.52]
    # The sightline is outside the screen only for the deliberate left turn.
    # The first image is dim while the dismount transition is still fading in.
    assert edge==list(range(min(edge),max(edge)+1))
    assert abs(min(edge)-1086)<=2 and abs(max(edge)-1144)<=2
    assert [a for a,k in groups]==[6,5,4,3,2] and groups[0][1]>590
    assert all(r[4]>.67 and r[5]>.04 and r[6]>.68 for r in measures)
    assert all((x<150 and cn>70) if n in edge else p>.67 for n,x,y,m,d,mgn,u,p,cn in measures)
    assert all(r[3]==6 for r in measures if r[0]<1610)
    write(root/'RenderedMeters.json',dict(movie=film['hash'],counts=groups,readings=measures))
    return groups,measures
if __name__=='__main__':
    inspect_film(sys.argv[1])

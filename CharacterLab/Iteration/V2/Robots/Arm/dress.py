"""External dresspack. Arc-length sampled flex lines with transported cross-sections.
A short train of auxiliary bones carries each moving transition. No curves are
sent to UE. The preformed, fixed runs are rigid like the metal clamps.
"""
from geometry import *
from foundation import outlet,louvres
from tool import OPTIC
from bisect import bisect_right
class End:
    def __init__(self,bone,p,dir,arm,across):
        self.bone=bone;self.p=V(p)
        self.dir=V(dir).normalized();self.arm=arm;self.across=V(across).normalized()
    def at(self,pose):
        f=pose[self.bone];m=f.to_3x3()
        return f@self.p,m@self.dir*self.arm,m@self.across
def arc(points):
    dist=[0.]
    for a,b in zip(points,points[1:]):dist.append(dist[-1]+(b-a).length)
    return dist
def polybezier(a,b,s=0.,bow=None,count=40):
    p,y,u=a
    q,z,v=b
    # Local bow with zero slope at each socket, keeping the tangent to the gland.
    bow=V(bow or (0.,0.,0.))
    pts=[]
    for i in range(count+1):
        t=i/count;k=1.-t
        pt=p*(k*k*k)+(p+y)*(3*t*k*k)+(q-z)*(3*t*t*k)+q*(t*t*t)
        if s:pt+=bow*(16*s*(t*k)**2)
        pts.append(pt)
    return pts
def sampleframes(pts,a,b,steps):
    dist=arc(pts);total=dist[-1];frames=[]
    for i in range(steps+1):
        t=i/steps;target=total*t
        j=min(len(pts)-2,bisect_right(dist,target)-1)
        frac=(target-dist[j])/(dist[j+1]-dist[j])
        pos=pts[j].lerp(pts[j+1],frac)
        start=pts[j-1] if j>0 else pts[0]-a[1].normalized()*(pts[1]-pts[0]).length
        end=pts[j+2] if j+2<len(pts) else pts[-1]+b[1].normalized()*(pts[-1]-pts[-2]).length
        tan=(pts[j+1]-start).normalized().lerp((end-pts[j]).normalized(),frac).normalized()
        if i==0:tan=a[1].normalized()
        if i==steps:tan=b[1].normalized()
        lat=a[2].lerp(b[2],t*t*(3.-2*t))
        up=tan.cross(lat)
        if up.length<1e-4:raise ValueError('singular loom frame')
        up.normalize();lat=up.cross(tan).normalized()
        frame=Matrix((lat,up,tan)).transposed().to_4x4()
        frame.translation=pos;frames.append(frame)
    return frames
class Flex:
    def __init__(self,label,a,b,bow,slack,steps,lines):
        self.label=label;self.a=a;self.b=b
        self.bow=V(bow).normalized()
        self.steps=steps;self.lines=lines
        self.names=[f'Flex_{label}_{i:02d}' for i in range(steps+1)]
        self.dist=[]
        for frm in range(1,152,3):
            j=sample(frm)
            pts=polybezier(a.at(j),b.at(j))
            self.dist.append(arc(pts)[-1])
        self.length=max(self.dist)+slack
        print('flex',label,'range',round(min(self.dist)),round(max(self.dist)),'target',round(self.length),flush=True)
    def at(self,pose,detail=1):
        a=self.a.at(pose);b=self.b.at(pose)
        bow=pose[self.a.bone].to_3x3()@self.bow
        low=0.;high=self.length*.68
        for _ in range(13):
            s=(low+high)*.5
            pts=polybezier(a,b,s,bow)
            if arc(pts)[-1]<self.length:low=s
            else:high=s
        return sampleframes(pts,a,b,self.steps*detail)
    def register(self):
        bind=self.at(BINDPOSE)
        for k,m in zip(self.names,bind):
            PARENTS[k]=self.a.bone
            BINDPOSE[k]=m
    def draw(self):
        detail=4
        frames=self.at(BINDPOSE,detail=detail)
        space=BINDPOSE[self.a.bone].inverted()
        w=[]
        for i in range(len(frames)):
            lo=min(self.steps-1,i//detail)
            frac=i/detail-lo
            w.append({self.names[lo]:1.-frac,self.names[lo+1]:frac})
        for dx,dy,r,material in self.lines:
            path=[space@f@T(dx,dy,0) for f in frames]
            sweep(self.a.bone,'Loom_'+self.label,path,r,material,w)
        # One mid-span cuff moves rigidly with its hose-section bone.
        if self.steps>=7:
            stops=[self.steps//2] if self.length<840 else [self.steps//3,self.steps*2//3]
            for stop in stops:
                unit=Unit(self.names[stop],'Tie_'+self.label+str(stop))
                strap(unit,self.lines)
def sweep(bone,group,frames,r,finish,masks=None,n=10):
    n=18 if r>=16. else 16 if r>=9. else 14
    v=[];fs=[];weights=[];uv=[]
    for i,f in enumerate(frames):
        verts=ringpts(r,0,n)
        v.extend([tuple(f@V(p)) for p in verts])
        if masks:weights.extend([masks[i]]*n)
        if i==0:continue
        a=(i-1)*n;b=i*n
        for j in range(n):
            k=(j+1)%n
            fs.append((a+j,a+k,b+k,b+j))
            uv.append([(j/n,(i-1)/(len(frames)-1)),((j+1)/n,(i-1)/(len(frames)-1)),((j+1)/n,i/(len(frames)-1)),(j/n,i/(len(frames)-1))])
    record(group,bone,I,v,fs,finish,('tube',n,len(frames),r,arc([f.translation for f in frames])[-1]),uv,weights=weights or None)
def strap(u,lines):
    first=min(x-r for x,y,r,mat in lines)
    last=max(x+r for x,y,r,mat in lines)
    height=2*max(abs(y)+r for x,y,r,mat in lines)
    unit=u.new(T((first+last)/2,0,-9.0))
    unit.plate(I,last-first+7,height+5,18,'rubber',height*.44,1.6,4)
    unit.plate(T(0,0,2.6),last-first+8,height+7,12.8,'graphite',height*.45,1.35,4)
    unit.box((0,height*.5+4.,9.),(25,6,10),'steel',1.3,2.,1)
def swage(u,lines,rev=False):
    for dx,dy,r,mat in lines:
        t=u.new(T(dx,dy,0)@(DOWN if rev else I))
        t.drum(T(0,0,-4),r*1.28,17,'iron',.8,12)
        t.drum(T(0,0,11),r*1.17,19,'rubber',.9,16)
        t.drum(T(0,0,14),r*1.25,4,'steel',.72,16)
        t.drum(T(0,0,22),r*1.2,3,'steel',.64,16)
        t.drum(T(0,0,34),r*1.06,6,'powder' if mat!='trace' else 'seal',.72,16)
def run(u,a,b,lines,across=(0,1,0),count=20):
    p,t=a;q,z=b
    start=(V(p),V(t),V(across));end=(V(q),V(z),V(across))
    frames=sampleframes(polybezier(start,end),start,end,count)
    for dx,dy,r,mat in lines:
        path=[u.F@f@T(dx,dy,0) for f in frames]
        sweep(u.bone,u.group,path,r,mat)
    return frames
LOOMS=[]
def update(pose):
    for c in LOOMS:
        pose.update(zip(c.names,c.at(pose)))
    return pose
BUNDLE=[(-37,0,13.8,'trace'),(0,0,21.,'weave'),(41,0,16.,'cable')]
FEED=[(-39,0,9.5,'trace'),(0,0,12.,'weave'),(39,0,10.8,'cable')]
BASE=[(-36,0,14.,'cable'),(0,0,18.5,'weave'),(36,0,13.,'trace')]
def register():
    if LOOMS:return
    # Lower service loop, return at rear of main beam and upper bridge.
    LOOMS.extend([
        Flex('Pedestal',End('root',(-490,159,HEIGHT+222),(0,.35,1),276,(0,1,0)),
             End('Turntable',(-142,222,-113),(0,-.39,-1),232,(0,1,0)),(-.08,1,.46),36,9,BASE),
        Flex('Riser',End('Turntable',(8,165,-109),(0,0,1),264,(1,0,0)),
             End('Shoulder',(-59,-64,349),(0,-.33,1),189,(1,0,0)),(-.7,.86,.85),22,10,BASE),
        Flex('Crown',End('Shoulder',(-207,-261,938),(-.10,0,1),410,(0,1,0)),
             End('Elbow',(-150,-66,445),(1,0,0),347,(0,1,0)),(-1,0,.25),21,12,BUNDLE),
        Flex('Bridge',End('Elbow',(37,-66,445),(1,0,0),215,(0,1,0)),
             End('Roll',(472,0,172),(1,0,0),155,(0,1,0)),(0,0,1),31,8,BUNDLE),
        Flex('Wrist',End('Roll',(878,0,201),(1,0,.24),359,(0,1,0)),
             End('Flange',(166,4,216),(0,0,-1),348,(0,1,0)),(.78,0,.94),31,12,FEED)
    ])
    for loom in LOOMS:loom.register()

def blocks():
    u=Unit('root','06_Mains',T(-490,159,HEIGHT+222))
    u.plate(T(0,0,-22),96,172,22,'iron',9.,1.6)
    u.studs(T(0,0,-1.),64,123,6.6,'bright','hex')
    swage(u.new(Z(90)),BASE)
    # Junction block on fixed portion of the slew table. Place two independent
    # glands on its upper face so the bridge can swing clear of the vertical drive.
    u=Unit('Turntable','08_Junctions')
    u.plate(T(-64,199,-338),288,166,202,'charcoal',20.,4.,3,2)
    u.plate(T(-64,199,-139),292,168,14,'seal',19.,2.2,3)
    u.plate(T(-64,199,-127),289,161,13,'graphite',18.,1.8,3)
    u.plate(T(-64,199,-116),282,154,8,'steel',16.,1.6,3)
    u.studs(T(-64,199,-108),250,130,6.6,'iron','socket',washer=False)
    swage(u.new(T(-142,222,-113)@Z(90)),BASE)
    swage(u.new(T(8,165,-109)),BASE)
    v=u.new(T(-63.,280,-226)@FAR)
    v.plate(I,177,116,8,'iron',7,1.2)
    v.label(T(0,0,8.52),156,83,'serial')
    v.studs(T(0,0,7.),158,96,4.6,'washer','slot',washer=False)
    # Cast-side cable route from the rotator to the rear shoulder spine.
    u=Unit('Shoulder','15_Transfer')
    u.plate(T(-44,-99,357),179,172,151,'graphite',20,3.,3,2)
    u.plate(T(-44,-99,349),182,175,15,'seal',21.,1.75,3)
    u.plate(T(-44,-99,345),182,176,10,'steel',18.,1.6,3)
    swage(u.new(T(-59,-64,352)),BASE,True)
    u.plate(T(-44,-99,507),178,175,14,'iron',18.,1.7,3)
    u.studs(T(-44,-99,520),136,131,7.2,'steel','socket',washer=False)
    v=u.new(T(-45,-15,435)@FAR)
    louvres(v,121,93,7)
    # A short cast elbow supports the terminal on the negative X edge of the spar.
    u.box((-141,-206,463),(134,171,107),'graphite',5.,23.,3)
    u.plate(T(-181,-261,495),107,149,26,'iron',17,2.,3)
    u.plate(T(-181,-261,518),105,146,8,'seal',14,1.4,3)
    swage(u.new(T(-191,-261,525)@Z(90)),BUNDLE)
    frames=run(u,((-191,-261,525),(-4,0,154)),((-207,-261,938),(-15,0,145)),BUNDLE,count=16)
    for ix in (5,13):
        w=u.new(frames[ix])
        w.box((0,-46,0),(122,78,40),'graphite',2.,5.,2)
        w.plate(T(0,0,-16),135,57,32,'rubber',20,2.,3)
        w.plate(T(0,0,-12),136,61,24,'steel',22,1.6,3)
        for sign in (-1,1):w.bolt(T(sign*48,25.5,0)@FAR,6.1,'washer','hex')
    # Paired strain guides at the bridge on top of A3.
    u=Unit('Elbow','26_Cable_rack')
    u.box((-56,-66,409),(187,168,55),'iron',4.,13.,2)
    u.box((-56,-66,424),(192,168,11),'seal',2.,7.,2)
    u.box((-56,-66,444),(188,152,48),'graphite',4.,11.,2)
    u.plate(T(-56,-66,464),189,154,13,'steel',9.,2.,2)
    u.studs(T(-56,-66,476),149,119,7.3,'iron','socket')
    u.label(T(-56,-66,477.48),110,61,'vent')
    swage(u.new(T(-149,-66,445)@NOSE),BUNDLE,True)
    swage(u.new(T(37,-66,445)@NOSE),BUNDLE)
    # Roll axis dresspack retainer. Adapts the carrier trunk into three slim service lines.
    u=Unit('Roll','34_Axial_race')
    for x,h in ((497,172),(698,201)):
        u.plate(T(x,0,66),104,144,h-52,'graphite',21,3,3)
        u.box((x,0,h-8),(90,163,47),'rubber',3.,11.,2)
        u.plate(T(x,0,h+10),79,156,23,'steel',11.,2.,2)
        u.studs(T(x,0,h+32),52,122,7.,'washer','hex')
    swage(u.new(T(472,0,172)@NOSE),BUNDLE,True)
    run(u,((521,0,172),(64,0,0)),((682,0,201),(76,0,0)),BUNDLE,count=11)
    u.plate(T(806,0,109),146,175,97,'graphite',15.,3.,3)
    u.plate(T(806,0,204),149,178,13,'seal',15.,1.65,3)
    u.plate(T(806,0,214),147,173,12,'ochre',14.,2.,3)
    u.label(T(806,0,226.5),94,49,'carrier')
    u.studs(T(806,0,225),120,148,6.6,'washer','socket',washer=False)
    swage(u.new(T(878,0,201)@NOSE),FEED)
    u=Unit('Flange','45_Feeds')
    swage(u.new(T(166,4,214)@Z(90)),FEED)
    # Optical head cable loop terminates in a strain-relieved pair on the locking adaptor.
    u.plate(T(46,-96,56)@NEAR,69,58,27,'graphite',7.,1.45,2)
    for i in (-1,1):
        p=OPTIC@V((-16,i*20,-69))
        q=V((43,-121,56+i*14))
        outlet(u.new(T(q)@NEAR),9.,'steel','seal',0)
        frames=run(u,(p,OPTIC.to_3x3()@V((0,0,-90))),(q,V((32,86,0))),[(0,0,6.3,'cable' if i<0 else 'trace')],(0,0,1),28)
        for f in (frames[0],frames[-1]@DOWN):u.drum(f,7.2,19.,'rubber',1.1,12)
def build():
    register()
    blocks()
    for loom in LOOMS:loom.draw()


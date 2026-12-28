"""Baked material inputs for the 07 freight deck. 1.8 m hard-surface repeat and
a surveyed 92 m decal/light mask. No captured game image is used as a texture.
"""
from pathlib import Path
import numpy as np,cv2,math,sys
from PIL import ImageFont, Image, ImageDraw
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'UE'))
import rg_layout as plan
F=ROOT/'Art/Foundry'
F.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(705218)
cv2.setNumThreads(4)
def save(n,channels):
    a=np.stack(channels,axis=-1);v=np.clip(np.rint(a*255.),0,255).astype('u1')
    print(n,v.shape,v.mean(axis=(0,1)).round(1),flush=True)
    Image.fromarray(v).save(F/('T_FD_'+n+'.png'),compress_level=3)
def unit(a):return np.clip(a,0.,1.)
def smooth(a):return a*a*(3-2*a)
def noise(shape,x,y=None):
    y=y or x
    r=rng.standard_normal((y,x),dtype='f')
    h,w=shape
    r=cv2.copyMakeBorder(r,2,2,2,2,cv2.BORDER_WRAP)
    xx=(round(2*w/x),round(2*h/y))
    return cv2.resize(r,(w+xx[0]*2,h+xx[1]*2),interpolation=cv2.INTER_CUBIC)[xx[1]:xx[1]+h,xx[0]:xx[0]+w]
def patina():
    n=2048;dims=(n,n)
    def f(c,h=None):return noise(dims,c,h)
    # Scratches are clustered in arcs and short groups, not a full-strength noise overlay.
    cut=np.zeros(dims,'u1');marks=np.zeros(dims,'u1')
    rand=rng.uniform
    for j in range(1280):
        x,y=rand(-40,n+40,2)
        angle=rand(-math.pi/2,math.pi/2)
        if j%4==0:angle*=.059
        offset=rand(.3,4.6)
        for t in range(int(rng.integers(1,7) if j%5==0 else 1)):
            length=min(131.,rng.lognormal(2.44,1.))
            theta=angle+rand(-.092,.092)
            u,v=math.cos(theta),math.sin(theta)
            d=offset*t
            x0=x+d*v;y0=y-d*u
            pts=np.array([(x0+u*length*p+rand(-.64,.64),y0+v*length*p+rand(-.63,.63))for p in (0.,.3,.75,1.)],np.int32)
            cv2.polylines(cut,[pts],False,int(rand(64,243)),1+(j%23==0),cv2.LINE_AA)
    for j in range(2170):
        x,y=rng.integers(n,size=2)
        cv2.ellipse(marks,(int(x),int(y)),(int(rand(1,10)),int(rand(1,4))),rand(0,161),0,360,int(rand(72,248)),-1,cv2.LINE_AA)
    for j in range(63):
        pt=tuple(map(int,rng.integers(n,size=2)))
        r=int(rand(55,422));ang=rand(-180,180)
        for k in range(4):
            s=r+int(rand(0,9))
            cv2.ellipse(cut,pt,(s,s),0.,ang+rand(-7,7),ang+rand(11,51),int(rand(30,136)),int(rand(1,2)),cv2.LINE_AA)
    flecks=marks.astype('f')/255.;scratch=cut.astype('f')/255.
    yy,xx=np.ogrid[:n,:n]
    seam=unit((1-np.maximum(abs(yy-n*.5),abs(xx-n*.5))/(n*.5))*14.).astype('f')
    micro=f(n);abrasion=unit(.69+.26*f(18)+.27*f(129)+.17*f(622))
    scratch=scratch*seam*unit(.81+.26*micro+.16*f(343))
    scratch=unit(scratch+cv2.GaussianBlur(scratch,(5,5),.74)*.47)
    pit=unit(.57*flecks*seam+.57*f(192)+.32*f(911)-1.39)*abrasion
    dimple=(f(760)+.68*micro+.29*f(208))*.041
    brushed=.52*f(3,1679)+.31*f(5,614)+.28*f(11,1360)
    silt=unit(.38+.113*f(4)+.092*f(11)+.066*f(33)+.072*f(104)+.035*f(323)+.032*micro+.044*brushed)
    trail=smooth(unit(.38*f(83,4)+.31*f(197,6)+.235*f(51,13)+.21*f(7)-.24))
    stain=unit(silt+.11*trail+.52*pit-.113*scratch)
    rough=unit(.485+.12*f(6)+.068*f(28)+.054*f(87)+.093*brushed+.045*micro+.07*flecks*seam+.13*trail-.21*scratch)
    scuff=unit(.33*flecks*seam*abrasion+scratch+unit(.32*f(68)+.23*f(360)+.26*micro-.863))
    save('Sheet',[stain,rough,scuff])
    h=(dimple+.027*brushed+.048*f(295)-.34*scratch-.17*pit-.04*flecks*seam).astype('f')
    def der(axis):
        return .5*(np.roll(h,1,axis=axis)-np.roll(h,-1,axis=axis))
    u=der(1);v=der(0)
    z=1./np.sqrt(1+u*u+v*v)
    save('MillN',[.5+.5*u*z,.5+.5*v*z,z*.5+.5])
def deck():
    w,h=4096,2048
    m=float(w)/9200.
    def px(x,y):return int(round((x+9400)*m)),int(round((y+2300)*m))
    oc=np.ones((h,w),dtype='f')
    for name,x,y,a,b,height,ang in plan.solids():
        dx=.72*max(a,b)+186.
        x0,y0=px(x-dx,y-dx);x1,y1=px(x+dx,y+dx)
        x0=max(0,x0);y0=max(0,y0);x1=min(w,x1);y1=min(h,y1)
        if x1<=x0 or y1<=y0:continue
        j,i=np.mgrid[y0:y1,x0:x1].astype('f')
        i=(i+.5)/m-(9400+x);j=(j+.5)/m-(2300+y)
        co,si=math.cos(math.radians(ang)),math.sin(math.radians(ang))
        u=np.abs(co*i+si*j)-a*.452;v=np.abs(-si*i+co*j)-b*.451
        r=np.sqrt(np.maximum(u,0.)**2+np.maximum(v,0.)**2)
        ao=1.-.52*np.exp(-r/10.4)-.293*np.exp(-r/min(.43*height,64.))
        oc[y0:y1,x0:x1]=np.minimum(oc[y0:y1,x0:x1],ao)
    # Surface transfer follows the actual loading lines. The nearly dry tyre
    # tracks break up as the hoist crosses the aisle. No geometry on the route.
    wear=np.zeros((h,w),'u1')
    paint=Image.new('L',(w,h))
    pen=ImageDraw.Draw(paint)
    def stripe(x,y,dx,dy,t=166):
        pen.rectangle((*px(x,y),*px(x+dx,y+dy)),fill=t)
    for k in (-1,1):
        for q in [-1.,1.]:
            y0=k*382.+q*37.
            for j in range(7):
                t=round(30+rng.uniform(0,44))
                pts=np.array([px(x0,y0+np.sin(x0*.003)*16.+(j-3)*4.+rng.uniform(-1.5,1.5))for x0 in np.linspace(-7050,-2940,219)],'i')
                cv2.polylines(wear,[pts],False,t,2,cv2.LINE_AA)
        for x in (-6910.,-3965.,-3305.):
            # Safety boundary around each turning recess. A short broken witness line at the crossing.
            for j in range(6):stripe(x+11.,k*536.+j*21.,6.4,11.,118)
            stripe(x-26.,k*536.,38.,6.,130)
        for x in (-7050.,-2660.):
            for j in range(6):
                a=149.+j*37.
                pen.polygon([px(x,k*a),px(x+36,k*(a+20)),px(x+36,k*(a+41)),px(x,k*(a+21))],fill=160)
        # Wide tyre marks at the base of the parked hauler.
        for y in (844.,1451.):
            v=px(0,y+k*46)[1]
            for j in range(4):
                cv2.line(wear,(px(-6909.,0)[0],v+j*3),(px(-3278.,0)[0],v+j*3),139,2,cv2.LINE_AA)
    for _ in range(1290):
        x=rng.uniform(-8690,-900);y=rng.normal(75.,481.)
        p=px(x,y)
        if not 18<p[1]<h-18:continue
        w0=max(1,int(rng.lognormal(1.8,.681)))
        cv2.ellipse(wear,p,(w0,int(rng.uniform(1.,3.))),rng.uniform(-140.,69.),0.,360,int(rng.integers(22,148)),-1,cv2.LINE_AA)
    for x,y,s in [(-6880,226,'07'),(-3530,-564,'07'),(-1580,248,'07')]:
        a=Image.new('L',(112,72))
        ImageDraw.Draw(a).text((56,34),s,anchor='mm',font=ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf',66),fill=187)
        p=px(x,y);paint.paste(a.transpose(Image.Transpose.ROTATE_90),(p[0]-36,p[1]-56))
    grime=noise((h,w),92,45)*.166+noise((h,w),487,214)*.29
    scars=unit(wear.astype('f')*(1/184.)*(1.+grime)+unit(.54*grime-.194))
    markings=np.array(paint,'f')*(1./255.)*unit(.86+.87*grime+.22*noise((h,w),2460,1240))
    save('Berth',[oc,scars,markings])
def insert():
    # Unnumbered pressed metal trim on the otherwise duplicated status display.
    h,w=128,1024
    y,x=np.mgrid[:h,:w].astype('f');y=y/h;x=x/w
    recess=unit(np.minimum.reduce((x,1.-x,y*.16,(1.-y)*.16))*80)
    brushed=noise((h,w),8,116)
    base=(.204+.022*brushed+.011*noise((h,w),512,81)+.087*(1.-y))*recess+.059
    for i in range(6):
        cx=.42+i*.032
        r=np.maximum(np.abs(x-cx)/.0085,np.abs(y-.5)/.25)
        base+=np.where(r<1.,-.143,np.where((r<1.39)&(x>cx),.173,0))
    for cx in (.057,.943):
        r=np.sqrt(((x-cx)*7.7)**2+(y-.5)**2)
        base+=np.where(r<.153,.133,np.where(r<.184,-.154,0))
        base-=np.where((r<.117)&(np.abs(y-.5+(x-cx)*5.)<.039),.181,0)
    save('Insert',[base*.953,base*.996,base*1.025])
if __name__=='__main__':
    patina();deck();insert()

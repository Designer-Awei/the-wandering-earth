"""Periodic multi-scale fields for atmosphere, ground and orbital rendering."""
from pathlib import Path
import cv2, numpy as np, math
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]/'Resources'/'Textures'/'ENV'
ROOT.mkdir(exist_ok=True,parents=True)
class Grid:
    def __init__(self,w,h=None,seed=1903):
        self.w=w;self.h=h or w
        self.rng=np.random.default_rng(seed)
        self.X,self.Y=np.meshgrid(np.arange(self.w,dtype='f')/self.w,np.arange(self.h,dtype='f')/self.h)
    def n(self,x,y=None,u=None,v=None):
        y=y or x;u=self.X if u is None else u;v=self.Y if v is None else v
        lattice=self.rng.standard_normal(size=(y,x),dtype='f')
        return cv2.remap(lattice,(u*x).astype('f'),(v*y).astype('f'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    def fbm(self,x,y=None,factor=.56,count=6,u=None,v=None):
        y=y or x
        return sum(factor**i*self.n(min(self.w,x*2**i),min(self.h,y*2**i),u,v) for i in range(count))
    def turbulence(self,scale=1.):
        u=self.X+self.fbm(6,5,count=4)*.047*scale;v=self.Y+self.fbm(5,5,count=4)*.047*scale
        return self.fbm(4,5,.695,9,u,v)
def ss(a,b,t):
    x=np.clip((t-a)/(b-a),0,1)
    return x*x*(3-2*x)
def store(name,*channels):
    arr=np.stack(channels,2)
    Image.fromarray((np.clip(arr,0,1)*255+.5).astype('uint8')).save(ROOT/('T_'+name+'.png'))
def ice():
    g=Grid(2048)
    # Tire grooves, compacted ice and diagonal streaks.
    matter=g.fbm(16,17,.65,8)
    streaks=g.fbm(5,147,.69,6,v=g.Y+.0023*math.sin(.28)*np.sin(g.X*math.tau*2)+matter*.0007)
    bands=g.fbm(2,24,.52,5)
    hair=g.fbm(8,619,.71,5,v=g.Y+.0025*np.sin(g.X*math.tau))
    sand=g.n(2048)
    pressure=.58+.091*streaks+.127*bands+.057*matter+.037*hair+.032*sand
    flakes=g.fbm(37,46,.72,7)
    snow=.46+.107*flakes+.06*streaks+.094*g.turbulence(.18)
    # Sparse fissures and striations on the exposed ice.
    veining=1.-ss(.002,.068,np.abs(g.fbm(9,8,.43,7)))
    scratches=ss(1.53,2.5,g.n(19,875))
    store('ICE_Field',pressure,snow,.47+hair*.087+sand*.066-veining*.28+scratches*.2)
    g=Grid(1024,1024,992)
    a=g.turbulence(.68)
    b=g.turbulence(.28)
    c=g.fbm(7,6,.77,8)
    store('SH_Field',.51+a*.149,.53+b*.144,.51+c*.136)
if __name__=='__main__':ice()

def orbit():
    """Domain-warped cloud cover on the cylindrical UVs of a separate shell."""
    g=Grid(4096,2048,1235)
    x,y=g.X,g.Y; u=x.copy();v=y.copy()
    for cx,cy,strength,r in ((.673,.313,2.67,.174),(.81,.356,2.55,.112),(.614,.66,-1.66,.129),(.521,.241,2.49,.113),(.896,.308,1.791,.117),(.174,.631,-2.778,.155),(.42,.695,-2.81,.124),(.312,.284,2.569,.193),(.74,.62,-2.41,.217),(.082,.376,1.66,.135)):
        dx=(u-cx)*2;dy=v-cy
        t=strength*np.exp(-2.26*(dx*dx+dy*dy)/(r*r))
        u+=.5*(dx*(np.cos(t)-1)-dy*np.sin(t))
        v+=dx*np.sin(t)+dy*(np.cos(t)-1)
    h=g.fbm(19,9,.69,7,u,v)
    u+=.011*h
    v+=.0091*g.fbm(28,16,.661,7,u,v)+.008*np.sin(u*math.tau*7)
    band=g.fbm(17,15,.71,8,u,v)
    front=g.fbm(21,26,.695,7,u,v)
    cells=g.fbm(151,75,.712,6,u,v)
    humid=np.sin(y*33)*.112+np.cos(y*math.tau*4)*.16+.27
    cover=np.clip(.47*ss(-.47,1.11,band+humid)+.51*ss(-.36,1.46,front+humid)+.19*cells-.177,0,1)
    main=ss(.09,.91,cover)
    cirrus=ss(.09,.92,.37+.194*h+.103*cells)
    west=cv2.GaussianBlur(main,(7,7),1.57)
    shadow=ss(.11,.85,np.roll(west,(3,4),(0,1)))
    store('ORB_Cloud_Field',main,shadow,cirrus)
    # Turbulent belts and rotating vortices. Designed for procedural gas giant.
    g=Grid(4096,2048,8822)
    u=g.X.copy();v=g.Y.copy()
    wx=g.fbm(11,14,.58,8)
    wy=g.fbm(26,36,.666,7)
    v+=.0033*wy+.0042*wx
    u+=.0035*wy+.022*wx
    shape=v*0
    for i in range(34):
        cx,cy,rx,ry=(.51,.589,.056,.045) if i==0 else (g.rng.uniform(.06,.94),g.rng.uniform(.2,.8),g.rng.uniform(.008,.024),g.rng.uniform(.004,.016))
        if i and abs(cx-.51)<.08 and abs(cy-.589)<.07:continue
        dx=(u-cx)/rx;dy=(v-cy)/ry
        d=dx**2+dy**2
        t=(4.7 if i==0 else 2.57)*np.exp(-.84*d)
        if i==0:shape=1-ss(.347,.927,d)
        u+=rx*(dx*(np.cos(t)-1)-dy*np.sin(t))
        v+=ry*(dx*np.sin(t)+dy*(np.cos(t)-1))
    L=1.-np.abs(2.*v-1.)
    layer=g.fbm(5,157,.689,6,u,v)
    base=np.sin(L*61.22+.71*np.cos(L*32.34)+.32*layer)
    whorl=g.fbm(71,115,.68,6,u,v)
    weight=np.clip(.57+.131*base+.114*layer+.046*whorl+.102*np.sin(L*37),.0,1.)
    weight=weight*.84+ss(.92,.99,L)*.12+ss(.62,.8,L)*.071
    red=ss(.166,.862,weight)
    r=.34+.661*weight;green=.201+.741*weight;b=.139+.72*weight
    r=r*(1-.113*shape);green=green*(1.-.417*shape);b=b*(1.-.48*shape)
    store('ORB_Belts',r,green,b)
    # Equal-area stars on a spherical background. Bright stars remain sparse.
    rng=g.rng
    w,h=4096,2048
    sky=np.zeros((h,w,3),np.float32)
    for i in range(31262):
        x=rng.integers(0,w);y=round((np.arccos(rng.uniform(-1,1))/np.pi)*(h-1))
        br=.023+.64*rng.random()**8
        tone=rng.uniform(.51,1.02)
        sky[y,x]=np.array((tone,.86,1.43-tone*.562))*br
    sky+=cv2.GaussianBlur(sky,(9,9),.92)*1.49
    haze=g.fbm(17,12,.68,7)
    cloud=np.exp(-((g.Y-.447+.086*np.sin(g.X*math.tau*2.)+.012*haze)/.107)**2)
    dust=np.maximum(.0,.553+.29*haze)*cloud
    store('ORB_Starfield',sky[:,:,0]+.043*dust+.007,sky[:,:,1]+.056*dust+.009,sky[:,:,2]+.103*dust+.018)

"""Procedural flipbooks for pressurised gas and ruptured ion chambers.
Integrate expanding packets in a fixed 3D coordinate system. Sheet RGB stores
emission in sRGB. The game controls the colour temperature and the exposure.
"""
import sys,os,math
from pathlib import Path
from rv_plate import png
import numpy as np
R=256;G=8
class Packet:
    def __init__(self,prng,j):
        a=prng.uniform(-np.pi,np.pi)
        z=prng.uniform(-1.,1.)
        self.axis=np.array([math.cos(a),math.sin(a),z],np.float32)
        self.axis/=np.linalg.norm(self.axis)
        self.radius=prng.uniform(.34,.92)
        self.birth=prng.uniform(-.098,.078)
        self.scale=prng.uniform(.52,1.36)
        self.boost=prng.uniform(.45,1.16)
        self.key=j
        self.z=z
        self.seed=a*4.662
        self.radius*=.61 if j%3==0 else .86 if j%3==1 else 1.
def advance(t):
    return 1.-np.exp(-3.16*t)
def curve(t):
    a=np.clip(t,0.,1.)
    return a*a*(3.-2.*a)
def srgb(x):
    return np.clip(np.where(x<.0031308,12.92*x,1.055*np.maximum(.00001,x)**(1./2.4)-.055),.0,1.)
def position():
    idx=np.arange(R,dtype='f')
    Y,X=np.meshgrid(2.*(idx+.5)/R-1.,2.*(idx+.5)/R-1.,indexing='ij')
    return X,Y
def bloom(jets,t,x,y,r,a,b):
    # Hot material rises out of the flash. Tearing occurs where a fast
    # ballistic front overtakes a slower packet of vented propellant.
    intensity=np.zeros_like(r)
    for j in jets:
        life=min(1.,max(.0,(t-j.birth)/(1.-j.birth)))
        if life<=.0:continue
        u=advance(life)
        px,py=(u*j.radius*j.axis[:2]).tolist()
        z=float(j.radius*j.z*u)
        s=.035+.132*u*j.scale
        x0=max(0,round((px+1.-s*1.53)*.5*R));x1=min(R,round((px+1.+s*1.53)*.5*R))
        y0=max(0,round((py+1.-s*1.53)*.5*R));y1=min(R,round((py+1.+s*1.53)*.5*R))
        if x1-x0<=1 or y1-y0<=1:continue
        sel=np.s_[y0:y1,x0:x1]
        axis=(x[sel]-px+a[sel]*(.04*u))/s
        cross=(y[sel]-py+b[sel]*(.041*u))/s
        rad=np.sqrt(axis**2+cross**2)
        hot=curve(1.04-rad)
        lip=np.maximum(0.,.85-abs(.64-rad)*5.74)
        w0=.78+.18*np.sin(life*12.+j.seed+z)+.22*z
        intensity[sel]+=(.816*hot+.218*lip*hot**.55)*w0*j.boost*(.68+u*.44)
    return intensity
def chamber(t,pack):
    x,y=position()
    r=np.sqrt(x*x+y*y);ang=np.arctan2(y,x)
    # Smooth Kelvin-Helmholtz lobes at three scales, fixed to the gas.
    u=advance(t+.054)
    q=x/max(.21,u);s=y/max(.21,u)
    a=.68*np.sin(s*24+1.7*np.cos(q*13+t*3)+t*2.41)+.245*np.sin(q*44.-s*61.+t*4.87)+.12*np.sin(93.*s+2.*np.sin(61.*q+t))
    b=.63*np.sin(q*22-1.13*np.sin(s*13-t*2.61)-t*2.31)+.28*np.sin(q*51.+s*44.+t*7.29)+.089*np.cos(q*94.+s*71.-t*5.7)
    I=bloom(pack,t,x,y,r,a,b)
    L=np.clip(1.-t,.0,1.)
    envelope=curve(L*3.011)
    d=np.maximum(.0,r+u*(.021*a+.017*b))
    core=np.exp(-(d/(.063+.221*u))**2*1.71)*(1.-curve(t/.741))*(2.4+t*.14)
    # No radial starbursts here. Dense metal fragments are actual geometry.
    wisps=np.abs(np.sin(ang*10.+1.231*np.sin(ang*5.)+.43*b))**12
    spray=wisps*np.exp(-np.square((r-.401*u)/(.286*u+.031)))*.151*L*I
    I*=np.clip(1.+.172*a+.134*b+.241*np.cos(18.*q+5.*np.sin(s*9.14)+2.75*t),.12,1.55)
    glow=np.exp(-r**2/.183)*(.061+.064*L)*L
    energy=np.maximum(.0,core+(I+spray)*L**1.19*(.921+u*.321))
    flare0=np.exp(-(r*r*8.3))*np.exp(-t*16.)
    hot=energy*1.477
    rgb=np.stack((hot,hot**1.52*.537,hot**2.26*.154),-1)
    rgb=1.-np.exp(-rgb)
    rgb+=np.stack((glow,glow*.584,glow*.496),-1)+flare0[:,:,None]*np.array([.93,.956,1.])
    return rgb*(envelope*curve((.984-r)*5.44))[:,:,None]
def wash(t,pack):
    x,y=position()
    # Occulted lens pulse, with a moving caustic. This drives the peripheral
    # shock flash. Triangular shrapnel and armour are separate world geometry.
    r=np.sqrt(x*x+y*y);a=np.arctan2(y,x)
    edge=curve((.982-r)*14.)
    progress=.068+.873*(1.-(1.-t)**1.37)
    f=progress*(1.+.00471*np.sin(7.*a+t*3.11)+.00833*np.cos(5.*a-t*2.495))
    d=(r-f)/(.011+.017*t)
    flare=np.exp(-r*r/(.032+.238*t))*np.exp(-5.25*t)
    band=np.maximum(.0,.41*np.exp(-.85*d*d)+.242*np.exp(-.031*d*d))
    band*=.48+.221*np.cos(a*2.-1.54)+.133*np.sin(a*7+t*2.4)
    ref=np.exp(-np.square(y/(.013+.066*t)))*np.exp(-(x*x*3.68))*np.exp(-11.*t)
    v=((band+flare+ref)*edge*curve((1.-t)*1.52))
    return np.stack((v*.83,v*.96,v),-1)
def bake(name,fn):
    rng=np.random.default_rng(17634)
    group=[Packet(rng,i)for i in range(83)]
    data=np.zeros((G*R,G*R,3),'uint8')
    for i in range(G*G):
        t=i/(G*G-1)
        p=fn(t,group)
        iy=i//G*R;ix=i%G*R
        assert np.isfinite(p).all()
        data[iy:iy+R,ix:ix+R]=(.5+255.*srgb(p)).astype(np.uint8)
    assert np.all(data[-R:,-R:]==0)
    file=Path(__file__).parent/'Atmos'/('T_PS_'+name+'.png')
    png(file,data);print(file.name,file.stat().st_size)
if __name__=='__main__':
    bake('Outgas',chamber)
    bake('Shear',wash)

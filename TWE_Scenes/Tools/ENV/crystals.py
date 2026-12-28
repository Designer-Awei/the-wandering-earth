"""Dendritic growth and sub-millimetre speckle. Generate a periodic data texture."""
from fields import *
def grow():
    g=Grid(2048,2048,32720)
    rng=g.rng
    n=g.w
    solid=np.zeros((n,n),'u1')
    def advance(x,y,th,length,width,steps):
        if length<1.:return
        ux=math.cos(th)*length;uy=math.sin(th)*length
        b=round(x+ux),round(y+uy)
        lx=math.floor((min(x,b[0])-3)/n);hx=math.floor((max(x,b[0])+3)/n)
        ly=math.floor((min(y,b[1])-3)/n);hy=math.floor((max(y,b[1])+3)/n)
        v=int(rng.uniform(122,251))
        for i in range(lx,hx+1):
            for j in range(ly,hy+1):
                p=i*n;q=j*n
                cv2.line(solid,(round(x)-p,round(y)-q),(b[0]-p,b[1]-q),v,max(1,round(width)),cv2.LINE_AA)
        if not steps:return
        for d in (-1.,1.):
            for k in range(1,5):
                f=k*.182+rng.uniform(-.079,.079)
                if f>.731 or rng.random()<.233:continue
                advance(x+ux*f,y+uy*f,th+d*(math.pi/3+rng.uniform(-.14,.15)),length*(1.-f)*rng.uniform(.327,.911),width*.651,steps-1)
    for i in range(896):
        x=rng.random()*n;y=rng.random()*n
        heading=rng.uniform(-math.pi,math.pi)
        r=rng.uniform(6.,62.)
        for j in range(int(rng.integers(2,7))):
            advance(x,y,heading+j*math.pi/3,r*rng.uniform(.727,1.251),r*.031,2)
    needles=solid.astype('f')/255.
    body=cv2.GaussianBlur(needles,(0,0),5.)
    drift=g.fbm(11,14,.69,7)
    chill=g.fbm(67,47,.71,5)
    frost=.327+drift*.108+body*.72
    grain=.194+.66*needles+.102*chill
    particles=.278+g.n(2048)*.17+.117*chill
    store('ICE_Rime_Mask',frost,grain,particles)
if __name__=='__main__':grow()

"""Only unoccupied, unlatched tongues travel to and from the two recessed pockets."""
from b4_hand import *
def park(k,t):
    if k=='Board':return 1.-m.ease(t,.840,.930)
    if k=='Release':return m.ease(t,2.067,2.266)
    return 0.
def supplement(k,t,n):
    a=park(k,t)
    if a<=0:return None
    if not n.startswith('SuitLatch')and not n.startswith('SuitTape'):return None
    h=1. if n.endswith('L')else -1.
    x=h*(18.1+a*16.70);y=34.1-a*10.64;z=24.2-a*.95+1.98*sin(pi*a)
    if n.startswith('SuitLatch'):return ueTR([x,y,z,0.,-h*90.*a,0.,1.,1.,1.])
    dx=x-h*27.6;dy=y-27.;dz=z-24.9
    return ueTR([27.6*h,27.,24.9,math.degrees(math.atan2(dz,math.hypot(dx,dy))),math.degrees(math.atan2(dy,dx)),0.,np.linalg.norm([dx,dy,dz])*.04,1.,1.])


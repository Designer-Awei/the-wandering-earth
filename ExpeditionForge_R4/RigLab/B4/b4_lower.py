"""World-anchored boots follow the fixed footplates, compensated once for seat pitch."""
from b4_skin import *
def seated_legs(p,params=(13.1,57.6,-18.1,-18.6,1.,.034),tilt=0.,offset=None):
    x,y,z,slope,turn,pole=params
    upright=m.RX(m.rad(13.5*tilt))
    for n,h in m.SIDE.items():
        bias=offset(n,h) if offset else np.zeros(3)
        goal=upright@(.01*np.array([x*h,-y,z])+bias)
        sole=upright@m.RX(m.rad(slope))@m.RZ(m.rad(turn*h))
        p.leg(n,goal,sole,pole=np.array([pole*h,-1.,1.]))
def seating(lean=5.7,pitch=3.,x=0.,y=.103,z=.157,yaw=0.,roll=0.,look=0.):
    return start((x,-y,z),lean,pitch,roll,yaw,look)


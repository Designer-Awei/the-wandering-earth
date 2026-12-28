"""Single, uninterrupted floating crane between the low loader and the crown.
World-space centre and Euler angles, lifted from a local track only at the two ends.
"""
from rise import *
from scipy.interpolate import make_interp_spline
import roller

START,STOP=5.42,9.83
FIRST,LAST=324,591

def pose(c):
    return np.array([*c.eye,math.degrees(math.atan2(c.forward[1],c.forward[0])),math.degrees(math.asin(c.forward[2])),roll0(c),fov0(c)])
def joins(s,t):
    h=.0016
    m,l,c,r,p=[s(t+j*h) for j in range(-2,3)]
    return [(1,(m-8*l+8*r-p)/(12*h)),(2,(-m+16*l-30*c+16*r-p)/(12*h*h))]

#              X       Y        Z     pan     tilt    bank   HFoV
PLAN=[
    [5.94,    4.28,  -22.14,  10.52,  41.61, -10.78, -.03, 64.19],
    [6.44,    -.36,  -14.59,  16.81,  19.15, -11.88,  1.29, 64.59],
    [6.88,   -7.38,   -8.46,  27.32,   7.83,  -9.64,  2.35, 64.92],
    [7.24,   -9.27,   -4.36,  39.94,   2.91,  -5.82,  2.12, 65.06],
    [7.60,   17.21,   -8.12,  68.04,   1.23,  -1.01,   .83, 65.14],
    [7.96,  167.72,  -47.01, 145.31,   1.06,   3.29, -1.22, 65.57],
    [8.35,  487.24, -149.89, 276.41,   2.46,   6.43, -3.56, 66.73],
    [8.76,  814.56, -317.65, 391.51,   5.31,   8.78, -4.94, 68.78],
    [9.25, 1222.51, -530.10, 506.50,  10.68,  11.36, -6.24, 71.56],
]
class Crane(GroundLens):
    def __init__(self):
        super().__init__()
        s=lambda t:pose(GroundLens.at(self,t))
        path=np.array([[START,*s(START)],*PLAN,[STOP,*s(STOP)]],np.float64)
        self.arc=make_interp_spline(path[:,0],path[:,1:],k=5,axis=0,bc_type=(joins(s,START),joins(s,STOP)))
    def at(self,t):
        old=super().at(t)
        if not START<t<STOP:return old
        x,y,z,h,p,r,f=self.arc(t)
        u=math.radians(h);a=math.radians(p)
        pos=v(x,y,z)
        axis=v(cos(u)*cos(a),sin(u)*cos(a),sin(a))
        return Lens(pos,pos+axis*100.,f,r,near=old.near,far=old.far,focus=old.focus,iris=old.iris)

class Lift(Ascent):
    def __init__(self,r):
        super().__init__(r)
        self.dolly=Crane()
def mountain(tag):
    s=atmosphere(tag)
    if tag=='scatter.glsl':
        # A veil in the yard gradually opens up into a clean air gap in the furnace's lee.
        s=shift(s,'vec3 plate=mix(surface,grey,1.-exp(-mist));',"""
    float gap=smoothstep(6.22,7.76,clock)*(1.-smoothstep(8.08,8.94,clock));
    float heightFall=smoothstep(.09,.64,sat(n.z+.25));
    mist*=1.-gap*(.49+.17*heightFall);
    vec3 plate=mix(surface,grey,1.-exp(-mist));""")
        s=shift(s,'float arc=smoothstep(7.61,8.87,clock);','float arc=smoothstep(7.26,8.86,clock);')
    return s
def stage(w,q):return build(Lift,mountain,'ice',w,q)
def sample(name,t,q):
    if q==2:
        n=16+round(9.*smooth(5.73,6.4,t)*(1.-smooth(7.98,9.61,t)))
        # Motion blur follows the angular velocity of the rising foreground.
        span=.55+.117*smooth(5.98,6.94,t)-.077*smooth(7.52,9.01,t)
        return n,span
    return (9 if q else 5),.62
def render(tag,w,first=FIRST,last=LAST,step=1):
    src=roller.source
    roller.source=lambda name:dict(src(name),**{'crane.py':roller.fingerprint(ROOT/'crane.py')})
    roller.FACTORY['liftOff']='crane'
    roller.program=sample
    roller.render(tag,'liftOff',w,first,last,step)
if __name__=='__main__':
    render(sys.argv[1],*map(int,sys.argv[2:]))

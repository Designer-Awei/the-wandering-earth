"""Measured LFT latch and armrest frame, analytic SH palm and individual finger targets."""
from b4_skin import *
from math import pi,sin,cos
def latch(n,t):
    h=m.SIDE[n]
    q=m.s(t)
    x=18.1+((5.36 if h>0 else 2.83)-18.1)*q
    rise=sin(q*3.141593)
    return .01*np.array([h*x,-(34.1+1.7*q+1.52*rise),24.2+1.5*q+3.552*rise])
def palm(n,pitch,spread,roll):
    h=m.SIDE[n]
    return m.RZ(m.rad(h*spread))@m.RX(m.rad(pitch))@m.RY(m.rad(h*roll))@m.down_frame(n,0.)
def handvector(n,u,target=None):
    x,y,z,pitch,spread,roll=u[:6]
    h=m.SIDE[n];wrist=.01*np.array([h*x,-y,z])
    if target is not None:wrist+=target
    return wrist,palm(n,pitch,spread,roll),np.r_[u[6:27],m.barq[21:]]
def anatom(p,n,params,pole_cm,reach=.5,lift=-.04,follow=0.):
    h=m.SIDE[n];p.shoulder(n,reach,lift);p.set('upperarm_'+n)
    x,y,z=pole_cm
    p.arm(n,*params,pole=.01*np.array([h*x,-y,z])-p.pos['upperarm_'+n],reaching=reach,raise_arm=lift,follow=follow)
def initial(n='l'):
    # offset from each latch in outward, forward and up centimetres, followed by orientation and 21 digit DOFs
    a=np.array([14.7,-9.2,11.7,20.,-35.,7.,*m.phalanges(m.barq,.90)[:21]])
    a[22:]=[14.,54.,-2.,-16.,6.]
    return a
def post(n='l'):
    a=np.array([34.,29.3,39.,5.,3.,0.,*m.phalanges(m.barq,.69)[:21]])
    a[22:]=[10.,56.,-1.,-15.,8.]
    return a


"""Mecanum running gear for the independent K-27 load carrier. UE coordinates, centimetres."""
from automata import *
from math import sqrt
def coupling(s):
    m=Model('K9Axle'+('L'if s<0 else'R'));c=m.cyl;b=m.box
    c((0.,7.37*s,0.),'y',3.86,6.53,'char',32,.342)
    c((0.,6.68*s,0.),'y',4.16,1.32,'steel',36,.221)
    c((0.,8.18*s,0.),'y',2.97,3.78,'brass',36,.368)
    m.band((0.,7.41*s,.0),'y',3.37,3.86,.92,'tire',32,.139)
    for i in range(7):
        a=tau*(i+.5)/7.
        rivet(m,(3.62*sin(a),7.37*s,3.62*cos(a)),'y',.316)
    # Angular toe guard stays above the roller envelope over the complete travel.
    b((0.,2.21*s,4.93),(6.22,4.79,5.21),'carbon',.674)
    m.prism((0.,2.07*s,0.),[(-3.3,5.1),(-2.3,10.28),(1.82,10.04),(3.37,6.02)],3.84,'blue',.424)
    m.span((0.,2.18*s,8.23),(0.,9.56*s,13.14),4.72,2.32,'steel',.399)
    cutplate(m,(0.,12.34*s,13.6),14.4,2.68,10.8,'char',1.06,.47)
    cutplate(m,(2.71,12.34*s,14.68),6.61,1.41,9.97,'warm',.655,.31)
    b((3.87,12.64*s,15.382),(1.84,9.11,.36),'orange',.112)
    for k in (-4.76,-2.34,-.05):rivet(m,(k,17.81*s,13.69),'y',.388)
    return m
RR=10.8;RC=8.971;AN=math.sqrt(.5)
def barrel(t):
    # A rotated oblique section needs a crowned roller, not a cylinder. Solve its
    # contact envelope as the intersection of the wheel cylinder and a tilted plane.
    a=np.linspace(0.,math.tau,360,endpoint=False)
    aa=AN*np.cos(a);hz=np.sin(a)
    A=aa*aa+hz*hz;B=aa*t*AN+hz*RC;C0=RC**2+(t*AN)**2-RR**2
    return float(((-B+np.sqrt(B*B-A*C0))/A).min())
def wheel(hand):
    m=Model('K9Omni'+('A' if hand>0 else 'B'));c=m.cyl
    N=10
    c((0,0,0),'y',6.74,7.98,'smoke',45,.307)
    c((0,0,0),'y',4.73,10.64,'tire',40,.341)
    # Diagonally opposed wheels share a handed unit. A pair of dished retaining rings.
    for j in S:
        m.band((0.,4.22*j,0.),'y',4.51,7.25,1.21,'steel',50,.22)
        m.band((0.,4.879*j,0.),'y',5.41,6.87,.53,'char',50,.127)
        m.band((0.,5.14*j,0.),'y',4.35,4.86,.723,'brass',45,.129)
        c((0,5.17*j,0.),'y',4.14,1.18,'carbon',32,.192)
        c((0,5.84*j,0.),'y',2.65,.677,'slate',14,.122)
        c((0,6.16*j,0.),'y',1.63,.618,'steel',12,.107)
        c((0,6.48*j,0.),'y',.99,.24,'black',8,.064)
        for h in range(N):
            phi=tau*(h+.5)/N
            rivet(m,(5.9*sin(phi),j*5.18,5.9*cos(phi)),'y',.53)
            c((4.09*sin(phi),j*5.486,4.09*cos(phi)),'y',.498,.66,'brass'if h%5==0 else 'char',8,.081)
        for h in range(6):
            phi=tau*h/6.;rivet(m,(3.25*sin(phi),j*5.813,3.25*cos(phi)),'y',.39)
    # Replaceable black elastomer sleeves. Origin at the centre of the bearing.
    path=[-4.93,-4.79,-4.48,-4.04,-3.52,-2.91,-2.32,-1.64,-.84,.0,.84,1.64,2.32,2.91,3.52,4.04,4.48,4.79,4.93]
    profile=[barrel(t)-(.112 if abs(t)>4.86 else 0.)for t in path]
    for n in range(N):
        u=n*tau/N
        radial=C((sin(u),0.,cos(u)));pt=radial*RC
        axle=C((hand*AN*cos(u),AN,-hand*AN*sin(u)))
        lateral=axle.cross(radial)
        nv=18;v=[];f=[]
        for j,(t,r) in enumerate(zip(path,profile)):
            for k in range(nv):
                a=tau*k/nv
                v.append(tuple(pt+axle*t+r*(cos(a)*radial+sin(a)*lateral)))
                if j:
                    i0=(j-1)*nv+k;i1=(j-1)*nv+(k+1)%nv
                    f.append((i0,i1,i1+nv,i0+nv))
        f.append(tuple(range(nv)));f.append(tuple(range(len(v)-nv,len(v))))
        m.append((0.,0.,0.),v,f,'tire'if n%3 else'grip',rounding=True)
        rod(m,pt-axle*5.91,pt+axle*5.91,.471,'steel',.087,12)
        for j in S:
            a0=pt+axle*5.43*j
            b0=C((a0.x*.674,j*4.49,a0.z*.674))
            m.span(a0,b0,1.54,1.86,'char',.386)
            c(a0,axle,.93,.967,'edge',12,.14)
            c(a0+axle*.56*j,axle,.69,.488,'brass',10,.081)
            rivet(m,a0+axle*.83*j,axle,.373)
    return m
def run():
    for j in S:
        finish(coupling(j));finish(wheel(j))
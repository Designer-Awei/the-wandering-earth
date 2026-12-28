"""Rigid part contracts shared by the DCC review scene and the cooked game.
Centimetres. Forward X. Rotation tuple order = pitch yaw roll, per UE.
"""
from math import sin,cos,atan2,sqrt,acos,radians,degrees,tau,pi
S=(-1,1)
def sat(x):return min(1.,max(x,0.))
def ease(x):x=sat(x);return x*x*(3.-2.*x)
def ramp(x,a,b):return ease((x-a)/(b-a))
def phase(t,a,b,c,d):return ramp(t,a,b)*(1.-ramp(t,c,d))
def gait(x):
    if x<.5:return 54.*(.25-x),0.
    v=2.*x-1.
    return 54.*(ease(v)-.25-.5*v),7.9*sin(pi*v)**2
def kick(t,u):
    offset=0. if u>0 else .5
    gaitstep=1.-abs(2.*((t+offset)%1.)-1.)
    return ease(max(0.,(gaitstep-.22)/.78))
def walker(d=0.,t=0.,look=0.,elev=0.,lean=0.,spin=0.,roll=0.,turn=0.,speed=0.):
    k={};rf=d/54.+.25
    bob=46.+.577*sin(3.82*t)-.98*speed*cos(2.*tau*rf)-3.32*lean-.96*turn
    k['Saddle']=('K9Hull','',(0.,0.,bob),(0.,0.,0.))
    k['Pivot']=('K9Spar','Saddle',(31.8,0.,16.5),(0.,look,0.))
    k['Probe']=('K9Scope','Pivot',(9.,0.,15.),(elev,0.,roll))
    for i in S:
        for j in S:
            side='L'if j<0 else'R';tag=('F'if i>0 else'B')+side
            y0=26.16
            x,rise=gait((rf+(.5 if i*j<0 else 0.))%1.)
            if i*j<0 and (d<13.5 or d>148.5):
                a=d if d<13.5 else 162.-d
                x=(1. if d<13.5 else -1.)*(27.*ease(a/13.5)-a)
                rise=5.72*max(0.,sin(pi*a/13.5))
            x+=i*5.37
            dy=da=0.
            if t*30.>=126 and d>161.99:
                # Alternate diagonal support pairs in five measured steps. Grounded contacts keep their world position.
                q=30.*t+1.
                T=lambda q:47.*ramp(q,128,163)
                grip=0.
                for h in range(5):
                    if (h%2==0)!=(i*j>0):continue
                    start=128+h*7
                    if q<start:break
                    end=47. if h>=3 else T(start+10.5)
                    u=sat((q-start)/7.)
                    grip+=(end-grip)*ease(u)
                    if u<1.:rise=5.88*max(0.,sin(pi*u))
                da=grip-T(q)
                c0=cos(radians(da));s0=sin(radians(da))
                dx=36.37*i;dy=(c0-1)*y0*j+s0*dx
                x+=dx*(c0-1.)-s0*y0*j
            z0=bob-6.-rise
            tilt=-degrees(atan2(dy,z0))
            z=sqrt(z0*z0+dy*dy)
            c=sqrt(x*x+z*z)
            assert c<=53.2,(tag,c)
            f=degrees(atan2(x,z));bend=degrees(acos(c/53.2))
            k['Hip'+tag]=('K9Upper'+side,'Saddle',(31.*i,y0*j,0.),(f-i*bend,0.,tilt))
            k['Knee'+tag]=('K9Shin'+side,'Hip'+tag,(0.,0.,-26.6),(i*2.*bend,0.,0.))
            k['Pad'+tag]=('K9Foot','Knee'+tag,(0.,0.,-26.6),(-f-i*bend,da,0.))
    return k
KMARKS={'Stand   /   待机':1,'Survey   /   观察':20,'Step out   /   起跑':56,'Brake   /   刹停':112,'Turn   /   转身':130,'Beckon   /   探头等候':165,'Signal   /   引路':202}
def kpose(frame):
    t=(frame-1)/30.;a=sat((frame-56)/72.)
    d=162*ease(a);speed=4*a*(1.-a)
    inspect=phase(frame,13,28,37,54)
    hold=phase(frame,160,172,184,205)
    turn=phase(frame,127,136,151,158)
    yaw=47.*ramp(frame,128,163)
    look=6.*sin(t*2.7)+31.*inspect-17.*phase(frame,116,130,133,147)+32.*hold-25.*phase(frame,196,213,220,241)
    elev=1.82*sin(t*4.51)-7.-13.*inspect+20.5*hold+9.*phase(frame,211,218,221,228)
    parts=walker(d,t,look,elev,inspect*.53+hold,0.,4.*sin(t*1.72)+hold*5.,turn,speed)
    return (d-81.,0.,0.),(0.,yaw,0.),parts,(.061,.802,1.),1.24+speed*2.+hold*1.83+1.22*sin(4.81*t)**6

GMARKS={'Standby   /   待机':1,'Reader pivots   /   转向':18,'Unlock   /   联锁':44,'Passage   /   通行':85,'Close   /   回收':115,'Power down   /   停机':160}
def gateparts(side,outer,yaw=0.,tilt=0.,skid=0.):
    p={'Arch':('GateCrown','',(0.,0.,0.),(0.,0.,0.)),
       'Beacon':('GateReader','',(42.8,0.,241.95),(tilt,yaw,0.))}
    for s in S:
        j='L'if s<0 else'R'
        p['Tread'+j]=('GateTread','',(0.,s*169.5,0.),(0.,skid*s,0.))
        p['Column'+j]=('GatePost'+j,'',(0.,s*169.5,0.),(0.,0.,0.))
        p['Inner'+j]=('GateLeafI'+j,'',(15.,s*(32.35+74.25*side),106.92),(0.,0.,0.))
        p['Outer'+j]=('GateLeafO'+j,'',(-10.,s*(93.22+13.88*outer),106.92),(0.,0.,0.))
    return p
def gpose(frame):
    t=(frame-1)/30.
    a=phase(frame,48,87,112,149)
    b=phase(frame,57,84,115,141)
    off=ramp(frame,154,172)
    tilt=-8.-3.*cos(3.45*t)-17.12*off
    yaw=13.9*phase(frame,7,22,30,43)-16.*phase(frame,95,109,113,127)
    skid=1.12*sin(t*3.36)*(1.-off)
    wait=(.986,.051,.018)
    pulse=1.24+1.33*sin(t*4.63)**6
    safe=a>.98
    rgb=(.047,.985,.577) if safe else(1.,.412,.043)if a>.025 else wait
    return (0.,0.,0.),(0.,0.,0.),gateparts(a,b,yaw,tilt,skid),rgb,(1.52 if safe else pulse)*(1.-off)
NMARKS={'Standby   /   巡视':1,'Acquire   /   转向':38,'Link   /   接通':71,'Bearing   /   指路':94,'Idle   /   复位':152}
def navparts(yaw,tilt,roll):
    return {'Mount':('NavMount','',(0.,0.,140.),(0.,0.,0.)),
        'Slew':('NavCradle','',(0.,0.,124.),(0.,yaw,0.)),
        'Pitch':('NavTorus','Slew',(0.,0.,-39.),(tilt,0.,0.)),
        'Roll':('NavInstrument','Pitch',(0.,0.,0.),(0.,0.,roll))}
def npose(frame):
    t=frame/30.
    b=phase(frame,52,72,140,162)
    yaw=8.*sin(2.73*t)*(1.-b)+25.*phase(frame,11,32,51,66)-46.*phase(frame,81,114,134,172)
    tilt=-11.6-6.*sin(t*1.31)-14.15*phase(frame,23,41,83,102)+6.*phase(frame,106,119,137,176)
    roll=9.3*sin(6.24*t)*(1.-b)+19.*phase(frame,61,74,77,89)-31.*phase(frame,91,118,139,165)
    return (0.,0.,0.),(0.,0.,0.),navparts(yaw,tilt,roll),(.047+.73*(1.-b),.49+.42*b,.19+.77*b),1.4+b*1.17+.73*sin(t*5.)**4
WHEEL=10.8
TRACK=26.16+13.87
LENGTH=36.37
OMARKS={'Load test   /   承重':1,'Release   /   起步':22,'Coast   /   直行':54,'Strafe   /   横移':83,'Pivot   /   原地回转':131,'Signal   /   回望':188,'Lower   /   等候':220}
def rolling(t,dx,dy,ang,look,pitch,load,ax=0.,ay=0.):
    # In-place rolls, straight runs and lateral runs. dx, dy are *accumulated body-space* travel.
    height=50.18-4.89*load+.37*sin(3.22*t)
    parts={'Saddle':('K9Hull','',(0.,0.,height),(0.,0.,0.)),
           'Pivot':('K9Spar','Saddle',(31.8,0.,16.5),(0.,look,0.)),
           'Probe':('K9Scope','Pivot',(9.,0.,15.),(pitch,0.,2.8*sin(t*2.51)))}
    for i in S:
        for j in S:
            side='L'if j<0 else'R';tag=('F'if i>0 else'B')+side
            x=i*5.37;z=height-WHEEL
            d=degrees(atan2(x,z))
            elbow=degrees(acos(sqrt(x*x+z*z)/53.2))
            # A right turn instantaneously advances the left pair and reverses the right pair.
            sign=i*j
            phi=-degrees((dx-sign*dy-j*radians(ang)*(TRACK+LENGTH))/WHEEL)
            parts['Hip'+tag]=('K9Upper'+side,'Saddle',(31.*i,26.16*j,0.),(d-i*elbow,0.,0.))
            parts['Knee'+tag]=('K9Shin'+side,'Hip'+tag,(0.,0.,-26.6),(i*2.*elbow,0.,0.))
            parts['Axle'+tag]=('K9Axle'+side,'Knee'+tag,(0.,0.,-26.6),(-d-i*elbow,0.,0.))
            parts['Hub'+tag]=('K9Omni'+('A' if sign>0 else 'B'),'Axle'+tag,(0.,j*13.87,0.),(phi,0.,0.))
    return parts
def opose(frame):
    t=(frame-1)/30.
    x=173.*ramp(frame,20,81)
    y=88.*ramp(frame,85,128)
    a=58.*ramp(frame,133,172)
    settle=phase(frame,1,8,16,31)*.47+phase(frame,70,82,87,96)*.72+phase(frame,212,234,260,275)*.67
    glance=phase(frame,168,192,206,229)
    yaw=3.*sin(t*3.)+16.33*phase(frame,66,85,114,136)+24.72*phase(frame,117,135,150,168)-34.14*glance
    tilt=-9.+3.77*sin(t*2.11)+19.*glance-11.17*phase(frame,6,14,17,29)
    return (x-86.5,y-44.,0.),(0.,a,0.),rolling(t,x,y,a,yaw,tilt,settle),(.086,.848,.97),1.52+glance*1.13+.96*sin(t*4.6)**6
HMARKS={'Lift   /   解除驻停':1,'Step L   /   左步':16,'Step R   /   右步':45,'Load   /   落稳':73,'Check   /   检视':83,'Open   /   放行':103,'Pass   /   通过':148,'Close   /   关门':175,'Off   /   停机':218}
def walking_frame(side,outer,yaw,tilt,travel,jounce,perfoot):
    parts=gateparts(side,outer,yaw,tilt)
    for name in list(parts):
        if name.startswith(('Column','Tread')):del parts[name];continue
        model,link,(x,y,z),r=parts[name]
        parts[name]=(model,link,(x,y,z+jounce),r)
    for s in S:
        tag='L' if s<0 else'R'
        x,lift=perfoot[tag]
        dz=136.+jounce-18.-lift
        dx=x-travel
        centre=degrees(atan2(dx,dz))
        flex=degrees(acos(sqrt(dx*dx+dz*dz)/130.))
        parts['Wing'+tag]=('GateLift'+tag,'',(0.,s*173.,jounce),(0.,0.,0.))
        parts['Drive'+tag]=('GateLever'+tag,'Wing'+tag,(0.,0.,136.),(centre+flex,0.,0.))
        parts['Leg'+tag]=('GateCalf'+tag,'Drive'+tag,(0.,0.,-65.),(-2*flex,0.,0.))
        parts['Toe'+tag]=('GateSole'+tag,'Leg'+tag,(0.,0.,-65.),(-centre+flex,0.,0.))
    return parts
def hpose(frame):
    t=(frame-1)/30.
    x=48.*ramp(frame,13,75)
    per={}
    for j,n in enumerate('LR'):
        t0=sat((frame-14-j*31)/29.)
        per[n]=(48.*ease(t0),12.4*sin(t0*pi)**2)
    a=phase(frame,105,146,174,210)
    b=phase(frame,113,143,177,205)
    bob=.52*sin(2.39*t)-2.55*phase(frame,9,17,19,30)-3.13*phase(frame,36,45,49,57)-3.21*phase(frame,69,74,77,88)-4.1*ramp(frame,218,233)
    pos=(x-24.,0.,0.);r=(0.,0.,0.)
    off=ramp(frame,216,231)
    yaw=13.*sin(2.5*t)*(1.-off)
    tilt=-7.81+4.04*sin(2.08*t)-16.*off
    rgb=(.046,.98,.41)if a>.98 else(1.,.379,.041)if a>.025 else (.987,.058,.012)
    return pos,r,walking_frame(a,b,yaw,tilt,x,bob,per),rgb,(1.4+1.41*sin(4.2*t)**6)*(1.-off)

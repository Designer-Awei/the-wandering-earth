"""LFT environment motion in seconds and metres. No input or scoring."""
from math import sin, cos, exp, atan2, degrees, pi, sqrt
from motion import altitude, drift, ring, smooth, clamp
DURATION=42.
STATIONS=(13.88,23.26,33.72)
FPS=60
# Cabin relative route. Interior stays at the physics origin.
# h is an art parameter for apparent curvature. Do not interpret it as km.
PROFILE=((0.,.032),(2.84,.032),(3.72,.044),(5.64,.095),(7.63,.159),
         (10.08,.227),(11.97,.288),(14.56,.371),(17.66,.456),(21.2,.552),
         (25.94,.646),(29.61,.738),(33.07,.843),(36.31,.932),
         (38.37,.981),(40.95,1.),(DURATION,1.))
def segment(t,a,b):return smooth((t-a)/(b-a))
def interpolate(points,x):
    # Shape-preserving Hermite tangents. Flat regions have no overshoot.
    if x<=points[0][0]:return points[0][1]
    def slope(i):
        a,b=points[i],points[i+1]
        return (b[1]-a[1])/(b[0]-a[0])
    def m(i):
        if i==0 or i==len(points)-1:return 0.
        a,b=slope(i-1),slope(i)
        return 2.*a*b/(a+b) if a*b>0. else 0.
    for i,((t0,y0),(t1,y1)) in enumerate(zip(points,points[1:])):
        if x>t1:continue
        gap=t1-t0
        u=(x-t0)/gap
        return y0+(y1-y0)*smooth(u)+gap*u*(1.-u)*((1.-u)*m(i)-u*m(i+1))
    return points[-1][1]
def height(t):return interpolate(PROFILE,t)
def ascent(t):
    h=height(t)
    return max(.0,altitude(h))
def speed(t):
    return (ascent(t+.01)-ascent(t-.01))/.02
def optical(t):
    # Moving transfer datum only. Match the heading rate of the catcher
    # under the car, then let it accelerate away. Time, cloud height and
    # rendezvous stay unchanged at the three gates and both endpoints.
    for at,k in zip(STATIONS,(.313,.334,.684)):
        dt=t-at
        if abs(dt)<1.46:
            t-=k*dt*(1.-(dt/1.46)**2)**3
            break
    h=height(t)
    return (h*h-.032*.032)*4281.
def signal(t):
    # Release the grippers first. The guide combs move only after clearance.
    h=height(t)
    unlocked=segment(t,1.36,2.48)
    dark=segment(t,6.53,7.91)*(1.-segment(t,8.55,9.93))
    space=segment(t,11.1,23.3)
    burst=segment(t,19.92,20.35)*(1.-segment(t,21.01,21.47))
    alarm=segment(t,19.66,20.117)*(1.-segment(t,30.6,35.4))
    hold=1.-segment(t,19.7,20.405)
    slip=segment(t,17.76,23.64)
    return dict(Flight=1.,Height=h,Seconds=t,Travel=ascent(t),Climb=speed(t),
                Glide=optical(t),ThroughCloud=dark,Stage=space,Released=unlocked,
                Collar=hold,Float=slip,Fault=alarm,Spark=burst,Wake=1.-segment(t,10.41,14.89),
                Bank=.171*(1.-segment(t,4.9,9.48)),DockMix=segment(t,35.21,40.88))
def inspector(t):
    # Idle seated until the release impulse. The centre of the GrabBar
    # crosses the reach line during the final drift. GAME decides attachment.
    u=segment(t,20.51,25.82)
    v=segment(t,22.39,26.09)
    slide=segment(t,23.19,29.71)
    trim=segment(t,30.27,37.56)
    sway=segment(t,22.29,24.18)*(1.-segment(t,29.91,33.27))
    x=1.451+.037*sway*sin((t-22.419)*1.371)
    y=-1.417+.234*min(1.,u*2.5)+.262*v-.262*slide-.151*slide+.151*trim
    z=.831+1.559*u+.226*v-.226*slide+.037*sway*sin(2.18*t)
    return (x,y,z),(sway*3.73*sin(1.14*t),-sway*6.43*sin(t*.671),sway*4.47*sin(t*1.643)),37.6*(1.-u)+sway*4.3*sin(t*2.291)
def wobble(t):
    shock=segment(t,1.82,2.08)*exp(-max(0.,t-2.08)*4.13)
    shaking=segment(t,2.871,4.132)*(1.-segment(t,16.241,20.15))
    return (.088*shock+.019*shaking)*sin(47.872*t)
def washer(t):
    a=signal(t)['Float']
    x,y,z,rx,ry,rz=ring(a)
    f=segment(t,23.2,25.43)
    return (x+f*.047*sin(1.192*t),y+.103*f*sin(t*.516),z+.071*f*sin(t*.783)),(-ry-f*4.6*cos(t),-rz-f*(t-24.)*26.,rx+f*(t-25.)*16.)

def retract(t,sign):
    delay=.234 if sign<0 else 0.
    a=t-delay
    # Short initial seal travel, then retract the head fully into the sleeve.
    return .086*segment(a,.711,1.163)+3.942*segment(a,1.194,2.556)

def inverse(h):
    a=2.84;b=40.95
    if h<=.032:return 0.
    for j in range(26):
        t=(a+b)*.5
        if height(t)>h:b=t
        else:a=t
    return (a+b)*.5

def guide_shift(t,index):
    # Recycle the *furthest* 60 m set behind the observer and put it back
    # above the car. No object is ever reset as it goes through the cabin.
    center=index*12.
    return ((center+90.-optical(t))%180.)-90.-center
ANGLE=.0743
TRANSFER=(86.,-19.02,710.)
def downline(t):
    z=1147.-max(0.,t-4.)*35.74
    return TRANSFER[0],TRANSFER[1]-(z-TRANSFER[2])*sin(ANGLE)/cos(ANGLE),z
def convoy(t):
    # A second climber on the far shaft floats in formation, then falls astern.
    return interpolate(((0.,-279.),(7.,-213.),(10.8,-124.),(14.1,-49.),
            (18.,38.),(21.,71.),(25.3,16.),(28.,-36.),(31.5,-155.),
            (37.1,-711.),(42.,-1518.)),t)

def crossing(t):
    # Two scales of parallax. The terminal closes axially while its rotating
    # habitation ring eases from the far tether to the near docking plane.
    x=interpolate(((0.,2416.),(23.,2416.),(29.,2316.),(32.,2051.),(35.,1617.),
                   (38.,1096.),(40.2,868.),(41.13,848.),(42.,848.)),t)
    y=interpolate(((0.,-1217.),(26.,-1217.),(31.,-816.),(35.,-409.),(38.,-51.),
                   (40.9,59.),(42.,59.)),t)
    return (x,y,4318.)

def service_run(t):
    # Relative flight path of a near-coasting maintenance vessel. Its broad
    # panels cross the sun while the station is still above the field of view.
    s=t-25.34
    early=max(0.,-s-3.1)
    late=max(0.,s-3.21)
    x=46.81-2.09*s+early**2*.037+late**2*1.39
    y=-16.123+14.715*s-early**2*1.411+late**2*1.68
    z=3.887-7.163*s+early**2*11.63-late**2*13.371
    track=segment(t,19.44,32.79)
    bank=segment(t,22.41,29.31)
    return (x,y,z),(-14.11+track*19.337,-16.431-11.47*bank,11.6+11.87*track)

def capture(t,side):
    # Outer rollers centre first. The pin cannot travel until the datum is level.
    delay=.074 if side<0 else 0.
    z=optical(DURATION)+.451
    reach=segment(t,40.044+delay,40.74+delay)
    y=6.72-3.316*reach
    return (7.842,side*y,z)
def pin(t,side):
    delay=.078 if side<0 else 0.
    press=segment(t,40.959+delay,41.568+delay)
    return (1.473-1.610*press,side*.277,0.)
def surveyor(t,p,r):
    v=interpolate(((0.,0.),(2.48,0.),(3.28,7.),(3.944,24.),(4.67,56.5),(5.413,109.),
        (6.1,181.),(7.17,334.),(10.7,912.),(17.,2491.),(42.,11291.)),t)
    turn=segment(t,2.9,5.383)
    return (p[0]+v*(.081+.104*turn),p[1]-v*(.164+.11*turn),p[2]+v),(r[0]-turn*8.982,r[1]-turn*6.38,r[2]+turn*17.46)

def petal(t):
    from ride_spec import FLOWER
    # Air movement from the ceiling vent. A single continuous trajectory, not
    # a second object at the glass. The arc reaches the viewer's side of the hoop.
    curve=((0.,*FLOWER),(27.71,*FLOWER),(28.672,.648,-.817,1.314),
           (30.062,.736,-.733,1.393),(31.846,.967,-.609,1.467),
           (33.12,1.263,-.483,1.504),(34.477,1.522,-.317,1.486),
           (35.613,1.704,-.132,1.427),(36.78,1.916,.059,1.351),
           (38.07,2.081,.229,1.367),(39.76,2.203,.393,1.467),
           (41.73,2.274,.49,1.536),(42.,2.275,.491,1.537))
    pt=tuple(interpolate([(r[0],r[j]) for r in curve],t) for j in (1,2,3))
    f=segment(t,27.71,31.226)
    u=max(0.,t-27.71)
    amt=f*(1.-segment(t,39.584,42.))
    xyz=(pt[0]+.0061*amt*sin(u*2.63),pt[1]+.0097*amt*sin(u*2.28),pt[2]+.0126*amt*sin(u*1.61))
    q=f*(u-.73)
    return xyz,(-23.21*q+18.714*amt*sin(1.711*u),29.71*q+21.46*amt*sin(2.173*u),-11.43*q+26.47*amt*cos(1.334*u))

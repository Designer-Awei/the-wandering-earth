"""LFT environment motion in seconds and metres. No input or scoring."""
from math import sin, cos, exp, atan2, degrees, pi, sqrt
from motion import altitude, drift, ring, smooth, clamp
DURATION=42.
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
    h=height(t)
    return (h*h-.032*.032)*4281.
def signal(t):
    # Release the grippers first. The guide combs move only after clearance.
    h=height(t)
    unlocked=segment(t,1.36,2.48)
    dark=segment(t,6.38,8.17)*(1.-segment(t,10.21,12.92))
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
    return (3392.,128.-7.68*t,4734.)

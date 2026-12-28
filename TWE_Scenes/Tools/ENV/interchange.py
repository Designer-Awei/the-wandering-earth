"""Hoist above the weather. Through-going stays, local traffic, pressure ferries.
A third inertial datum is used to keep mid-distance station parallax readable.
"""
from flightkit import *
from pilgrim import PORT,emit,sector
from lift_path import ANGLE,TRANSFER,downline
PAIR=(378.,127.)
TWIST=.399
def place(a,key,p=ZERO,label=None,parent=None,turn=0,scale=1.,zone='Transit',shadow=True):
    emit(a,key,tf(p,rz=turn)@Matrix.Scale(scale,4),label,parent,zone,shadow)
def strands(a):
    m=Mesh()
    # Rail behind the opposing passenger car. The main strands are featureless
    # in Z. Only the collars and associated hoist plants need to translate.
    with m.at(tf((*PAIR,0.),rz=TWIST)@Matrix.Scale(2.542,4)):
        for s in both():
            for dx in (-.91,.91):
                m.cyl((dx,8.866*s,0.),.227,2119.,'Iron',10)
                m.cyl((dx-.269,8.866*s,0.),.082,2119.,'Etched',9)
    a.part('TransferCable',m)
    place(a,'TransferCable',zone='Strand',shadow=False)
    m=Mesh()
    for i,ang in enumerate(angles(9,.253)):
        rad=50.6 if i%2 else 49.71
        with m.at(tr((PORT[0],PORT[1],0))@rot(ang)):
            for j in range(0,79):
                z=65.*j-342.
                m.cyl((rad,0,z),1.747,2.49,'Iron',10)
                m.cyl((rad,0,z+1.38),1.72,.51,'Titan',9)
                if j%3==0:
                    for s in both():m.box((rad,1.914*s,z),(.969,1.624,3.686),'Etched')
    # The return lane is raked outboard. At closest approach it eclipses
    # the sun. At orbital height it has left the observation window.
    with m.at(tf(TRANSFER,rx=ANGLE)):
        for s in both():
            y=8.866*s
            for dx in (-.91,.91):
                m.cyl((dx,y,1531.),.214,7326.,'Iron',10)
                m.cyl((dx-.261,y,1531.),.063,7326.,'Titan',9)
            for j in range(108):
                z=j*46.5-1021.
                for dx in (-.91,.91):
                    m.cyl((dx,y,z),.397,.76,'Etched',10)
                    if j%3==0:m.cyl((dx,y,z-.436),.411,.211,'Safety',10)
                m.box((0.,y,z),(2.127,.54,.266),'Petrol')
    a.part('HighClamps',m)
    place(a,'HighClamps',zone='Track',shadow=False)
def intercar(a):
    m=Mesh()
    # Each of the three decks is a separate sealed capsule. The spine and
    # four travelling skates reveal the load path along the vertical line.
    for i in (-1,0,1):
        z=11.29*i
        m.chamfer((.81,0,z),(7.824,11.851,10.76),1.52,'Petrol')
        m.chamfer((-.116,0,z),(7.68,12.631,9.213),1.693,'Etched' if i!=0 else 'Slate')
        m.chamfer((-1.061,0,z),(6.43,11.827,8.664),1.31,'Iron')
        for j in range(4):
            y=(j-1.5)*2.17
            cap(m,(-4.212,y,z),(.727,2.127,8.08),'Satin' if i else 'Slate',.366)
            m.box((-4.61,y,z+.81),(.169,2.09,2.128),'Recess')
            m.box((-4.742,y,z+.851),(.161,1.84,1.787),'BlackGlass')
            for k in range(3):
                m.box((-4.844,y+(k-1)*.533,z+1.383),(.091,.477,.447),'WhiteTube' if (i+j*k)%3 else 'Slate')
            m.box((-4.622,y,z-2.831),(.23,1.806,1.109),'Ceramic')
            for k in range(4):
                m.box((-4.74,y,z-2.421-.21*k),(.149,1.713,.121),'Iron')
        if i==0:
            cap(m,(-4.897,0.,-.391),(.451,9.,7.62),'Baffle',.521)
            placard(m,8,(-5.134,0.,.317),8.42)
            for j in range(11):
                m.box((-5.172,.707*(j-5),-3.099),(.169,.438,.424),'Tube' if j%3 else 'Etched')
        for s in both():
            cap(m,(-.413,s*5.97,z+.391),(3.267,1.924,9.687),'Ceramic',.449)
            for k in range(5):
                m.box((-2.148,s*6.371,z+.373+(k-2)*1.674),(.376,.861,1.378),'Satin' if k!=1 else 'Carmine')
            m.chamfer((0.,0.,z+s*4.856),(8.773,12.979,.576),2.192,'Iron')
            m.chamfer((.134,0.,z+s*4.844),(8.902,13.144,.326),2.41,'Safety' if not i else 'Etched')
    for s in both():
        for y in (4.549,5.427):
            m.cyl((-3.62,y*s,.17),.341,38.26,'Iron' if y>5 else 'Etched',12)
            for j in range(10):
                m.cyl((-3.62,y*s,-17.+3.771*j),.398,.41,'Inconel',10)
        for k in range(3):
            m.cyl((4.711,k*s*1.41,0),.73,38.91,'Petrol',10)
        for j in (-1,1):
            z=j*18.841
            m.box((1.162,s*5.479,j*17.54),(4.832,1.742,9.544),'Iron')
            m.beam((1.323,5.351*s,z+j*3.271),(.0,8.84*s,z),1.143,1.171,'Satin')
            m.beam((-1.411,5.771*s,z-j*3.719),(0,8.84*s,z),1.024,1.071,'Slate')
            y=s*8.866
            cap(m,(0,y,z),(3.18,2.248,7.381),'Baffle',.717)
            for q in (-1,1):
                m.cyl((.91*q,y,z),.827,7.613,'Iron',12)
                for dz in (-3.246,-2.881,.31,3.226):
                    m.cyl((.91*q,y,z+dz),.946,.381,'Satin' if dz<0 else 'Safety',12)
            m.box((-1.998,y,z),(.491,.926,5.417),'Iron')
            m.box((-2.278,y,z),(.097,.496,4.89),'Tube' if j>0 else 'WhiteTube')
            m.box((-2.297,.611*s+y,z+2.912),(.329,.519,.317),'Warning')
            m.cyl((.0,2.483*s,z),1.283,4.89,'Iron',16)
            for k in range(5):
                m.cyl((.0,2.483*s,z+1.311*j+.574*k*j),1.63,.267,'Etched',18)
            m.rod((.0,2.483*s,z+2.281*j),(.0,.831*s,z+5.931*j),1.613,'Ceramic',20,.461)
            m.cyl((0.,.871*s,z+j*6.743),.173,2.81,'Iron',10)
            m.cyl((0.,.871*s,z+j*8.116),.206,.373,'Warning',8)
    a.part('PressureFerry',m,.031,1)
    emit(a,'PressureFerry',tf(downline(0.),rx=ANGLE),'CounterCar','HighClamps','Vehicle')
    # A slow car sharing the main mast. The skates register with the outer bundle.
    # A distinct service track clears the full sweep of the exchange arms.
    place(a,'PressureFerry',(*PAIR,-279.),'Hauler',turn=TWIST,scale=2.542,zone='Vehicle')

def relay(a):
    # Intermediate transfer stages on the main hoist. A whole ring, not a billboard.
    m=Mesh()
    for r,w,z,h,mat in ((46.7,7.6,1.51,2.431,'Slate'),(48.7,6.34,-5.2,2.187,'Etched'),
                         (56.1,2.31,4.627,1.731,'Titan'),(53.7,3.61,2.243,1.76,'Iron'),
                         (59.8,1.39,-7.642,1.726,'Petrol'),(61.9,1.84,-9.4,.942,'Safety'),
                         (58.2,5.44,-14.876,1.41,'Iron'),(55.7,1.91,-15.91,.82,'Satin')):
        m.ring((0,0,z),r-w*.5,r+w*.5,h,mat,96)
    for i,phi in enumerate(angles(36,.253)):
        with m.at(rot(phi)):
            m.rod((45.,0.,1.361),(60.,0.,-7.138),.647,'Etched',9)
            m.rod((57.,0.,5.31),(48.,0.,-5.561),.593,'Slate',9)
            m.rod((61.,0.,-9.141),(57.,8.1,-14.53),.543,'Satin',8)
            m.rod((61.,0.,-9.141),(57.,-8.1,-14.53),.543,'Iron',8)
            m.rod((61.,0.,-7.1),(57.,0.,6.341),.743,'Petrol',8)
            m.box((53.,.0,4.276),(10.924,1.511,1.231),'Etched')
            if i%4==0:
                cap(m,(50.,0.,.34),(9.49,11.651,29.17),'Iron',2.1)
                for k in range(6):
                    m.cyl((50.,0.,-12.31+5.367*k),6.27,1.491,'Etched' if k!=2 else 'Carmine',12)
                m.chamfer((57.24,0,1.717),(5.931,6.46,14.45),.71,'Slate')
                for sign in both():
                    m.cyl((62.,sign*2.417,0),.871,22.737,'Iron',10)
                    m.box((62.832,sign*2.417,1.166),(.632,.794,9.887),'Warm')
            elif i%3==0:
                m.box((61.2,0.,-6.1),(6.871,9.177,7.861),'Iron')
                m.box((64.71,0.,-5.49),(.943,7.66,5.624),'Satin')
                m.box((65.221,0.,-5.17),(.511,6.79,2.327),'Recess')
                for k in range(4):
                    m.box((65.639,1.493*(k-1.5),-4.581),(.311,1.249,.614),'WhiteTube')
            m.box((59.,0,5.691),(3.121,3.621,2.681),'Baffle')
            if i%3!=1:m.box((60.8,0.,5.301),(.49,2.717,.708),'Tube')
    for i,phi in enumerate(angles(3,.253+pi*.44)):
        with m.at(rot(phi)):
            for s in both():
                m.beam((55.,s*4.91,-8.6),(122.,s*2.36,-9.29),2.787,2.663,'Etched')
                m.beam((57.,s*4.91,4.7),(122.,s*2.36,-9.29),1.71,2.363,'Iron')
                m.rod((55.4,s*4.91,6.),(55.4,s*4.91,33.),.587,'Iron',9)
                m.rod((55.4,s*4.91,33.),(119.,s*2.3,-9.141),.341,'Titan',8)
                for j in range(9):
                    m.rod((56.+j*6.666,s*3.776,-9.),
                          (59.+j*6.661,s*3.776,4.91-j*1.49),.641,'Slate',8)
            m.box((71.3,0.,3.276),(18.31,6.1,8.96),'Slate')
            m.box((70.6,0.,7.77),(16.49,6.681,3.571),'Ceramic')
            m.cyl((121.,0.,-13.),2.57,15.384,'Iron',10)
            m.cyl((121.,0.,-17.),3.287,1.89,'Safety',10)
            for j in range(4):
                m.box((120.,(j-1.5)*1.771,-8.16),(7.71,1.441,3.591),'Etched')
            for z in (3.014,4.67):
                m.box((80.642,0.,z),(.544,4.971,1.059),'WhiteTube')
            m.cyl((121.,.11,-4.36),.661,3.76,'Warning',10)
    a.part('Exchange',m)
    for i,z in enumerate((643.,1446.,2742.,4254.)):
        angle=(i*2-1)*tau/9.
        place(a,'Exchange',(*PORT[:2],z),f'Exchange_{i}',parent='HighClamps',turn=angle)
def track(a):
    strands(a);intercar(a);relay(a)

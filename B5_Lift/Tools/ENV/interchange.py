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
            for dx in (-4.23,4.23):
                m.cyl((dx,9.48*s,0.),.332,2119.,'Iron',12)
                m.cyl((dx-.308,9.48*s,0.),.091,2119.,'Etched',9)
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
            y=9.48*s
            for dx in (-4.23,4.23):
                m.cyl((dx,y,1531.),.294,7326.,'Iron',12)
                m.cyl((dx-.258,y,1531.),.081,7326.,'Titan',9)
            for j in range(108):
                z=j*46.5-1021.
                for dx in (-4.23,4.23):
                    m.cyl((dx,y,z),.397,.76,'Etched',10)
                    if j%3==0:m.cyl((dx,y,z-.436),.411,.211,'Safety',10)
                    m.box((dx,y,z),(1.119,.54,.266),'Petrol')
    a.part('HighClamps',m)
    place(a,'HighClamps',zone='Track',shadow=False)
def intercar(a):
    from sev_exchange import service_mesh
    m=service_mesh()
    a.part('PressureFerry',m,.031,1)
    emit(a,'PressureFerry',tf(downline(0.),rx=ANGLE),'CounterCar','HighClamps','Vehicle')
    # A slow car sharing the main mast. The skates register with the outer bundle.
    # A distinct service track clears the full sweep of the exchange arms.
    place(a,'PressureFerry',(*PAIR,-279.),'Hauler',turn=TWIST,scale=2.542,zone='Vehicle')

def track(a):
    from sev_exchange import relays
    strands(a);intercar(a);relays(a)

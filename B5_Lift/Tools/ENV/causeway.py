"""The last road into the elevator, visible from the passenger side."""
from flightkit import *
from pilgrim import emit
from coast_path import pave,TRAFFIC,courier

def viaduct(a):
    m=Mesh()
    # An asymmetric, slightly banked taper. Extrude one continuous roadbed to
    # avoid cracks between the spans when the camera looks straight down.
    verts=[];faces=[];mats=[]
    section=[(-7.93,-1.04),(-7.93,.96),(-7.64,.96),(-7.64,.0),(-7.29,.0),(-7.12,.0),
          (-.201,0.),(-.079,0.),(.079,0.),(.201,0.),(7.12,.0),(7.29,.0),(7.64,.0),
          (7.64,.96),(7.93,.96),(7.93,-1.04),(5.0,-1.15),(4.61,-2.83),(-4.61,-2.83),(-5.,-1.15)]
    finishes=['Iron','GripPaint','Gneiss','GraphiteRoad','Ceramic','Petrol','GripPaint','GraphiteRoad','GripPaint','Petrol','Ceramic','GraphiteRoad','Gneiss','GripPaint','Iron','Satin','Gneiss','Iron','Gneiss','Satin']
    n=len(section)
    for i in range(201):
        x=5.124*i
        p=V(pave(x))
        direction=V(pave(x+.2))-V(pave(x-.2))
        left=V(Z).cross(direction).normalized()
        rot=frame(p,direction)
        for y,z in section:verts.append(p+left*y+V(Z)*z)
        if i:
            for j,c in enumerate(finishes):
                k=(j+1)%n
                faces.append((i*n-n+j,i*n+j,i*n+k,i*n-n+k))
                mats.append(c)
        with m.at(rot):
            m.box((0,0,.022),(5.19,.083,.06),'Soot')
            for sign in both():
                if i%2==0:
                    m.box((0.,3.981*sign,.054),(4.026,.187,.07),'Ceramic')
                if i%8==0:
                    m.cyl((.0,sign*7.768,3.154),.112,6.13,'Petrol',7)
                    m.rod((0.,sign*7.768,6.182),(0.,sign*5.307,6.718),.096,'Iron',7)
                    m.box((0.,sign*5.357,6.612),(.421,1.288,.161),'Warm')
                    m.box((0.,sign*7.831,1.217),(.171,.196,.591),'GripPaint')
            if i%9==0:
                m.chamfer((0.,0.,-2.894),(4.612,16.244,2.1),.47,'Gneiss')
                for k in both():
                    m.beam((0.,k*7.48,-2.963),(0.,k*1.6,-10.34),1.57,2.21,'Satin')
                    m.cyl((0.,k*7.607,-2.158),.184,.823,'Warm',9,'Y')
            if i in (24,56,108,142):
                for w in both():
                    m.box((0.,w*7.194,4.36),(.622,.612,8.74),'Iron')
                m.box((0.,0.,8.714),(.771,15.59,.871),'Iron')
                for k in both():
                    m.box((.0,3.47*k,8.287),(.72,6.372,1.58),'Petrol')
                    m.box((-.412,3.47*k,8.323),(.181,4.72,.384),'Tube' if k>0 else 'Warning')
        if i%9==0:
            h=p.z+65.
            m.cyl((p.x,p.y,-68.+h*.5),2.238,h,'RockCut',9,r2=2.119)
            m.cyl((p.x,p.y,-61.46),4.328,6.728,'Gneiss',11,r2=3.17)
            m.cyl((p.x,p.y,-58.671),3.484,.687,'GripPaint',11)
    m.add(verts,faces,mats)
    a.part('LastCauseway',m)
    emit(a,'LastCauseway')
    m=Mesh()
    m.chamfer((0.,0.,1.131),(14.071,3.591,1.027),.33,'Soot')
    m.chamfer((4.81,0.,2.421),(4.421,3.718,2.666),.647,'Ceramic')
    m.chamfer((5.781,0.,2.811),(2.691,3.861,1.12),.633,'BlackGlass')
    m.chamfer((4.789,0.,3.749),(3.321,3.78,.316),.412,'Iron')
    m.box((-2.061,0.,2.829),(9.417,3.427,2.672),'GripPaint')
    for d in both():
        for j in range(8):
            m.box((-6.417+1.214*j,1.76*d,2.827),(.158,.082,2.638),'Iron')
        for x in (-5.73,-3.86,-1.07,1.,4.062,5.923):
            m.cyl((x,d*1.713,.794),.836,.591,'Rubber',12,'Y')
        m.box((7.007,d*1.188,1.411),(.116,.679,.347),'WhiteTube')
        m.box((-7.096,d*1.341,1.343),(.168,.469,.312),'Warning')
    a.part('PlatformLorry',m)
    for j in range(len(TRAFFIC)):
        p,r=courier(0.,j)
        emit(a,'PlatformLorry',tf(p,ry=-radians(r[0]),rz=-radians(r[1])),f'Courier_{j}')

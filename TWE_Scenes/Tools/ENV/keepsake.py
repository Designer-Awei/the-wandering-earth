"""A pencil sketch clipped beside the release rail, for S05's opening shot."""
from surface import *
def slip(a):
    palette('Note','c7b79c',0,.881,ice=0.,wear=.301)
    palette('Ink','3b393b',0,.814,ice=0.,wear=.041)
    palette('Sienna','7d3827',0,.618,ice=0.,wear=.131)
    palette('Tape','b59d6a',.091,.766,ice=0.,wear=.259)
    paper=tf((-1.055,1.274,2.263),-.062,-.09,radians(-153.))
    rng=random.Random(216)
    m=Mesh()
    m.box((-.012,0,0),(.013,.218,.148),'Graphite')
    for s in both():
        m.box((-.006,s*.079,.072),(.027,.031,.024),'Nickel')
        m.rod((.011,s*.079,.079),(.0133,s*.079,.045),.003,'Lead',9)
        m.box((.012,s*.079,.047),(.007,.036,.013),'Lead')
        m.cyl((.0129,s*.079,.072),.008,.013,'Alloy',12,'X')
        m.cyl((.019,s*.079,.072),.004,.002,'Graphite',6,'X')
    m.rod((-.019,0.,-.023),(-.121,-.038,.01),.021,'Steel',10)
    m.box((-.104,-.027,.007),(.073,.136,.062),'Lead')
    a.one('ClipBoard',m,paper,.0008,1,sockets={'PhotoGuide':(.008,.0,.0)})
    m=Mesh()
    def curl(y,z):
        return .002+rng.uniform(-.00012,.00012)+.0045*(y/.107)**4*(z/.071)**4+.001031*sin(y*54.+z*13.19)+.00061*cos(z*147.-y*10.)
    def pos(y,z,offset=0.):return (curl(y,z)+offset,y,z)
    pts=[];quads=[]
    for i in range(19):
        for j in range(13):
            y=.202*(i/18-.5);z=.135*(j/12-.5)
            pts.append(pos(y,z))
            if i==18 or j==12:continue
            n=i*13+j
            quads.append((n,n+13,n+14,n+1))
    m.add(pts,quads,'Note',smooth=True)
    for y in [-.052,.066]:
        with m.at(tr((.0057,y,-.061))@rot(rng.uniform(-.34,.34),'X')):
            m.box(ZERO,(.00061,.048,.0137),'Tape')
    def pen(path,width=.00051,c='Ink'):
        points=[]
        for y,z in path:
            points.append(pos(y+rng.uniform(-.00019,.00019),z+rng.uniform(-.00019,.00019),.00086))
        for p,q in zip(points,points[1:]):
            if (V(q)-V(p)).length>.00018:m.rod(p,q,width*rng.uniform(.74,1.26),c,5)
    def loop(y,z,r,k=1.,c='Ink',w=.00041):
        t0=rng.uniform(-.32,.312)
        pen([(y+r*(cos(t+t0)+.036*sin(3.*t)),z+r*k*(sin(t+t0)+.027*cos(5.*t))) for t in angles(47)]+[(y+r*cos(t0),z+r*k*sin(t0))],w,c)
    loop(.038,.004,.037,.924,'Sienna',.00077)
    loop(.039,.003,.038,.923,'Sienna',.00037)
    loop(-.047,-.01,.021,.994,'Ink',.00071)
    loop(.056,-.006,.007,.518,'Sienna')
    for i in range(6):
        z=-.022+i*.009861;span=sqrt(max(0.,.036**2-(z-.004)**2))
        pen([(.038+span*(j/8-1),z+.001091*cos(j*.72+i)+.003*(j/8-1)) for j in range(17)],.00058 if i%3 else .001041,'Sienna')
    pen([(-.063,-.004),(-.056,-.001),(-.054,.007),(-.046,.008),(-.045,.001),(-.041,-.001),(-.048,-.004),(-.041,-.011),(-.048,-.013),(-.053,-.028)],.00071)
    pen([(-.037,.003),(-.031,-.004),(-.038,-.009),(-.035,-.016),(-.029,-.018)],.000711)
    pen([(-.045,.017),(-.03,.024),(-.009,.031),(.003,.031)],.00046)
    pen([(-.002,.034),(.003,.031),(-.003,.028)],.00049)
    for y,z in ((-.078,.029),(-.015,-.024),(.084,.021),(-.028,.042),(.076,-.029)):
        pen([(y-.002,z),(y+.002,z)],.000437)
        pen([(y,z-.003),(y,z+.003)],.000437)
    for s in both():
        for d in both():
            edge=.091*s
            v=.046*d
            pen([(edge-.007*s,v),(edge,v),(edge,v-.009*d)],.000571)
    a.one('Memo',m,paper,movable=True)

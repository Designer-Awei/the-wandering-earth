"""High-altitude logistics port. Metres, positive Z is up the lift cable.
This is the long-lens district outside the playable car, attached to its vertical travel datum.
"""
from atelier import *
PORT=(480.,173.,-42.8)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sector(m,r,z,w,h,name,angle=pi/6,gap=.003):
    m.ring((0,0,z),r-w*.5,r+w*.5,h,name,17,-angle+gap,angle-gap)
def circle_frame(a):
    """Six support sectors. Suspended tramway and external inspection traverses."""
    m=Mesh()
    for radius,width,z,depth,mat in [(53.32,1.53,-1.04,.43,'Petrol'),(47.27,2.53,-1.,.57,'Iron'),(42.56,1.19,.62,.47,'Satin'),(45.6,7.45,.1,1.02,'Slate'),
                                      (52.5,.83,.96,.64,'Petrol'),(51.14,.66,-2.17,.3,'Iron'),(48.91,.76,-2.26,.37,'Satin'),(46.42,2.91,-3.71,.71,'Etched'),
                                      (45.26,.571,-4.89,.371,'Titan'),(43.12,.78,-2.7,.35,'Iron'),(52.473,.63,-3.691,.247,'Slate'),(42.434,.369,1.246,.126,'Safety')]:
        sector(m,radius,z,width,depth,mat,gap=.0001)
    for i in range(18):
        ang=(i-8.5)*pi/54
        with m.at(rot(ang)):
            for x in (43.2,48.4,52.34):
                m.rod((x,0,-3.84),(x,0,1.33),.12,'Iron',8)
                m.beam((x,0,-2.97),(x-.263,2.69,.391),.191,.19,'Satin')
            m.box((47.329,0,-1.35),(10.513,.281,1.39),'Recess')
            m.rod((44.,0,-3.393),(53.,0,.82),.142,'Iron',8)
            m.box((52.012,0,1.641),(.18,.23,1.432),'Titan')
            m.rod((52.012,-1.54,2.24),(52.012,1.54,2.24),.074,'Satin',7)
            m.box((46.344,.011,1.061),(5.971,2.542,.942),'Etched' if i%5 else 'Soot')
            if i%3==0:
                m.box((53.159,0,.19),(.541,1.095,1.89),'Carmine')
                m.box((53.461,0,.491),(.081,.322,.281),'Tube')
            for j in range(3):
                m.box((50.52+j*.431,0,-1.676),(.271,2.448,1.13),'Titan')
    for s in both():
        with m.at(rot(.35*s)):
            m.box((41.76,0,-.986),(8.2,1.4,2.3),'Petrol')
            m.rod((38.,0,1.18),(38.,0,6.48),.278,'Titan',9)
            m.rod((38.,0,6.21),(43.,0,.91),.182,'Iron',8)
            m.box((47.193,0,2.261),(4.721,3.61,2.21),'Ceramic')
            m.box((47.331,0,3.478),(5.142,3.79,.424),'Satin')
            m.box((49.651,0,2.677),(.135,3.441,.677),'BlackGlass')
            for j in range(4):
                m.box((47.24,-1.197+.814*j,3.753),(4.24,.677,.149),'Iron')
    a.part('TorusDeck',m)
    m=Mesh()
    # The inner latticeway is asymmetric so the corners read at a distance.
    for j in range(3):
        z=-2.4+j*1.84
        sector(m,18.61,z,.58,.31,'Petrol')
        sector(m,22.43,z,.77,.37,'Titan')
    for i in range(12):
        with m.at(rot((i-5.5)*pi/36)):
            m.box((20.47,0,.319),(4.889,1.557,.499),'Slate')
            m.box((20.47,0,-1.062),(4.417,.131,2.45),'Soot')
            m.rod((22.421,-.881,-2.4),(22.421,.882,1.44),.087,'Etched',6)
            for s in both():
                m.rod((18.531,s*.261,-2.4),(18.531,s*.261,1.44),.079,'Titan',7)
    for s in both():
        y=2.41*s
        m.beam((20.7,y,0.),(46.,y,0.),.451,.771,'Iron')
        m.beam((20.7,y,-2.1),(46.,y,-2.97),.361,.521,'Titan')
        for j in range(7):
            x=20.7+j*3.61
            m.rod((x,y,0),(x+3.61,y,-2.6),.116,'Petrol',7)
            m.rod((x,y,-2.37),(x,y,1.46),.133,'Titan',7)
        m.rod((20.7,y,1.316),(46.,y,1.316),.079,'Satin',7)
    m.box((33.05,0,.433),(23.97,4.83,.24),'Soot')
    a.part('Skywalk',m)
def carrier(a):
    # Cantilevered work decks, paired sheaves and guide-shoe frame.
    m=Mesh()
    for sign in both():
        y=sign*4.23
        m.chamfer((1.88,y,.764),(21.3,2.711,3.86),.77,'Slate')
        m.chamfer((4.35,y,-1.86),(16.83,2.99,2.193),.86,'Etched')
        m.rod((-8.77,y,4.117),(14.6,y,4.117),.407,'Satin',12)
        for j in range(4):
            x=-7.66+j*5.49
            m.rod((x,y,4.21),(x+2.71,y,.18),.281,'Etched',9)
            m.rod((x+2.63,y,.183),(x+5.37,y,4.21),.334,'Soot',9)
        for j in range(7):
            m.box((1.076+1.62*j,y,2.779),(.972,3.118,.471),'Petrol')
        for j in range(3):
            x=3.1+j*3.21
            m.cyl((x,y,-2.73),1.351,3.813,'Iron',24,'Y')
            m.cyl((x,y,-2.73),1.183,4.24,'Titan',24,'Y')
            m.cyl((x,y,-2.73),.861,4.37,'Soot',20,'Y')
            m.cyl((x,y,-2.73),.451,4.64,'Safety',18,'Y')
        for j in range(3):
            x=-3.96+j*3.97
            m.chamfer((x,y,4.011),(3.611,2.731,2.74),.331,'Etched')
            m.box((x,y,5.67),(3.549,3.024,.759),'Iron')
            m.rod((x-.72,y,-3.091),(x-.72,y,5.281),.249,'Petrol',9)
        for j in range(5):
            z=2.12+.471*j
            m.box((-8.12,y,z),(.641,2.96,.411),'Titan')
    m.chamfer((10.479,0,.273),(7.821,5.271,5.082),1.679,'Recess')
    m.box((12.941,0,2.62),(3.146,5.271,1.433),'Satin')
    m.box((14.517,.11,.87),(.43,5.241,1.199),'BlackGlass')
    for i in range(9):
        m.box((14.663,(i-4)*.581,.79),(.188,.149,1.426),'Satin')
    for d in both():
        m.box((15.14,d*3.18,.722),(.573,.722,1.141),'Safety')
        m.cyl((15.46,d*3.19,.712),.173,.27,'Tube',9,'X')
        m.rod((1.91,d*3.47,-2.37),(1.91,d*3.47,-7.847),.219,'Titan',9)
        m.beam((-9.02,d*5.751,-.42),(1.91,d*3.47,-7.847),.416,.752,'Slate')
        m.beam((1.91,d*3.47,-7.847),(12.399,d*4.16,-1.471),.319,.619,'Recess')
        m.box((1.957,d*3.519,-6.717),(4.341,1.181,1.841),'Etched')
    m.cyl((11.063,-2.071,6.634),.11,9.87,'Iron',8)
    m.cyl((11.063,-2.071,11.641),.164,.39,'Warning',8)
    a.part('ServiceBay',m)
    m=Mesh()
    for i in range(2):
        ang=i*pi*.5
        with m.at(rot(ang)):
            for d in both():
                m.beam((2.441*d,-2.441,-12.),(2.441*d,-2.441,13.5),.479,.774,'Slate')
                m.beam((2.441*d,2.441,-12.),(2.441*d,2.441,13.5),.479,.774,'Titan')
                for j in range(4):
                    z=-12.+6.42*j
                    m.rod((2.441*d,-2.441,z),(2.441*d,2.441,z+6.42),.234,'Iron',8)
                    m.box((2.441*d,.22,z),(.614,5.304,.391),'Etched')
    for z in (-11.62,-8.,-6.,-.03,3.83,9.72,12.21):
        m.chamfer((0,0,z),(6.89,6.4,1.079),.88,'Recess')
        m.ring((0,0,z+.72),1.387,3.741,.654,'Satin',24)
        m.ring((0,0,z-.72),1.411,3.638,.417,'Soot',24)
    a.part('Coupling',m)
def cables(a):
    m=Mesh()
    for i,ang in enumerate(angles(9,.253)):
        rad=50.6 if i%2 else 49.71
        with m.at(rot(ang)):
            m.cyl((rad,0,0),1.03 if i%3 else 1.36,3854.,'Iron',14)
            for j in range(4):
                off=(-2.31,-1.25,1.27,2.36)[j]
                m.cyl((rad+.218,off,0),.184 if j in (0,3) else .336,3854.,'Titan' if j%2 else 'Petrol',8)
            # Clamps ride the moving height datum from interchange.strands.
    for i,ang in enumerate(angles(12,-.01)):
        r=29.64 if i%3 else 16.13
        m.cyl(circle(r,ang),.614 if i%4 else 1.283,3849.,'Petrol',10)
        m.cyl(circle(r+1.959,ang),.298,3849.,'Etched',8)
    # Lateral wind stays: fanned, rather than parallel, to ground level.
    for i,ang in enumerate(angles(15,.04)):
        skew=(.5+.5*sin(i*7.61))*4.
        m.rod(circle(64.+skew,ang,-1501.),circle(56.,ang,1609.),.207 if i%3 else .344,'Soot',7)
    a.part('Suspension',m)
def emit(a,key,t=I,who=None,parent=None,zone='LiftPort',sh=True):
    return a.instance(key,t,who,parent,movable=True,sample=True,zone=zone,shade=sh)
def shore(a):
    circle_frame(a);carrier(a);cables(a)
    emit(a,'Suspension',tr(PORT))
    for z,k in [(0.,0),(94.,1),(238.,2),(411.,3)]:
        for i,ang in enumerate(angles(6,pi/6)):
            q=tr(add(PORT,(0,0,z)))@rot(ang)
            emit(a,'Skywalk',q,f'Foot_{k}_{i}')
            if not k or i%3:
                emit(a,'TorusDeck',q,f'Torus_{k}_{i}')
            if k in (0,1,2) and i not in (1,5):
                emit(a,'ServiceBay',q@tr((55.,0,1.23)),f'Haul_{k}_{i}')
    for i,ang in enumerate(angles(9,.253)):
        emit(a,'Coupling',tr(PORT)@rot(ang)@tr((50.,0,1.23)),f'Link_{i}')
        if i%3==0:
            emit(a,'Coupling',tr(PORT)@rot(ang)@tr((50.,0,93.)),f'UpperLink_{i}')
    flight(a)
def stacks(a):
    # Tapered suspension pylons and stepped process decks, at industrial scale.
    m=Mesh()
    rng=random.Random(51182)
    for sign in both():
        for x,y,w,z,c in [(0.,23.,19.,82.,'Satin'),(-4.,13.7,14.,87.,'Titan'),(-2.,7.,10.,79.,'Recess')]:
            m.chamfer((x,sign*y,z-61.),(w*1.39,13.9,123.),2.13,c)
        m.chamfer((-2.,17.86*sign,77.),(19.4,14.,23.),3.41,'Iron')
        m.chamfer((-2.,18.2*sign,91.17),(17.211,14.981,7.41),2.68,'Etched')
        for i in range(5):
            y=sign*(11.3+i*3.14)
            m.box((-.712,y,95.41),(17.34,2.162,1.324),'Satin')
            m.chamfer((-14.9,y,44.291),(7.,2.871,83.94),.62,'Soot' if i%2 else 'Slate')
            m.cyl((-18.17,y,47.18),.711,80.55,'Titan',9)
            m.cyl((-18.17,y,84.41),.938,8.612,'Ceramic',10)
        for i in range(7):
            x=(i-3)*3.47
            m.chamfer((x,sign*29.631,36.17),(2.91,5.691,96.31),.614,'Titan' if i%2 else 'Iron')
            x+=(.21 if i%2 else -1.)
            m.cyl((x,sign*32.17,39.476),.771,92.07,'Etched',9)
            for k in range(9):
                m.cyl((x,sign*32.17,3.41+9.412*k),1.04,.94,'Ceramic',8)
        for i in range(11):
            z=8.*i-1.05
            m.chamfer((-3.611,18.491*sign,z),(32.,25.84,1.186),2.,'Petrol' if i%3==2 else 'Ceramic')
            m.chamfer((-3.619,18.712*sign,z+.945),(32.379,26.17,.511),2.139,'Satin')
            m.box((-20.12,24.341*sign,z+2.481),(.732,9.231,2.817),'Etched')
            if i%3:
                m.box((-21.378,24.*sign,z+2.793),(2.373,7.93,3.927),'Iron')
                for j in range(6):
                    m.box((-22.49,sign*(21.1+j*1.086),z+3.912),(.221,.961,.471),'BlackGlass' if rng.random()<.871 else 'Tube')
        for i in range(4):
            z=21.22*i
            m.rod((-7.,sign*33.,z),(-13.,sign*36.,z+19.),.672,'Titan',8)
            m.beam((-13.,sign*36.,z),(6.,sign*34.,z+19.),1.14,2.03,'Etched')
        y=sign*10.12
        m.cyl((4.923,y,101.),.273,14.79,'Petrol',8)
        m.cyl((4.923,y,109.14),.42,.48,'Warning',8)
    for i in range(18):
        x=rng.uniform(-11.,9.);y=rng.choice((-1,1))*rng.uniform(11.,26.)
        z=rng.uniform(2.7,6.31)
        m.chamfer((x,y,92.+z*.49),(rng.uniform(1.9,4.2),2.7,z),.37,rng.choice(['Etched','Petrol','Slate']))
    for j in range(3):
        m.chamfer((-.81,-1.317,78.-j*26.38),(9.41,31.1,6.871),1.93,'Iron')
        m.chamfer((-.761,-1.358,81.6-j*26.38),(12.12,31.,1.17),1.81,'Satin')
        for k in range(4):m.cyl((-5.116,0,77.+k*.891-j*26.38),.417,24.01,'Etched',10,'Y')
    a.part('LiftHouse',m)
    m=Mesh()
    # Articulated freight handling booms with triangular lattice cross section.
    for s in both():
        y=5.18*s
        m.beam((0,y,-2.4),(-72.,y,-2.4),.91,1.28,'Petrol')
        m.beam((1.87,y,6.7),(-70.,y,5.7),.72,1.071,'Satin')
        for j in range(9):
            x=-8.*j
            m.rod((x,y,6.19),(x-7.97,y,-2.21),.317,'Ceramic',8)
            m.rod((x,y,-2.21),(x-7.97,y,6.17),.26,'Iron',8)
            m.box((x-7.62,y,1.64),(.861,1.34,8.167),'Etched')
            for d in both():
                m.rod((x,y,-2.21),(x-7.97,-y,6.103*d),.193,'Titan',7)
        m.cyl((-67.31,y,1.09),4.78,3.17,'Petrol',24,'Y')
        m.cyl((-67.31,y,1.11),3.99,3.711,'Satin',24,'Y')
        m.cyl((-67.31,y,1.11),2.76,4.112,'Iron',22,'Y')
        m.cyl((-67.31,y,1.09),1.98,4.817,'Ceramic',15,'Y')
        m.rod((-67.68,y,.79),(-18.07,y,33.39),.227,'Soot',7)
        m.rod((-67.68,y,.79),(8.,y,40.26),.173,'Iron',7)
        m.rod((-67.68,y,1.09),(-67.68,y,-34.672),.228,'Recess',7)
        m.rod((-18.07,y,33.39),(1.39,y,-1.98),.81,'Iron',9)
        m.rod((-18.07,y,33.39),(-36.76,y,4.89),.491,'Titan',8)
        m.rod((-18.07,y,33.39),(8.,y,40.26),.216,'Soot',8)
        m.rod((8.,y,40.26),(5.377,y,.1),.721,'Petrol',8)
        m.rod((8.,y,40.26),(-18.413,y,4.21),.393,'Etched',8)
        for j in range(3):
            m.box((8.,y,39.2-j*2.792),(1.46,1.23,1.4),'Carmine')
        m.cyl((8.,y,40.86),.293,.781,'Warning',9)
    m.chamfer((-27.,0,1.),(34.64,8.476,7.66),1.12,'Slate')
    m.chamfer((-67.69,0,-35.69),(7.75,12.71,3.782),1.3,'Safety')
    for j in range(14):
        m.box((-4.42-j*4.37,0,5.21),(3.841,9.497,.689),'Etched')
    a.part('Outreach',m)
def launch_port(a):
    stacks(a)
    m=Mesh()
    rng=random.Random(77653)
    m.chamfer((.0,.0,-26.),(144.,148.,48.),11.,'Iron')
    for j in range(8):
        m.chamfer((0,0,-.91-j*3.181),(152.-j*.27,151.3-j*.27,1.06),8.,'Etched' if j%2 else 'Soot')
        for s in both():
            for k in range(4):
                x=-43.+34.1*k
                m.box((x,s*72.,-5.-j*3.232),(17.42,13.5,1.847),'Ceramic')
                m.box((s*72.,x,-5.-j*3.232),(14.41,17.31,1.82),'Satin')
    for sign in both():
        for j in range(13):
            x=-62.+j*10.3
            m.chamfer((x,sign*49.,1.83),(9.9,24.,4.98),1.61,'Slate' if j%2 else 'Satin')
            for i in range(3):m.box((x-2.746+i*2.88,sign*49.,4.494),(1.68,23.7,1.341),'Iron')
        m.box((-51.7,25.31*sign,1.11),(36.044,16.411,4.741),'Etched')
        for j in range(9):
            y=sign*(17.21+j*1.744)
            m.box((-54.711,y,3.68),(42.37,1.66,1.741),'Ceramic')
            m.box((-54.811,y,4.612),(40.41,1.364,.279),'Satin')
        for i in range(18):
            x=-70.+7.88*i
            h=rng.uniform(4.87,26.7)
            m.chamfer((x,sign*67.,h*.5),(7.421,9.663,h),.966,'Titan' if i%3 else 'Soot')
            m.chamfer((x,sign*67.,h+.99),(7.791,9.57,1.734),.73,'Satin')
            m.cyl((x-1.79,sign*64.39,h+2.15),1.28,3.73,'Petrol',9)
            m.cyl((x+1.93,sign*68.13,h+2.05),1.62,3.17,'Slate',10)
    for j in range(13):
        m.box((-16.5,-12.+j*2.04,-.381),(104.,1.134,2.137),'Slate' if j%2 else 'Iron')
    a.part('Mooring',m)
    # Foundations are world-height independent. Each pedestal reaches the sea floor.
    m=Mesh()
    for side in both():
        for rank in both():
            x=45.*side;y=47.41*rank
            m.chamfer((x,y,.475),(24.4,23.19,1.049),4.21,'Iron')
            m.chamfer((x,y,.479),(27.,26.,.053),2.75,'Recess')
            m.chamfer((x,y,.821),(28.,27.19,.114),3.56,'Slate')
            m.box((x+11.17*side,y,.51),(5.87,12.73,.903),'Petrol')
            m.cyl((x,y,.094),21.12,.18,'Ceramic',12,r2=16.2)
            m.cyl((x,y,.679),19.172,.129,'Petrol',14)
            m.cyl((x,y,.679),19.488,.024,'Etched',14)
            for j in range(5):
                m.cyl((x-14.*side,y-8.+4.*j,.486),1.351,1.004,'Iron' if j%2 else 'Ceramic',7)
            if side>0:m.box((0.,y,.522),(94.,11.,.052),'Iron')
    a.part('Pier',m)
    # Varied tide heights and divergent pier angles leave channels under the lifts.
    for i,(p,theta,sx,sy,sz) in enumerate([
            ((624.,-322.,-18.),-.143,.71,.69,.51),((852.,-393.,6.),.19,.841,.828,.674),
            ((1132.,-311.,-25.),.58,.549,.726,.438),((1226.,-602.,18.),.22,1.133,.982,1.347),
            ((546.,-448.,-29.),.61,.591,.692,.539),((944.,-283.,-12.),-.191,.443,.676,.483),
            ((1317.,-414.,-31.),-.37,.424,.63,.796),((1586.,-581.,-8.),.32,1.11,1.269,.632),
            ((817.,-687.,23.),.174,.798,.728,1.136),((1452.,-221.,-34.),.373,.43,.464,.376)]):
        f=tf(p,rz=theta)@Matrix.Diagonal((sx,sy,sz,1.))
        emit(a,'Mooring',f,f'Crown_{i}')
        top=p[2]-sz*19.
        emit(a,'Pier',tf((p[0],p[1],-76.),rz=theta)@Matrix.Diagonal((sx,sy,76.+top,1.)),f'Pier_{i}')
        emit(a,'LiftHouse',f@tr((17.,0.,6.33)),f'Rack_{i}')
        if i%2==0:
            for j in both():
                emit(a,'Outreach',f@tf((7.31,j*23.96,48.),ry=.189,rz=j*.291),f'Boom_{i}_{j}')
        else:
            emit(a,'LiftHouse',f@tr((-43.,15.,0.))@rot(.576)@Matrix.Scale(.764,4),f'Return_{i}')
        if p[2]-sz*48.>-59.:
            emit(a,'Mooring',f@tr((-7.89,0.,-51.))@Matrix.Diagonal((1.086,1.067,1.206,1.)),f'Floor_{i}')
    m=Mesh()
    # Basalt breakwater and streets; keep the fine highlights to occasional lamps.
    palette('HarborStone','313134',.067,.831,ice=0.,wear=.05)
    palette('SeaWall','525253',.09,.789,ice=0.,wear=.08)
    palette('WetYard','403d39',.172,.591,ice=0.,wear=.112)
    m.chamfer((1356.,-1147.,-81.),(2296.,1719.,42.),86.,'WetYard')
    for j in range(12):
        with m.at(tr((1793.,-1221.,367.))@rot(-.11)):
            y=-789.+137.*j
            x=0.
            for t in range(3):
                m.box((0,y+8.*t,-409.),(3796.,5.63,7.425),'Iron' if t==0 else 'Satin')
            for k in range(19):
                x=-691.+152.*k
                h=rng.uniform(6.,35.)
                m.box((x,y,-417.),(9.,32.,27.),'Petrol')
                for n in range(rng.randint(4,9)):
                    pt=(x+rng.uniform(-51.,51.),y+rng.uniform(35.,178.),-426.+h*.5)
                    size=(rng.uniform(9.,52.),rng.uniform(12.,36.),h)
                    m.box(pt,size,rng.choice(['HarborStone','Iron','HarborStone','WetYard','SeaWall']))
                    if rng.random()<.6:
                        m.box(add(pt,(0.,0.,h*.573)),(size[0]*.91,size[1]*.94,h*.157),'WetYard')
                        if rng.random()<.46:
                            m.box(add(pt,(size[0]*.13,0.,h*.671)),(size[0]*.461,size[1]*.714,h*.128),'HarborStone')
                    if rng.random()<.18:
                        m.box(add(pt,(0.,size[1]*.5,h*.253)),(size[0]*.69,1.61,.43),'Tube')
                    h=rng.uniform(4.23,54.)
    a.part('District',m)
    emit(a,'District')
def flight(a):
    # A high-altitude survey shuttle, swept lifting body, two crew windows.
    m=Mesh()
    profile=[(0.,-9.27),(.951,-9.27),(1.364,-8.57),(1.67,-5.6),(1.731,-3.13),(1.529,.71),(1.124,4.),(.964,5.4),(.68,7.5),(.067,10.884),(.01,11.02)]
    m.lathe(profile,'Satin',31,closed=False)
    for i in range(8):
        m.ring((0,0,1.79+.37*i),1.031,1.429-i*.045,.063,'Etched',24)
    m.ball((-1.,0.,4.681),(.718,.851,2.319),'BlackGlass',19,11)
    m.ball((-.711,0.,6.417),(.447,.724,1.27),'BlackGlass',19,11)
    m.cyl((0,0,10.927),.05,2.21,'Titan',8)
    from cloudrunner import fair_wing,systems
    systems(m)
    for s in both():
        fair_wing(m,s)
        m.cyl((0,1.679*s,-3.672),.892,8.337,'Iron',22,r2=.647)
        m.cyl((0,1.687*s,-7.618),1.014,1.241,'Soot',24)
        m.cyl((0,1.688*s,-8.83),.856,1.41,'Ceramic',22,r2=.946)
        m.cyl((0,1.688*s,-9.557),.731,.161,'Tube',20)
        m.rod((0,1.679*s,.1),(0.,1.148*s,3.11),.614,'Etched',19,.178)
        m.rod((.346,6.78*s,-7.729),(2.169,6.935*s,-5.54),.141,'Etched',8)
        m.rod((.971,1.788*s,-7.633),(2.729,2.264*s,-8.299),.129,'Etched',7)
        m.rod((.318,6.86*s,-7.919),(.123,6.87*s,-5.786),.247,'Titan',12)
        for j in range(4):
            m.ring((0,1.67*s,-6.74+.391*j),.828,.937,.062,'Titan',15)
        with m.at(tf((.74,1.68*s,-6.17),rz=s*.251)):
            m.box((1.491,0,0),(2.811,.19,4.1),'Etched')
            m.beam((.11,0,5.713),(2.851,0,2.13),.389,.311,'Satin')
            m.beam((.11,0,3.732),(2.677,0,1.621),.294,.291,'Iron')
    for i in range(3):
        m.cyl((.431,.641*(i-1),-9.167),.271,.31,'Recess',14)
    # Segmented high-temperature skirts and a recessed annular core.
    palette('ScoutThroat','d5eaff',.0,.22,18.7)
    for side in both():
        with m.at(tr((0.,1.688*side,-9.54))):
            m.ring(ZERO,.68,.991,.256,'Inconel',36)
            m.cyl((0.,0.,-.185),.707,.067,'ScoutThroat',36)
            m.ring((0.,0.,-.383),.799,.85,.04,'DriveGold',36)
            for j,ang in enumerate(angles(18)):
                m.lathe([(.722,-.729),(.813,-.729),(.97,.11),(.838,.113)],'Oxidized' if j%3 else 'CowlSteel',
                        2,ang,ang+tau/18.*.928)
                m.rod(circle(.983,ang,.41),circle(.887,ang,-.407),.043,'Inconel',7)
    a.part('Surveyor',m)
    emit(a,'Surveyor',tf((204.6,32.4,-34.62),ry=.028,rz=-.127)@Matrix.Scale(1.624,4),'Surveyor')
    from math import exp
    palette('Condensate','f3cf92',0,.38,1,shader='Fibre',scalar=dict(Power=5.34,Diffuse=.278,Trace=0.))
    palette('Streamers','fff5d5',0,.38,1,shader='Fibre',scalar=dict(Power=1.28,Diffuse=.119,Trace=0.))
    # Circular sections, densely spaced at the nozzle. U is age, V azimuth.
    # The UE vertex stage lays the plume along the past path of this ship.
    m=Mesh()
    for side in both():
        for core,mat in ((True,'Condensate'),(False,'Streamers')):
            verts=[];faces=[];uv=[]
            n,steps=(24,106) if core else (14,79)
            for j in range(steps+1):
                t=(j/steps)**1.45
                h=(-9.761 if core else -8.18)-190.*t
                r=(.746+5.71*t**1.06+.138*sin(187.*t)*exp(-13.*t)) if core else .16+1.733*t**.9
                x=0. if core else .548
                y=side*(1.688 if core else 7.89)
                for i,ang in enumerate(angles(n)):
                    verts.append((x+r*cos(ang),y+r*sin(ang),h))
                    if not j:continue
                    ia=j*n+i;ib=j*n+(i+1)%n
                    v0=i/n;v1=(i+1)/n
                    t0=((j-1)/steps)**1.45
                    faces.append((ia-n,ia,ib,ib-n))
                    uv.append([(t0,v0),(t,v0),(t,v1),(t0,v1)])
            m.add(verts,faces,mat,uv,True)
    a.part('Vortices',m)
    emit(a,'Vortices',I,'Streamers','Surveyor',sh=False)

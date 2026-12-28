"""The visible upper half of the traveller in the exterior cameras.
Bench coordinates are shared with the suit, gimbal, yoke and gloves.
"""
from travelsuit import tailoring
from passengerkit import *

def jacket():
    m=Mesh()
    tailoring(m,[(0.,-.031,.114,.152,.121),(0.,-.049,.241,.173,.139),
                 (0.,-.069,.33,.18,.137),(0.,-.071,.418,.199,.15),
                 (0.,-.058,.525,.208,.144),(0.,-.046,.593,.215,.119),
                 (0.,-.043,.64,.179,.103),(0.,-.054,.653,.088,.063)],
              'SuitShell',.742,46,6,.0061,(.01,3.19,4.21,5.244))
    for s in both():
        # Bent upper sleeve under the yoke. The forearms and gloves remain
        # the same rigidly tracked pieces as in the first-person view.
        tailoring(m,[(s*.139,-.039,.571,.101,.103),(s*.197,-.043,.551,.091,.101),
                      (s*.253,-.031,.507,.08,.079),(s*.282,-.009,.449,.079,.072),
                      (s*.308,.012,.364,.078,.075),(s*.317,.018,.334,.077,.074)],
                  'SuitShell',1.47+s*.39,34,6,.0048,(.075,3.01))
        with m.at(tf((s*.259,-.018,.486),ry=-s*.379)):
            cushion(m,(s*.052,0.,.0),(.039,.083,.073),'SuitTape',.625,30,14,.00131)
            m.cyl((s*.084,0.,.012),.044,.013,'FlightMetal',32,'X')
            m.cyl((s*.092,0.,.012),.037,.005,'GripPaint',32,'X')
            m.cyl((s*.095,0.,.012),.029,.005,'CapSeal',32,'X')
            for i in range(3):m.box((s*.099,0.,.021-i*.009),(.003,.034,.004),'Satin')
        strip(m,[(s*.126,.024,.653),(s*.131,-.111,.648),(s*.116,-.181,.583),
                 (s*.102,-.215,.498),(s*.093,-.22,.357),(s*.121,-.206,.245)],
              X,.052,.008,'StrapDark','Backpad')
        with m.at(tf((s*.107,-.213,.509),rx=-.163)):
            m.chamfer((0.,0.,0.),(.069,.017,.061),.007,'Etched')
            m.box((0.,-.011,0.),(.052,.009,.044),'CapSeal')
            m.cyl((0.,-.016,0.),.007,.061,'Inconel',8,'X')
        line=spline([(s*.106,-.124,.682),(s*.131,-.195,.628),
                     (s*.137,-.237,.533),(s*.203,-.191,.41),(s*.173,-.092,.281)],11)
        m.tube(line,.013,'Petrol',12)
        for i in range(2,len(line)-2):
            m.rod(line[i],line[i].lerp(line[i+1],.355),.014,'Titan' if i>36 else 'Slate',10)
    m.chamfer((0.,-.217,.411),(.171,.052,.127),.013,'Petrol')
    m.box((0.,-.245,.41),(.146,.011,.106),'Baffle')
    for i in range(3):
        m.box((-.046+i*.037,-.254,.393),(.027,.009,.015),'BoardLed' if i==2 else 'Satin')
    decal(m,30,(0.,-.257,.432),.128,'Y',1,lit=True)
    for z,r,h,c in ((.623,.16,.043,'SuitTape'),(.649,.153,.013,'Titan'),
                    (.667,.135,.023,'CapSeal'),(.683,.141,.013,'GripPaint'),
                    (.691,.149,.009,'Inconel'),(.718,.115,.054,'SuitTape')):
        m.cyl((0.,-.074,z),r,h,c,44)
    return m

def dome(m,offset,ang,h,mat,bevel=0.,open_top=False):
    # The visor is a cropped, asymmetric ellipsoid. A second nested
    # shell forms the gasket. The two sweeps have a rolled upper edge.
    v=[];f=[]
    rows=22;cols=48
    for k in range(rows+1):
        for j in range(cols+1):
            u=(j/cols*2-1.)
            w=(k/rows*2-1.)
            a=u*ang*(1.-.052*abs(w)**6)
            lat=w*h*(1.-.224*abs(u)**4)-.151*u*u+.057
            r=offset+bevel*(min(1.,(1-abs(w))*12.,(1-abs(u))*18.))
            v.append(((.148+r)*sin(a)*cos(lat),-.018-(.156+r)*cos(a)*cos(lat),(.166+r)*sin(lat)))
            if k and j:
                i=k*(cols+1)+j
                f.append((i-cols-2,i-cols-1,i,i-1))
    m.add(v,f,mat,smooth=True)
    for k in (0,rows):
        m.tube(v[k*(cols+1):(k+1)*(cols+1)],.0032,'Etched' if open_top else 'CapSeal',7)

def helmet():
    m=Mesh()
    cushion(m,(0.,.019,-.003),(.154,.164,.168),'RailWhite',.873,52,31,.00091)
    cushion(m,(0.,.017,.002),(.151,.172,.161),'CapSeal',.84,52,28,.00067)
    dome(m,.012,1.366,.829,'CapSeal',.002)
    dome(m,.019,1.283,.741,'Inconel',.0028,True)
    dome(m,.024,1.252,.708,'Baffle',.0018)
    dome(m,.027,1.15,.599,'GoldVisor',.0011)
    for k in range(2):
        # Two separate brow rails wrap over the sun visor.
        points=[]
        for j in range(31):
            u=(j/30*2.-1.)
            a=1.21*u
            lat=.698*(1.-.221*u**4)-.159*u*u+.046+k*.06
            points.append((.174*sin(a)*cos(lat),-.021-.184*cos(a)*cos(lat),.189*sin(lat)))
        m.tube(points,.0082 if k==0 else .0061,'Inconel' if not k else 'GripPaint',9)
    for d in both():
        # Ear seals, communication plugs, side lights and locking jaws.
        for x,z,r,h,c in ((.143,.009,.082,.031,'CapSeal'),(.161,.009,.072,.017,'Primer'),
                     (.17,.009,.059,.009,'Satin'),(.176,.009,.049,.011,'Etched'),
                     (.187,.009,.033,.013,'Petrol'),(.193,.009,.021,.009,'TankAlloy')):
            m.cyl((x*d,.015,z),r,h,c,28,'X')
        for a in angles(8):
            sockethead(m,(.169*d,.015+.067*sin(a),.009+.067*cos(a)),.0034,'NickelScrew','X',d)
        for j in range(5):
            with m.at(tf((.128*d,.083,.015-.012*j),ry=.094,rz=.269*d)):
                m.box((0.,0.,0.),(.014,.047,.008),'Iron')
        m.beam((.137*d,.014,.033),(.091*d,-.021,.137),.029,.027,'Drywall')
        m.chamfer((.135*d,-.045,.084),(.048,.077,.031),.01,'Petrol')
        m.chamfer((.136*d,-.084,.084),(.038,.005,.009),.003,'CabinLed')
        m.rod((.138*d,.022,-.032),(.103*d,-.097,-.091),.022,'RailWhite',12)
        for j in range(3):
            m.box((.136*d,-.059+j*.013,.103),(.027,.006,.004),'Etched')
    cushion(m,(0.,-.122,-.106),(.105,.047,.049),'Petrol',.58,34,16,.00097)
    for i in both():
        m.box((.055*i,-.162,-.117),(.041,.008,.017),'GripPaint')
    for j in range(6):
        m.box((.009*(j-2.5),-.169,-.108),(.005,.007,.036),'Etched')
    return m

def portrait(a):
    palette('GoldVisor','382b1d',.86,.141,wear=.041,shader='PressureVisor',
            maps={'Dirt':'T_SH_Wear.png'})
    palette('TankAlloy','818488',.571,.317,wear=.317)
    a.one('PressureCoat',jacket(),I,.0011,1,movable=True,parent='Seat_07A',zone='Rider',collide=False)
    a.one('Helmet07A',helmet(),tf((0.,-.086,.853),rz=1.162),.0008,1,movable=True,parent='Seat_07A',zone='Rider',collide=False)

"""B4 orbital maintenance tender. Two photovoltaic wings, pressure drum and
a pressurised utility pallet. The player stays on the original seat and line.
Dimensions are in metres. +X follows the vehicle's service axis.
"""
from flightkit import *
from orbwork import cushion as blanket,spar
from pilgrim import emit
from passengerkit import decal
from lift_path import service_run

def crew_drum(m):
    # Turn a multilayer conical airlock and docking skirt along the X axis.
    with m.at(rot(pi*.5,'Y')):
        m.lathe([(.03,-7.774),(.861,-7.774),(1.124,-7.66),(1.248,-7.23),
                 (1.547,-6.785),(2.002,-6.051),(2.214,-5.609),(2.29,-4.727),
                 (2.37,-3.021),(2.456,-2.883),(2.456,.303),(2.301,.639),
                 (2.04,.764),(1.84,1.13),(.06,1.13)],'Beta',52,closed=False)
        for z,r,h,c in ((-7.867,1.084,.212,'Tungsten'),(-7.704,1.162,.093,'Heatpipe'),
                (-7.16,1.383,.211,'Kapton'),(-6.833,1.583,.139,'Tungsten'),(-6.69,1.661,.083,'Copper'),
                (-5.771,2.241,.187,'Invar'),(-5.568,2.283,.171,'Binder'),
                (-4.961,2.354,.094,'Heatpipe'),(-3.018,2.452,.143,'Flax'),
                (-2.798,2.566,.194,'Tungsten'),(-2.602,2.523,.116,'Invar'),
                (-.071,2.497,.129,'Tungsten'),(.347,2.553,.184,'Heatpipe'),(.62,2.483,.353,'Mylar')):
            m.ring((0,0,z),r-.153,r,h,c,46)
        for j,phi in enumerate(angles(18,pi/18)):
            with m.at(rot(phi)):
                c='FrostWhite' if j%4 else 'Slate'
                for i in range(2):
                    dz=-1.914+i*1.21
                    m.box((2.434,0.,dz),(.126,.823,1.171),c if j not in (3,11) else 'Invar')
                    if j%5==1:
                        m.box((2.521,0.,dz),(.127,.446,1.101),'Tungsten')
                        for k in range(7):
                            m.box((2.622,0.,dz+.115*(k-3)),(.081,.399,.051),'Invar')
                    else:
                        blanket(m,(2.516,.0,dz),(0,.757,0),(0,0,1.1),.047,'Beta' if j not in (3,11) else 'Kapton',9,11,j+i*.21)
                m.rod((2.42,.438,-2.677),(2.487,.437,-.137),.038,'Heatpipe',7)
                m.cyl((1.008,0.,-8.017),.062,.146,'Invar',8)
                if j%2==0:
                    m.box((2.231,0.,-4.46),(.251,.811,1.418),'Tungsten')
                    m.box((2.358,0.,-4.433),(.128,.787,1.246),'Invar')
                    m.box((2.417,0.,-4.547),(.117,.631,.784),'BlackGlass')
                    m.box((2.448,0.,-3.984),(.078,.529,.106),'CabinLed' if j in (2,8,14) else 'FrostWhite')
                else:
                    m.rod((2.382,0.,-3.248),(2.301,0.,-4.814),.069,'Copper',10)
    # A recessed service docking cone, eight guidance lights, independent latches.
    m.cyl((-7.934,0.,0.),.941,.079,'Baffle',42,'X')
    m.cyl((-8.011,0.,0.),.719,.143,'Invar',38,'X')
    m.cyl((-8.093,0.,0.),.658,.086,'Mylar',36,'X')
    for i,phi in enumerate(angles(8,pi/8)):
        with m.at(rot(phi,'X')):
            m.box((-8.159,.831,0.),(.186,.219,.199),'Tungsten')
            m.cyl((-8.247,.842,0.),.061,.046,'CabinLed' if i%2 else 'GripPaint',10,'X')
            m.box((-7.195,1.431,0.),(.48,.216,.558),'Invar' if i%2 else 'Kapton')
    m.box((-8.162,0.,0.),(.126,.977,.38),'Tungsten')
    decal(m,27,(-8.228,0.,.034),.924,'X')
    for d in both():
        m.box((-1.5,2.57*d,0.),(1.87,.17,.738),'Slate')
        decal(m,27,(-1.48,2.66*d,.01),1.766,'Y',-d)

def platform(m):
    # Open aluminium cage aft of the pressure drum. Paired insulated tanks are
    # strapped to the truss with individual saddles and copper return lines.
    m.cyl((3.826,0.,0.),1.703,6.118,'Tungsten',25,'X')
    m.cyl((1.039,0.,0.),2.491,.236,'Mylar',32,'X')
    m.cyl((6.443,0.,0.),2.812,.347,'Invar',32,'X')
    m.cyl((6.656,0.,0.),2.683,.216,'Flax',32,'X')
    for j,phi in enumerate(angles(8)):
        with m.at(rot(phi,'X')):
            y=2.49
            spar(m,(.95,y,0.),(6.54,y,0.),.103,'Invar','FrostWhite',9)
            m.rod((1.13,y,0.),(6.49,y*.707,y*.707),.061,'Heatpipe',8)
            if j%2:
                m.cyl((3.641,2.18,.0),.772,3.191,'Kapton',22,'X')
                for s in both():
                    m.ball((3.641+1.428*s,2.18,0.),(.777,.771,.771),'Kapton',16,11)
                    m.cyl((3.641+.98*s,2.18,0.),.801,.129,'Heatpipe',24,'X')
                m.rod((1.73,2.904,0.),(5.721,2.904,0.),.061,'Copper',9)
            else:
                m.box((5.131,2.228,.0),(2.074,.636,1.563),'Tungsten')
                blanket(m,(5.123,2.558,.0),(-1.977,0.,0.),(0.,0.,1.481),.137,'Beta',12,13,j)
                m.box((5.126,2.761,.187),(1.744,.046,.153),'Binder')
                for s in both():
                    m.box((5.08+s*.756,2.689,-.387),(.261,.146,.132),'Warm')
    for i in range(3):
        m.cyl((6.981+i*.284,0.,0.),1.71-i*.261,.302,'Mylar',24,'X')
    # Steerable communications dish above the service module.
    m.rod((3.84,0.,1.98),(4.71,0.,4.971),.147,'Invar',10)
    spar(m,(5.934,0.,2.121),(4.746,0.,4.733),.089,'FrostWhite','Copper')
    with m.at(tf((4.634,0.,4.716),rx=.467,ry=-.963)):
        m.lathe([(.01,-.111),(.371,-.11),(1.24,.134),(1.863,.44),(1.834,.517),(1.438,.331),(.772,.137),(.01,.046)],'Beta',37)
        m.ring((0.,0.,.502),1.814,1.852,.084,'Heatpipe',36)
        for ph in angles(3):
            m.rod((1.744*cos(ph),1.744*sin(ph),.447),(0.,0.,1.886),.024,'Invar',7)
        m.cyl((0.,0.,1.833),.16,.386,'Kapton',16)
    for x,y in ((-1.816,1.47),(-.794,-1.92),(6.331,.251)):
        m.cyl((x,y,2.938),.052,2.52,'Invar',9)
        m.cyl((x,y,4.224),.107,.178,'Sodium',9)
    # Folded handling boom underneath, parked against its thermal pads.
    for s in both():
        p=[(-1.8,s*1.231,-1.853),(-3.41,s*1.624,-3.517),
           (1.371,s*1.662,-3.161),(3.621,s*1.321,-2.63)]
        for i in range(len(p)-1):
            a,b=p[i:i+2]
            spar(m,a,b,.154,'FrostWhite','Copper',12)
            m.cyl(a,.31,.481,'Tungsten',17,'Y')
            m.cyl((a[0],a[1]+s*.261,a[2]),.242,.069,'Heatpipe',14,'Y')

def solar(m):
    # Rolls of individual photovoltaic blankets with open framing on the back.
    for d in both():
        m.cyl((2.247,2.747*d,0.),.633,2.584,'Invar',19,'Y')
        m.cyl((2.247,3.781*d,0.),.694,.462,'Kapton',22,'Y')
        m.cyl((2.247,4.147*d,0.),.531,.477,'Tungsten',20,'Y')
        with m.at(tf((2.247,4.183*d,0.),ry=-.174,rx=d*.121)):
            for z in (-.286,.286):
                for x in (-.211,.211):
                    m.cyl((x,8.176*d,z),.061,16.45,'Heatpipe',8,'Y')
            for j in range(20):
                a=j*.814
                b=(j+1)*.814
                for k in both():
                    m.rod((.207*k,a*d,.274),(.214*k,b*d,-.274),.043,'Invar',7)
                    m.rod((.207*k,a*d,.274),(-.207*k,b*d,.274),.043,'Invar',7)
                m.box((0.,a*d,0.),(.471,.079,.679),'Tungsten')
            for j in range(5):
                y=d*(1.701+j*3.242)
                for side in both():
                    z=side*2.083
                    # Slight panel-to-panel hinge offsets break the rim glint.
                    with m.at(tf((0.,y,z),ry=(side*.032-.0061*j))):
                        m.box((0.,0.,0.),(.091,3.138,3.253),'Tungsten')
                        for k in both():
                            m.card((.057*k,0.,0.),(0.,3.057*k,0.),(0.,0.,3.172),'Cells')
                            m.box((0.,1.573*k,0.),(.121,.058,3.327),'FrostWhite')
                            m.box((0.,0.,1.63*k),(.143,3.151,.042),'Invar')
                        for v in range(1,4):
                            m.box((-.066,-1.564+v*.782,0.),(.022,.017,3.188),'Copper')
                        for v in range(1,8):
                            m.box((-.069,0.,-1.581+v*.394),(.022,3.087,.016),'Invar')
                    m.cyl((0.,y,side*.351),.073,3.029,'Invar',8,'Y')
            m.box((0.,16.361*d,0.),(.728,.321,.633),'Mylar')
            m.cyl((0.,16.617*d,0.),.139,.274,'PilotRed' if d==1 else 'CabinLed',10,'Y')

def machine(a):
    m=Mesh()
    crew_drum(m)
    platform(m)
    a.part('ServiceDrum',m)
    emit(a,'ServiceDrum',tr(service_run(0.)[0]),'Tending',zone='Vehicle')
    solar_wings=Mesh()
    solar(solar_wings)
    a.part('ServiceWing',solar_wings)
    emit(a,'ServiceWing',I,'ServicePanels','Tending','Vehicle')

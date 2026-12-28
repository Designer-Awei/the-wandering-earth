"""ICE-02. Local X forward, +Y driver left, Z up. Datum matches ICE-01."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from freight import *
GLASS_ANGLE=-math.atan(.44/1.5)
def readout(m,i,p,right,up):
    x=i%2*.5;y=1.-i//2*.5
    m.card(p,right,up,'HaulCab',(x+.002,y-.496,x+.498,y-.004))
def coach():
    palette('HaulCab','ffffff',0.,.46,1.,shader='DriveGlass',maps={'Face':'T_ICE_Instruments_Panel.png','Digits':'T_COR_Numeric_Panel.png'},
            scalar=dict(SpeedKph=0.,SupplyMPa=4.1,RearDistance=70.45,Gain=1.13))
    a=Asset('ICE-02','Vehicles','Cab')
    m=Mesh();g=Mesh()
    m.chamfer((8.344,0,3.337),(4.493,5.69,.328),.34,'Jet')
    for s in both():
        m.chamfer((8.241,s*2.654,3.659),(4.066,.484,.55),.174,'Rescue')
        m.chamfer((8.26,s*2.712,4.02),(4.181,.501,.177),.15,'IcePaint')
    m.chamfer((10.331,0,3.659),(.65,5.518,.55),.26,'Rescue')
    m.chamfer((10.382,0,4.02),(.681,5.584,.177),.29,'IcePaint')
    m.chamfer((8.102,0,5.746),(4.606,6.102,.234),.376,'Graphite')
    m.chamfer((8.055,0,5.909),(4.513,5.991,.123),.316,'Rescue')
    m.chamfer((8.066,0,6.008),(4.244,5.66,.091),.441,'IcePaint')
    m.chamfer((6.218,0,4.651),(.345,5.478,2.275),.123,'Steel')
    # Lower cockpit floor, rear tunnel and thermal lining.
    m.box((8.52,0,3.52),(3.93,5.291,.127),'Rubber')
    m.box((10.048,0,3.911),(.253,5.262,.251),'Graphite')
    # Seat height 3.94, legwells recessed below the outer armour belt.
    m.box((6.426,0,4.76),(.073,1.302,1.61),'Jet')
    m.box((6.479,0,4.75),(.052,1.18,1.465),'Storm')
    m.box((6.523,0,5.332),(.057,1.098,.349),'Smoke')
    atlas(m,3,(6.52,0,4.723),(0,.618,0),(0,0,.309))
    for j in range(13):
        m.box((6.72+j*.246,0,5.603),(.192,4.988,.059),'Steel' if j%3 else 'Jet')
    m.box((10.072,0,5.551),(.359,5.317,.148),'Jet')
    m.box((10.627,0,3.613),(.261,4.742,.636),'Mill')
    m.box((10.802,0,3.622),(.107,4.633,.523),'Mill')
    m.box((10.896,0,3.641),(.047,1.316,.547),'IcePaint')
    atlas(m,0,(10.922,0,3.641),(0,1.281,0),(0,0,.521))
    for s in both():
        # Distinct side air towers and thermal shutters.
        m.chamfer((6.794,2.458*s,4.901),(1.29,.892,2.362),.096,'Graphite')
        m.chamfer((6.821,s*2.598,5.942),(1.427,.818,.342),.078,'White')
        vent(m,(6.837,s*2.919,4.951),.934,1.48,12,'Steel','Jet',rot(s*pi/2))
        m.box((7.548,s*2.715,4.867),(.242,.315,1.65),'IcePaint')
        m.box((7.683,s*2.716,4.867),(.078,.295,1.67),'Jet')
        for j in range(5): m.box((7.523,s*2.89,4.282+j*.262),(.159,.047,.126),'Lead')
        # Armoured diagonal front corners and three sight lines.
        m.beam((10.584,s*2.38,4.017),(10.09,s*2.283,5.725),.205,.169,'Jet')
        m.beam((10.645,s*2.422,4.088),(10.163,s*2.306,5.74),.132,.117,'IcePaint')
        m.beam((10.212,s*2.835,4.03),(9.724,s*2.732,5.726),.121,.121,'Steel')
        m.beam((10.212,s*2.835,4.03),(10.58,s*2.371,4.03),.144,.132,'Jet')
        g.quad([(10.584,s*.066,4.097),(10.584,s*2.395,4.097),(10.144,s*2.301,5.597),(10.144,s*.066,5.597)],'Glass',flip=s<0)
        g.quad([(10.584,s*2.395,4.097),(10.212,s*2.835,4.097),(9.772,s*2.732,5.597),(10.144,s*2.301,5.597)],'Glass',flip=s<0)
        g.quad([(10.212,s*2.835,4.097),(7.671,s*2.835,4.097),(7.671,s*2.732,5.597),(9.772,s*2.732,5.597)],'Glass',flip=s<0)
        m.beam((8.165,s*2.826,4.045),(8.107,s*2.773,5.701),.114,.169,'Graphite')
        m.box((8.819,s*2.873,3.764),(2.335,.099,.576),'Orange')
        m.box((8.093,s*2.938,3.771),(.733,.035,.481),'IcePaint')
        atlas(m,2,(8.093,s*2.959,3.771),(-s*.706,0,0),(0,0,.421))
        hoist(m,(9.355,s*2.971,3.795),.398,.031,'Jet',rot(s*pi/2))
        # Side ladder and step grip.
        for j in range(4):
            m.box((7.834,3.085*s,3.376+.227*j),(.519,.208,.054),'Steel')
            m.box((7.834,3.193*s,3.376+.227*j),(.489,.013,.04),'Ochre')
        for j in both(): m.rod((7.834+j*.251,3.108*s,3.213),(7.834+j*.251,3.108*s,4.138),.029,'Alloy')
        for p in ((9.72,2.552*s,3.891),(9.116,2.503*s,5.556)):
            m.rod(p,(p[0]-.105,p[1],p[2]),.046,'Nickel')
        # Light bar, crash structure, secondary mirror pods.
        m.chamfer((10.31,1.36*s,5.753),(.34,1.875,.272),.055,'Navy')
        for j in range(7):
            m.box((10.488,s*(.575+j*.259),5.742),(.035,.188,.125),'Day' if j<5 else 'Honey')
            m.box((10.441,s*(.575+j*.259),5.628),(.067,.214,.053),'Steel')
        for j in range(3):
            m.box((10.881,s*(1.089+j*.41),3.63),(.055,.362,.331),'Cherry')
            m.box((10.91,s*(1.089+j*.41),3.622),(.021,.152,.324),'White',rot(-.42*s,'X'))
        m.rod((11.043,s*2.71,1.91),(10.861,s*2.637,3.98),.079,'Steel')
        m.rod((10.895,s*2.631,3.882),(10.805,s*2.217,4.085),.079,'Steel')
        m.rod((10.895,s*2.661,3.875),(10.291,s*2.874,3.895),.079,'Steel')
        m.box((10.983,s*2.679,2.97),(.175,.2,.348),'Rescue')
        for z in (4.526,5.028):
            m.rod((9.789,s*2.799,z),(10.015,s*3.118,z),.036,'Lead')
        m.chamfer((10.02,s*3.139,4.812),(.195,.298,.749),.062,'Jet')
        m.box((9.907,s*3.14,4.812),(.044,.269,.681),'Smoke',rot(s*.18))
        m.box((10.126,s*3.151,4.855),(.024,.234,.063),'Warm')
        for z in (4.683,4.967):
            m.rod((10.07,s*2.219,z),(10.321,s*2.193,z),.029,'Alloy')
        # Isolated roof service gear.
        m.chamfer((7.923,s*1.856,6.167),(2.034,.946,.23),.08,'Alloy')
        m.box((7.842,s*1.856,6.302),(1.654,.819,.067),'Lead')
        for j in range(8): m.box((7.108+j*.206,s*1.856,6.367),(.101,.756,.111),'Nickel')
        m.cyl((6.664,s*2.518,6.204),.227,.207,'Jet',16)
        m.cyl((6.664,s*2.518,6.37),.14,.17,'Honey',16)
        m.cyl((6.664,s*2.518,6.473),.144,.048,'Graphite',16)
        m.rod((6.643,s*1.68,6.129),(6.491,s*1.68,6.928 if s==1 else 7.32),.022,'Lead',8,.009)
        for x in (6.748,7.216,8.149,8.727,9.393):
            m.box((x,s*2.747,6.108),(.079,.08,.228),'Steel')
        m.rod((6.704,s*2.747,6.214),(9.413,s*2.747,6.214),.031,'Nickel')
        m.rod((8.09,s*1.325,5.496),(9.038,s*1.325,5.496),.023,'Warm')
        m.box((9.621,s*1.294,5.429),(.422,1.693,.276),'Graphite')
        m.box((9.413,s*1.294,5.399),(.052,1.569,.202),'Seal')
        for j in range(19): m.box((9.379,s*(.622+j*.071),5.394),(.025,.041,.04),'Warm' if j%4==0 else 'Steel')
    m.cyl((7.207,0,6.191),.827,.233,'Graphite',40)
    m.cyl((7.207,0,6.341),.732,.123,'IcePaint',40)
    bolts(m,(7.207,0,6.423),.592,16,.037,.052,'Steel')
    m.box((7.207,0,6.509),(.476,.068,.146),'Ochre')
    m.beam((10.58,0,4.087),(10.137,0,5.607),.156,.152,'Jet')
    m.beam((10.65,0,4.087),(10.209,0,5.607),.078,.091,'Alloy')
    m.rod((11.015,-2.69,3.05),(11.015,2.69,3.05),.049,'Nickel')
    for side in both():
        # Fixed bearing lives outside the glazing. Main arm rotates about its X axis.
        with m.at(tf((10.573,.459*side,4.15),ry=GLASS_ANGLE)):
            m.cyl((.012,0.,0.),.04,.013,'Jet',28,'X')
            m.box((.011,0.,-.044),(.012,.057,.089),'Steel')
    a.one('CabFrame',m,bevel=.017,segments=2,sockets={'Seat_Driver':SEAT,'Eye_Driver':EYE,'WheelMount':WHEEL},movable=True)
    a.one('Windows',g,parent='CabFrame',movable=True)
    interior(a)
    import cockpit
    cockpit.binnacle(a)
    cockpit.monitor(a)
    m=Mesh()
    m.cyl((.059,0,0),.039,.077,'Steel',24,'X')
    m.cyl((.112,0,0),.031,.042,'Jet',16,'X')
    m.cyl((.131,0,0),.021,.014,'Nickel',8,'X')
    m.rod((.09,0,0),(.09,.779,.093),.027,'Seal')
    m.rod((.083,.13,.047),(.082,.732,.058),.012,'Lead')
    m.box((.088,.779,.093),(.074,.212,.061),'Lead',rot(.014,'X'))
    m.box((.049,.779,.093),(.063,1.075,.037),'Jet',rot(.014,'X'))
    m.box((.021,.779,.093),(.025,1.098,.015),'Rubber',rot(.014,'X'))
    a.part('WiperL',m,.003)
    a.instance('WiperL',tf((10.573,.459,4.15),ry=GLASS_ANGLE),'Wiper_L','CabFrame',True)
    # Independent mirrored blade. No negative object scales.
    m.v=[(x,-y,z) for x,y,z in m.v];m.f=[tuple(reversed(f)) for f in m.f]
    a.part('WiperR',m,.003)
    a.instance('WiperR',tf((10.573,-.459,4.15),ry=GLASS_ANGLE),'Wiper_R','CabFrame',True)
    a.finish(((8.51,0,4.72),7.3))
def interior(a):
    m=Mesh()
    for s in both():
        y=1.04*s
        # Safety-cell seats.
        m.chamfer((8.728,y,3.72),(.706,.742,.306),.084,'Steel')
        m.chamfer((8.729,y,3.89),(.719,.732,.1),.097,'Fabric')
        m.box((8.397,y,4.292),(.167,.709,.855),'Fabric',rot(-.119,'Y'))
        m.box((8.326,y,4.798),(.206,.461,.277),'Rubber')
        for j in both():
            m.box((8.652,y+j*.33,3.993),(.597,.102,.165),'Lead')
            m.box((8.48,y+j*.227,4.384),(.061,.082,.674),'Tar',rot(-.119,'Y'))
            m.box((8.556,y+j*.322,4.019),(.112,.048,.057),'Orange')
        for j in range(6):
            m.box((8.719+.081*(j-2.5),y,3.943),(.012,.518,.01),'Rubber')
        for j in range(2):
            m.box((9.436,y+(.107 if j else -.107),3.754),(.11,.128,.254),'Rubber',rot(.33,'Y'))
        with m.at(tr((.106,0.,0.))):
            m.box((9.883,y,4.046),(.617,1.311,.504),'Jet')
            m.box((9.708,y,4.176),(.332,1.209,.355),'Graphite',rot(-.151,'Y'))
            m.box((9.706,y,4.389),(.511,1.284,.043),'Seal')
            m.box((9.626,y,4.421),(.148,1.178,.021),'Lead')
            # Instrument cluster seen from -X.
            for j in both():
                p=V((9.536,y+j*.29,4.203))
                m.box(p,(.075,.573,.319),'Tar',rot(-.151,'Y'))
                readout(m,(0 if s==1 else 2)+(1 if j<0 else 0),p+V((-.04,0,-.006)),(0,-.518,0),(-.039,0,.259))
            for j in range(14):
                m.box((9.513,y+.042*(j-6.5),4.024),(.034,.032,.013),'Green' if j<3 else 'Honey' if j<9 else 'Navy')
            for j in both():
                m.cyl((9.542,y+j*.593,4.136),.038,.081,'Nickel',24,'X')
                m.cyl((9.493,y+j*.593,4.136),.04,.061,'Jet',24,'X')
                m.box((9.461,y+j*.593,4.16),(.008,.008,.016),'White')
        # Accessory display and grab handles.
        with m.at(tr((9.634,s*1.929,4.18))@rot(-s*.494)):
            m.chamfer(ZERO,(.236,.68,.54),.047,'Jet')
            readout(m,2 if s>0 else 3,(-.124,0,.044),(0,-.603,0),(0,0,.302))
            for j in range(6): m.box((-.134,-.226+j*.091,-.183),(.051,.067,.047),'Rescue' if j==5 else 'Steel')
        for z in (4.196,4.546):
            hardline(m,[(9.312,2.734*s,z),(9.305,2.464*s,z),(8.844,2.464*s,z),(8.783,2.734*s,z)],.032,'Ochre')
        m.box((8.887,2.396*s,4.13),(1.241,.465,.294),'Tar')
        for j in range(12):
            m.box((8.416+j*.087,2.341*s,4.293),(.049,.146,.036),'Steel' if j%4 else 'Orange')
        m.box((9.812,2.331*s,4.723),(.148,.411,.337),'Jet',rot(-s*.42))
        m.box((9.742,2.36*s,4.728),(.044,.371,.288),'Smoke',rot(-s*.42))
    m.box((9.264,0,3.99),(1.735,.744,.571),'Seal')
    with m.at(tr((9.483,0,4.321))@rot(-.246,'Y')):
        m.chamfer(ZERO,(.186,.796,.481),.033,'Graphite')
        readout(m,2,(-.097,0,.031),(0,-.715,0),(0,0,.3575))
        for j in range(9):
            m.box((-.106,-.309+j*.077,-.181),(.026,.059,.021),'Honey' if j in (0,8) else 'Nickel')
    for j in range(5):
        for k in range(5):
            p=(9.207-j*.097,.22-.113*k,4.301)
            m.box(p,(.076,.091,.049),'Graphite')
            m.box((p[0],p[1],4.327),(.037,.064,.014),'Warm' if k==3 and j%2 else 'Jet')
    m.cyl((8.677,.09,4.352),.065,.182,'Orange',16)
    m.cyl((8.677,.09,4.444),.069,.018,'Rescue',16)
    with m.at(tf(WHEEL,ry=.56)@rot(pi/2,'Y')):
        m.cyl((0,0,.21),.038,.347,'Seal',32)
        m.cyl((0,0,.206),.061,.253,'Jet',32)
        m.cyl((0,0,.091),.064,.024,'Steel',32)
        for j in range(8):m.cyl((0,0,.147+.018*j),.068,.012,'Rubber',32)
    a.one('Console',m,bevel=.007,parent='CabFrame',movable=True)
    m=Mesh()
    with m.at(rot(pi/2,'Y')):
        m.torus(ZERO,.236,.023,'Rubber',64,12)
        m.ring((0,0,-.006),.207,.216,.014,'Nickel',64)
        for ang in (pi/2,-pi/2,0):
            with m.at(rot(ang)):
                m.box((.141,0,0),(.153,.059,.027),'Steel')
                m.box((.151,0,-.015),(.104,.045,.017),'Jet')
                m.box((.185,0,-.027),(.01,.019,.006),'Warm')
        m.cyl(ZERO,.097,.065,'Jet',32)
        m.cyl((0,0,-.037),.072,.009,'Steel',24)
        m.box((-.236,0,0),(.049,.015,.052),'Oxide')
    for s in both():
        for j in range(8):
            z=(j-3.5)*.013
            m.cyl((0,s*math.sqrt(.236**2-z**2),z),.024,.003,'Lead',12)
        m.box((.038,s*.157,.034),(.019,.039,.057),'Mill')
    import cockpit
    cockpit.wheel(m)
    a.one('Yoke',m,tf(WHEEL,ry=.56),.002,sockets={'Grip_L':[0,.236,0],'Grip_R':[0,-.236,0]},parent='CabFrame',movable=True)
if __name__=='__main__':
    coach();save_palette()

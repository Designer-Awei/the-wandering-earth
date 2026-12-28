"""LFT-01 | modular pressurised ascent cabin and independent bulkhead doors.
The inside of the panoramic window is -X. Action plane at X=1.38.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flightkit import *
def deck(a):
    m=Mesh()
    m.chamfer((-.7,0,-.267),(7.793,12.21,.434),.501,'Recess')
    m.chamfer((-.7,0,-.534),(7.936,12.363,.277),.537,'Petrol')
    a.one('Floor',m,collision='box')
    m=Mesh()
    m.chamfer((0,0,-.027),(.936,1.146,.046),.073,'Iron')
    m.chamfer((0,0,-.014),(.844,1.037,.028),.057,'Slate')
    for d in both():
        for k in (-.474,0.,.474):
            m.cyl((d*.421,k,-.004),.024,.013,'Recess',12)
            m.cyl((d*.421,k,.003),.014,.014,'Titan',6)
        m.box((0,d*.486,.002),(.551,.015,.007),'Etched')
        m.box((.213,d*.511,.003),(.126,.018,.009),'Safety')
        for k in range(8):
            y=d*(.081+k*.046)
            for s in both():
                m.box((.191*s,y,.002),(.283,.018,.007),'Ceramic',rot(-d*s*.106))
    m.box((0,0,.002),(.041,.721,.008),'Petrol')
    a.part('Tile',m)
    for i in range(7):
        for j in range(10):
            a.instance('Tile',tf((-3.578+.949*i,1.158*(j-4.5),0),rz=pi if (i+j)%2 else 0),f'Tread_{i}_{j:02d}')
    m=Mesh()
    for side in both():
        y=4.034*side
        m.box((-.722,y,.007),(7.066,.131,.017),'Petrol')
        m.box((-.722,y+.052*side,.019),(7.066,.017,.009),'Safety')
        for j in range(9):
            m.box((-3.862+.774*j,y,.021),(.481,.028,.016),'Warm' if j in (1,5,8) else 'Etched')
        y=5.891*side
        for k in range(39):
            m.box((-4.11+.181*k,y,.028),(.093,.347,.052),'Etched')
        for z in (.093,.284):
            m.cyl((-.781,y-.074*side,z),.066,7.133,'Petrol',12,'X')
    for x in (-3.11,.671,2.549):
        m.box((x,0,.021),(.174,11.67,.04),'Petrol')
        for s in both():
            y=4.987*s
            m.box((x,y,.049),(.124,1.418,.012),'Soot')
            for i in range(9):m.box((x,y+(i-4)*.142,.058),(.111,.064,.012),'Safety',rot(.473*s))
            m.box((x+.061*s,0,.043),(.013,8.355,.014),'Titan')
        for i in range(20):
            y=(i-9.5)*.423
            m.cyl((x,y,.041),.037,.011,'Iron',12)
            m.cyl((x,y,.047),.022,.008,'Etched',6)
    # Level ramp on the room side of the rear pressure door.
    m.box((-4.294,0,-.007),(.468,11.74,.114),'Iron')
    a.one('Trim',m)
def glass(a):
    m=Mesh()
    # Bulkhead ring. Two wide radiused cross sections surround the recessed glazing.
    for x,w,h,rim,depth,c in [(3.016,10.236,3.905,.893,.612,'Iron'),(2.707,10.119,3.82,.412,.111,'Satin'),(2.624,9.987,3.671,.128,.173,'Etched'),(2.541,9.948,3.624,.061,.061,'Seal'),(2.577,9.962,3.641,.14,.057,'Petrol'),(2.493,9.943,3.605,.029,.032,'Titan'),(3.353,10.632,4.322,.491,.246,'Glaze'),(3.48,10.428,4.164,.211,.146,'Iron'),(3.543,10.31,4.071,.082,.114,'Satin')]:
        frame8(m,x,0,2.547,w,h,depth,rim,c,.626,.599)
    # Ligament at each end. The central bay is uninterrupted for a full traverse.
    for side in both():
        y=side*3.279
        m.beam((2.639,side*3.138,.72),(2.643,side*3.411,4.412),.091,.127,'Petrol')
        m.beam((2.576,side*3.138,.72),(2.579,side*3.411,4.412),.03,.047,'Titan')
        for j in range(9):
            m.cyl((2.546,side*(3.154+.032*j),.929+j*.398),.013,.031,'Iron',6,'X')
        for z in (.424,4.673):
            m.chamfer((2.526,y,z),(.271,.355,.421),.034,'Petrol')
            studs(m,2.381,y,z,.246,.287,2,3,.023)
            m.box((2.371,y,z),(.051,.081,.322),'Satin')
        for h in (1.182,3.958):
            m.chamfer((2.368,5.161*side,h),(.649,.913,.551),.091,'Iron')
            m.box((2.023,side*5.133,h),(.044,.631,.372),'Ceramic')
            studs(m,1.997,5.139*side,h,.511,.304,4,2,.014)
        for i in range(6):
            y=side*(.393+.772*i)
            for z in (.603,4.488):
                sign=1 if z<1 else -1
                m.box((2.583,y,z),(.119,.761,.132),'Titan')
                for j in range(6):
                    yy=y+.12*(j-2.5)
                    m.cyl((2.501,yy,z),.012,.049,'Petrol',8,'X')
                m.box((2.547,y,z+sign*.094),(.061,.714,.033),'Seal')
            # Load-bearing sill under the glass.
            cap(m,(2.51,y,.303),(.46,.743,.548),'Slate' if i%3 else 'Etched',.053)
            cap(m,(2.249,y,.322),(.079,.63,.405),'Petrol',.024)
            for z in (.178,.261,.344,.427):
                m.box((2.196,y,z),(.046,.538,.036),'Iron',rot(.326,'Y'))
            if i in (1,4):
                m.box((2.136,y,.44),(.081,.167,.229),'Iron')
                m.box((2.086,y,.409),(.039,.097,.056),'Warm')
            # Cushion plates and hooded top lights.
            cap(m,(2.373,y,4.797),(.488,.748,.42),'Iron',.04)
            m.box((2.087,y,4.796),(.141,.597,.231),'Recess')
            for j in range(7):m.box((2.001,y+.072*(j-3),4.787),(.063,.052,.197),'Etched',rot(.173,'X'))
            if i%3!=1:
                m.box((2.051,y,4.582),(.168,.623,.093),'Petrol')
                m.box((2.026,y,4.539),(.093,.541,.029),'WhiteTube')
        m.cyl((2.202,side*2.41,.601),.045,4.763,'Etched',16,'Y')
        m.cyl((2.162,side*2.42,.523),.019,4.714,'Burnish',12,'Y')
        y=5.144*side
        for j in range(2):
            x=2.334+j*.189
            hardline(m,[(x,y,.47),(x,side*4.829,.83),(x,side*4.829,1.177),(x,side*4.831,3.815),(x,y,4.19),(x,y,4.582)],.021 if j==0 else .039,'Petrol','Etched')
        for j in range(10):
            m.cyl((2.46,5.088*side,1.259+j*.279),.022,.165,'Titan',8,'X')
    m.box((2.601,0,.178),(.72,11.455,.397),'Iron')
    m.box((2.77,0,5.193),(1.04,11.812,.784),'Iron')
    for s in both():
        for j in range(3):
            y=s*(1.09+j*.913)
            x=2.282
            cap(m,(x,y,.486),(.081,.403,.113),'Baffle',.014)
            cap(m,(x-.034,y,.489),(.039,.378,.099),'Titan',.008)
            placard(m,(7+j+s)%8+8,(x-.058,y,.49),.269,'X',1,.082)
            for side in both():sockethead(m,(x-.056,y+side*.17,.49),.007)
        for h in (1.611,3.431):
            y=s*4.911
            m.box((2.428,y,h),(.153,.117,.331),'Iron')
            for k in (-.091,0,.091):
                m.cyl((2.337,y,h+k),.019,.072,'FlightMetal',17,'X')
                sockethead(m,(2.294,y,h+k),.012)
            for k in range(3):
                cable(m,[(2.391,y-.044*s,h+.088*k-.091),(2.433,y-.119*s,h+.106*k-.051),(2.572,y-.133*s,h+.139*k-.057),(2.668,y-.122*s,h+.124*k-.041),(2.708,y-.046*s,h+.134*k-.04)],.009,'Carmine' if k==2 else 'CapSeal','Titan',4,8,7)
        for k in range(5):
            y=(1.+.57*k)*s
            m.box((2.361,y,4.437),(.231,.152,.105),'Steel')
            m.box((2.186,y,4.443),(.157,.121,.09),'Inconel')
            sockethead(m,(2.103,y,4.443),.021,'Titan')
    a.one('Panoramic',m,bevel=.005,segments=2,collision='complex')
    m=Mesh()
    # The transparent flight window is an explicit flat collision barrier.
    m.card((2.842,0,2.539),(0,-10.571,0),(0,0,4.246),'Porthole')
    a.one('Window',m,collision='complex',shade=False)
    m=Mesh()
    palette('Defrost','42444a',.3,.53,shader='Defrost')
    m.card((2.786,0,2.547),(0,-9.851,0),(0,0,3.736),'Defrost')
    for j in range(3):
        for side in both():
            m.box((2.684,side*4.927,2.081+.146*j),(.024,.074,.063),'Petrol')
    a.one('Heater',m,shade=False)
def rail(a):
    m=Mesh()
    for d in both():
        y=d*.726
        m.box((.361,y,-.986),(.768,.321,.246),'Iron')
        m.chamfer((.338,y,-.812),(.646,.262,.172),.051,'Satin')
        m.beam((.531,y,-.885),(.021,y,-.069),.149,.097,'Petrol')
        m.rod((.13,y,-.794),(0,y,0),.063,'Titan',16)
        m.rod((.127,y,-.717),(.063,y,-.379),.079,'Etched',16)
        m.rod((.154,y,-.716),(.142,y,-.659),.083,'Safety',16)
        m.cyl((0,y,0),.094,.179,'Iron',24,'Y')
        m.cyl((0,.821*d,0),.068,.033,'Titan',16,'Y')
        m.cyl((0,.843*d,0),.039,.026,'Petrol',6,'Y')
        for j in both():
            m.cyl((.216,y+.094*j,-.702),.021,.064,'Petrol',6)
        m.cyl((0,d*.526,0),.041,.209,'Safety',24,'Y')
        for i in range(9):m.cyl((0,d*(.436+i*.022),0),.042,.006,'Safety',16,'Y')
        m.cyl((0,.41*d,0),.049,.036,'Etched',16,'Y')
        m.cyl((0,.368*d,0),.042,.031,'Warm',16,'Y')
        for k in (-1,1):
            sockethead(m,(-.101,y+k*.061,-.89),.014,'Titan')
        m.box((-.018,y,-.889),(.047,.219,.113),'Petrol')
        placard(m,10,(-.045,y,-.889),.176)
        for j in range(6):
            m.cyl((0.,d*(.455+.027*j),0.),.0416,.013,'Baffle',30,'Y')
        for j in range(7):
            m.cyl((.135+j*.0016,y,-.712-.011*j),.08,.007,'CapSeal',16)
        m.rod((.282,y,-.771),(.116,y,-.291),.027,'Titan',16)
        m.rod((.292,y,-.787),(.214,y,-.556),.036,'Baffle',16)
        m.cyl((.218,y,-.572),.038,.044,'FlightMetal',18)
        m.cyl((.147,y,-.689),.086,.016,'Inconel',20)
        m.cyl((.216,y,-.76),.018,.32,'GripPaint',16,'Y')
    m.cyl(ZERO,.031,1.496,'GripPaint',32,'Y')
    for j in range(31):m.cyl((0,(j-15)*.022,0),.032,.004,'Soot',16,'Y')
    # Removable fastener ledge, riveted to the forward foot. The ring is a separate actor.
    m.chamfer((.248,-.928,-.806),(.238,.293,.141),.038,'Iron')
    m.chamfer((.248,-.941,-.739),(.228,.289,.026),.029,'FlightMetal')
    for d in both():
        sockethead(m,(.248+.084*d,-.859,-.723),.008,'Titan','Z')
        m.box((.248+.104*d,-.982,-.781),(.008,.147,.071),'GripPaint')
        m.box((.248+.102*d,-.982,-.724),(.008,.147,.004),'Baffle')
    m.cyl((.248,-.978,-.718),.0095,.016,'Inconel',14)
    a.one('Handrail',m,tr((.88,2.65,1.11)),.003,1,sockets={'Rail_01':[0,0,0],'Rail_L':[0,.224,0],'Rail_R':[0,-.224,0]},collision='complex')
    m=Mesh()
    m.ring(ZERO,.024,.061,.012,'Titan',48)
    m.ring((0,0,.004),.046,.049,.008,'Safety',48)
    m.ring((0,0,-.006),.031,.037,.005,'Iron',48)
    for ang in angles(6):
        with m.at(rot(ang)):m.box((.056,0,.006),(.009,.002,.003),'Petrol')
    a.one('Washer',m,tr((1.128,1.672,.393)),.001,2,movable=True)
def deck_unit(a):
    palette('Repeater','cbe5ed',0.,.38,1.,shader='Repeater',
            maps={'Legends':'T_LFT_Repeater_Panel.png','Digits':'T_COR_Numeric_Panel.png'},
            scalar={'Height':.032,'Fault':0.,'Secured':1.,'Gain':.631})
    m=Mesh()
    cap(m,(.049,0,0),(.21,1.121,.367),'Iron',.042)
    cap(m,(-.056,0,0),(.121,1.067,.361),'Baffle',.039)
    cap(m,(-.116,0,0),(.035,1.029,.315),'Etched',.023)
    cap(m,(-.134,0,0),(.031,.983,.283),'CapSeal',.024)
    for j in both():
        for k in both():
            sockethead(m,(-.134,k*.486,.129*j),.011,'Iron')
        m.box((-.161,j*.501,0.),(.046,.019,.207),'FlightMetal')
        m.box((-.126,.0,j*.153),(.031,.873,.014),'Iron')
        for k in range(4):
            m.box((.021,.544*j,(k-1.5)*.068),(.173,.066,.034),'Petrol')
        m.cyl((.019,.56*j,.0),.083,.039,'Satin',24,'Y')
        m.cyl((.019,.591*j,.0),.047,.044,'Baffle',16,'Y')
    m.box((-.172,0.,.158),(.148,1.074,.026),'Iron')
    m.box((-.224,0.,.138),(.043,1.044,.021),'CapSeal')
    for i in range(12):
        m.box((.046,.077*(i-5.5),.19),(.143,.046,.014),'Slate')
    m.card((-.1512,0.,.0),(0.,-.949,0.),(0.,0.,.23725),'Repeater')
    a.one('Repeater',m,tf((2.077,.886,.337),ry=.193),.0013,1,collision='complex')

def cabin():
    a=Asset('LFT-01','Environments','Capsule')
    palette('Porthole','56717f',.32,.141,.01,shader='Laminate',maps={'Abrasions':'T_SH_Wear.png','Buildup':'T_SH_Field.png'},scalar={'Height':.032,'Return':.399,'Smear':.677})
    deck(a);glass(a);rail(a);deck_unit(a)
    from house import back
    back(a)
    from pressure_seat import seats
    from boarding_bridge import boarding
    seats(a);boarding(a)
    from travelsuit import occupant
    occupant(a)
    from flight_helmet import portrait
    portrait(a)
    from pressure_wall import wall
    wall(a)
    from bloom import keepsake
    keepsake(a)
    a.finish(((-.665,0,2.69),11.33))
if __name__=='__main__':
    cabin();save_palette()

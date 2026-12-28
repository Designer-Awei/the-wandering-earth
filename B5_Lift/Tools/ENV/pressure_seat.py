"""Passenger carriage. Gimbal, restraint, pressure cushions and independent controls."""
from passengerkit import *

def base():
    m=Mesh()
    for s in both():
        x=.308*s
        m.chamfer((x,-.136,.067),(.149,1.001,.086),.024,'FlightMetal')
        m.chamfer((x,-.136,.096),(.09,.856,.067),.019,'Petrol')
        for y in (.216,-.523):
            for d in both():sockethead(m,(x+.03*d,y,.126),.013,'NickelScrew','Z')
            m.box((x,y,.139),(.104,.081,.021),'GripPaint')
        m.beam((x,.197,.111),(x,-.168,.474),.071,.081,'RailWhite')
        m.beam((x,-.469,.107),(x,.083,.468),.071,.069,'Iron')
        m.cyl((x,.036,.429),.085,.089,'Etched',24,'X')
        m.cyl((x+s*.052,.036,.429),.068,.059,'CapSeal',24,'X')
        m.cyl((x+s*.083,.036,.429),.046,.014,'Inconel',16,'X')
        sockethead(m,(x+s*.098,.036,.429),.023,'Etched','X',s)
        m.rod((x,.291,.154),(x,-.017,.458),.037,'Titan',16)
        m.rod((x,.268,.179),(x,.171,.276),.047,'Baffle',16)
        for j in range(6):
            y=.169+.012*j
            m.rod((x,y,.268-.012*j),(x,y+.006,.262-.012*j),.05,'CapSeal',14)
        # toes hook below these holders
        x=s*.137
        with m.at(tf((x,-.671,.161),rx=-.197)):
            m.chamfer((0.,0.,0.),(.252,.436,.058),.042,'Etched')
            m.chamfer((0.,0.,.028),(.219,.379,.041),.026,'CapSeal')
            for j in range(12):m.box((0.,.028*(j-5.5),.053),(.197,.011,.016),'UpholsterySide')
            for d in both():
                m.beam((d*.107,.12,.014),(d*.107,-.143,.109),.031,.026,'FlightMetal')
                for y in (.167,-.171):sockethead(m,(d*.096,y,.041),.009,'Inconel','Z')
            m.box((0.,.194,.094),(.24,.054,.114),'Slate')
            m.box((0.,.163,.129),(.219,.033,.03),'GripPaint')
            m.box((0.,-.186,.083),(.233,.042,.054),'Petrol')
        m.beam((x,-.084,.344),(x,-.722,.119),.077,.057,'Satin')
        m.rod((x,-.191,.224),(x,-.524,.123),.023,'Inconel',12)
    m.cyl((0.,-.472,.121),.036,.726,'Etched',16,'X')
    m.chamfer((0.,-.118,.259),(.51,.676,.211),.046,'Iron')
    m.box((0.,-.43,.233),(.444,.091,.167),'Baffle')
    m.box((0.,-.48,.251),(.416,.01,.122),'Satin')
    decal(m,10,(0.,-.487,.254),.388,'Y')
    return m

def padded():
    # All coordinates above the base trunnion. Knees travel with the seat.
    m=Mesh()
    m.chamfer((0.,-.101,-.125),(.692,.662,.106),.071,'Etched')
    m.chamfer((0.,-.113,-.092),(.673,.659,.097),.073,'CapSeal')
    cushion(m,(0.,-.101,-.018),(.309,.317,.084),'Upholstery',.46,40,20,.0023,seam='Backpad')
    cushion(m,(0.,-.252,.026),(.236,.145,.041),'Backpad',.52,36,18,.00197)
    for s in both():
        cushion(m,(s*.243,-.121,.021),(.071,.283,.073),'UpholsterySide',.56,28,16,.0021)
        m.box((s*.311,-.133,.011),(.026,.52,.134),'Iron')
        m.beam((s*.303,-.294,-.028),(s*.314,.061,.224),.031,.061,'RailWhite')
        for y in (-.296,.069):
            m.cyl((s*.332,y,.082),.037,.035,'Etched',16,'X')
            sockethead(m,(s*.356,y,.082),.016,'Inconel','X',s)
        m.chamfer((s*.342,-.153,.205),(.113,.497,.126),.021,'Satin')
        m.chamfer((s*.342,-.179,.263),(.113,.446,.068),.031,'RailWhite')
        cushion(m,(s*.342,-.126,.298),(.059,.171,.023),'UpholsterySide',.43,24,14,.00069)
        m.chamfer((s*.343,-.345,.301),(.096,.073,.025),.013,'Baffle')
        for i in range(3):
            m.box((s*.343+.02*(i-1),-.345,.315),(.013,.046,.006),'Etched' if i<2 else 'GripPaint')
        m.box((s*.342,-.41,.217),(.092,.023,.107),'CapSeal')
        m.box((s*.342,-.423,.238),(.067,.009,.019),'BoardLed')
        for i in (-1,1):sockethead(m,(s*.342+.025*i,-.421,.183),.006,'NickelScrew','Y',-1)
    # Protective hard case, lumbar sections, separate shoulder and head pads.
    with m.at(tf((0.,.147,.114),rx=-.094)):
        cushion(m,(0.,.103,.318),(.34,.073,.471),'RailWhite',.32,38,18,.001)
        cushion(m,(0.,.043,.323),(.323,.069,.463),'Baffle',.374,40,18,.001)
        cushion(m,(0.,-.021,.254),(.289,.089,.353),'Backpad',.43,46,32,.0036,.009)
        for j in range(3):
            cushion(m,(0.,-.086,.044+.186*j),(.217,.032,.091),'Upholstery',.48,36,16,.0024)
        for s in both():
            with m.at(tf((.256*s,-.076,.252),rz=.228*s)):
                cushion(m,ZERO,(.067,.116,.344),'UpholsterySide',.49,32,20,.0023,seam='Backpad')
                for t in (-1,1):m.cyl((.027*t,-.103,.163),.004,.276,'Baffle',8)
            m.box((.251*s,.161,.267),(.074,.061,.571),'Etched')
            for z in (.034,.353,.531):
                sockethead(m,(.251*s,.203,z),.014,'Inconel','Y',1)
            m.rod((.109*s,.049,.539),(.109*s,.043,.964),.021,'NickelScrew',16)
            m.cyl((.109*s,.048,.627),.032,.056,'Etched',16)
        # The seat shell is a gasketed composite panel with pressings and
        # a split along the top, clear of the fabric headrest and the yoke.
        for d in both():
            m.rod((d*.307,.129,.001),(d*.307,.161,.652),.012,'Baffle',11)
            for j in range(7):
                y=.154 if j>2 else .143
                sockethead(m,(d*.289,y,.02+.092*j),.0098,'Inconel','Y',1)
            m.beam((d*.244,.154,.594),(d*.19,.155,.689),.036,.043,'Etched')
            m.chamfer((d*.207,.179,.619),(.094,.061,.117),.018,'Iron')
            m.chamfer((d*.209,.214,.621),(.081,.017,.098),.009,'Etched')
            m.box((d*.209,.223,.616),(.043,.007,.056),'Baffle')
            for i in (-1,1):
                m.cyl((d*.209+i*.021,.229,.652),.0056,.007,'Titan',9,'Y')
            m.cyl((d*.181,.226,.616),.008,.013,'GripPaint',11,'Y')
            m.rod((d*.176,.178,.547),(d*.176,.225,.614),.008,'Titan',11)
        m.chamfer((0.,.169,.716),(.328,.022,.095),.009,'Baffle')
        m.chamfer((0.,.183,.717),(.303,.011,.076),.006,'Drywall')
        m.box((0.,.191,.719),(.284,.006,.046),'CapSeal')
        for j in range(21):m.box((.013*(j-10),.196,.719),(.005,.007,.043),'Etched',rot(.071,'Y'))
        for height in (.049,.5,.76):
            m.box((0.,.175,height),(.56 if height<.65 else .371,.006,.006),'Baffle')
        # Hard back with aircraft-style rear stowage.
        m.chamfer((0.,.179,.273),(.383,.077,.415),.03,'Drywall')
        m.box((0.,.212,.207),(.359,.049,.217),'Primer')
        for j in range(5):m.box((0.,.238,.134+j*.032),(.267,.016,.013),'Baffle')
        m.box((0.,.222,.413),(.29,.036,.088),'Slate')
        decal(m,14,(0.,.242,.413),.264,'Y',-1)
        m.cyl((0.,.256,.563),.017,.398,'Inconel',16,'X')
        for s in both():m.rod((.19*s,.134,.563),(.19*s,.259,.563),.02,'Petrol',12)
        m.chamfer((0.,.022,.771),(.424,.129,.354),.046,'Iron')
        cushion(m,(0.,-.041,.777),(.239,.105,.172),'UpholsterySide',.46,44,20,.0028,seam='Backpad')
        cushion(m,(0.,-.099,.779),(.183,.068,.145),'Upholstery',.524,40,18,.0023)
        for s in both():
            with m.at(tf((.205*s,-.089,.759),rz=.31*s)):
                cushion(m,ZERO,(.047,.101,.145),'Upholstery',.53,28,16,.0016,seam='UpholsterySide')
    # A continuous roll hoop through two ratchet plates.
    pts=[(-.321,.203,.521),(-.321,.229,.818),(-.297,.249,1.003),(-.241,.25,1.088),(-.128,.25,1.096),
         (.128,.25,1.096),(.241,.25,1.088),(.297,.249,1.003),(.321,.229,.818),(.321,.203,.521)]
    cable(m,pts,.027,'RailWhite','Petrol',7,14)
    for s in both():
        for y,z,h in ((.218,.671,.117),(.234,.807,.089),(.243,.94,.038)):
            m.cyl((s*.318,y,z),.033,h,'Satin',16)
        m.rod((s*.324,.094,.121),(s*.326,.183,.653),.028,'FlightMetal',16)
        cable(m,[(s*.309,.185,.237),(s*.383,.18,.313),(s*.402,.202,.481),(s*.384,.203,.63),(s*.362,.164,.681)],.019,'CapSeal','GripPaint',5,9,3)
        for i in range(4):
            m.box((s*.325,.148,.246+i*.044),(.039,.187,.028),'Drywall')
        for i in range(6):
            phi=pi*(.116+.136*i)
            m.rod((s*.381,PIVOT[1]+.101*cos(phi),PIVOT[2]+.101*sin(phi)),
                  (s*.381,PIVOT[1]+.134*cos(phi),PIVOT[2]+.134*sin(phi)),.006,'Petrol',7)
        for k,(r,w,mat) in enumerate([(.124,.077,'Baffle'),(.119,.05,'RailWhite'),(.094,.034,'Inconel'),(.079,.037,'Slate'),(.031,.033,'Titan')]):
            m.cyl((s*(.306+.026*k),PIVOT[1],PIVOT[2]),r,w,mat,32,'X')
        for a in angles(6):
            sockethead(m,(s*.397,PIVOT[1]+.066*cos(a),PIVOT[2]+.066*sin(a)),.007,'NickelScrew','X',s)
        # Retraction reel and unoccupied shoulder strap.
        m.box((s*.173,.086,.712),(.082,.079,.059),'Etched')
        m.cyl((s*.173,.046,.701),.022,.084,'Inconel',14,'X')
        strip(m,[(s*.17,.091,.722),(s*.18,.012,.681),(s*.197,-.012,.508),(s*.231,-.034,.28),(s*.249,-.048,.144),(s*.277,.011,.077)],X,.049,.0039,'StrapDark','Backpad')
        m.box((s*.231,-.048,.279),(.078,.031,.071),'NickelScrew')
        m.box((s*.231,-.067,.277),(.056,.016,.044),'CapSeal')
    return m

def yoke():
    """The arch hinges at the two pins above the arm rests. Its centre is open."""
    m=Mesh()
    for s in both():
        points=[(s*.343,0,0),(s*.322,-.129,.035),(s*.276,-.284,.068),(s*.246,-.431,.026),
                (s*.221,-.539,-.093),(s*.198,-.589,-.231),(s*.143,-.597,-.294),(s*.048,-.598,-.306)]
        cable(m,points,.033,'FlightMetal','Etched',5,16)
        m.cyl((s*.343,0.,0.),.092,.066,'Primer',26,'X')
        # Dense energy-absorbing padding follows the arc of both clavicles.
        pts=spline(points[1:-1],7)
        v=[];f=[];n=16
        for j,q in enumerate(pts):
            u=j/(len(pts)-1)
            n1=(pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)]).normalized()
            b=n1.cross(V(X)).normalized();a=b.cross(n1)
            t=.953+.126*sin(pi*u)-.074*(cos(8*pi*u)**28)
            for ang in angles(n):v.append(q+t*(a*.047*signed(cos(ang),.73)+b*.056*signed(sin(ang),.73)))
            if j:
                for k in range(n):
                    i=(k+1)%n
                    f.append(((j-1)*n+k,(j-1)*n+i,j*n+i,j*n+k))
        f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
        m.add(v,f,'UpholsterySide',smooth=True)
        for i in (0,3,6,9,12):
            pts2=[v[n*j+i] for j in range(len(pts))]
            m.tube(pts2,.00174,'StrapDark',6)
            for p,q in zip(pts2[:-1],pts2[1:]):
                m.rod(p.lerp(q,.14),p.lerp(q,.71),.00188,'Backpad',6)
        for j in (7,22):
            m.rod(pts[j-1],pts[j+1],.057,'StrapDark',18)
        m.box((s*.228,-.565,-.091),(.073,.039,.12),'Baffle',rot(.374,'X'))
        m.box((s*.229,-.581,-.082),(.057,.019,.051),'TrimRed',rot(.374,'X'))
        m.cyl((s*.228,-.595,-.087),.011,.016,'PilotRed',14,'Y')
    m.cyl((0.,-.598,-.306),.041,.268,'Petrol',18,'X')
    m.chamfer((0.,-.594,-.307),(.214,.103,.097),.022,'FlightMetal')
    m.chamfer((0.,-.598,-.258),(.157,.089,.021),.012,'CapSeal')
    m.chamfer((0.,-.598,-.247),(.123,.067,.017),.011,'TrimRed')
    m.chamfer((0.,-.598,-.238),(.089,.051,.005),.006,'LockRed')
    with m.at(tf((0.,-.598,-.2343),rz=-pi*.5)):decal(m,20,ZERO,.081,'Z')
    for side in both():
        for j in range(4):
            m.box((side*.052,-.598+.009*(j-1.5),-.238),(.009,.004,.002),'TrimRed')
        for k in both():
            sockethead(m,(side*.087,-.594+.031*k,-.256),.006,'Inconel','Z')
    m.box((0.,-.537,-.297),(.122,.014,.042),'Baffle')
    decal(m,11,(0.,-.528,-.299),.12,'Y',-1)
    return m

def seats(a):
    a.part('Pedestal',base(),.0034,2,collision='complex')
    a.part('CrashSeat',padded(),.002,1,collision='complex',sockets={'Eye':[0.,-.128,.864],'Yoke':list(PIVOT)})
    a.part('ShoulderBar',yoke(),.0015,1)
    for idx,(y,code) in enumerate([(.312,1),(2.32,3),(-1.747,5),(-3.642,7)]):
        for aisle in (0,1):
            from ride_spec import NEIGHBOUR
            if aisle:y=(NEIGHBOUR[1],1.278,-2.774,-4.626)[idx]
            x=SEAT[0]-.934*aisle
            player=idx==0 and not aisle
            key=('07','08','06','05')[idx]+('B' if aisle else 'A')
            a.instance('Pedestal',tr((x,y,0.)),label='Floor_'+key)
            label=a.instance('CrashSeat',tr((x,y,SEAT[2])),label='Seat_'+key,movable=True)
            a.instance('ShoulderBar',tf(PIVOT,rx=radians(-94. if idx!=3 else -16.)),label='Bar_'+key,parent=label,movable=True)
            m=Mesh()
            for s in both():
                with m.at(tr((s*.377,.164,.461))):
                    cap(m,ZERO,(.044,.271,.09),'Petrol',.011)
                    decal(m,code+aisle,(s*.023,0.,.0),.258,'X',-s)
            m.box((0.,.242,1.098),(.317,.074,.095),'CapSeal')
            for s in both():decal(m,code+aisle,(0.,.242-.039*s,1.098),.292,'Y',s,lit=player)
            if player:
                m.box((-.412,.163,.401),(.025,.244,.014),'BoardLed')
                m.box((0.,.24,1.161),(.199,.046,.023),'BoardLed')
                m.box((-.417,-.137,.062),(.041,.398,.189),'Petrol')
                decal(m,19,(-.442,-.137,.068),.38,lit=True)
            a.one('SeatTag_'+key,m,bevel=.0016,segments=1,parent=label,movable=True)

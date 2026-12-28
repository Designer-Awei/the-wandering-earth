"""LFT safety plates and serviceable air mover. Blender, metres."""
from atelier import *
palette('FlightMetal','686c6a',.636,.343,ice=0.,wear=.678)
palette('Bonded','56504c',.271,.572,ice=0.,wear=.327)
palette('Service','ffffff',.37,.482,0,'T_LFT_Service.png')
palette('Inconel','847768',.87,.282,ice=0.,wear=.491)
palette('GripPaint','ae6727',.16,.616,ice=0.,wear=.561)
palette('Cartridge','8b8c81',.31,.46,ice=0.,wear=.532)
palette('CapSeal','13191a',.016,.616,ice=0.,wear=.169)
palette('Baffle','1d2426',.428,.411,ice=0.,wear=.352)
def placard(m,n,p,width,axis='X',s=1,height=None):
    h=height or width*.5
    right,up={'X':((0.,-width*s,0.),(0.,0.,h)),'Y':((width*s,0.,0.),(0.,0.,h)),
              'Z':((0.,-width*s,0.),(h,0.,0.))}[axis]
    u=.25*(n%4);v=1.-.25*(n//4)
    m.card(p,right,up,'Service',(u+.0006,v-.2494,u+.2494,v-.0006))
def sockethead(m,p,r=.008,c='Titan',axis='X',s=-1):
    with m.at(tr(p)@{'X':rot(s*pi*.5,'Y'),'Y':rot(-s*pi*.5,'X'),'Z':rot(0.)}[axis]):
        m.cyl((0,0,0.),r*1.359,.43*r,'CapSeal',12)
        m.cyl((0,0,.341*r),r,.571*r,c,12)
        m.cyl((0,0,.691*r),.504*r,.231*r,'CapSeal',6)
def flutes(m,x,y,z,r,w,c='CapSeal',n=31):
    m.cyl((x,y,z),r,w,'GripPaint',36,'Y')
    for i in range(n):
        a=y+w*((i+.5)/n-.5)
        m.cyl((x,a,z),r+.0008,.00194,c,24,'Y')
    for sign in both():
        for t,off,length,mat in ((.002,.00121,.006,'Inconel'),(.011,.0021,.011,'CapSeal'),(.027,.00221,.016,'Etched')):
            m.cyl((x,y+sign*(w*.5+t),z),r+off,length,mat,28,'Y')
def turbine(m,s):
    # The curved vanes and inlet guard are concentric with the bearings.
    with m.at(tr((.084,s*.756,0.))@rot(-s*pi*.5,'X')):
        m.cyl((0,0,-.129),.302,.214,'Baffle',52)
        m.cyl((0,0,-.025),.284,.027,'CapSeal',52)
        m.lathe([(.259,-.161),(.303,-.161),(.319,-.132),(.321,-.084),(.311,.052),
            (.304,.093),(.294,.102),(.266,.102),(.256,.096),(.249,.062),(.247,.023)],'FlightMetal',72)
        for r,z,h,c in ((.313,-.038,.018,'CapSeal'),(.312,.028,.019,'Inconel'),(.307,.081,.011,'Titan'),(.288,.106,.008,'Iron')):
            m.ring((0,0,z),r-.007,r+.003,h,c,58)
        for i in range(23):
            # Blade twist about the radius, taper towards the outer seal.
            with m.at(rot(tau*i/23)):
                points=[];faces=[]
                for j in range(8):
                    f=j/7.
                    r=.069+.18*f
                    a=.45*f*f-.019*f
                    for t in (-1.,-.73,-.33,.12,.73,1.):
                        phi=a+t*(.179-.078*f)
                        points.append(circle(r,phi,.034+.027*t*(1.-.44*f)+.01*(1.-t*t)))
                    if j:
                        for k in range(5):
                            ix=j*6+k
                            q=(ix-6,ix,ix+1,ix-5)
                            faces.append(q)
                points.extend([(x,y,z-.0028) for x,y,z in tuple(points)])
                faces.extend([tuple(k+48 for k in q[::-1]) for q in tuple(faces)])
                rim=[0,1,2,3,4,5,11,17,23,29,35,41,47,46,45,44,43,42,36,30,24,18,12,6]
                for v1,v2 in zip(rim,rim[1:]+rim[:1]):faces.append((v1,v2,v2+48,v1+48))
                m.add(points,faces,'Etched' if i%3 else 'FlightMetal',smooth=True)
        m.lathe([(.001,.001),(.081,.002),(.09,.041),(.082,.071),(.073,.085),(.061,.09),(.051,.112),(.026,.114),(.002,.114)],'Iron',48)
        m.ring((0,0,.107),.049,.053,.007,'Titan',40)
        m.cyl((0,0,.117),.031,.021,'Baffle',14)
        m.cyl((0,0,.131),.022,.011,'Inconel',8)
        m.cyl((0,0,.138),.014,.004,'CapSeal',8)
        for j,r in enumerate((.084,.115,.154,.192,.224,.244)):
            m.torus((0.,0.,.115-.071*r),r,.0021 if j%2 else .0032,'Baffle',52,6)
        for i,a in enumerate(angles(11,.22)):
            m.rod(circle(.062,a,.116),circle(.269,a+.261,.10),.0044,'Baffle',7)
        for i,a in enumerate(angles(21,.08)):
            sockethead(m,circle(.276,a,.103),.0057,'Inconel','Z')
            if i%3==0:
                with m.at(rot(a+.151)):
                    m.box((.3,0.,.074),(.036,.034,.057),'Iron')
                    m.box((.301,0.,.109),(.017,.025,.009),'GripPaint')
        for j in range(4):
            m.ring((0.,0.,.108),.271,.287,.008,'GripPaint',13,j*1.57+.024,j*1.57+.179)

def fascia(m,s):
    y=.633*s
    cap(m,(-.312,y,0.),(.237,.157,.451),'Baffle',.036)
    cap(m,(-.312,y+.067*s,-.01),(.204,.104,.371),'Bonded',.033)
    cap(m,(-.408,y+.034*s,0.),(.097,.139,.373),'Etched',.026)
    cap(m,(-.464,y+.034*s,0.),(.037,.117,.305),'CapSeal',.019)
    for i in range(9):
        m.box((-.482,y+.034*s,-.128+i*.032),(.025,.105,.008),'FlightMetal',rot(.53,'Y'))
    for z in (-.184,.176):
        m.box((-.464,y+.037*s,z),(.021,.139,.027),'GripPaint')
        for d in both():sockethead(m,(-.477,y+.037*s+.051*d,z),.0057)
    for x in (-.369,-.248):
        for z in (-.137,.136):sockethead(m,(x,y+.122*s,z),.008,'Iron','Y',s)
    # Offset flex lines follow the housing. Each run terminates under a crimp.
    for j,(r,c) in enumerate(((.012,'Baffle'),(.011,'Inconel'),(.009,'Carmine'))):
        x=-.237-j*.036
        path=[(x+.044,s*.744,.194),(x+.017,s*.774,.136),(x-.016,s*.809,-.01),
              (x+.025,s*.798,-.124),(x+.059,s*.738,-.244)]
        cable(m,path,r,c,'CapSeal',6,9,7)
        for t in (-.189,.181):
            m.cyl((x+.05,s*.746,t),r*1.41,.072,'Titan',8)
    m.box((-.305,s*.801,.013),(.141,.043,.028),'Petrol')
    for j in (-1,1):
        sockethead(m,(-.306+j*.051,s*.826,.011),.0059,'Etched','Y',s)
    for z in (-.257,.264):
        for j in range(2):
            m.cyl((-.292+.101*j,s*.757,z),.021,.029,'Iron',16,'Y')
            sockethead(m,(-.292+.101*j,s*.771,z),.012,'Titan','Y',s)
def strut(m,s,i):
    z=.341*i
    y=s*.608
    # Module end caps. Folded corner shields and anti-chafe bands.
    cap(m,(-.021,y,z),(.587,.271,.214),'Baffle',.051)
    cap(m,(-.011,y,z),(.493,.291,.238),'Cartridge',.061)
    cap(m,(-.317,y,z),(.128,.271,.227),'FlightMetal',.046)
    cap(m,(-.388,y,z),(.038,.23,.153),'Iron',.031)
    cap(m,(-.411,y,z),(.025,.183,.101),'CapSeal',.015)
    for j in both():
        sockethead(m,(-.429,y+j*.071,z),.011)
        for k in (-.092,.092):
            sockethead(m,(-.383,y+j*.073,z+k),.006,'Petrol')
    m.box((-.425,y,z),(.021,.084,.042),'Tube' if i>0 else 'Titan')
    for j in range(4):
        m.box((-.437,y+(j-1.5)*.023,z),(.006,.007,.047),'Baffle')
    for j in range(9):
        x=-.204+.049*j
        m.box((x,y,z+.121*i),(.026,.174,.006),'Petrol')
        m.box((x+.011,y,z+.125*i),(.004,.168,.009),'FlightMetal')
    for j in both():
        t=-.017+j*.161
        m.box((t,y+s*.144,z),(.022,.014,.143),'Titan')
        for k in both():sockethead(m,(t,y+s*.153,z+k*.059),.008,'Iron','Y',s)
    m.box((.001,y+.147*s,z),(.229,.013,.127),'Bonded')
    placard(m,4 if i==1 else 14,(.001,y+s*.156,z),.209,'Y',s)
    for j in (-1,1):
        m.cyl((-.021+j*.227,y,z+.119*i),.023,.027,'Etched',14)
        m.cyl((-.021+j*.227,y,z+.137*i),.011,.016,'CapSeal',6)
    # A replaceable impact hoop isolated from the intake and the landing lugs.
    for x in (-.268,.244):
        m.rod((x*.839,y,z),(x,s*.893,z+.071*i),.027,'Titan',14)
        m.cyl((x,s*.892,z+.069*i),.039,.041,'Iron',12,'X')
        m.ball((x,s*.895,z+.071*i),(.034,.033,.035),'Etched',18,8)
    m.rod((-.268,s*.895,z+.071*i),(.244,s*.895,z+.071*i),.031,'Etched',24)
    m.cyl((-.049,s*.895,z+.071*i),.034,.292,'CapSeal',22,'X')
    for k in range(4):
        m.cyl((-.192+k*.094,s*.895,z+.071*i),.035,.009,'Carmine' if k in (0,3) else 'Iron',18,'X')
def forward(m):
    # Frame and inspection windows are offset to allow for an independent lens carrier.
    cap(m,(-.49,.156,-.028),(.053,.689,.389),'Baffle',.059)
    cap(m,(-.517,.162,-.026),(.027,.623,.361),'Etched',.053)
    cap(m,(-.536,.159,-.026),(.017,.58,.347),'CapSeal',.047)
    frame8(m,-.541,.081,-.022,.304,.297,.014,.016,'Inconel',.075,.075)
    for i in (-1,1):
        for j in range(8):
            y=-.37+.104*j
            sockethead(m,(-.493,y,.211*i-.024),.0069)
        for j in range(4):
            y=-.331+.325*j
            m.box((-.463,y,i*.254),(.038,.267,.035),'Baffle')
            for k in range(12):
                m.box((-.485,y+.019*(k-5.5),i*.254),(.008,.005,.028),'Etched')
    # Separate metal ID plate with recessed perimeter and threaded inserts.
    cap(m,(-.503,-.348,.042),(.026,.333,.194),'CapSeal',.017)
    cap(m,(-.523,-.348,.042),(.018,.325,.187),'FlightMetal',.014)
    placard(m,0,(-.535,-.348,.043),.308)
    for i in both():
        for j in both():sockethead(m,(-.537,-.348+i*.138,.043+j*.067),.006,'Petrol')
    cap(m,(-.509,-.33,-.123),(.023,.305,.115),'Baffle',.021)
    for j in range(19):
        m.box((-.522,-.33+(j-9)*.014,-.121),(.024,.007,.091),'FlightMetal',rot(.373))
    m.cyl((-.518,.437,-.118),.039,.071,'Titan',22,'X')
    m.cyl((-.558,.437,-.118),.033,.009,'Iron',22,'X')
    m.cyl((-.568,.437,-.118),.023,.013,'BlackGlass',22,'X')
    with m.at(tr((-.553,.381,.072))@rot(pi/2,'X')):
        m.box((0.,0.,0.),(.026,.106,.089),'Baffle')
    for j in range(6):
        m.box((-.568,.382,.029+.017*j),(.016,.078,.007),'Etched',rot(.41,'Y'))
    for s in both():
        cap(m,(-.459,.317*s,-.318),(.093,.264,.068),'FlightMetal',.021)
        m.box((-.511,s*.317,-.318),(.019,.219,.031),'CapSeal')
        for k in range(8):m.box((-.523,s*.317+(k-3.5)*.023,-.318),(.008,.019,.016),'Diagnostic')
        for j in both():sockethead(m,(-.509,.317*s+.111*j,-.301),.0056)
        m.cyl((-.628,s*.577,.292),.061,.128,'Baffle',32,'Y')
        m.cyl((-.628,s*.624,.292),.064,.007,'Titan',32,'Y')
        m.cyl((-.628,s*.646,.292),.049,.022,'Etched',32,'Y')
        m.cyl((-.628,s*.661,.292),.031,.018,'Petrol',16,'Y')
        sockethead(m,(-.628,s*.67,.292),.019,'Inconel','Y',s)
        m.cyl((-.628,s*.463,.292),.039,.136,'Inconel',28,'Y')
        m.cyl((-.628,s*.404,.292),.046,.017,'Baffle',28,'Y')
        m.cyl((-.628,s*.377,.292),.035,.042,'Titan',28,'Y')
        for x,z in [(-.606,.315),(-.403,.336)]:
            m.cyl((x,s*.57,z),.022,.047,'Inconel',14,'Y')
        m.beam((-.365,s*.594,.338),(-.625,s*.558,.292),.056,.061,'FlightMetal')
        m.beam((-.388,s*.594,.327),(-.613,s*.553,.283),.039,.067,'Baffle')
        m.beam((-.386,s*.589,.29),(-.571,s*.561,.292),.023,.027,'Titan')
        m.cyl((-.628,s*.127,.292),.031,.009,'Tube',24,'Y')
    flutes(m,-.628,0.,.292,.028,.701,'Inconel',37)
    m.cyl((-.628,0.,.292),.029,.199,'GripPaint',32,'Y')
def objective(m):
    with m.at(rot(-pi/2,'Y')):
        m.cyl(ZERO,.147,.131,'Baffle',56)
        m.lathe([(.07,.027),(.152,.027),(.157,.04),(.157,.063),(.151,.07),(.149,.076),
            (.139,.081),(.139,.093),(.125,.099),(.113,.112),(.106,.119),(.088,.119),(.079,.112),(.069,.092)],'FlightMetal',72)
        m.ring((0,0,.099),.108,.129,.007,'Baffle',56)
        m.ring((0,0,.107),.111,.117,.007,'Inconel',48)
        for i,th in enumerate(angles(65)):
            with m.at(rot(th)):
                m.box((.143,0.,.076),(.009,.004,.011),'Titan')
                if i%5==1:m.box((.154,0.,.053),(.01,.003,.033),'CapSeal')
        m.ring((0,0,.12),.086,.109,.006,'Baffle',48)
        m.ring((0,0,.124),.082,.086,.005,'Inconel',48)
        m.ring((0,0,.129),.078,.081,.003,'Titan',48)
        m.ring((0,0,.122),.066,.071,.008,'WhiteTube',64,-1.371,-.281)
        m.ring((0,0,.122),.066,.071,.008,'WhiteTube',64,1.84,2.84)
        m.ring((0,0,.125),.069,.073,.009,'Baffle',56)
        m.cyl((0.,0.,.104),.07,.018,'CapSeal',68)
        for i in range(12):
            with m.at(rot(tau*i/12)):
                m.extrude([(.014,-.028),(.052,-.021),(.062,.01),(.051,.021),(.026,.008)],.114,.116,'Baffle' if i%3 else 'Iron')
        m.cyl((0,0,.119),.027,.008,'BlackGlass',40)
        m.ball((0,0,.123),(.059,.059,.019),'OpticalGlass',56,22)
        m.ring((0.,0.,.117),.059,.064,.017,'Inconel',56)
        for i,a in enumerate(angles(12,.24)):sockethead(m,circle(.096,a,.124),.0041,'Titan','Z')
        for j in range(11):
            t=-.56+j*.071
            with m.at(rot(t)):m.box((.126,0.,.101),(.014 if j%5==0 else .006,.002,.004),'Cartridge' if j else 'Carmine')
    for i in (-1,1):
        with m.at(tr((-.091,.213,.054*i))@rot(-pi*.5,'Y')):
            m.cyl(ZERO,.039,.081,'Baffle',27)
            m.ring((0.,0.,.034),.027,.042,.026,'FlightMetal',36)
            m.ring((0.,0.,.051),.021,.034,.008,'Inconel',28)
            m.cyl((0.,0.,.049),.021,.007,'BlackGlass',30)
            m.cyl((0.,0.,.055),.017,.005,'WhiteTube' if i==1 else 'Diagnostic',34)
            for j in range(4):m.box((.0075*(j-1.5),0.,.058),(.0013,.028,.002),'Baffle')
def berth(m):
    # Pad crown 220.7 mm. Ribs are relieved under the four damper feet.
    for i in range(11):
        y=(i-5)*.131
        for s in both():
            if .369<abs(y)<.607:
                m.box((.078*s,y,.216),(.144,.035,.008),'Iron')
            else:
                m.box((.232*s,y,.219),(.413,.051,.011),'Iron')
                m.box((.232*s,y+.021,.226),(.404,.008,.003),'FlightMetal')
    for s in both():
        # Rails for the moving hook carriages. All material stays below Z 0.21
        # along Y = 1.015 .. 1.486 except the two outboard guide blocks.
        m.box((0,s*.923,.222),(1.26,.133,.09),'Iron')
        m.box((0,s*.932,.275),(1.141,.097,.026),'Titan')
        m.box((0,s*.937,.29),(.891,.025,.012),'CapSeal')
        for k in range(15):
            m.box(((k-7)*.059,s*.937,.301),(.051,.017,.008),'Diagnostic')
        for j in both():
            x=.264*j;y=s*.491
            m.cyl((x,y,.217),.096,.0074,'CapSeal',36)
            m.ring((x,y,.232),.066,.105,.043,'Etched',36)
            m.ring((x,y,.252),.071,.096,.009,'Inconel',36)
            m.ring((x,y,.247),.098,.113,.004,'Iron',36)
            for a in angles(7):sockethead(m,(x+.086*cos(a),y+.086*sin(a),.257),.006,'Titan','Z')
            m.cyl((j*.683,.801*s,.301),.037,.241,'Inconel',28)
            for h in (.235,.39,.404,.421):m.cyl((j*.683,.801*s,h),.043,.009,'Baffle',23)
            m.cyl((j*.683,.801*s,.453),.041,.064,'Iron',22)
            m.cyl((j*.683,.801*s,.451),.0417,.019,'GripPaint',22)
            m.cyl((j*.683,.801*s,.486),.031,.009,'Titan',20)
            sockethead(m,(j*.683,.801*s,.491),.011,'Baffle','Z')
            for k in range(4):
                m.box((.689*j,(.291+.123*k)*s,.213),(.095,.051,.013),'GripPaint',rot(.471*s*j))
            # Identifiable bushings and a genuine slot for lateral movement.
            m.box((j*.547,1.203*s,.253),(.086,.416,.121),'Petrol')
            m.box((j*.547,1.195*s,.318),(.066,.397,.016),'Titan')
            for k in (-.216,.216):
                sockethead(m,(j*.547,1.265*s+k,.403),.012,'Iron','Z')
            m.cyl((j*.547,1.281*s,.366),.021,.504,'Inconel',24,'Y')
            for k in (1.049,1.481):
                m.box((j*.547,k*s,.351),(.089,.069,.09),'FlightMetal')
            m.box((j*.547,1.365*s,.192),(.129,.399,.087),'Baffle')
            m.box((j*.536,1.392*s,.131),(.167,.239,.064),'Iron')
        m.chamfer((-.77,s*.671,.158),(.16,.518,.176),.032,'Petrol')
        m.box((-.842,s*.671,.159),(.046,.456,.077),'Baffle')
        for n in range(9):m.box((-.871,s*.671+(n-4)*.046,.162),(.012,.043,.033),'Diagnostic')
        for j in both():sockethead(m,(-.866,.671*s+j*.197,.216),.012)
        for j in range(15):
            m.box((-.724,.731*s-j*.045*s,.219),(.119,.009,.011),'CapSeal')
    m.box((-.804,0,.172),(.128,.812,.22),'Soot')
    m.box((-.873,0,.174),(.017,.462,.227),'FlightMetal')
    placard(m,2,(-.884,0,.179),.416)
    for j in both():
        for k in both():
            sockethead(m,(-.886,.215*j,.182+k*.099),.009)
        for n in range(6):
            m.box((-.871,.309*j,.108+.024*n),(.018,.127,.01),'Titan',rot(.373,'Y'))
    # Independent service inlet. A free connector does not magically plug itself in on landing.
    m.box((.242,1.567,.099),(.364,.474,.189),'Iron')
    m.chamfer((.242,1.696,.239),(.339,.352,.276),.061,'Petrol')
    m.chamfer((.242,1.696,.382),(.327,.313,.028),.041,'Titan')
    m.cyl((.242,1.696,.411),.105,.079,'Iron',32)
    m.ring((.242,1.696,.454),.064,.098,.048,'GripPaint',32)
    m.ring((.242,1.696,.461),.057,.074,.034,'Titan',32)
    m.cyl((.242,1.696,.444),.056,.011,'CapSeal',32)
    for t in angles(5):
        m.cyl((.242+.019*cos(t),1.696+.019*sin(t),.453),.006,.011,'Inconel',12)
    placard(m,3,(.068,1.696,.251),.187)
def cleat(m):
    m.chamfer((0.,0.,.02),(.926,.211,.301),.043,'Baffle')
    m.chamfer((0.,0.,.154),(.911,.208,.087),.036,'FlightMetal')
    m.chamfer((0.,-.027,.197),(.86,.197,.017),.023,'CapSeal')
    m.box((0,-.164,.142),(.613,.065,.079),'GripPaint')
    m.box((0,-.196,.142),(.619,.019,.058),'CapSeal')
    for n in range(19):
        m.box((-.387+.043*n,-.013,.206),(.018,.158,.006),'Iron')
    for i in both():
        m.chamfer((i*.379,-.013,.166),(.126,.219,.093),.017,'Titan')
        m.cyl((i*.381,0,.046),.071,.318,'Etched',20,'Y')
        m.cyl((i*.381,.131,.046),.056,.087,'CapSeal',20,'Y')
        for j in range(4):
            m.cyl((i*.381,.124+j*.016,.046),.062,.006,'FlightMetal',18,'Y')
        m.cyl((i*.451,0,.012),.063,.09,'Iron',26,'X')
        m.cyl((i*.486,0,.012),.049,.047,'FlightMetal',30,'X')
        sockethead(m,(i*.514,.0,.012),.029,'Inconel','X',i)
        with m.at(tr((i*.547,0.,-.032))@rot(pi*.5,'X')):
            m.ring(ZERO,.023,.032,.146,'FlightMetal',24)
            m.ring((0.,0.,.052),.023,.033,.009,'Baffle',24)
        m.box((i*.5,0.,-.022),(.045,.092,.062),'Iron')
        m.box((i*.433,.0,-.084),(.099,.178,.142),'Iron')
        m.box((i*.445,.046,-.067),(.09,.112,.164),'Petrol')
        for j in both():sockethead(m,(i*.379,j*.063,.216),.012,'Inconel','Z')
    for j in range(11):
        m.box((-.273+j*.055,.109,-.011),(.025,.022,.137),'Bonded')
    placard(m,13,(0.,-.003,.213),.315,'Z')

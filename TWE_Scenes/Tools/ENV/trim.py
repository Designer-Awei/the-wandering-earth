"""COR-04 | brake console. Lever angle is measured from vertical."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface import *
def station():
    a=Asset('COR-04','Machinery','Governor')
    m=Mesh()
    # Split cast pedestal, narrow base with anchor feet.
    m.chamfer((.112,0,.042),(.73,1.49,.084),.099,'Lead')
    for i in both():
        m.chamfer((.123,i*.508,.423),(.417,.214,.747),.045,'Graphite')
        m.chamfer((.124,i*.509,.197),(.458,.258,.308),.039,'Steel')
        m.box((-.092,i*.512,.493),(.055,.153,.426),'Orange')
        for k in both():m.cyl((.115+k*.271,i*.599,.091),.036,.067,'Nickel',6)
        for j in range(4):
            z=.122+j*.139
            m.box((.329,i*.503,z),(.082,.191,.042),'Nickel')
    for j in range(6):
        y=.044*(j-2.5)
        hardline(m,[(.176,y,.737),(.176,y,.52),(.193,y,.375),(.362,y,.188),(.381,y,.095)],.018,'Rubber' if j%3 else 'Rescue',steps=8)
    m.chamfer((.024,0,.759),(.931,1.818,.218),.138,'Jet')
    m.chamfer((.025,0,.887),(.956,1.828,.079),.124,'Alloy')
    m.chamfer((.048,0,.937),(.844,1.747,.055),.092,'Graphite')
    for s in both():
        hoist(m,(-.428,s*.625,.829),.325,.019,'Ochre',rot(pi))
        m.box((-.465,s*.569,.872),(.023,.563,.023),'Warm')
        for j in range(3):
            m.cyl((-.344+j*.313,s*.829,.961),.018,.032,'Nickel',8)
    # Pivot bearing stanchions, safety latch and hazard bands.
    m.chamfer((-.098,.226,.974),(.527,.548,.023),.05,'Lead')
    for j in both():
        with m.at(tr((-.074,.226+j*.167,1.037))):
            m.chamfer((0,0,-.006),(.173,.082,.123),.024,'Steel')
            m.cyl(ZERO,.078,.092,'Lead',32,'Y')
            with m.at(rot(-pi*j/2,'X')):
                m.ring((0,0,.048),.054,.081,.009,'Nickel',36)
                m.ring((0,0,.051),.059,.067,.009,'Ochre',36)
                for t in angles(8):
                    m.cyl(circle(.069,t,.055),.005,.009,'Steel',6)
            m.box((-.08,.005*j,-.018),(.025,.071,.078),'Rubber')
            for n in range(4):
                m.box((-.094,0.,-.04+.016*n),(.006,.057,.006),'Nickel' if not n else 'Steel')
            m.cyl((-.088,0.,.018),.009,.016,'Jet',14,'X')
            m.cyl((-.096,0.,.018),.007,.005,'Honey' if j>0 else 'Green',14,'X')
            m.cyl((0,j*.061,0),.053,.044,'Steel',24,'Y')
            m.cyl((0,j*.092,0),.031,.031,'Nickel',8,'Y')
        for k in range(5):
            m.box((-.292+.078*k,.226+j*.23,.987),(.04,.054,.005),'White',rot(.46))
    m.box((-.108,.226,.986),(.467,.214,.01),'Seal')
    for j in range(11):
        x=-.255+.034*j
        for y in (.141,.311):
            m.box((x,y,.992),(.011,.045,.007),'Rubber')
    for xx in (-.332,.14):
        for yy in (.011,.421):
            m.cyl((xx,yy,.988),.012,.009,'Jet',18)
            m.cyl((xx,yy,.995),.008,.009,'Nickel',6)
    for y in (.033,.427):
        m.box((-.289,y,.994),(.067,.014,.014),'Ochre')
    # Layered console, upper face oriented toward the player.
    with m.at(tr((.137,-.387,1.205))@rot(-.231,'Y')):
        m.chamfer((.014,0,0),(.162,.814,.496),.026,'Graphite')
        m.box((-.069,0,0),(.047,.783,.456),'Nickel')
        m.box((-.095,0,0),(.017,.747,.414),'Jet')
        m.box((-.122,0,.233),(.168,.821,.037),'Lead')
        for i in both():
            m.box((-.128,i*.39,0),(.144,.036,.481),'Steel')
            for j in both():m.cyl((-.204,i*.393,j*.198),.01,.013,'Alloy',8,'X')
        for j in range(6):m.box((-.116,-.329+j*.039,-.201),(.02,.027,.008),'Green' if j<2 else 'Lead')
        m.card((-.106,0,.002),(0,-.704,0),(0,0,.384),'Horizon')
    m.chamfer((.225,.81,1.021),(.416,.573,.122),.061,'Steel')
    m.box((.014,.805,1.021),(.014,.423,.095),'Lead')
    m.box((.005,.746,1.021),(.009,.241,.079),'Jet')
    for j in range(15):
        m.box((.001,.641+.015*j,1.021),(.011,.008,.064),'Steel',rot(-.31,'Z'))
    m.box((.006,.941,1.021),(.009,.121,.076),'Nickel')
    m.card((-.001,.941,1.021),(0,-.117,0),(0,0,.064),'BrakePlates',(.751,.001,.999,.249))
    for y in (.608,1.004):
        for z in (.992,1.051):
            m.cyl((.003,y,z),.008,.016,'Nickel',12,'X')
            m.cyl((-.005,y,z),.004,.004,'Jet',6,'X')
    for s in both():
        m.box((.089,.795+s*.174,1.084),(.109,.046,.014),'Jet')
        m.box((.089,.795+s*.174,1.092),(.088,.033,.011),'Steel')
        for n in range(3):
            m.box((.067+.023*n,.795+s*.174,1.099),(.014,.018,.008),'Honey' if n==1 else 'Tar')
    for s in both():
        m.rod((.269,.769,.792),(.244,.811+.191*s,1.226),.036,'Nickel',16)
        m.cyl((.207,.811+.169*s,1.139),.038,.226,'Graphite',18)
        m.cyl((.207,.811+.169*s,1.103),.044,.024,'Nickel',18)
    for i in range(3):
        hardline(m,[(.223,.797+.063*i,1.371),(.346,.797+.049*i,1.341),(.436,.747+.041*i,1.172),(.404,.652+.028*i,.884)],.018,'Rubber','Nickel')
    with m.at(tr((.136,.821,1.383))@rot(.115)@rot(-.233,'Y')):
        m.chamfer(ZERO,(.136,.498,.382),.016,'Jet')
        m.box((-.064,0,.0),(.058,.487,.321),'Alloy')
        m.box((-.088,0,-.002),(.034,.472,.298),'Tar')
        m.card((-.107,0,.007),(0,-.457,0),(0,0,.252),'TrimBand')
        for s in both():
            m.box((-.091,s*.237,.0),(.041,.017,.33),'Steel')
            m.box((-.083,.0,.17*s),(.067,.482,.028),'Graphite')
            for z in (-.152,.152):
                m.cyl((-.118,.233*s,z),.009,.018,'Nickel',12,'X')
                m.cyl((-.128,.233*s,z),.004,.004,'Tar',6,'X')
            m.cyl((.062,s*.179,-.241),.028,.231,'Steel',20)
            m.cyl((.062,s*.179,-.284),.034,.059,'Nickel',20)
        for i in range(9):
            m.box((-.108,-.191+i*.047,-.142),(.021,.038,.013),'Green' if i==1 else 'Lead')
        m.box((-.131,0,.189),(.179,.497,.023),'Jet')
        m.box((-.213,0,.188),(.023,.461,.012),'Nickel')
    for s in both():
        m.cyl((.246,-.387+.257*s,1.056),.049,.211,'Graphite',16)
        m.cyl((.246,-.387+.257*s,1.016),.053,.048,'Nickel',16)
    for j in range(16):
        y=-.755+j*.083
        m.box((.329,y,.944),(.146,.069,.023),'Lead')
        m.cyl((.378,y,.964),.013,.018,'Nickel',6)
    # Protection shroud, mechanical keycaps, individual push bottoms and feedback windows.
    def plate(j,x,y,z,w=.061):
        u=j%4*.25;v=1-j//4*.25
        m.card((x,y,z),(0,-w,0),(w*.5,0,0),'BrakePlates',(u+.001,v-.249,u+.249,v-.001))
    for i in range(8):
        y=-.169-i*.082
        m.chamfer((-.228,y,.987),(.107,.081,.039),.008,'Steel')
        m.chamfer((-.234,y,1.007),(.081,.071,.029),.008,'Tar')
        m.chamfer((-.236,y,1.021),(.072,.064,.026),.007,'Brick' if i in (0,6) else 'Lead')
        plate(i,-.24,y,1.035,.061)
        m.box((-.216,y,1.036),(.009,.031,.006),'Green' if i in (1,3) else 'Honey' if i==0 else 'Graphite')
        m.box((-.351,y,.964),(.061,.073,.013),'Jet')
        m.cyl((-.355,y,.977),.021,.012,'Graphite',16)
        m.cyl((-.355,y,.984),.011,.009,'Green' if i==1 else 'Tar',16)
    for s in both():
        y=-.455+s*.352
        hardline(m,[(-.329,y,.967),(-.329,y,1.039),(-.307,y,1.061),(-.166,y,1.061),(-.141,y,1.036),(-.141,y,.966)],.009,'Nickel','Lead',14)
    m.box((-.111,-.447,.97),(.074,.642,.014),'Lead')
    for i in range(25):
        y=-.151-i*.024
        m.box((-.116,y,.98),(.05,.011,.009),'Tar')
    for j in range(3):
        y=.498+.138*j
        m.cyl((-.236,y,.977),.051,.039,'Steel',32)
        m.cyl((-.236,y,1.005),.042,.046,'Nickel',32)
        m.cyl((-.236,y,1.027),.036,.044,'Jet',32)
        for n in range(18):
            theta=n*tau/18.
            m.box((-.236+.038*cos(theta),y+.038*sin(theta),1.031),(.004,.007,.038),'Rubber',rot(theta))
        for t in range(16):
            with m.at(tr((-.236,y,1.002))@rot(t*.33-.94)):
                m.box((.045,0.,0.),(.009,.002,.006),'White' if t<12 else 'Orange')
        m.box((-.251,y,1.049),(.027,.004,.005),'White',rot(.361-j*.283))
        plate(10+j,-.348,y,.968,.092)
    for code,x,y in [(8,-.327,.227),(9,.161,.226)]:
        m.box((x,y,1.038),(.06,.139,.017),'Jet')
        plate(code,x,y,1.0476,.111)
    for k in range(4):
        for s in both():
            xx=-.354+k*.242
            m.cyl((xx,s*.886,.934),.011,.021,'Jet',8)
    m.chamfer((-.329,-.025,.983),(.112,.115,.042),.018,'Steel')
    m.cyl((-.329,-.025,1.028),.048,.059,'Rubber',24)
    m.cyl((-.329,-.025,1.046),.051,.024,'Nickel',24)
    atlas(m,8,(-.461,0,.754),(0,-.356,0),(0,0,.174))
    m.cyl((-.329,-.025,1.051),.038,.017,'Tar',24)
    a.one('Plinth',m,bevel=.003,segments=2,collision='complex',sockets={'LeverPivot':[-.074,.226,1.037]})
    m=Mesh()
    m.cyl(ZERO,.041,.227,'Steel',32,'Y')
    for i in both():
        m.box((0,i*.089,.164),(.043,.036,.322),'Steel')
        for z in (.05,.304):
            m.cyl((0,i*.089,z),.023,.041,'Nickel',16,'Y')
            m.cyl((0,i*.108,z),.016,.006,'Jet',16,'Y')
            m.cyl((0,i*.112,z),.01,.007,'Steel',6,'Y')
        m.box((-.004,i*.089,.209),(.044,.04,.133),'Rescue')
        m.cyl((0,i*.089,.334),.038,.047,'Steel',24,'Y')
        m.cyl((0,i*.172,.334),.046,.021,'Steel',32,'Y')
        m.cyl((0,i*.172,.334),.047,.007,'Ochre',32,'Y')
        m.cyl((0,i*.183,.334),.031,.006,'Jet',32,'Y')
        m.cyl((0,i*.186,.334),.019,.012,'Nickel',8,'Y')
        m.cyl((0,i*.191,.334),.009,.005,'Tar',6,'Y')
    m.cyl((0,0,.334),.023,.35,'Nickel',20,'Y')
    m.cyl((0,0,.334),.034,.289,'Cherry',24,'Y')
    for i in range(14):m.cyl((0,-.121+i*.0186,.334),.035,.005,'Rescue',20,'Y')
    for i in both():m.cyl((0,.134*i,.334),.035,.009,'Warm',20,'Y')
    a.one('Handle',m,tf((-.074,.226,1.037),ry=radians(18)),.002,2,sockets={'Lever_01':[0,0,.334]},movable=True)
    m=Mesh();m.cyl(ZERO,.031,.032,'Cherry',16);m.cyl((0,0,.021),.022,.013,'Marker',16)
    a.one('Release',m,tr((-.329,-.025,1.066)),.003,2,movable=True)
    a.finish()
if __name__=='__main__':
    palette('Horizon','ffffff',0,.6,1,shader='Horizon',maps={'Field':'T_SH_Field.png','Sunfall':'T_PH_Dusk.hdr','Readout':'T_COR_Telemetry_Panel.png'},scalar={'Phase':.0,'Wind':1.})
    palette('TrimBand','ffffff',0,.6,1,shader='TrimBand',maps={'Face':'T_COR_Trim_Panel.png','Numbers':'T_COR_Numeric_Panel.png'},scalar={'Brake':.0,'Coast':.0})
    palette('Brick','903b33',.41,.39,wear=.31,ice=0.)
    palette('BrakePlates','ffffff',.224,.437,0,'T_COR_Labels.png')
    station();save_palette()

"""Service decks, moving equipment pallets and segmented outboard docking arcs."""
from orbwork import *

def gutter(a):
    m=Mesh()
    for d in both():
        z=2.958*d
        for x,y,h,w,c in [(66.649,.0,.31,.231,'Invar'),(67.21,.0,.391,.193,'Tungsten'),(68.067,.0,.23,.166,'BrightAlloy'),(71.478,.0,.334,.218,'Radiator'),(72.63,.0,.471,.089,'Heatpipe')]:
            m.ring((0,0,z+y),x-w/2,x+w/2,h,c,9,-pi/24,pi/24)
        for j in range(21):
            with m.at(rot((j-10)*pi/252)):
                m.box((67.226,0,d*2.886),(1.816,.127,.469),'Tungsten')
                m.rod((66.447,0,d*3.236),(68.133,.855,d*3.246),.079,'Invar',6)
                m.box((71.773,0,d*2.873),(1.914,.115,.337),'Invar')
                if j%3==1:
                    m.box((67.046,0,d*3.224),(.511,.421,.393),'BrightAlloy')
                    m.box((67.146,0,d*3.519),(.156,.221,.211),'ArcWindow' if j%5 else 'AirWindow')
    for d in both():
        m.rod((61.533,1.21*d,1.173),(48.14,.664*d,1.23),.186,'Invar',8)
        m.rod((61.536,1.21*d,-1.173),(48.14,.664*d,1.23),.145,'BrightAlloy',8)
        m.rod((48.14,.664*d,1.23),(10.94,1.878*d,3.023),.051,'Radiator',6)
        m.rod((48.14,.664*d,1.23),(10.94,1.878*d,-2.741),.043,'Invar',6)
    m.box((48.33,0,1.212),(.681,1.711,.591),'Invar')
    m.box((48.323,0,1.567),(.327,1.029,.251),'ArcWindow')
    a.part('Rim',m)

def panels(a,index):
    m=Mesh()
    rng=random.Random(31+3197*index)
    C=['Invar','Radiator','Heatpipe','Tungsten','Tungsten','BrightAlloy']
    for j in range(6):
        with m.at(rot((j-2.5)*pi/72)):
            if (j+index)%2==0:
                m.rod((73.6,-1.582,1.827),(73.6,1.594,1.827),.142,'Invar',7)
                for y in (-1.487,.711,1.478):
                    m.box((73.41,y,.312),(.443,.183,3.211),'Tungsten')
                    if j==2:
                        m.box((73.62,y,1.33),(.259,.12,.358),'AirWindow')
            with m.at(tr((69.663,0.,2.863))):
                for k in range(4):
                    for p in range(2):
                        x=1.336*(p-.5);y=(k-1.5)*.729
                        if rng.random()<.23:continue
                        h=rng.uniform(.094,.273)
                        m.chamfer((x,y,h*.34),(1.261,.687,h),.078,rng.choice(C))
                        if rng.random()<.57:continue
                        for s in both():
                            m.box((x+s*.381,y,h),(.217,.471,.118),'FrostWhite' if k==2 else 'Tungsten')
                            if rng.random()<.101:
                                m.box((x+s*.381,y,h+.091),(.112,.419,.082),'AirWindow')
                for k in range(rng.randrange(1,5)):
                    x=-1.09+k*.237
                    m.rod((x,-1.533,.344),(x,1.513,.344),.071,rng.choice(C),7)
                    for y in (-1.3,.939):
                        m.rod((x,y,.344),(x,y+.156,.344),.12,'Tungsten',7)
                if (j+index)%3==1:
                    m.chamfer((.557,.016,.472),(1.347,2.176,.946),.181,'Tungsten')
                    m.chamfer((.51,-.189,.939),(.971,1.54,.214),.113,'Radiator')
                    for y in both():
                        m.box((.528,.927*y,.967),(1.178,.176,.247),'Invar')
                        for k in range(5):
                            m.box((.13+k*.197,-.361,1.096),(.078,1.009,.116),'Heatpipe')
                        m.box((.193,.669*y,1.153),(.271,.193,.119),'AirWindow')
                elif j%2==0:
                    m.cyl((.747,.145,.38),.603,.622,'Invar',14)
                    m.cyl((.747,.145,.713),.661,.09,'Heatpipe',14)
                    m.cyl((.747,.145,.772),.493,.094,'Tungsten',14)
                    m.cyl((.747,.145,.839),.336,.11,'Radiator',14)
            if (index*7+j)%5==2 and index!=1:
                # Latch, twin nav/inspection lamps and offset service rails.
                m.chamfer((73.383,.366,1.85),(1.736,.967,1.411),.123,'Radiator')
                m.chamfer((73.649,.317,2.661),(1.243,.872,.351),.103,'Tungsten')
                for s in both():
                    m.rod((72.06,.826*s,2.81),(75.271,.892*s,3.329),.093,'Heatpipe',7)
                    m.rod((72.567,.83*s,1.017),(75.28,.891*s,3.33),.079,'Invar',7)
                    m.box((75.249,.898*s,3.36),(.632,.437,.403),'Invar')
                    m.box((75.424,.901*s,3.593),(.315,.216,.163),'AirWindow')
            if j in (2,5):
                m.box((66.862,0,3.141),(1.741,1.227,.843),'Tungsten')
                for d in both():
                    m.rod((65.853,d*.513,3.57),(69.447,d*.513,3.464),.103,'BrightAlloy',7)
                m.box((66.64,0,3.661),(.469,.789,.264),'Heatpipe')
                m.box((66.633,0,3.854),(.292,.526,.141),'AirWindow')
    a.part('PalletStrip'+str(index),m)
def flying(a):
    from outer import arc
    m=Mesh()
    for s in both():
        arc(m,86.6,s*.612,.122,.281,'Radiator')
        arc(m,87.4,s*.612,.581,.28,'Ivory')
        arc(m,78.53,s*1.094,.191,.148,'BrightAlloy')
        for j in range(10):
            th=(j-5)*pi/120
            m.rod(circle(86.6,th,.59*s),circle(87.39,th+pi/120,-.59*s),.069,'Invar',6)
            m.rod(circle(86.6,th,.59*s),circle(87.39,th,.59*s),.077,'Ivory',6)
            m.rod(circle(87.39,th,.59*s),circle(87.39,th+pi/120,-.59*s),.066,'Radiator',6)
        m.rod((72.712,1.339*s,1.076),(87.12,1.02*s,.613),.182,'Invar',9)
        m.rod((72.712,1.339*s,-1.076),(87.12,1.02*s,-.613),.182,'BrightAlloy',9)
        m.rod((79.211,1.311*s,.813),circle(87.12,s*.094,.613),.083,'Invar',6)
        m.rod((78.791,1.311*s,-.813),circle(87.12,s*.094,-.613),.069,'Invar',6)
    for j in range(6):
        x=73.118+j*2.311
        m.box((x,0,0),(.211,2.647,1.721),'Invar')
        for s in both():
            m.rod((x,1.233*s,-.803),(x+2.312,1.203*s,.762),.087,'Radiator',7)
            m.rod((x,1.233*s,.841),(x+2.312,-1.203*s,.762),.077,'Heatpipe',7)
    m.chamfer((87.06,0,0),(3.991,4.911,1.911),.443,'Tungsten')
    for j in range(4):
        m.box((86.881,(j-1.5)*1.131,1.086),(3.664,.992,.31),'FrostWhite')
    a.part('Peripheral',m)
def instruments(a):
    m=Mesh()
    for d in both():
        m.box((34.114,2.431*d,2.152),(49.463,.226,.251),'Heatpipe')
        for j in range(11):
            x=12.497+j*4.36
            m.rod((x,2.421*d,2.121),(x+.943,d*1.732,1.447),.147,'Invar',6)
            m.rod((x,2.421*d,2.121),(x-.941,d*1.712,1.396),.067,'Invar',6)
            if j%2:
                m.box((x+.411,d*2.48,1.071),(3.841,.397,2.288),'Invar')
                for k in range(6):
                    m.box((x-1+k*.622,d*2.699,1.183),(.478,.291,1.761),'Radiator')
            for k in range(3):
                r=d*(1.356-k*.251)
                m.rod((x-1.,r,2.44),(x+3.361,r,2.441),.081,'Tungsten' if k!=1 else 'BrightAlloy',7)
            if j%3==0:
                m.cyl((x,.41*d,2.119),.391,3.988,'Invar',10,'X')
                m.cyl((x+.427,d*.41,2.119),.457,.272,'Heatpipe',10,'X')
                m.cyl((x-.797,d*.41,2.119),.427,.29,'Tungsten',10,'X')
            if j%4==2:
                m.box((x,2.764*d,0),(2.78,1.022,2.669),'BrightAlloy')
                m.box((x,3.312*d,0),(2.277,.411,2.133),'Tungsten')
        m.rod((8.877,d*2.,6.4),(60.177,d*3.151,2.117),.087,'Invar',7)
        m.rod((8.377,d*2.,6.274),(60.177,d*3.151,2.021),.037,'Tungsten',6)
    a.part('Umbilical',m)
def details(a):
    gutter(a);flying(a);instruments(a)
    for i in range(3):panels(a,i)

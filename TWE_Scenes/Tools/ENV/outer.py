"""Pressure wheel, independent concentrator, stationary spine and drive.
Everything is built in axis space. Repeated arcs share FBX meshes in Unreal.
"""
from orbwork import *

palette('Ivory','b3b5b3',.31,.339,ice=0,wear=.279)
palette('BrightAlloy','cdcece',.733,.192,ice=0,wear=.159)
palette('Radiator','4e555c',.65,.229,ice=0,wear=.397)
palette('AirWindow','b9eaff',.05,.322,6.83)
palette('DriveGlow','61cfff',0,.32,42.)
palette('SunGlass','725438',.644,.352,ice=0,wear=.24)
palette('ArcWindow','8c9eaf',0,.27,1.33)
def arc(m,r,z,w,h,c,cut=.0,n=7,angle=pi/24):
    m.ring((0,0,z),r-w/2,r+w/2,h,c,n,-angle+cut,angle-cut)
def line(m,r,z,t,c,start=-pi/24,end=pi/24,n=6):
    pts=[circle(r,start+(end-start)*j/n,z) for j in range(n+1)]
    segments(m,pts,t,c,'Heatpipe',7)
def cagearc(m,ri,ro,d,c,steps,k=1.):
    delta=pi/24
    for s in both():
        arc(m,ri,d*s,.237*k,.264*k,c,n=steps)
        arc(m,ro,d*s,.279*k,.264*k,c,n=steps)
    for j in range(steps):
        a=-delta+2*delta*j/steps
        b=a+2*delta/steps
        for s in both():
            u,v=(ri,ro) if j%2 else (ro,ri)
            m.rod(circle(u,a,s*d),circle(v,b,s*d),.089*k,c,7)
            m.rod(circle(ri,a,s*d),circle(ro,a,s*d),.072*k,'Invar',7)
            r=ri if s==1 else ro
            m.rod(circle(r,a,-d),circle(r,a,d),.095*k,'FrostWhite',7)
            m.rod(circle(r,a,d*(s if j%2 else -s)),circle(r,b,d*(-s if j%2 else s)),.065*k,c,7)
def cabin_sector(a):
    """Double skin with two distinct pressure barrels, heat conduits and service ledges."""
    m=Mesh()
    rng=random.Random(738189)
    arc(m,68.85,0.,4.94,4.781,'Baffle',.00061)
    arc(m,69.789,0.,5.67,3.835,'Radiator',.0008)
    arc(m,71.986,0.,2.482,2.31,'Tungsten',.00201)
    for z,r,t,c in [(-2.49,67.31,.12,'Invar'),(2.535,67.51,.181,'Heatpipe'),(-2.611,69.954,.131,'Heatpipe'),
                    (1.1,73.01,.16,'Heatpipe'),(-1.12,73.,.18,'BrightAlloy'),(1.272,65.646,.09,'Tungsten'),
                    (-1.69,65.711,.34,'Tungsten'),(0,65.944,.421,'Heatpipe')]:
        line(m,r,z,t,c)
    for s in both():
        arc(m,70.96,s*2.399,1.3,.237,'BrightAlloy',.00073)
        arc(m,71.945,s*2.46,.475,.197,'Invar',.00084)
        arc(m,72.371,s*2.086,.382,.28,'Tungsten')
        arc(m,65.23,s*2.126,.19,.37,'FrostWhite')
        arc(m,64.91,s*2.454,.171,.192,'Invar')
        for j in range(9):
            with m.at(rot((j-4)*pi/108)):
                m.rod((64.93,0,s*2.44),(67.23,0,s*2.43),.068,'Invar',7)
                m.rod((64.91,0,s*2.44),(66.79,0,s*.969),.081,'Invar',7)
                m.box((69.828,0,2.5*s),(2.81,1.922,.254),rng.choice(['Ivory','Invar','FrostWhite','Tungsten','Heatpipe']))
                m.box((69.796,-.81,2.69*s),(3.535,.102,.16),'Tungsten')
                m.box((71.682,0,2.497*s),(.671,1.913,.143),'Invar')
                if j%3==0:
                    for t in both():
                        m.box((69.671,t*.281,2.706*s),(1.693,.476,.189),'Tungsten')
                        for x in range(7):m.box((69.018+x*.211,t*.281,2.814*s),(.058,.447,.047),'Heatpipe')
                else:
                    w=rng.uniform(.634,1.321)
                    m.chamfer((69.389,0,2.72*s),(w,1.274,.204),.16,'Radiator')
                    for x in both():m.box((69.391+w*.381*x,0,2.85*s),(.066,1.171,.082),'Invar')
                    if rng.random()<.35:
                        m.box((70.666,.1,2.711*s),(.511,.844,.167),'Tungsten')
                        for y in [-.102,.067,.236,.405]:
                            m.box((70.67,y,2.811*s),(.339,.083,.05),'ArcWindow')
    # Insulation rings with slotted radiator panels, gutters and windows.
    for j in range(6):
        with m.at(rot((j-2.5)*pi/72)):
            m.box((73.211,0,0),(.213,3.096,1.75),'Baffle')
            for s in both():
                m.box((72.799,0,s*1.663),(.649,3.021,.66),'Ivory' if j%3 else 'Radiator')
                m.box((73.19,1.474,s*.997),(.43,.15,2.247),'Heatpipe')
                m.box((73.2,.163,s*1.52),(.167,2.189,.169),'Tungsten')
                m.box((72.794,0,s*2.058),(.791,2.411,.196),'Heatpipe')
            for k in range(4):
                y=(k-1.5)*.709
                m.box((73.309,y,0),(.197,.631,1.641),'Radiator' if j%3 else 'Ivory')
                m.box((73.426,y,.357),(.081,.471,.739),'Tungsten')
                m.box((73.499,y,.363),(.072,.347,.567),rng.choice(['Baffle']*6+['ArcWindow']*2+['AirWindow']))
                for k0 in range(4):m.box((73.42,y,-.654+k0*.121),(.058,.484,.065),'Invar')
            if j in (0,3):
                m.chamfer((73.631,-.212,-.061),(.437,1.82,1.846),.2,'Ivory')
                for k in both():
                    m.box((73.917,-.211+.811*k,-.014),(.192,.160,1.757),'BrightAlloy')
                for k in range(8):m.box((73.881,-.236,-.714+k*.19),(.12,1.177,.107),'Tungsten')
    # Inner rail and anchored stand-offs.
    cagearc(m,61.239,63.121,1.197,'Invar',8)
    for j in range(4):
        with m.at(rot((j-1.5)*pi/48)):
            for s in both():
                m.rod((62.54,0,s*1.14),(65.56,0,s*2.17),.133,'FrostWhite',8)
                m.rod((62.54,0,s*1.14),(65.56,s*2.17,s*2.17),.071,'Invar',7)
            if j%2==0:
                m.box((64.254,0,.021),(2.137,1.19,1.371),'Radiator')
                for s in both():
                    m.box((64.353,s*.515,.079),(2.626,.11,1.611),'FrostWhite')
                    m.box((64.823,s*.281,.781),(.363,.203,.117),'AirWindow')
    a.part('PressureArc',m)
def concentrator(a):
    """The light wheel has an open triangulated rim and segmented bronze collectors."""
    m=Mesh()
    cagearc(m,67.71,71.442,.921,'Ivory',8,1.18)
    for s in both():
        arc(m,71.326,s*.974,.574,.38,'Invar')
        arc(m,67.721,s*.933,.381,.29,'Heatpipe')
        arc(m,54.822,s*.971,.681,.26,'FrostWhite')
        line(m,54.328,s*.927,.116,'Invar')
        line(m,29.71,s*.944,.181,'BrightAlloy')
    arc(m,55.69,0.,1.199,1.96,'Tungsten')
    arc(m,55.155,0,1.15,1.234,'Radiator')
    arc(m,43.774,0.,.661,.511,'Heatpipe')
    arc(m,30.77,0.,1.761,1.782,'Invar')
    arc(m,31.49,0.,.421,2.463,'Tungsten')
    for j in range(4):
        with m.at(rot((j-1.5)*pi/48)):
            m.box((55.246,0,0),(1.776,3.288,2.318),'Radiator' if j%2 else 'Ivory')
            for s in both():
                m.box((55.301,0,s*1.271),(1.72,3.292,.181),'Tungsten')
                for n in range(3):m.box((55.315,(n-1)*.943,s*1.387),(1.48,.86,.087),'Heatpipe')
            for n in range(3):
                r0=32.+n*7.431
                r1=r0+7.236
                pts=[circle(r0,.03109,-.11),circle(r0,-.03109,-.11),circle(r1,-.03109,.11),circle(r1,.03109,.11)]
                m.quad(pts,'Cells',(0,0,1.5,2.))
                m.quad([(x,y,z+.037) for x,y,z in pts],'SunGlass')
                for k in range(7):
                    r=r0+(k+1)*.907
                    m.box((r,0,(r-r0)*.0304-.042),(.034 if k!=3 else .116,r*.063,.042),'Invar' if k!=3 else 'Tungsten')
                m.box((r1,0,.12),(.115,r1*.063,.17),'BrightAlloy')
            m.rod(circle(30.14,.032725,.35),circle(55.21,.032725,.31),.116,'FrostWhite',7)
    for s in both():
        # Split bridges, small power bus and long exposed tensioning members.
        m.box((61.743,.924*s,0),(11.725,.24,1.71),'Tungsten')
        for z in both():
            m.box((61.796,.948*s,z*.863),(11.92,.33,.219),'BrightAlloy')
            for j in range(6):
                x=56.62+j*1.934
                m.rod((x,.913*s,z*.877),(x+1.8,.913*s,-z*.877),.083,'Ivory',6)
        m.box((65.86,.458*s,0),(2.86,.641,2.267),'Radiator')
        m.rod((67.84,.994*s,.74),(55.722,6.842*s,.91),.062,'Heatpipe',6)
        for j in (1,2,3):
            m.box((56.281,1.524*j*s,0),(.817,1.22,1.61),'FrostWhite')
            m.box((56.784,1.524*j*s,.36),(.19,.176,.162),'ArcWindow')
    m.box((69.484,0,0),(4.003,2.811,2.326),'Tungsten')
    for j in range(5):
        m.box((68.077+j*.699,0,1.139),(.599,2.431,.231),'FrostWhite')
    a.part('CollectorArc',m)

def spoke(a):
    m=Mesh()
    m.cyl((34.7,0,0),1.778,54.1,'Radiator',28,'X')
    for sign in both():
        for d in both():
            m.box((34.931,1.612*sign,1.715*d),(54.712,.466,.427),'Invar')
            m.rod((8.,1.812*sign,1.902*d),(61.092,1.812*sign,1.902*d),.134,'FrostWhite',8)
            m.rod((11.,2.1*sign,.382*d),(61.092,2.1*sign,.382*d),.143,'Heatpipe',8)
        for j in range(13):
            x=9.39+j*3.92
            m.box((x,0,0),(.274,4.036,3.98),'Tungsten')
            m.cyl((x+.372,0,0),1.954,.34,'Invar',20,'X')
            m.rod((x,1.771*sign,-1.81),(x+3.91,1.77*sign,1.81),.099,'Invar',7)
            m.rod((x,-1.771,1.831*sign),(x+3.91,1.77,1.831*sign),.105,'Invar',7)
            if (j%5)<3:
                m.box((x+2.019,0,sign*1.823),(3.53,2.887,.338),'Ivory' if j%2 else 'Heatpipe')
                m.box((x+2.121,0,sign*2.018),(2.966,1.965,.072),'Radiator')
                for k in range(5):m.box((x+.895+k*.624,0,sign*2.086),(.101,2.047,.066),'Tungsten')
            if j%4==2:
                m.box((x+1.912,sign*2.217,.039),(3.19,.747,2.232),'Ivory')
                m.box((x+1.912,sign*2.647,.167),(1.881,.175,1.382),'Tungsten')
                for k in range(5):m.box((x+1.22+k*.34,sign*2.748,.481),(.149,.073,.391),'AirWindow' if k<2 else 'ArcWindow')
            if j%2:
                m.box((x,1.891*sign,2.147),(.54,.53,.494),'Radiator')
                m.box((x,1.891*sign,2.409),(.306,.318,.143),'AirWindow')
        for d in both():
            m.rod((9.1,sign*7.,d*3.76),(38.,sign*1.821,d*1.86),.234,'Tungsten',9)
            m.rod((55.24,sign*1.847,d*1.846),(61.4,sign*6.97,d*1.17),.227,'Ivory',9)
            m.rod((8.1,sign*8.11,d*4.32),(60.47,sign*7.6,d*.913),.052,'Invar',6)
    for x,d in [(9.9,5.63),(22.93,3.6),(56.66,3.49),(62.546,4.07)]:
        m.chamfer((x,0,0),(d+1.962,d+1.071,d+.465),.631,'Invar')
        for s in both():
            m.box((x,d*s*.479,0),(d+.871,1.128,d+.663),'Tungsten')
            m.box((x+.54,0,(d*.5+.391)*s),(d-.181,d-.812,.36),'Ivory')
            for t in both():
                m.box((x,t*(d*.5-.061),s*(d*.5+.366)),(d+1.55,.342,.472),'Heatpipe')
                m.box((x-.419,t*(d*.5-.061),s*(d*.5+.613)),(.719,.131,.114),'AirWindow')
    a.part('ElevatorSpoke',m)
    m=Mesh()
    for d in both():
        m.rod((7.,.693*d,-1.611),(54.7,.693*d,-.693),.11,'Tungsten',7)
        m.rod((7.,.693*d,1.611),(54.7,.693*d,.693),.116,'BrightAlloy',7)
        for j in range(8):
            x=9.612+2.659*j
            h1=1.68-j*.074
            m.rod((x,d*.697,-h1),(x,d*.697,h1),.071,'Ivory',6)
            m.rod((x,d*.697,-h1),(x+2.659,d*.697,h1-.074),.062,'Invar',6)
    m.rod((9.112,0,0),(32.1,0,0),.41,'Radiator',8)
    for j in range(3):
        m.box((26.789+j*1.012,0,0),(.941,1.99,2.746),'Ivory')
        m.box((26.789+j*1.012,0,1.458),(.671,1.474,.223),'Tungsten')
    a.part('WebSpoke',m)
def mast(a):
    m=Mesh()
    # Lagged cryogenic canisters in a deep backbone truss.
    m.cyl((0,0,-49.),3.991,133.2,'Tungsten',48)
    for j in range(14):
        z=-95.82+7.641*j
        m.ring((0,0,z),3.51,6.76,.627,'Invar',40)
        m.ring((0,0,z+.621),4.,6.182,.26,'Heatpipe',40)
        m.ring((0,0,z-.467),4.,6.248,.172,'Tungsten',40)
    for k,th in enumerate(angles(10)):
        with m.at(rot(th)):
            m.rod((5.176,0,-99.49),(5.176,0,4.681),.921,'Radiator',12)
            for d in both():
                m.rod((6.182,d*.411,-98.),(6.182,d*.411,4.),.119,'Heatpipe' if d==1 else 'Copper',8)
                m.box((6.721,1.871*d,-48.536),(.334,.341,99.332),'Invar')
                for j in range(13):
                    z=-95.82+7.641*j
                    m.rod((6.781,1.876*d,z),(6.781,-1.876*d,z+7.62),.131,'Invar',7)
                    m.rod((6.71,1.871*d,z),(6.71,0.,z),.136,'Ivory',7)
            for j in (1,4,7,9,11):
                z=-92.59+7.641*j
                if (k*7+j)%5<3:
                    m.chamfer((6.58,0,z),(1.711,3.424,6.276),.351,'Ivory' if j%2 else 'Invar')
                    for s in both():
                        m.box((7.49,s*1.37,z),(.312,.211,6.371),'BrightAlloy')
                        m.box((7.47,0,z+2.719*s),(.223,2.72,.457),'Radiator')
                        m.box((7.667,s*.86,z-2.713),(.171,.321,.176),'AirWindow')
                    for n in range(10):
                        m.box((7.46,0,z-2.17+n*.473),(.129,2.446,.141),'Radiator')
            for j in [0,1,2]:
                z=-96.42-j*3.921
                m.box((5.596,0,z),(3.995,4.621,3.71),'Invar')
                m.box((7.671,0,z),(.216,3.161,3.577),'Tungsten')
                for d in both():
                    m.cyl((8.0,1.132*d,z),.578,3.217,'Ivory',12)
    for z,r,h,c in [(10.4,5.61,8.74,'Ivory'),(15.2,4.77,3.387,'Tungsten'),(17.,3.644,2.84,'Invar'),(18.4,2.87,1.067,'FrostWhite'),(-85.,7.11,6.,'Tungsten'),(-92.7,7.9,4.3,'Radiator'),(-107.,7.6,7.61,'Invar')]:
        m.cyl((0,0,z),r,h,c,48)
        for s in both():
            m.ring((0,0,z+h*.432*s),r*.83,r*1.066,h*.065,'Heatpipe',48)
    for k,th in enumerate(angles(16)):
        with m.at(rot(th)):
            m.box((5.54,0,9.423),(.971,1.771,6.352),'Ivory' if k%2 else 'Radiator')
            for s in both():
                m.box((6.061,.742*s,9.423),(.469,.118,6.273),'Invar')
            m.box((5.631,0,13.52),(.443,.952,.677),'Tungsten')
            m.box((5.982,0,13.791),(.307,.666,.101),'AirWindow')
            if k%4==0:
                m.rod((4.951,0,13.96),(4.951,0,29.17),.127,'Heatpipe',7)
                m.rod((4.951,0,26.471),(4.951,0,36.731),.046,'Ivory',6)
                m.rod((4.951,0,36.714),(4.951,0,36.979),.133,'AirWindow',7)
    m.cyl((0,0,18.901),2.343,.327,'Baffle',40)
    for r in [1.4,1.511,2.191,2.416]:
        m.ring((0,0,19.143),r-.07,r,.218,'BrightAlloy',44)
    a.part('SpinKeel',m,sockets={'LabCrown':(0,0,18.97),'DriveCore':(0,0,-122.3)})
    m=Mesh()
    for th in angles(3,.15):
        for s in both():
            m.rod(circle(6.426,th+s*.131,6.77),circle(31.,th,39.49),.167,'Tungsten',7)
            m.rod(circle(31.,th,39.49),circle(31.,th+s*.01,95.49),.056,'Invar',6)
        m.rod(circle(31.,th,39.49),circle(31.,th,87.49),.214,'Heatpipe',9)
        m.rod(circle(31.,th,87.49),circle(31.,th,96.881),.181,'Tungsten',9)
        for j in range(6):
            m.box(circle(31.,th,42.49+j*9.06),(.695,.865,1.172),'Invar')
        m.ball(circle(31.,th,96.881),(.212,.212,.243),'AirWindow',9,6)
        with m.at(rot(th)):
            for s in both():
                m.rod((9.36,s*2.71,7.41),(31.,s*3.96,39.49),.193,'Tungsten',8)
                m.rod((10.42,s*2.55,7.41),(31.,s*3.96,39.49),.077,'Ivory',7)
                m.rod((31.,s*3.96,39.49),(39.,s*4.886,196.),.129,'Invar',7)
                m.rod((31.,s*3.96,39.49),(37.,s*4.886,196.),.417,'Tungsten',8)
                m.rod((31.,0,39.49),(37.,s*3.86,196.),.186,'Heatpipe',7)
                m.rod((31.,s*3.96,39.49),(31.,0.,39.49),.173,'BrightAlloy',8)
                for k in range(12):
                    x=31.+k*.482
                    y=(3.96+.076*k)*s
                    z=39.49+12.617*k
                    m.box((x+.066,y,z),(1.21,1.043,1.772),'Invar')
                    m.box((x+.41,y,z+1.82),(.97,.911,2.534),'Tungsten')
                    m.box((x-.48,y,z-.797),(.187,.731,.376),'ArcWindow')
                    m.rod((x,y,z),(x+.661,y-.277*s,z+12.73),.063,'BrightAlloy',7)
        m.box(circle(31.,th,39.49),(2.03,1.852,2.391),'Tungsten')
    a.part('Rigging',m)
def hub(a):
    m=Mesh()
    m.ring(ZERO,6.611,10.791,7.37,'Tungsten',72)
    for s in both():
        for z,ri,ro,h,c in [(3.87,7.21,10.557,.571,'Heatpipe'),(4.69,6.83,9.871,1.317,'Invar'),(5.626,7.4,9.274,.767,'Radiator'),(6.,7.378,9.474,.107,'Ivory'),(6.281,7.111,8.685,.471,'Tungsten'),(6.612,7.09,8.516,.197,'Invar')]:
            m.ring((0,0,z*s),ri,ro,h,c,72)
    for k,th in enumerate(angles(36)):
        with m.at(rot(th)):
            m.box((10.669,0,0),(.731,1.779,6.971),'Radiator' if k%3 else 'Ivory')
            m.box((11.092,0,0),(.319,1.277,5.311),'Tungsten')
            for s in both():
                m.box((11.27,.348*s,0),(.271,.23,4.491),'Invar')
                m.cyl((9.077,0,5.464*s),.214,1.38,'BrightAlloy',8)
                m.box((8.831,0,s*6.21),(1.228,1.23,.317),'Heatpipe' if k%3 else 'Ivory')
                if k%3==1:
                    m.box((8.831,0,s*6.433),(.792,.571,.196),'AirWindow')
                if k%6==0:
                    m.box((11.622,0,s*1.911),(2.181,1.71,2.22),'Ivory')
                    m.box((12.787,0,s*1.847),(.316,1.66,1.651),'Baffle')
    a.part('Bearing',m)

def drive(a):
    m=Mesh()
    for z,r,h,r2,c in [(-106.,9.51,5.7,8.551,'Tungsten'),(-111.4,9.552,5.281,9.521,'Ivory'),(-116.,8.,4.7,9.91,'Radiator'),(-119.6,6.423,2.681,7.713,'Tungsten')]:
        m.cyl((0,0,z),r,h,c,64,r2=r2)
        for s in both():
            m.ring((0,0,z+s*h*.386),r*.828,r*1.037,.317,'Heatpipe',64)
    for k,th in enumerate(angles(20)):
        with m.at(rot(th)):
            r=10.494 if k%5 else 11.881
            m.chamfer((r,0,-111.86),(3.918,3.106,15.41),.617,'Radiator')
            for s in both():
                m.box((r+2.,1.218*s,-111.29),(.331,.354,12.593),'FrostWhite')
                m.cyl((r+2.26,.417*s,-112.538),.317,12.561,'Invar',9)
            for j in range(6):
                m.box((r+2.297,0,-118.711+2.319*j),(.737,2.817,.619),'BrightAlloy' if j%3 else 'Tungsten')
            if k%5==0:
                m.rod((r,0,-107.),(32.,0,-107.),.491,'Ivory',9)
                for s in both():
                    for j in range(4):
                        m.box((16.19+j*4.419,2.171*s,-107.),(4.31,3.871,.311),'Radiator')
                        for d in both():
                            m.card((16.19+j*4.419,2.171*s,-107.+d*.166),(4.231,0,0),(0,3.764,0),'Cells')
                    m.rod((13.,0,-112.627),(22.,0,-107.),.211,'Invar',9)
                m.box((31.449,0,-107.),(.311,8.333,.518),'Ivory')
                m.ball((31.449,0,-107.),(.339,.34,.411),'Marker',10,6)
        if k%2==0:
            with m.at(tr(circle(5.6,th,-120.52))):
                m.lathe([(1.27,-3.71),(1.432,-3.82),(.966,-.41),(1.281,2.64),(.931,2.64),(.841,-.61)],'Invar',21)
                m.cyl((0,0,-2.881),1.219,.431,'DriveGlow',24)
    m.cyl((0,0,-121.),3.7,3.38,'BrightAlloy',40)
    m.ring((0,0,-123.01),3.66,4.014,2.47,'Invar',48)
    m.cyl((0,0,-122.611),3.584,.328,'DriveGlow',48)
    a.part('Propulsion',m)
def gantry(a):
    m=Mesh()
    for s in both():
        for t in both():
            m.box((79.294,s*.993,t*.983),(18.227,.319,.29),'Invar')
            for j in range(6):
                x=71.231+j*2.931
                m.rod((x,s*.992,t*.973),(x+2.931,-s*.992,t*.973),.089,'Invar',6)
                m.rod((x,s*.992,t*.973),(x+2.931,s*.992,-t*.973),.092,'Ivory',6)
        m.rod((72.113,s*6.171,.31),(79.341,s*1.13,0),.153,'Ivory',7)
    m.cyl((85.892,0,0),1.492,8.732,'Radiator',18,'X')
    for s in both():
        m.box((85.814,0,1.4*s),(8.074,2.349,.369),'Ivory')
        for j in range(6):
            m.box((82.329+j*1.332,0,1.622*s),(.827,2.241,.169),'Radiator')
    m.rod((89.837,0,0),(94.824,0,0),.181,'BrightAlloy',8)
    m.ball((94.821,0,0),(.207,.21,.217),'ArcWindow',8,6)
    a.part('RadialDock',m)
    m=Mesh()
    for s in both():
        for j in range(9):
            x=74.797+j*2.816
            m.box((x,2.176*s,0),(2.753,3.976,.393),'Invar')
            m.card((x,2.176*s,-.215),(2.673,0,0),(0,3.864,0),'Cells')
            m.box((x,2.176*s,.183),(2.671,3.874,.119),'SunGlass')
            for k in range(6):
                m.box((x-1.141+k*.461,2.176*s,.269),(.028,3.79,.038),'Radiator')
    m.box((84.42,0,0),(29.36,.49,.739),'Ivory')
    a.part('LongCell',m)
def assembly(a):
    from lacery import details
    details(a)
    cabin_sector(a);concentrator(a);spoke(a);hub(a);mast(a);drive(a);gantry(a)
    def item(key,t=I,label=None,parent='SpinKeel'):
        return a.instance(key,t,label,parent,movable=True,sample=True,zone='Wheel')
    base=tf((0.,360.,0.),0,-pi/2,-.74)
    item('SpinKeel',base,parent=None)
    item('Propulsion')
    item('Rigging')
    item('Bearing',I,'Spin_Habitat')
    item('Bearing',tf((0,0,-61.2),rz=.294),'Spin_Collector')
    for k,th in enumerate(angles(24)):
        item('Rim',rot(th),f'Rail_{k}','Spin_Habitat')
        item('PalletStrip'+str((k*17+k//4)%3),rot(th),f'Bay_{k}','Spin_Habitat')
        if k%8==0:
            item('Umbilical',rot(th),f'Bundle_{k//8}','Spin_Habitat')
        if k not in (1,7,13,17,21):
            item('Peripheral',rot(th),f'RadialSplice_{k}','Spin_Habitat')
        item('PressureArc',rot(th),f'Habitat_{k:02d}','Spin_Habitat')
        item('CollectorArc',rot(th),f'Collector_{k:02d}','Spin_Collector')
        item('WebSpoke',rot(th),f'CableSpoke_{k:02d}','Spin_Collector')
        if k%8==0:
            item('ElevatorSpoke',rot(th),f'Transfer_{k//8}','Spin_Habitat')
        if k%6==0 or k%6==2:
            item('RadialDock',rot(th)@tr((16.,0.,0.)),f'PortArm_{k}','Spin_Habitat')
        elif k%6==4:
            item('LongCell',rot(th)@tr((15.,0.,0.)),f'Array_{k}','Spin_Habitat')

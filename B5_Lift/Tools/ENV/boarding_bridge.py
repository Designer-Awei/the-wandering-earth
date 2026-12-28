"""Open-sided service pier at the foot of the cable. Separate lift-off sleeve."""
from passengerkit import *

def boarding(a):
    # There is one continuous walking surface. The pressurised side of the sill
    # stays in the cabin when the pier retracts, with a 1:6 landing slope.
    m=Mesh()
    m.box((-10.037,0,.083),(9.652,3.467,.301),'Petrol')
    m.box((-10.48,0,-.296),(8.66,3.182,.497),'Primer')
    m.box((-14.58,0,1.951),(.347,3.794,3.921),'Iron')
    for d in both():
        y=d*1.635
        m.box((-10.,y,.28),(9.58,.126,.224),'Iron')
        for z,r in ((1.345,.054),(.855,.022),(.546,.027)):
            m.cyl((-9.822,y,z),r,8.995,'Etched',16,'X')
        for j in range(7):
            x=-5.412-j*1.479
            m.box((x,y,.781),(.083,.106,1.149),'Slate')
    a.one('PierFloor',m,bevel=.006,segments=1,collision='complex',movable=True,zone='Jetway')
    m=Mesh()
    m.box((-4.782,0,.179),(1.141,2.55,.12),'Satin')
    m.box((-3.574,0,.053),(1.33,2.54,.128),'Slate',rot(.187,'Y'))
    for j in range(21):
        y=.114*(j-10)
        m.box((-4.829,y,.241),(.724,.07,.01),'CapSeal')
    for d in both():
        m.box((-4.27,d*1.284,.242),(2.041,.077,.037),'GripPaint')
        m.box((-3.557,d*1.249,.127),(1.384,.043,.027),'Etched',rot(.187,'Y'))
    a.one('ThresholdRamp',m,bevel=.003,segments=1,collision='complex')
    m=Mesh()
    # Station flooring, brushed steel tracks and slotted drainage plates.
    for i in range(10):
        x=-5.773-i*.906
        for s in both():
            y=s*.677
            m.chamfer((x,y,.252),(.894,1.323,.036),.043,'FlightMetal' if (i+s)%3 else 'Bonded')
            m.chamfer((x,y,.27),(.818,1.174,.018),.031,'Slate')
            for j in range(13):
                v=y+s*(j-6)*.081
                m.box((x,v,.278),(.77,.028,.009),'Petrol')
                if j%3==2:m.box((x+.255,v,.284),(.046,.016,.005),'Etched')
            for t in both():
                for h in both():sockethead(m,(x+.391*t,y+.543*h,.281),.011,'Etched','Z')
            m.box((x,1.205*s,.284),(.837,.122,.014),'GripPaint')
            m.box((x,1.291*s,.287),(.883,.018,.014),'Inconel')
            for j in range(7):
                m.box((x+.116*(j-3),1.207*s,.294),(.044,.124,.007),'CapSeal',rot(.482*s))
            m.box((x,s*.904,.292),(.714,.067,.032),'CapSeal')
            m.box((x,s*.904,.31),(.612,.024,.01),'BoardLed' if i%2==0 else 'CabinLed')
            if i in (1,3,5,7,9):m.box((x+.051,.113*s,.287),(.073,.249,.011),'RailWhite',rot(s*.561))
    for i in (1,4,8):
        x=-5.771-i*.906
        m.box((x,0,.295),(.306,1.083,.021),'Baffle')
        decal(m,31 if i==1 else 18,(x,0,.306),1.036,'Z')
    for d in both():
        y=1.634*d
        for j in range(6):
            x=-5.412-(j+.5)*1.479
            m.cyl((x,y,1.345),.056,1.347,'GripPaint',24,'X')
            m.cyl((x,y,.313),.033,1.39,'Inconel',16,'X')
            for i in both():
                m.cyl((x+i*.65,y,1.345),.059,.056,'Etched',16,'X')
                m.box((x+i*.65,y,.629),(.082,.098,.41),'Satin')
            for k in range(13):m.rod((x+.1*(k-6),y,.569),(x+.1*(k-6),y,.852),.007,'Etched',6)
            # Hinged electrical boxes break the rhythm in the open balustrade.
            if (j*2+d)%5==1:
                m.box((x,y,1.231),(.504,.199,.716),'Petrol')
                m.box((x,y-d*.131,1.232),(.431,.081,.659),'RailWhite')
                decal(m,14,(x,y-d*.173,1.332),.371,'Y',d)
                for k in range(6):m.box((x,y-d*.184,1.131+.022*k),(.279,.026,.014),'Iron')
            m.box((x,d*1.622,3.717),(1.462,.191,.269),'Drywall')
        for z,r,col in ((.017,.067,'Inconel'),(-.253,.118,'Slate'),(3.392,.049,'Primer'),(3.591,.086,'Etched')):
            m.cyl((-9.871,1.819*d,z),r,9.003,col,16,'X')
            for j in range(14):m.cyl((-5.68-j*.651,1.819*d,z),r*1.16,.037,'Petrol',16,'X')
        # Suspended load frame and diagonal tension members on the retractable boarding bridge.
        for j in range(4):
            x=-5.471-j*2.961
            m.box((x,d*1.849,-3.677),(.486,.637,14.849),'Petrol')
            m.box((x,d*1.618,2.052),(.275,.181,3.394),'RailWhite')
            for z in (.165,.784,1.843,2.941,3.651):
                m.box((x,d*1.676,z),(.443,.419,.187),'FlightMetal')
                for t in both():sockethead(m,(x+.173*t,d*1.454,z),.036,'Inconel','Y',-d)
            if j<3:
                m.beam((x,d*1.94,3.622),(x-2.963,d*1.94,-.612),.129,.173,'Etched')
                m.beam((x,d*1.941,-7.163),(x-2.96,d*1.941,-.563),.227,.383,'Satin')
                m.rod((x,d*2.13,-1.471),(x-2.96,d*2.13,3.917),.059,'Titan')
            if j%2:
                m.box((x+.091,d*1.44,1.881),(.314,.231,.917),'Iron')
                m.box((x+.091,d*1.31,1.891),(.131,.071,.762),'Warm')
    for j in range(3):
        x=-6.91-j*2.968
        m.box((x,0,3.869),(2.97,3.714,.237),'Petrol')
        for s in both():
            m.box((x,s*.97,3.66),(2.931,1.196,.144),'Iron')
            m.box((x,s*1.03,3.543),(2.551,.212,.203),'Recess')
            for h in both():
                m.box((x+.624*h,s*1.03,3.432),(1.102,.106,.021),'WhiteTube')
            for k in range(14):m.box((x+.179*(k-6.5),s*.581,3.548),(.113,.221,.099),'Baffle')
        for k in range(5):m.cyl((x,.126*(k-2),3.657),.058,2.978,'Etched' if k%3 else 'GripPaint',12,'X')
    for j in range(4):
        x=-5.459-j*2.966
        m.box((x,0,3.807),(.324,3.779,.361),'Iron')
        for s in both():
            m.beam((x,1.626*s,2.924),(x,1.016*s,3.567),.227,.159,'Drywall')
            m.cyl((x,s*1.317,3.232),.091,.334,'Etched',16,'X')
    # Inner face of the staff gate at the back of the playable space.
    cap(m,(-14.34,0,1.875),(.272,3.44,3.231),'Slate')
    for s in both():
        cap(m,(-14.144,.676*s,1.805),(.263,1.337,3.031),'Drywall')
        cap(m,(-13.97,.676*s,2.003),(.164,.923,.627),'BlackGlass')
        for j in range(4):m.box((-13.992,.676*s,.721+j*.086),(.093,.739,.04),'CapSeal')
    decal(m,9,(-13.938,.714,1.48),1.,'X',-1)
    a.one('Jetway',m,bevel=.003,segments=1,movable=True,zone='Jetway')
    m=Mesh()
    for d in both():
        # Recessed side raceways and telescoping bellows close the daylight gap.
        for j in range(6):
            x=-5.268-j*.084
            frame8(m,x,0,1.857,2.819,3.226,.072,.134 if j%2 else .22,'CapSeal' if j%2 else 'Primer',.287,.29)
        y=1.73*d
        m.box((-5.593,y,1.958),(.469,.522,3.801),'Petrol')
        m.box((-5.882,y,1.857),(.192,.466,3.336),'Slate')
        for z in (1.154,2.871):
            m.cyl((-5.941,y,z),.134,.117,'Iron',24,'X')
            m.cyl((-6.01,y,z),.097,.063,'BoardLed',24,'X')
        for k in (-1,1):
            m.cyl((-5.923,y+.173*k,1.94),.027,2.821,'Inconel',16)
            m.box((-5.975,y+.173*k,2.161),(.044,.034,1.111),'CabinLed')
    cap(m,(-5.651,0,3.183),(.434,2.157,.598),'Petrol',.049)
    cap(m,(-5.89,0,3.189),(.064,2.039,.545),'Etched',.017)
    decal(m,0,(-5.924,0,3.193),1.99,lit=True)
    a.one('DockSeal',m,bevel=.006,segments=2,movable=True,zone='Jetway')

"""Azimuth carriage, trunnion saddles, maintenance access and power distribution."""
from geo import *
def foot():
    m=Part('BGFoot')
    m.mark('Anchor flange')
    # A sealed rotating interface sits on six independent radial deck anchors.
    m.cyl((0,0,7),'z',246,14,'iron',48,1.42)
    m.band((0,0,13),'z',201,253,15,'cast',64,1.21)
    m.cyl((0,0,30),'z',209,31,'coal',48,1.2,202)
    for z,ri,ro,d,k in [(23,172,221,8,'zinc'),(28,194,217,4,'rubber'),(34,196,216,8,'iron'),(45,161,207,16,'cast'),(52,165,215,5.6,'zinc'),(55,182,212,3.2,'rubber')]:
        m.band((0,0,z),'z',ri,ro,d,k,48,.64)
    m.cyl((0,0,51),'z',179,17,'coal',32)
    for j in range(12):
        a=j*30.;r=h.rotate((0.,0.,a))
        def q(x,y,z):return r@V((x,y,z))
        m.arcplate(223,249,a-14.4,a+14.4,22,5.6,'slate' if j%3 else 'bone',5,.6)
        for i in (-1,1):m.screw(q(232,36*i,25),'z',4.31,cost=1)
        if j%2:continue
        m.oct(q(244,0,8),(107,85,16),'coal',17,1.3,t=r)
        m.oct(q(249,0,19),(91,73,14),'cast',13,1.4,t=r)
        m.oct(q(233,0,30),(68,53,19),'lunar',9.3,1.75,t=r)
        for i in (-1,1):
            m.screw(q(280,i*17,26.1),'z',5.23,'zinc','iron')
            m.prism(q(240,i*17,28),[(-39,3),(-39,22),(-12,22),(22,4),(22,-3),(-33,-3)],8.75,'iron',.98,t=r)
        m.box(q(270,0,28),(5.,46.,3.6),'honey',.4,t=r)
        m.sticker(q(292.02,0,18.8),27.6,11.8,'stripe','x',r)
    m.mark('Azimuth index')
    for a in range(0,360,6):
        m.box(up((0,0,35.),215.,a),(11.,9.,7.6),'steel' if a%30 else 'honey',t=(0,0,a))
    return m
def access(m):
    # A low, open, port-side EVA station. The boarding point is between the
    # inner hand rails. Its supports rise with yaw and never follow recoil.
    m.mark('Boarding catwalk and identifier')
    for y in (-299,-226):
        m.span((-140.,y+7.,38.),(-418.,y,30.),15.,19.,'iron',1.6)
        m.span((-150.,y+8.,65.),(-342.,y,29.),11.,14.,'blue',1.1)
        m.box((-389.,y,33.),(71.,22.,18.),'lunar',2.1)
        for x in (-365.,-403.):m.screw((x,y,42.2),'z',3.1)
    m.oct((-285.,-260.,45.),(329.,106.,10.),'coal',18,1.15)
    for x in (-407.,-336.,-265.,-194.):
        m.oct((x,-260.,51.),(69.,99.,5.1),'cast',8,.64)
        m.slots((x-26.5,-260,54.3),(6.61,0.,0.),(2.5,74.,1.9),9,'iron')
        for y in (-301,-219):
            m.box((x,y,54.),(49.,4.4,1.4),'honey')
    for y in (-295.,-218.):
        m.box((-402.,y,103.),(10.,10.,152.),'iron',1.4)
        m.box((-397.,y,60.),(24.,18.,24.),'cast',1.6)
        m.span((-265.,y,55.),(-401.,y,169.),9.,8.6,'steel',1.15)
        m.cable([(-401.,y,96.),(-421.,y,107.),(-421.,y,173.),(-410.,y,182.),(-401.,y,182.)],3.4,'orange',14,.355,5)
        for z in (108.,168.):m.cyl((-421.,y,z),'z',4.09,4.3,'iron',10)
        m.cyl((-421.,y,140.),'z',3.58,41.,'honey',14)
        m.cyl((-401.,y,178.),'z',9.,11.,'carbon',16,1.)
        m.cyl((-401.,y,184.2),'z',6.21,2.3,'marker',16,.72)
        m.cable([(-400.,y,173.),(-354.,y,173.),(-250.,y,181.),(-208.,y,217.),(-172.,y,236.)],3.4,'steel',10)
        m.cyl((-364.,y,173.),'x',3.74,27.,'honey',10)
        # A frame open to the rear leaves the ray from low -X clear.
    for z in (15.,43.,74.,103.):
        m.box((-416.,-251.,z),(17.,95.,6.8),'steel',.75)
        m.slots((-422.,-284.,z+3.73),(0.,6.6,0.),(3.2,3.2,.49),11,'bright')
        m.box((-424.7,-251.,z),(1.,80.,4.88),'honey',.36)
    m.box((-411.,-251.,150.),(5.4,72.,39.),'carbon',2.1)
    m.box((-409.,-251.,147.),(7.,91.,6.9),'iron',1.)
    m.sticker((-413.85,-251.,150.),66.,33.,'steps')
    m.box((-415.,-251.,167.5),(4.3,36.,2.4),'iron',.5)
    m.box((-417.35,-251.,167.1),(1.,31.,1.1),'marker',.24)
    m.box((-310.,-309.,47.),(160.,9.,18.),'navy',2.)
    for x in (-376.,-275.):
        m.box((x,-314.,47.),(23.,1.8,5.7),'marker',.62)
def yaw():
    m=Part('BGYaw')
    m.mark('Traverse bearing')
    m.cyl((0,0,13),'z',209.,25.,'navy',56,2.)
    m.band((0,0,9),'z',184.,219.,16.,'iron',56,1.05)
    m.band((0,0,19),'z',182.,224.,14.,'cast',56,1.)
    m.oct((0,0,43),(379.,496.,48.),'iron',85.,3.5)
    m.oct((0,0,64),(279.,475.,18.),'coal',53.,1.9)
    for a in range(0,360,15):
        m.arcplate(204.,228.,a-6.8,a+6.8,22.4,15.,'lunar' if a%60 else 'orange',3,.86)
        m.screw(up((0.,0.,29.8),218.,a),'z',3.15)
    m.mark('Outboard bearing cheeks')
    for i in (-1,1):
        out=(0,i,0)
        def panel(y,outline0,width,k,b=1.):
            m.prism((0.,y*i,0.),outline0,width,k,b)
        # The stepped shoulder ties the lower torque box to each independent hinge.
        panel(236,[(-230.,18.),(184.,18.),(206.,62.),(120.,162.),(103.,291.),(63.,339.),(-66.,339.),(-139.,214.),(-166.,112.),(-230.,89.)],54.,'iron',3.2)
        panel(263,[(-189.,51.),(177.,51.),(191.,68.),(106.,178.),(91.,258.),(-84.,258.),(-150.,144.),(-151.,109.),(-189.,89.)],28.,'navy',2.8)
        panel(283,[(-140.,91.),(137.,91.),(66.,205.),(-103.,205.)],19.,'lunar',2.9)
        panel(293,[(-127.,103.),(115.,103.),(98.,129.),(-119.,129.)],2.3,'bone',.48)
        panel(294,[(-112.,113.),(67.,113.),(62.,120.),(-110.,120.)],1.22,'orange',.29)
        m.oct((-4.,i*246.,60.),(423.,94.,53.),'cast',15.,2.)
        for x in (-165.,-106.,118.,167.):m.screw((x,274.*i,86.5),'z',5.2)
        m.box((-11.,i*294.,162.),(111.,3.8,46.),'coal',1.5)
        m.sticker((-11.,i*296.15,162.),84.,41.,'trunnion',sign(i))
        for j in (-1,1):
            m.screw((-11.+j*49.5,i*296.,163.),out,3.62)
            m.span((j*175.,i*282.,89.),(j*73.,i*282.,243.),24.,14.,'steel',2.26)
            m.cable([(j*169.,i*294.,80.),(j*172.,i*294.,99.),(j*91.,i*298.,220.),(j*79.,i*298.,241.)],3.18,'rubber',12,.4,5)
            m.cyl((j*165.,i*293.,100.),'z',5.6,8.4,'bronze',12)
        # Bearings use concentric but separately shaded sealant, oxide and steel.
        for y,r,d,k,n in [(229.,104.,37.,'cast',32),(254.,109.,32.,'iron',32),(272.,105.,19.,'coal',32),(284.,93.,19.,'slate',40),(298.,72.,15.,'titan',40),(309.,54.,12.,'iron',36),(316.,34.,7.,'navy',24)]:
            m.cyl((0.,i*y,274.),'y',r,d,k,n,1.82)
        for y,ri,ro,d,k in [(279.,92.,105.,5.,'lunar'),(289.,74.,80.,11.,'coal'),(304.,64.,72.,5.,'zinc'),(314.,45.,49.,4.,'bronze'),(318.,25.,34.,6.,'cast')]:
            m.band((0.,i*y,274.),'y',ri,ro,d,k,36,.52)
        m.circle((0.,i*294.,274.),out,84.,20,3.6)
        m.circle((0.,i*315.,274.),out,39.,12,2.64,phase=.5)
        m.sticker((0.,i*319.65,274.),37.,18.5,'rotor',sign(i))
        for j in range(13):
            a=deg(-56.+j*9.333)
            m.box((91.3*sin(a),i*284.4,274.+91.3*cos(a)),(4.2,3.2,10.66 if j%3==0 else 7.09),'honey'if j==6 else 'ice',.34,t=(0.,j*9.333-56.,0.),s=1)
        m.mark('Slave actuator and coolant loom')
        for j,x in enumerate((-161.,147.)):
            p0=V((x*1.08,236.*i,91.));p1=V((.46*x,236.*i,252.));v=p1-p0
            m.cyl(p0+.27*v,v,15.1,.58*v.length,'rubber',16,1.05)
            m.cyl(p0+.267*v,v,16.3,.466*v.length,'slate',16,1.27)
            m.cyl(p0+.721*v,v,9.12,.51*v.length,'bright',16,.65)
            for j3 in (.055,.42,.514,.56,.863):m.cyl(p0+v*j3,v,17.2 if j3<.65 else 12.53,5.8,'iron',14)
        m.cable([(91.,289.*i,133.),(130.,290.*i,81.),(166.,292.*i,68.),(196.,277.*i,48.),(204.,129.*i,44.),(179.,87.*i,44.)],4.6,'carbon',10)
    m.mark('Rear differential')
    m.oct((-177.,0.,59.),(74.,314.,55.),'blue',13.,2.1)
    for j in range(11):
        y=(j-5)*25.
        m.box((-214.,y,61.),(6.,22.,38.),'carbon',1.03)
        m.slots((-217.5,y,47.),(0.,0.,7.),(5.,19.,3.),5,'cast',(0.,-14.,0.),.41)
    for j in (-1,1):
        m.cyl((-187.,148.*j,62.),'x',24.,78.,'iron',18,2.)
        m.cyl((-228.,148.*j,62.),'x',18.,7.,'titan',18,1.)
        m.circle((-232.,148.*j,62.),(-1,0,0),13.5,8,1.8)
    access(m)
    return m

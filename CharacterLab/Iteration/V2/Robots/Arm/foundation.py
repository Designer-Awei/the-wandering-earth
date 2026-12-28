"""Fabricated non-OEM base, trunnions, service packs and guards."""
from geometry import *
def splashcap(u,rad=160,kind='scale',highlight='warmcast',bolts=12):
    """Machined bearing cartridge. Plane z=0 sits at the outer bearing lip."""
    r=rad;s=r/160
    u.drum(T(0,0,-.78*r),r*.917,.798*r,'iron',3*s,56,segments=2)
    u.drum(T(0,0,-.052*r),1.04*r,.107*r,'seal',3*s,64)
    u.drum(T(0,0,.026*r),1.03*r,.088*r,'steel',2.8*s,64,bore=.81*r)
    u.drum(T(0,0,.043*r),.85*r,.142*r,'graphite',5*s,56,segments=2)
    u.drum(T(0,0,.144*r),r*.788,.06*r,'seal',1.45*s,56,bore=.51*r)
    u.drum(T(0,0,.166*r),.772*r,.086*r,highlight,3.2*s,56,segments=2)
    u.bolts(T(0,0,.108*r),.932*r,bolts,8.7*s,'washer','socket',start=180/bolts,washer=False)
    if kind=='scale':
        u.dial(T(0,0,.253*r),.515*r,.728*r,'azimuth',64)
        u.drum(T(0,0,.242*r),r*.508,.028*r,'seal',s,48,bore=.359*r)
        u.drum(T(0,0,.231*r),r*.447,.067*r,'charcoal',3.2*s,48)
        u.bolts(T(0,0,.296*r),r*.343,4,6.0*s,'bright','slot',45,washer=False)
        u.drum(T(0,0,.287*r),r*.218,.047*r,'iron',2.3*s,28,bore=r*.144)
        u.drum(T(0,0,.282*r),r*.156,.059*r,'washer',2.5*s,8)
        u.drum(T(0,0,.339*r),r*.094,.024*r,'black',.65*s,6)
    elif kind=='cover':
        u.drum(T(0,0,.244*r),.63*r,.025*r,'graphite',.9*s,48)
        u.drum(T(0,0,.265*r),.585*r,.064*r,'iron',3.1*s,48)
        u.bolts(T(0,0,.324*r),r*.475,6,5.6*s,'bright','socket',0,washer=False)
        u.drum(T(0,0,.314*r),.354*r,.032*r,'charcoal',1.25*s,32)
        u.dial(T(0,0,.347*r),.08*r,.323*r,'witness',48)
    else:
        u.drum(T(0,0,.239*r),r*.44,.026*r,'iron',1*s,32,bore=.36*r)
        u.bolts(T(0,0,.249*r),.588*r,5,6.4*s,'bright','slot',90,washer=False)
        u.drum(T(0,0,.24*r),r*.325,.045*r,'charcoal',2*s,24)
def outlet(u,r=18,tone='steel',insert='seal',pins=4):
    u.drum(I,r*1.25,r*.22,'seal',.85,16)
    u.drum(T(0,0,r*.16),r*1.2,r*.42,tone,1.,6)
    u.drum(T(0,0,r*.55),r*.95,r*.52,tone,.86,24,bore=.78*r)
    u.drum(T(0,0,r*.52),r*.794,r*.31,insert,.62,16)
    if pins:
        u.bolts(T(0,0,r*.805),r*.47,pins,r*.112,'brass','pin',washer=False)
def louvres(u,w,h,count,body='iron'):
    u.plate(I,w,h,3.2,'seal',6.,.75,n=3)
    step=(h-8.)/count
    for row in range(count):
        y=(row-(count-1)*.5)*step
        u.plate(T(0,y,2.2)@X(-20.),w-12.,step*.58,4.6,body,step*.22,.9,n=1)
def padeye(u,height=34,width=60,mat='iron'):
    u.drum(I,width*.51,height*.27,mat,1.6,24)
    u.drum(T(0,0,height*.25),width*.425,height*.30,'graphite',1.15,8)
    u.drum(T(0,.12*height,height*.96)@NEAR,width*.45,height*.24,mat,1.65,28,bore=width*.239,segments=2)
def bed():
    # Exposed mass under the machined casting. All feet bottom at world Z=0.
    u=Unit('root','01_Footprint')
    u.plate(T(-76,0,0),1270,1040,23,'seal',154,3,1)
    u.plate(T(-76,0,18),1290,1056,51,'graphite',152,5.5,1,2)
    u.plate(T(-76,0,63),1114,881,80,'iron',163,4,1)
    u.plate(T(-76,0,134),1160,917,36,'graphite',154,5,1)
    u.plate(T(-76,0,166),1139,897,18,'iron',145,2.5,1)
    for e in (-1,1):
        # Load webs with chamfered free corners and a root weld.
        for x in (-376,-196,-16,164):
            pos=T(x+12*e,440*e,65)@Y(-90)@Z(-90 if e<0 else 90)
            tri=[(-8,0),(65,0),(65,9),(11,72),(-8,72)]
            # Local plate spans outward along +/-Y and rises along +Z.
            vv=T(x+12*e,435*e,65)@(Y(-90)@Z(90) if e>0 else Y(90)@Z(-90))
            # Use an explicit frame to keep the triangular web vertical.
            vv=T(x-12*e,435*e,65)@NOSE if e>0 else T(x-12*e,435*e,65)@TAIL
            u.extrude(vv,tri,24,'graphite',2)
            u.box((x,463*e,69),(29,76,7),'weld',2.,4.,1)
        for sign in (-1,1):
            at=T(-76+sign*482,e*393,63)
            u.drum(at,74,87,'iron',4.2,28)
            u.drum(at@T(0,0,83),68,40,'graphite',2.5,32)
            u.drum(at@T(0,0,119),58,10,'seal',2.,32)
            u.bolt(at@T(0,0,128),34,'steel','hex')
            u.drum(at@T(0,0,165),18,10,'iron',1.1,20)
            for notch in range(3):
                u.drum(at@T(0,0,166+notch*2.7),18.4,1.45,'bright',.3,18)
        # Two extra through-bolts outboard by each elbow.
        for x in (-541,389):
            u.bolt(T(x,e*486,68),22,'steel','hex')
        # Low, guarded lifting slots on both long faces. Black inset + bright lip.
        w=u.new(T(-109,e*441,101)@(FAR if e>0 else NEAR))
        w.plate(I,131,47,5.,'black',8,1.)
        w.plate(T(0,0,3.5),113,32,2.0,'soot',6,.5)
        for sg in (-1,1):w.box((0,sg*23,5),(124,6,6),'steel',1.,2.,1)
    # Real trunnion and cable gland for a service junction box on the back.
    u=Unit('root','02_Power_panel',T(-587,0,HEIGHT+111)@TAIL)
    u.plate(T(0,-1,-4),532,157,16,'seal',14,2.2)
    u.plate(T(0,-1,10),523,148,11,'graphite',11,1.8)
    u.studs(T(0,-1,20),497,123,6.5,'steel','socket')
    for x in (-189,-117,-46):outlet(u.new(T(x,-5,20)),23.5 if x==-189 else 20.5,pins=5)
    u.plate(T(108,-1,19),196,120,6,'iron',8.,1.)
    u.label(T(108,-1,25.75),180,98,'serial')
    for x in (-36,36):u.bolt(T(-116+x,43,21),4.8,'bright','pin',False)
    # Rings on known source bearing. z in source frame.
    u = Unit('root','03_Index_ring',T(0,0,HEIGHT))
    u.drum(T(0,0,214),260,24,'iron',3.2,80,bore=209.)
    u.drum(T(0,0,237),253,16,'charcoal',2.4,80,bore=218.)
    u.drum(T(0,0,249),237,21,'steel',2.3,80,bore=213.)
    u.drum(T(0,0,266),236,17,'seal',1.8,80,bore=219.)
    u.drum(T(0,0,283),235,16,'iron',1.4,80,bore=218.)
    for k in range(16):
        a=360*k/16+11.25
        m=Z(a)@T(243,0,234)
        if abs(180-a)>30:u.bolt(m,10.5,'steel','hex',False)
    # Socket studs through exposed mounting lands.
    for e in (-1,1):
        for s in (-1,1):
            # The original eight anchor lands have a 400 mm bolt circle radius.
            # Take up the actual counterbores, not the narrow webs between them.
            for x,y in ((243.5,317.3),(317.3,243.5)):
                w=u.new(T(e*x,s*y,49.12))
                w.drum(T(0,0,-28.),14.2,32,'steel',1.1,20)
                w.drum(I,26.2,7,'iron',.96,24)
                w.bolt(T(0,0,5.5),20.3,'steel','hex',washer=False)
                w.drum(T(0,0,22.4),12.2,8.4,'iron',1.,20)
                w.drum(T(0,0,28.3),12.3,2.,'bright',.4,20,bore=9.6)
            w=u.new(T(e*282.8,s*282.8,50.4))
            w.drum(I,21.,7,'iron',.9,18)
            w.bolt(T(0,0,5.8),13.,'washer','socket',False)
            for xt in (306.,351.):u.bolt(T(e*xt,s*325.,50.8),10.5,'iron','pin',False)
    u=Unit('root','04_Inspection_panel',T(510,0,104)@NOSE)
    u.plate(T(0,0,-47),451,70,45,'iron',8.,1.8)
    u.plate(T(0,0,-3),432,66,9,'graphite',5,1.)
    u.label(T(2,0,6.5),332,45,'headplate')
    u.studs(T(0,0,5),402,39,6.,'bright','slot')
    # Countersunk inspection ticks on the base perimeter.
    for side in (-1,1):
        f=Unit('root','05_Lift_cautions',T(-67,side*455,151)@(FAR if side>0 else NEAR))
        f.plate(T(0,0,-2),440,29,6,'graphite',2.,.7,1)
        f.label(T(0,0,4.5),423,20,'chevrons')
def gearbox():
    main=Unit('Shoulder','11_Reduction_A2',T(0,-327,0)@NEAR)
    splashcap(main,165,'scale','warmcast',14)
    # Fixed reader on the table. The actual A2 dial turns behind it.
    indicator(Unit('Turntable','08_A2_datum',T(320,-327.,0)@NEAR),165)
    # The wrist dial instead belongs to the carrier and its hand follows A5.
    indicator(Unit('Bend','35_A5_reader',T(0,-197.5,0)@NEAR),83.5)
    service=Unit('Shoulder','14_Reduction_A3',T(0,-378,1125)@NEAR)
    splashcap(service,134,'cover','ochre',12)
    for side in (-1,1):
        w=Unit('Roll','32_Pitch_bearings',T(1142.5,side*197.5,0)@(NEAR if side<0 else FAR))
        splashcap(w,83.5,'scale' if side<0 else 'cover','graphite',10)
        # Gearbox access strip on the flat of the wrist carrier.
        w=Unit('Roll','31_Wrist_carrier',T(881,side*196,0)@(NEAR if side<0 else FAR))
        w.plate(T(0,0,-17),257,127,19,'seal',38,2.3,4)
        w.plate(T(0,0,1),251,121,12,'ochre',35,2.4,4,2)
        w.studs(T(0,0,12),196,79,6.7,'iron','socket',washer=False)
        w.label(T(0,0,13.53),161,56,'carrier' if side<0 else 'kinematic')
        w.box((-91.,0,13.8),(6,47,2.8),'powder',.55,2,1)
    # Longitudinal gear drive barrel. Each sleeve has its own bead.
    trunk=Unit('Roll','30_Drive_sleeves',NOSE)
    for z,r,h,mat in [(226,112,12,'seal'),(234,114,23,'iron'),(251,107,19,'steel'),(266,104,12,'charcoal'),(538,98,19,'iron'),(554,105,9,'seal'),(567,113,61,'graphite'),(617,120,14,'steel'),(628,121,22,'graphite')]:
        trunk.drum(T(0,0,z),r,h,mat,1.8,48,bore=r-22)
    trunk.bolts(T(0,0,649)@X(180),110,12,7.,'washer','hex',15)
    for k in range(16):
        trunk.plate(Z(22.5*k)@T(112,0,598)@NOSE,9,41,5,'iron',2.,1.,1)
    # Fixed-side encoder drive, cable port and fan cover.
    trunk=Unit('Turntable','08_Motor_A2',T(320,355,0)@FAR)
    trunk.plate(T(0,0,-22),174,180,35,'graphite',43,3.5,3,2)
    trunk.plate(T(0,0,11),160,164,12,'seal',36,2,3)
    trunk.plate(T(0,0,20),156,160,30,'charcoal',35,3,3)
    trunk.studs(T(0,0,49),108,113,6.7,'iron','socket')
    louvres(trunk.new(T(0,0,49)),93,96,9)
    trunk=Unit('Elbow','22_Motor_A3',T(8,188,15)@FAR)
    trunk.plate(T(0,0,-15),178,184,25,'seal',37,2.,3)
    trunk.plate(T(0,0,9),174,178,23,'charcoal',35,4.,3,2)
    trunk.studs(T(0,0,31),125,130,7.,'steel','socket',washer=False)
    louvres(trunk.new(T(0,0,31)),109,92,9)
    # Rear of the elbow drive, concentric around roll axis.
    trunk=Unit('Elbow','23_Encoder',T(-275,0,200)@TAIL)
    trunk.drum(T(0,0,-14),125,20,'seal',2.5,52)
    trunk.drum(T(0,0,4),121,14,'iron',1.9,52)
    trunk.drum(T(0,0,17),86,19,'graphite',3.,48)
    trunk.drum(T(0,0,31),76,9,'charcoal',2.,48)
    trunk.bolts(T(0,0,17),104,10,7.5,'bright','socket',18,washer=False)
    trunk.dial(T(0,0,40.48),7,70,'witness')
    trunk.drum(T(0,0,38),10,6,'steel',1.,10)
    trunk.plate(T(-216,0,-61),148,175,48,'warmcast',29.,3.5,3)
    trunk.plate(T(-216,0,-15),144,169,9,'graphite',24.,1.45,3)
    trunk.label(T(-216,0,-5.44),117,57,'vent')
    trunk.studs(T(-216,0,-6),109,132,5.5,'steel','socket',washer=False)

def jackets():
    # Tilt follows the measured taper of the long cast spar.
    f=T(76,-398,560)@NEAR@X(4.13)@Z(4.6)
    unit=Unit('Shoulder','12_Spar_panel',f)
    cover=[(-105,-201),(-70,-260),(68,-260),(100,-228),(100,239),(65,273),(-72,273),(-105,229)]
    unit.extrude(T(0,0,-44),cover,50,'graphite',3,2)
    unit.extrude(T(0,0,3),inset(cover,4),6,'seal',1.4)
    unit.extrude(T(0,0,7),inset(cover,6),16,'ochre',3.3,2)
    for y in (-199,0,215):
        for x in (-80,78):unit.bolt(T(x,y,22),6.3,'iron','socket',False)
    unit.label(T(0,122,23.52),139,180,'station')
    unit.plate(T(0,-29,20),128,49,8,'graphite',5,1.2)
    unit.label(T(0,-29,28.4),113,38,'load')
    unit.bolt(T(-53,-28,28),3.2,'bright','pin',False)
    unit.bolt(T(53,-28,28),3.2,'bright','pin',False)
    louvres(unit.new(T(0,-138,22.8)),119,105,7,'graphite')
    unit.box((-3,-215,23.5),(85.,7,2.),'powder',.4,1,1)
    # Reverse spar junction panel, with a strain relief to either side.
    f=T(32,-170,556)@FAR@X(-4.)@Z(-5.)
    unit=Unit('Shoulder','13_Driver_bank',f)
    unit.plate(T(0,0,-35),218,468,40,'graphite',34,2.8,3)
    unit.plate(T(0,0,2),214,464,8,'seal',29,1.7,3)
    unit.plate(T(0,0,9),206,458,31,'warmcast',28,3.5,3)
    unit.plate(T(0,99,39),171,179,6,'iron',14,1.)
    unit.label(T(0,99,45.45),144,107,'serial')
    unit.studs(T(0,0,39),166,402,7.5,'steel','socket',washer=False)
    for k in range(8):
        unit.plate(T(-69.+k*19,-106,38.7),11,159,23,'warmcast',5.,1.6,2)
    # Elbow side panel and drive fan.
    unit=Unit('Elbow','21_Elbow_skin',T(-62,-169,219)@NEAR)
    unit.plate(T(0,0,-55),353,171,59,'seal',23.,3.,3)
    unit.plate(T(0,0,2),345,165,18,'graphite',22.,2.6,3,2)
    unit.studs(T(0,0,19),296,128,6.3,'bright','socket',washer=False)
    unit.plate(T(-61,0,18),163,105,8,'iron',8.,1.25)
    unit.label(T(-61,0,26.5),144,90,'kinematic')
    louvres(unit.new(T(89,0,19)),100,96,8,'steel')
    # Twin panel with manual drive connector on the far side.
    unit=Unit('Elbow','24_Terminal_box',T(-88,303,218)@FAR)
    unit.plate(T(0,0,-33),274,179,37,'graphite',28,3.,3)
    unit.plate(T(0,0,2),270,174,8,'seal',26,1.2,3)
    unit.plate(T(0,0,9),259,168,25,'ochre',23,3.6,3)
    unit.studs(T(0,0,33),209,121,6.,'iron','socket',washer=False)
    for x in (-56,2,60):outlet(unit.new(T(x,18,33)),16.8,insert='rubber',pins=5)
    unit.label(T(0,-36,34.45),155,31,'load')
    # Top-mounted conduit rack. Two section ribs carry actual wire guides.
    unit=Unit('Elbow','25_Manifold',T(-46,13,344))
    unit.plate(T(0,0,-40),310,328,58,'graphite',34.,4.,2)
    unit.plate(T(0,0,15),306,324,10,'seal',31.,2.,2)
    unit.plate(T(0,0,23),298,314,16,'warmcast',28.,2.3,2)
    unit.studs(T(0,0,38),258,262,7.5,'steel','hex')
    for x in (-61.,61.):
        unit.plate(T(x,0,38),36,242,22,'iron',9.,1.7,2)
        unit.studs(T(x,0,59),15,191,4.5,'bright','socket',washer=False)
    # Arc-shaped anti-chafe collars at actual trunnion faces.
    unit=Unit('Turntable','07_Seat_blocks')
    for s,y in ((1,59.),(-1,-450.)):
        u=unit.new(T(-349,y,-142)@(FAR if s==1 else NEAR))
        u.drum(T(0,0,-15),57,20,'graphite',2.,32)
        u.drum(T(0,0,3),53,12,'steel',1.7,32)
        u.drum(T(0,0,14),41,7,'iron',1.,32)
        u.bolts(T(0,0,14),44,6,5.6,'washer','hex',washer=False)
        u.drum(T(0,0,19),22.,9,'charcoal',1.45,18)
    # Accumulator rings follow the true canister axis, sloping 0.20897 rad.
    unit=Unit('Counterbalance','10_Preload_spring',Y(-degrees(.20897))@NOSE)
    for z,r,h,mat in [(-388,168,18,'iron'),(-370,169,7,'steel'),(-356,169,14,'iron'),(-60,169,13,'graphite'),(81,169,17,'graphite'),(103,180,10,'seal'),(110,188,30,'graphite'),(134,161,15,'steel'),(144,101,16,'iron'),(154,72,28,'seal')]:
        unit.drum(T(0,0,z),r,h,mat,2.,52,bore=max(27,r-53))
    unit.bolts(T(0,0,139),171,12,10.5,'washer','hex',start=15)
    unit.bolts(T(0,0,-384)@X(180),128,10,8.,'washer','hex',start=18)
    unit.drum(T(0,0,-425),98,29,'graphite',3.2,44)
    unit.drum(T(0,0,-434),68,13,'iron',2.,40)
    unit.drum(T(0,0,-436),36,14,'seal',1.7,28)
    unit.drum(T(0,0,-444),18,14,'steel',1.3,6)
    # Two tangent plates on the pressure spring body. No floating serial labels.
    for sign in (-1,1):
        f=T(-203,sign*165,0)@(NEAR if sign<0 else FAR)
        w=Unit('Counterbalance','10_Preload_spring',Y(-degrees(.20897))@f)
        w.plate(T(0,0,-21),206,92,23,'graphite',7,1.3)
        w.plate(T(0,0,1),201,86,4,'steel',6,1.)
        w.label(T(0,0,5.54),181,70,'pressure')
        w.studs(T(0,0,4.55),186,67,3.5,'iron','slot',washer=False)
    unit=Unit('Slide','09_Pushrod')
    for y,r,h,mat in [(346,28,12,'steel'),(356,29,9,'seal'),(365,31,16,'iron'),(393,31,9,'iron')]:
        unit.drum(T(0,y,0)@FAR,r,h,mat,1.25,24)
    # End of the eye is clevis-mounted to the shoulder. Fastener rotates with the eye.
    for sign in (-1,1):
        u=unit.new(T(sign*53,471,0)@(NOSE if sign==1 else TAIL))
        u.drum(T(0,0,-34),30,42,'steel',2,28)
        u.bolt(T(0,0,5.),19,'washer','hex')
def indicator(unit,r):
    # Recessed round foot and bent metal pointer. The tip is above every screw.
    w=unit.new(T(0,0,.374*r))
    w.drum(T(0,0,-.048*r),.146*r,.065*r,'steel',.007*r,22)
    path=[(-.058,-.064),(.058,-.064),(.053,.411),(.024,.597),(0.,.65),(-.024,.597),(-.053,.411)]
    w.extrude(T(0,0,.013*r),[(x*r,y*r) for x,y in path],.027*r,'washer',.006*r)
    face=[(-.032,.238),(.032,.238),(.015,.561),(0.,.611),(-.015,.561)]
    w.extrude(T(0,0,.039*r),[(x*r,y*r) for x,y in face],.0065*r,'ochre',.0018*r)
    w.drum(T(0,0,.021*r),.089*r,.036*r,'iron',.006*r,16)
    w.bolt(T(0,0,.054*r),.053*r,'steel','slot',washer=False)
def terminals():
    # New service hatch in place of the original raised casting marks.
    u=Unit('root','06_Gland_hatch',T(-500,-83,HEIGHT+207))
    u.plate(T(0,0,-3),174,303,8,'seal',15,1.35,3)
    u.plate(T(0,0,4),169,299,9,'graphite',14,1.65,3)
    u.plate(T(0,0,11),151,271,5,'iron',11,1.3,3)
    u.plate(T(0,0,14),146,266,5,'graphite',9,1.15,3)
    u.studs(T(0,0,18),119,240,6.2,'steel','socket',washer=False)
    for x in (-1,1):
        u.bolt(T(x*65,0,18.),5.6,'washer','slot',False)
    for y in (-86,78):
        w=u.new(T(-82,y,12))
        w.box((0,0,-2),(33,61,14),'iron',1.85,4.,2)
        w.axle((0,-32,0),(0,32,0),10.4,'washer',.95,20)
        w.axle((0,-13,0),(0,13,0),11.7,'steel',.94,20)
        w.axle((0,-34,0),(0,34,0),7.1,'iron',.95,16)
    # Recessed lifting handle, two captive pivots.
    u.plate(T(0,-59,18.5),96,53,4,'black',7.,.9,3)
    for x in (-35,35):u.box((x,-59,26),(15,42,13),'washer',2.,5.,2)
    u.axle((-42,-53,34),(42,-53,34),7.,'steel',1.1,16)
    u.label(T(-1,39,19.46),86,77,'power')
    u=Unit('root','06_Gland_hatch',T(-514,-283.3,HEIGHT+107)@NEAR)
    u.plate(T(0,0,-3),132,135,7,'seal',11,1.25,3)
    u.plate(T(0,0,2),128,131,7,'graphite',10,1.4,3)
    u.studs(T(0,0,8.6),104,107,5.2,'steel','socket',washer=False)
    u.plate(T(0,0,8),84,84,7,'iron',8.,1.2,2)
    u.drum(T(0,0,14),37,9,'black',1.25,28)
    u.drum(T(0,0,22),33,8,'steel',1.2,28,bore=24)
    u.drum(T(0,0,20),24,15,'graphite',1.5,8)
    u.drum(T(0,0,33),17.,3.,'seal',1.,20)
    u.box((0,0,37),(8,25,3),'washer',.63,2.,1)
    # Drive cap on the axis-4 saddle. One hand, one buried connector per side.
    for s in (-1,1):
        w=Unit('Roll','33_Cable_datum',T(402,91.*s,0)@(FAR if s>0 else NEAR))
        w.plate(T(0,0,-4.),138,70,8.,'seal',23,1.15,3)
        w.plate(T(0,0,3.),132,65,7.,'graphite',22,1.4,3)
        w.studs(T(0,0,9.),101.,33.,5.1,'steel','slot',washer=False)
        w.drum(T(0,0,9.),23.,5.,'iron',.76,24)
        w.drum(T(0,0,13.),19.,4.,'steel',.9,22)
        w.drum(T(0,0,16.),12.,5.,'charcoal',.75,6)
        for x in (-31.,30.):w.box((x,0,10.1),(3.8,23,1.1),'ochre',.37,1.,1)
    # Protected oil service manifold sits deep in the transverse rotator passage.
    u=Unit('Turntable','07_Return_bank',T(163.,-35.,-248.)@NEAR)
    u.plate(T(0,0,-144),146,117,147,'graphite',17,3.,3,2)
    u.plate(T(0,0,1),139,106,8,'seal',14,1.75,3)
    u.plate(T(0,0,6),134,101,12,'iron',13,2.,3)
    u.studs(T(0,0,17.),114,80.,5.2,'steel','hex',washer=False)
    for x in (-30,30):
        v=u.new(T(x,0,16))
        v.drum(I,22,15,'steel',1.7,6)
        v.drum(T(0,0,13),18,9,'seal',.91,20)
        v.drum(T(0,0,20),18,7,'brass' if x<0 else 'washer',1.,8)
        v.drum(T(0,0,25),11.5,3.,'iron',.57,12)
        v.drum(T(0,0,27),7.2,2.,'charcoal',.53,6)
    u=Unit('Turntable','07_Seat_blocks')
    for x,z in [(-328.65,-219.3),(-278.65,-219.3),(-304,-280),(-254,-280)]:
        t=u.new(T(x,-453.,z)@NEAR)
        t.drum(I,14.4,4.6,'iron',.8,16)
        t.bolt(T(0,0,4.),10.,'steel','socket',False)
def build():
    bed();gearbox();jackets();terminals()



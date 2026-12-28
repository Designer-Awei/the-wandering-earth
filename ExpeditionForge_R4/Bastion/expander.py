"""Type B hull. Five-deck tug block, quick-release dock and exposed side collector.
Every part shares the original centre of rotation for fracture motion in UE.
All units cm. Aft port is visible against the planet as the ship heels over."""
from rv_forge import *
from deck_trim import sloped_radiator, tower_top, port_services, powerbus
def spine():
    m=Model('RVBSStern')
    loft(m,[(-3961.,0.,103.,1191.,988.),(-3512.,0.,153.,1386.,1121.),(-2630.,0.,139.,1334.,1283.),(-2083.,0.,168.,1168.,1015.),(-1149.,0.,0.,817.,691.)],'smoke',17.)
    loft(m,[(-3647.,0.,95.,804.,1352.),(-2763.,0.,0.,961.,1545.),(-2001.,0.,-31.,908.,1151.),(-942.,0.,107.,582.,692.)],'char',22.)
    # Transverse stringers bridging original drive units and main hull.
    for side in (-1.,1.):
        y=lambda x:x*side
        m.span((-1136.,y(874.),93.),(-2336.,y(601.),105.),289.,293.,'slate',14.)
        m.span((-1264.,y(1078.),-67.),(-2421.,y(884.),428.),211.,165.,'steel',8.)
        taper(m,(-1104.,y(1224.),186.),(-2231.,y(931.),708.),64.,'copper',12)
        for j in range(8):
            x=-3517.+j*182.
            z=473.+(76. if j in (4,5)else 0.)
            m.box((x,y(523.),z),(158.,226.,539.),'steel'if j in (2,3)else 'smoke',12.,t=(side*14.,0.,0.))
            m.box((x,y(471.),601.),(131.,127.,107.),'ruby' if j in(6,7)else'char',7.)
        for j in range(3):
            x=-3274.+j*419.
            m.box((x,y(650.),-124.),(361.,179.,644.),'slate',18.)
            bars(m,x,y(679.),242.,293.,178.,43.,7)
        m.tube([(-3651.,y(611.),-331.),(-3417.,y(830.),-515.),(-2293.,y(782.),-525.),(-1602.,y(640.),-325.),(-1360.,y(408.),-281.)],33.,'copper')
        loft(m,[(-4203.,y(697.),51.,551.,804.),(-3391.,y(842.),176.,694.,1066.),(-2517.,y(1002.),217.,753.,954.),(-1820.,y(780.),136.,591.,739.),(-1118.,y(640.),0.,397.,396.)],'char',12.)
        m.prism((-2937.,y(1086.),151.),[(-1068.,247.),(-823.,356.),(112.,498.),(994.,203.),(1036.,-124.),(419.,-276.),(-313.,-285.),(-996.,-139.)],256.,'slate',17.)
        # Negative silhouette breaks along heel, working bay and upper radiator.
        for j in range(9):
            x=-3620.+j*181.
            c='steel'if j<2 else ('ruby'if j==2 else'smoke')
            m.box((x,y(1216.),222.),(168.,192.,615.-j*17.),c,8.,t=(side*14.,-7.,0.))
            m.box((x+27.,y(1276.),-31.),(98.,184.,162.),'coal',7.,t=(side*14.,-7.,0.))
            m.box((x,y(1381.),323.),(102.,33.,52.),'ruby'if j<4 else'coal',4.)
        m.span((-3916.,y(1213.),114.),(-1835.,y(1258.),156.),253.,128.,'char',11.)
        m.span((-3828.,y(1351.),146.),(-2116.,y(1388.),168.),38.,58.,'ruby',3.)
        m.span((-3459.,y(1373.),136.),(-2546.,y(1399.),148.),26.,19.,'PS_Flux',1.)
        drive(m,(-4395.,y(679.),71.),276.,'redled','steel')
        for z in (-407.,392.):drive(m,(-4147.,y(477.),z),133.,'redled','char',0)
        m.span((-3247.,y(986.),-219.),(-3872.,y(1326.),-754.),183.,298.,'slate',8.)
        m.prism((-3423.,y(1273.),-513.),[(-766.,-523.),(-41.,75.),(596.,196.),(-268.,-437.)],127.,'smoke',11.,t=(side*12.,12.,0.))
        m.box((-4113.,y(1381.),-916.),(122.,107.,63.),'redled',5.)
    for z in (-167.,388.):drive(m,(-4367.,0.,z),273.,'redled','steel')
    m.prism((-2734.,0.,-587.),[(-738.,106.),(81.,152.),(1244.,276.),(251.,-326.),(-537.,-413.)],678.,'char',28.)
    for j in range(5):
        m.box((-3291.+j*198.,0.,-906.+j*10.),(138.,695.,169.),'ruby'if j==2 else'slate',11.)
    port_services(m)
    return m
def tower():
    m=Model('RVBSCitadel')
    m.prism((-2651.,0.,762.),[(-823.,-252.),(-677.,322.),(-513.,532.),(-192.,683.),(227.,566.),(812.,-17.),(744.,-169.)],591.,'smoke',18.)
    flat(m,(-2997.,0.,1186.),982.,990.,286.,'char',.236,15.)
    flat(m,(-3014.,0.,1364.),1019.,1044.,113.,'slate',.182,7.)
    flat(m,(-3021.,0.,1437.),971.,921.,56.,'steel',.182,9.)
    for t in (-1.,1.):
        y=lambda x:t*x
        m.box((-3014.,y(484.),1225.),(819.,97.,121.),'coal',4.)
        for i in range(15):
            x=-3361.+i*49.
            m.box((x,y(537.),1231.),(32.,12.,23.),'warmled' if i%7 not in (1,4) else 'black',.81)
        m.span((-3089.,y(343.),674.),(-3246.,y(426.),1189.),137.,102.,'steel',9.)
        m.span((-2616.,y(336.),574.),(-2525.,y(352.),1153.),116.,96.,'steel',7.)
        m.box((-2814.,y(306.),822.),(391.,209.,291.),'slate',12.)
        m.box((-2833.,y(429.),821.),(289.,46.,195.),'ruby',4.)
        # Stencilled double slash, a measurement cue against the windows.
        for i in (-1,1):m.box((-2833.+64.*i,y(462.),823.),(54.,21.,146.),'edge',1.,t=(0.,29.,0.))
        m.cyl((-2961.,y(332.),1635.),'z',22.,518.,'steel',8)
        m.cyl((-2961.,y(332.),1892.),'z',29.,19.,'redled',8)
    for i in range(13):
        y=-354.+i*58.
        m.box((-2498.,y,1229.),(29.,33.,23.),'warmled' if i%7 not in (1,5) else 'steel',1.)
    for j in range(3):
        m.box((-3347.+156.*j,0.,1468.),(119.,562.,151.),'slate',7.)
    m.cyl((-3168.,0.,1712.),'z',31.,561.,'char',10)
    m.cyl((-3168.,0.,2029.),'z',13.,377.,'steel',10)
    m.cyl((-3168.,0.,2216.),'z',16.,21.,'redled',8)
    for h,w in ((1797.,531.),(1992.,275.)):
        m.box((-3168.,0.,h),(58.,w,47.),'slate',5.)
        for t in (-1,1):m.box((-3168.,t*w*.48,h),(42.,61.,88.),'steel',2.)
    tower_top(m)
    return m
def batteries():
    m=Model('RVBSCollector')
    # Armoured switching gear tying the forward racks to the new keel.
    # This is the actual second target, placed on the side facing the gun.
    x=-645.; z=-11.
    m.span((-1766.,-1034.,259.),(-613.,-1330.,137.),441.,428.,'slate',16.)
    m.span((-1336.,-1102.,-311.),(-141.,-1361.,-339.),373.,211.,'steel',8.)
    m.span((-1854.,-936.,236.),(-1185.,-1427.,-196.),147.,136.,'char',9.)
    for j in range(4):
        z0=-334.+j*212.
        m.span((-1978.,-1384.,z0*.6+185.),(-895.,-1553.,z0),93.,84.,'char',6.)
        m.span((-1976.,-1426.,z0*.6+202.),(-894.,-1613.,z0+18.),28.,26.,'copper',3.)
    for y,d,r,k in [(-1278.,516.,523.,'char'),(-1498.,279.,492.,'slate'),(-1622.,193.,427.,'ruby'),(-1721.,111.,354.,'coal'),(-1772.,31.,291.,'PS_Flux'),(-1784.,61.,164.,'char'),(-1816.,59.,101.,'PS_Flux')]:
        m.cyl((x,y,z),'y',r,d,k,20,8.)
    for ir,rad,cy,w,paint in [(439.,537.,-1581.,87.,'steel'),(372.,421.,-1694.,96.,'smoke'),(314.,348.,-1754.,56.,'copper'),(191.,221.,-1787.,71.,'edge')]:
        m.band((x,cy,z),'y',ir,rad,w,paint,20,5.)
    for j in range(20):
        a=tau*j/20;u,v=cos(a),sin(a)
        def point(y,r):return (x+r*u,y,z+r*v)
        m.box(point(-1558.,525.),(125.,218.,133.),'slate'if j%4 else'ruby',7.,t=(0.,-j*18.,0.))
        m.span(point(-1644.,492.),point(-1782.,292.),35.,41.,'steel',3.)
        m.cyl(point(-1757.,361.),'y',16.,56.,'char',8)
    iris(m)
    powerbus(m)
    return m
def coolant(m,s):
    # Service covers are placed on a long taper. Separate strips of differently
    # weathered porcelain tiles catch the grazing station light.
    def pad(x):
        if x<204.:return 1419.+x*.092
        return 1445.-(x-204.)*.137-max(0.,x-830.)*.32
    for i in range(6):
        x=124.+i*188.
        y=pad(x)
        hi=414.-(i**2)*6.7
        tilt=(0.,0.,s*(-8. if i<4 else -17.))
        m.box((x,s*(y+17.),-112.),(168.,75.,hi),'slate' if i in(2,5)else 'smoke',8.,t=tilt)
        m.box((x,s*(y+54.),-24.),(158.,43.,118.),'coal',4.,t=tilt)
        m.box((x,s*(y+75.),-27.),(135.,24.,87.),'char',3.,t=tilt)
        for j in range(5):
            m.box((x-53.+j*24.,s*(y+98.-j*3.),-28.),(15.,21.,71.),'steel',t=(s*24.,-14.,s*-9.))
        m.box((x,s*(y+68.),-127.),(161.,46.,37.),'ruby'if i<3 else 'shell',2.,t=tilt)
        for j in range(3):
            m.box((x-58.+j*45.,s*(y+96.-j*4.),-127.),(14.,11.,23.),'char',t=(0.,-21.,s*-9.))
        if i<4:
            m.box((x,s*(y+49.),-233.),(112.,22.,85.),'black',3.,t=tilt)
            m.box((x,s*(y+65.),-239.),(96.,29.,59.),'steel',3.,t=tilt)
    for j in (0.,1.):
        z=-309.-j*34.
        m.tube([(72.,s*1388.,z+36.),(133.,s*1511.,z),(588.,s*1473.,z),
                (739.,s*1426.,z+56.),(933.,s*1323.,z+101.),(1038.,s*1037.,z+92.)],12.,'copper'if j else 'slate',8)
    for j in range(6):
        x=77.+141.*j
        y=pad(x)+57.
        m.box((x,s*y,174.),(107.,87.,135.),'char'if j<4 else 'shell',7.,t=(0.,-5.,s*-9.))
        m.box((x,s*(y+48.),182.),(69.,13.,67.),'steel',1.,t=(0.,-5.,s*-9.))
        m.box((x,s*(y+57.),183.),(48.,18.,21.),'warmled' if j!=1 else'coal',1.2,t=(0.,-5.,s*-9.))
    # Narrow bridge work-light and cooling straps along the sloped leading edge.
    p=C((628.,941.*s,397.));q=C((187.,1648.*s,1116.))
    d=q-p
    m.span(p+C((80.,0.,87.)),q+C((80.,0.,87.)),74.,67.,'char',6.)
    for j in range(8):
        u=p+d*(.12+j*.102)+C((119.,s*29.,36.))
        m.span(u,u+d*.071,61.,83.,'slate'if j%4 else'steel',5.)
        if j in(2,3):m.span(u+C((22.,s*15.,68.)),u+d*.063+C((22.,s*15.,68.)),24.,32.,'ruby',3.)
    sloped_radiator(m,s)
def iris(m):
    # Cooling iris, rotating dog, gap windows and an exposed copper return.
    x=-645.;z=-11.
    m.cyl((x,-1852.,z),'y',72.,34.,'carbon',16,3.)
    m.band((x,-1876.,z),'y',31.,58.,20.,'brass',16,1.)
    m.cyl((x,-1889.,z),'y',31.,8.,'warmled',16,1.)
    for j in range(8):
        a=j*tau/8
        def p(r,y):return (x+r*cos(a),y,z+r*sin(a))
        m.span(p(148.,-1824.),p(334.,-1811.),39.,43.,'char',3.)
        m.box(p(295.,-1811.),(46.,44.,86.),'steel',2.,t=(0.,-45.*j,0.))
        m.cyl(p(295.,-1841.),'y',19.,27.,'coal',8,1.)
        m.bolt(p(295.,-1858.),'y',11.)
        m.box(p(121.,-1851.),(27.,28.,46.),'steel',1.,t=(0.,-45.*j,0.))
    for j in range(40):
        a=tau*j/40.
        def p(r,y):return (x+r*cos(a),y,z+r*sin(a))
        m.box(p(248.,-1804.),(81.,26.,10.),'char' if j%5 else 'slate',1.3,t=(0.,-9.*j,0.))
        m.box(p(350.,-1806.),(71.,43.,39.),'brass'if j%10 else'edge',2.,t=(0.,-9.*j,0.))
        if j%2:m.cyl(p(398.,-1731.),'y',16.,33.,'coal',8)
def bezel(m):
    # Break up front emission at first-wave combat ranges.
    m.cyl((2107.,0.,112.),'x',61.,41.,'coal',16,3.)
    m.band((2131.,0.,112.),'x',28.,56.,14.,'brass',16,2.)
    m.cyl((2138.,0.,112.),'x',26.,16.,'warmled',16,1.)
    for j in range(24):
        a=tau*j/24.
        def p(depth,r):return (depth,r*cos(a),112.+r*sin(a))
        m.box(p(2108.,103.),(42.,57.,12.),'steel',2.,t=(j*15.,0.,0.))
        if j%2:
            m.span(p(2117.,161.),p(2087.,345.),35.,34.,'smoke',3.)
            m.cyl(p(2112.,303.),'x',29.,51.,'char',10,2.)
            m.bolt(p(2140.,303.),'x',18.)
        if j%3:
            m.box(p(2173.,407.),(222.,55.,87.),'steel'if j%4 else'ruby',5.,t=(j*15.,0.,0.))
            m.box(p(2243.,406.),(88.,82.,44.),'char',4.,t=(j*15.,0.,0.))
            m.cyl(p(2291.,407.),'x',17.,14.,'warmled'if j%5 else 'steel',8)

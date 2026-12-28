"""Substructure for the dorsal pressure hull and launch racks, in UE centimetres.
Stencil lettering is cut directly into shell-colour polylines to allow distance mips
to soften it with the same finish as the adjacent plating. No added draw slots."""
from rv_forge import *

def sloped_radiator(m,s):
    # Skin and outer fixtures follow the real folded arm from shipyard.shoulder.
    rot=rotate((-s*26.,0.,0.));base=C((133.,s*1511.,733.))
    def p(u,z,d):return base+rot@C((u,s*(72.+d),z))
    def plate(points,d,h,k,b=1.):
        m.prism(p(0.,0.,d),points,h,k,b,t=rot)
    def bar(xa,za,xb,zb,w,d,h,k):
        a=p(xa,za,d);b=p(xb,zb,d)
        angle=math.degrees(math.atan2(zb-za,xb-xa))
        m.box((a+b)*.5,((b-a).length,h,w),k,0.,t=rot@rotate((0.,-angle,0.)))
    # Load-spreading plates: break up the knife-edge and leave an angular, open truss.
    main=[(-77.,100.),(-123.,307.),(81.,419.),(291.,381.),(385.,143.),(333.,-121.),(275.,-210.)]
    plate(main,6.,17.,'carbon',3.)
    plate([(-61.,111.),(-106.,302.),(90.,402.),(279.,363.),(364.,138.),(321.,-106.),(274.,-183.)],16.,10.,'smoke',2.)
    plate([(324.,-161.),(392.,112.),(581.,-326.),(495.,-431.),(398.,-326.)],7.,19.,'slate',4.)
    plate([(150.,390.),(282.,364.),(366.,150.),(341.,133.),(261.,331.),(148.,355.)],23.,9.,'steel',1.)
    plate([(-779.,491.),(-375.,309.),(-165.,212.),(-125.,343.),(-462.,478.),(-749.,557.)],8.,19.,'steel',2.)
    # Furnace ducts and cable trunking running down to the hull.
    for j in range(3):
        d=21.+j*28.
        bar(392.+j*24.,-202.+j*36.,511.+j*23.,-368.+j*25.,18.,21.,16.,('char','copper','char')[j])
    for j in range(7):
        x=338.+23.*j;z=303.-54.*j
        bar(x-16.,z+17.,x+11.,z-49.,11.,11.,12.,'shell'if j<4 else 'ruby')
    for i in range(2):
        m.tube([p(-590.,442.+i*23.,2.),p(-511.,410.+i*23.,39.),p(-245.,293.+i*23.,45.),
                p(-142.,228.+i*24.,42.),p(-75.,117.+i*19.,34.),p(184.,-117.+i*26.,31.),p(207.,-143.+i*25.,7.)],
                8.,'steel' if i else 'copper',7)
    for i in range(5):
        u=-481.+76.*i;z=409.-36.*i
        bar(u-19.,z-39.,u+18.,z+30.,18.,42.,26.,'char')
    # Slanted grille, ceramic hatch, clearance chevrons and mast pin.
    plate([(-371.,398.),(-220.,332.),(-116.,406.),(-166.,496.),(-385.,539.)],25.,34.,'char',3.)
    for j in range(7):
        u=-337.+27.*j
        bar(u-22.,419.-5.*j,u+11.,512.-7.*j,14.,54.,24.,'slate'if j!=5 else 'ruby')
    bar(199.,-51.,324.,-88.,34.,24.,8.,'coal')
    for i in range(5):
        bar(210.+20.*i,-66.-6.*i,230.+20.*i,-41.-6.*i,12.,32.,10.,'warning')
    for u,z in [(-56.,143.),(103.,355.),(301.,114.),(251.,-105.),(490.,-378.),(45.,78.)]:
        m.cyl(p(u,z,27.),rot@C((0.,s,0.)),12.,11.,'edge',10)
        m.cyl(p(u,z,35.),rot@C((0.,s,0.)),6.,8.,'coal',6)
    # Split stencils. Right in the visible port elevation is the hull's negative X.
    def dash(a,b,c,d):
        def ux(x):return 147.+s*(x-99.)
        bar(ux(a),107.+b,ux(c),107.+d,21.,25.,4.,'chalk')
    for line in [(9,155,67,155),(69,154,76,142),(76,143,76,104),(75,108,13,44),(12,45,12,13),(2,13,85,13),
                 (132,157,105,65),(105,61,197,61),(176,130,176,75),(176,44,176,3)]:
        dash(*line)
    bar(-8.,319.,75.,350.,8.,27.,6.,'ruby')
    bar(84.,348.,192.,326.,8.,27.,6.,'ruby')
    # Cast hinge and exposed piston at the bottom of the sweep. This is also visible head-on.
    q=p(436.,-270.,45.)
    axis=rot@C((0.,s,0.))
    m.cyl(q,axis,64.,108.,'coal',12,3.)
    m.band(q+axis*58.,axis,33.,58.,15.,'steel',16,2.)
    m.cyl(q+axis*66.,axis,23.,31.,'brass',10,2.)
    for j in (0.,1.):
        a=p(132.+j*36.,-34.,39.)
        b=q+C((0.,s*(43.-j*30.),31.+j*21.))
        taper(m,a,a.lerp(b,.69),14.,'char',10)
        taper(m,a.lerp(b,.65),b,9.7,'edge',10)
    # Small, armored downlights and their recessed shields at the upper lip.
    for i in range(9):
        x=-578.+i*83.;z=497.-i*13.
        bar(x-32.,z,x+31.,z-11.,57.,22.,51.,'char')
        if i not in (1,5):
            bar(x-23.,z-3.,x+20.,z-11.,11.,51.,9.,'warmled')
            bar(x-21.,z+12.,x+20.,z+4.,7.,53.,8.,'light'if i in (0,3)else'steel')

def tower_top(m):
    # Separated armoured galleries, baffles, viewing slits and a working crane
    # silhouette. The roof is deliberately low beside the communications mast.
    for side in (-1.,1.):
        def p(x,y,z):return C((x,y*side,z))
        m.span(p(-3411.,474.,1280.),p(-2604.,474.,1280.),198.,54.,'steel',4.)
        m.span(p(-3403.,545.,1175.),p(-2604.,545.,1175.),95.,39.,'char',4.)
        for j in range(9):
            x=-3401.+98.*j
            m.span(p(x,577.,1173.),p(x-11.,537.,1308.),23.,31.,'carbon',2.)
            if j in (0,4,7):m.span(p(x,475.,1171.),p(x+42.,562.,986.),34.,50.,'steel',4.)
        for j in range(4):
            x=-3386.+200.*j
            m.box(p(x+72.,407.,1494.),(152.,138.,106.),'steel'if j<3 else'slate',6.)
            m.box(p(x+77.,493.,1498.),(133.,59.,77.),'coal',4.)
            for t in range(4):
                m.box(p(x+24.+t*32.,530.,1499.),(19.,15.,57.),'char' if t else 'ruby',1.,t=(0.,-13.,0.))
        for y in (621.,664.):
            m.tube([p(-3384.,421.,1323.),p(-3317.,y,1343.),p(-2768.,y,1343.),p(-2628.,476.,1324.)],6.,'edge',7)
        for j in range(6):
            x=-3289.+j*98.
            m.span(p(x,502.,1305.),p(x,661.,1346.),19.,13.,'carbon',1.)
        # Two-tone reinforcement ribs with a smaller non-luminous thermal strip.
        for i in range(7):
            x=-3214.+i*92.
            m.span(p(x,330.,769.),p(x-50.,401.,1096.),55.,48.,'steel' if i%3 else 'carbon',3.)
            m.box(p(x,388.,1028.),(43.,56.,38.),'warm' if i<3 else'char',1.)
    for i in range(7):
        y=-366.+i*122.
        m.span((-2453.,y,1176.),(-2516.,y,1327.),29.,25.,'smoke',1.8)
    m.box((-2468.,0.,1163.),(112.,743.,38.),'carbon',4.)
    m.box((-2462.,0.,1311.),(98.,731.,28.),'smoke',4.)
    m.cyl((-2667.,-139.,1518.),'z',118.,156.,'char',12,5.,86.)
    m.cyl((-2667.,-139.,1631.),'z',68.,164.,'steel',12,5.)
    m.cyl((-2667.,-139.,1701.),'z',78.,44.,'char',12,4.)
    m.box((-2657.,-193.,1735.),(161.,106.,83.),'carbon',5.)
    for j in (-1.,1.):
        m.box((-2656.+j*91.,-192.,1746.),(53.,118.,61.),'slate',5.)
        m.cyl((-2656.+j*91.,-257.,1746.),'y',15.,33.,'redled'if j<0 else 'black',10,1.)
    for i in range(3):
        p0=(-2831.-i*78.,245.,1493.)
        taper(m,p0,(p0[0]-78.,346.,1867.+137.*i),11.,'char',6,r2=5.)

def port_services(m):
    # Pipe rack along the tug block. Three overlapping thresholds, two coolant
    # manifolds set at different depth, and a vented armoured shutter at the rear.
    for s in (-1.,1.):
        p=lambda x,y,z:C((x,s*y,z))
        for i in range(3):
            z=246.+i*29.
            m.tube([p(-3741.,1220.,z-81.),p(-3584.,1427.,z),p(-2705.,1436.,z),p(-2572.,1457.,z+86.),
                    p(-2316.,1386.,z+57.),p(-2160.,1151.,z-27.)],10.1,'steel'if i!=1 else 'brass',7)
        for i in range(8):
            x=-3639.+i*154.
            m.box(p(x,1411.,305.),(31.,77.,201.),'smoke'if i!=3 else 'ruby',3.)
            m.box(p(x+4.,1458.,249.),(41.,39.,34.),'edge',1.)
        for j in range(5):
            x=-3564.+j*229.
            m.box(p(x,1288.,435.),(194.,149.,167.),'coal',8.,t=(s*18.,0.,0.))
            for i in range(6):
                m.box(p(x-76.+i*29.,1365.,451.),(17.,48.,126.),'steel' if i<5 else 'char',1.,t=(s*18.,-17.,0.))
            m.box(p(x,1360.,522.),(206.,66.,24.),'slate',2.)
            m.box(p(x,1383.,359.),(95.,75.,17.),'shell' if j<3 else 'ruby',1.)
        for j in range(2):
            m.span(p(-3517.,1434.,101.+j*93.),p(-3225.,1415.,-243.+j*93.),58.,66.,'steel',5.)
        for i in range(12):
            x=-3477.+i*89.
            m.box(p(x,1377.,-169.),(76.,89.,126.),'char',4.,t=(0.,0.,1.))
            m.box(p(x,1428.,-158.),(47.,24.,41.),'steel' if i%3 else 'redled',1.)
        # The lit windows above read as decks, not a string of glowing squares.
        for i in range(9):
            x=-3594.+i*181.
            m.box(p(x,1397.,-26.),(123.,41.,86.),'carbon',2.)
            for j in range(4):
                m.box(p(x-39.+j*26.,1422.,-23.),(21.,17.,26.),'warmled'if (i*3+j)%6 not in(0,4)else 'steel')
            m.box(p(x,1417.,27.),(142.,79.,17.),'slate',1.)
        for i in (-1.,1.):
            m.tube([p(-3702.,1286.,-147.),p(-3709.,1429.,-179.),p(-3923.+i*41.,1424.,-655.),
                    p(-4113.+i*37.,1378.,-911.)],11.,'edge'if i==1. else'copper',7)

def powerbus(m):
    for j in range(4):
        z=-334.+j*212.
        a=C((-1978.,-1384.,z*.6+185.));b=C((-895.,-1553.,z))
        for k in range(7):
            spot=a.lerp(b,.136+.124*k)
            m.box(spot+C((0.,-47.,0.)),(29.,69.,126.),'char',3.,t=(0.,4.,-10.))
            m.box(spot+C((2.,-86.,-18.)),(38.,16.,25.),'edge',1.)
        m.tube([a+C((0.,-42.,-26.)),a.lerp(b,.18)+C((0.,-107.,-51.)),b+C((-84.,-96.,-71.)),b+C((0.,-18.,10.))],13.,'steel',9)
    for i in range(20):
        a=i*tau/20.; c=cos(a);s=sin(a);t=(0.,-18.*i,0.)
        p=lambda radius,depth,u=0.:C((-645.+radius*c-u*s,depth,-11.+radius*s+u*c))
        # Tapered articulated clamps around the power ring. Four keyed service gaps.
        m.box(p(513.,-1674.),(109.,34.,121.),'carbon',4.,t=t)
        m.box(p(564.,-1677.),(32.,55.,124.),'steel',3.6,t=t)
        for j in (-1.,1.):
            m.box(p(499.,-1696.,j*31.),(27.,12.,35.),'warmled'if i%5 else'brass',1.,t=t)
            m.bolt(p(565.,-1708.,j*42.),'y',9.)
        m.box(p(588.,-1581.),(35.,126.,61.),'smoke' if i%5 else'ruby',3.,t=t)
        m.box(p(613.,-1581.),(24.,72.,47.),'steel',2.,t=t)
        if i%5==0:
            m.box(p(516.,-1714.),(68.,32.,47.),'ruby',3.,t=t)
            for j in (-1.,1.):m.box(p(519.+j*16.,-1737.),(12.,25.,42.),'chalk',1.,t=t)


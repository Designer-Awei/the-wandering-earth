"""ICE-01 service fleet. Pressed steel tub with an actual hollow bed, articulated
double-acting jacks and a wedge cab. All part axes are shared with quarry.py.
"""
from snowkit import *
from quarry import BASE,LUG,ANCHOR,joint
import quarry
palette('Dredge','c59553',.52,.593,wear=.991,ice=.465)
palette('RedScale','78351e',.46,.672,wear=1.,ice=.152)
palette('Baked','9e7b50',.57,.559,wear=.997,ice=.357)
palette('OldYellow','d6ac68',.38,.568,wear=.976,ice=.71)
palette('Windscreen','263845',.74,.193,wear=.087)
palette('Grease','181c1e',.62,.364,wear=.72)
def plate(m,pts,y1,y2,col):
    with m.at(rot(pi/2,'X')):m.extrude(pts,-y2,-y1,col)
def side(m,d,pts,y0,y1,col):
    plate(m,pts,*sorted((d*y0,d*y1)),col)
def cross(m,pts,a,b,col):
    with m.at(frame(ZERO,Y,Z)@rot(pi/2,'X')):
        # local X = Y, local Y = Z, local Z = X.
        m.extrude(pts,a,b,col)
def body():
    # Origin is the rear trunnion. The open volume has a wear liner,
    # deep twin lower rails, keel skids and a welded lip.
    m=Mesh()
    rng=random.Random(57131)
    m.chamfer((8.692,0.,.171),(20.016,4.512,.259),.162,'Graphite')
    m.box((8.752,0.,.33),(19.77,4.331,.101),'Mill')
    for i in range(10):
        m.box((-1.308+(i+.5)*1.996,0.,.394),(1.984,4.092,.031),'Mill' if i%4 else 'Steel')
    for x in (0.,4.71,8.77,12.86,17.67):
        m.box((x,0.,.023),(.469 if x else .681,4.74,.193),'Grease')
        m.box((x,0.,-.069),(.373,4.521,.073),'Steel')
    # Boxed slant headwall, reinforced spill visor and vertical end gate.
    plate(m,[(18.28,.33),(18.643,.279),(19.922,4.417),(19.594,4.421)],-3.023,3.023,'Baked')
    plate(m,[(19.494,4.235),(19.666,4.508),(22.591,4.551),(22.478,4.366)],-3.225,3.225,'Dredge')
    plate(m,[(-1.112,.331),(-.963,.384),(-1.413,4.462),(-1.678,4.397)],-3.031,3.031,'Dredge')
    for i in range(5):
        y=(i-2)*1.246
        m.beam((-1.187,y,.447),(-1.653,y,4.358),.17,.138,'Baked')
        m.beam((18.644,y,.372),(19.951,y,4.311),.27,.182,'Mill')
        plate(m,[(19.821,3.429),(20.027,3.491),(22.521,4.359),(19.878,4.362)],y-.102,y+.102,'Graphite')
        m.box((21.207,y,4.577),(2.647,.221,.091),'OldYellow',rot(-.016,'Y'))
    for j in range(3):
        m.box((-1.306-.155*j,0.,.734+1.581*j),(.19,5.994,.163),'Mill' if j==0 else 'Baked')
    for d in both():
        # Each side has a single rolled lower cheek with a plane change,
        # the inside and outside surfaces are independent.
        cross(m,[(d*y,z) for y,z in ((2.034,.147),(2.293,.103),(3.055,1.944),(3.019,4.437),(2.849,4.391),(2.838,2.043))],-1.36,18.569,'Mill')
        m.box((8.641,1.564*d,.05),(19.923,.251,.161),'Steel')
        m.box((8.636,d*2.943,3.149),(19.99,.236,2.277),'Dredge')
        side(m,d,[(18.447,2.017),(19.043,1.95),(19.864,4.43),(18.453,4.43)],2.837,3.09,'Baked')
        side(m,d,[(-1.68,4.41),(-1.376,2.017),(-1.153,2.017),(-1.143,4.41)],2.811,3.096,'Dredge')
        # Inclined ribs and lugs frame five removable access plates.
        m.box((8.99,d*3.061,2.014),(20.733,.144,.211),'Grease')
        m.box((9.04,d*3.123,1.976),(20.627,.06,.086),'RedScale')
        m.chamfer((9.12,d*3.035,4.395),(21.991,.471,.184),.134,'OldYellow')
        m.box((9.213,d*3.107,4.241),(21.898,.16,.131),'Baked')
        for j in range(11):
            x=-1.286+j*1.998
            m.rod((x,d*2.833,.065+1.01),(x,d*2.302,.14),.077,'Lead',8)
            for k in (0,1):m.cyl((x+.139*k,d*3.278,4.402),.031,.035,'Nickel',6,'Y')
            m.box((x,d*2.82,3.18),(.172,.106,2.337),'Baked')
            m.box((x,d*2.749,2.21),(.189,.066,.256),'Burnish')
            if j%2==1:continue
            side(m,d,[(x-.123,1.9),(x+.123,1.9),(x+.671,4.268),(x-.671,4.268)],3.013,3.198,'Baked')
            side(m,d,[(x-.142,2.042),(x+.142,2.042),(x+.47,4.302),(x-.47,4.302)],3.163,3.232,'Dredge')
            m.beam((x,d*2.318,.134),(x,d*3.154,1.931),.273,.278,'Lead')
            m.beam((x,d*2.45,.248),(x,d*3.224,1.949),.137,.102,'Baked')
            side(m,d,[(x-.174,4.38),(x-.135,4.087),(x,3.939),(x+.135,4.087),(x+.174,4.38)],3.222,3.274,'OldYellow')
            m.cyl((x,d*3.281,4.165),.068,.019,'Grease',24,'Y')
            m.cyl((x,d*3.289,4.168),.039,.021,'Steel',8,'Y')
        for j in range(5):
            x=.712+3.996*j
            side(m,d,[(x-1.114,2.139),(x+1.114,2.139),(x+.971,3.568),(x+.649,3.975),(x-.624,3.975),(x-.997,3.522)],3.055,3.137,'Burnish')
            side(m,d,[(x-1.047,2.208),(x+1.027,2.208),(x+.93,3.518),(x+.597,3.903),(x-.576,3.903),(x-.923,3.471)],3.076,3.151,'Baked')
            side(m,d,[(x-.669,2.656),(x+.669,2.656),(x+.632,3.189),(x+.443,3.387),(x-.48,3.387),(x-.663,3.161)],3.096,3.271,'Dredge' if j!=3 else 'RedScale')
            m.box((x,3.179*d,2.389),(1.389,.114,.401),'Grease')
            m.box((x,3.239*d,2.413),(1.188,.096,.327),'Mill')
            for s in both():
                m.rod((x+.53*s,d*3.293,2.23),(x+.53*s,d*3.293,2.982),.042,'Graphite')
                m.cyl((x+.53*s,d*3.296,2.994),.067,.105,'Nickel',10,'Y')
                m.box((x+.64*s,d*3.195,2.169),(.226,.273,.136),'Lead')
                m.cyl((x+.64*s,d*3.268,2.157),.07,.299,'Grease',12,'X')
            m.box((x,d*3.301,2.665),(1.39,.068,.044),'Nickel')
            m.box((x,d*3.287,2.179),(1.467,.122,.077),'Steel')
            for i in range(7):
                m.box((x-.507+i*.169,3.287*d,2.394),(.108,.047,.196),'Jet')
            lip(m,(x,3.266*d,3.39),(1.142,.082,.046),rng)
        lip(m,(9.167,3.178*d,4.484),(21.763,.148,.073),rng)
        # Hinges, ladders and fixed high-level pins.
        m.cyl((0.,d*2.107,0.),.231,.674,'Steel',32,'Y')
        m.cyl((0.,d*2.466,0.),.178,.064,'Nickel',32,'Y')
        m.cyl((0.,d*2.506,0.),.129,.067,'Grease',12,'Y')
        m.box((LUG[0],d*3.127,1.924),(.73,.342,.567),'Baked')
        m.cyl((LUG[0],d*3.21,LUG[2]),.202,.189,'Mill',32,'Y')
        for x in (-1.137,-.531):
            m.rod((x,d*3.362,.32),(x,d*3.362,4.629),.048,'Steel')
            for z in (.42,1.937,3.667,4.574):
                m.rod((x,d*(2.329 if z<1 else 3.024),min(4.385,z)),(x,d*3.362,z),.043,'Mill')
        for j in range(14):
            z=.484+.304*j
            m.rod((-1.133,d*3.367,z),(-.537,d*3.367,z),.029,'Nickel' if j%4 else 'Ochre')
        atlas(m,26,(14.816,d*3.075,3.659),(-d*.919,0,0),(0,0,.462),'Stencil')
    return m

def deck():
    m=Mesh()
    g=random.Random(92467)
    # Deep longitudinal torque box with room between the wheel rows.
    m.chamfer((-.485,0,1.671),(30.796,2.115,1.167),.249,'Jet')
    m.chamfer((-.292,0,2.981),(31.707,5.922,.375),.246,'Grease')
    m.chamfer((-5.696,0,3.227),(20.406,5.736,.164),.178,'Steel')
    m.chamfer((9.799,0,3.337),(9.464,5.518,.396),.184,'Graphite')
    for d in both():
        # Offset U-section skids stop below the hinged tub even at 18 degrees.
        m.box((-4.806,d*1.563,3.484),(17.44,.349,.366),'Rubber')
        m.box((-14.451,d*2.667,3.536),(.59,.201,.492),'Lead')
        m.cyl((-14.45,d*2.669,BASE[2]),.236,.234,'Nickel',36,'Y')
        for x in quarry.AXLES:
            m.cyl((x,d*1.292,1.34),.223,.654,'Lead',24,'Y')
            m.box((x,d*.717,1.353),(.647,.907,.583),'Steel')
            for u in both():
                m.beam((x+.119*u,d*1.47,1.41),(x+.671*u,d*1.044,2.311),.148,.216,'RedScale')
                m.rod((x+.241*u,d*1.437,1.573),(x+.837*u,d*1.141,2.543),.133,'Nickel',12)
                m.rod((x+.41*u,d*1.362,1.814),(x+.837*u,d*1.141,2.543),.179,'Jet',12)
            m.box((x,d*2.143,2.764),(.719,1.763,.128),'Steel')
            m.chamfer((x,d*2.728,2.979),(3.111,1.024,.253),.207,'Lead')
            m.box((x,d*3.251,2.986),(2.811,.111,.236),'Baked')
            for k in (-1.23,1.23):
                m.box((x+k,d*3.301,2.986),(.238,.087,.152),'Grease')
                m.box((x+k,d*3.349,2.986),(.127,.022,.057),'Honey')
            for k in range(11):
                m.box((x+.203*(k-5),d*3.316,2.986),(.124,.024,.161),'IcePaint' if k%3 else 'Oxide',rot(-.327*d,'Y'))
            lip(m,(x,d*3.064,3.123),(2.997,.139,.071),g)
        for x,length in [(-14.334,2.917),(-9.033,7.32),(-2.328,5.139)]:
            m.box((x,d*2.847,3.221),(length,.536,.198),'OldYellow')
            m.box((x,d*3.123,3.216),(length,.053,.123),'RedScale')
            lip(m,(x,d*3.057,3.311),(length,.104,.073),g)
        # Ice guard toolbox occupies the gap between axle groups.
        m.chamfer((-4.496,d*2.006,1.831),(2.725,1.773,1.518),.246,'Lead')
        m.box((-4.516,d*2.887,1.889),(2.487,.121,1.304),'Mill')
        vent(m,(-4.991,d*2.967,1.916),1.142,.941,11,'Nickel','Jet',rot(d*pi/2))
        m.box((-3.826,d*2.97,1.891),(.889,.067,1.131),'Dredge')
        atlas(m,21,(-3.843,d*3.009,1.943),(-.616*d,0,0),(0,0,.321),'Stencil')
        for u in both():
            m.cyl((-4.492+1.173*u,d*2.988,1.91),.058,1.446,'Baked',12)
            m.box((-4.524+u*1.365,d*2.173,1.921),(.073,1.806,1.756),'Jet')
        m.rod((-5.703,d*2.938,1.19),(-3.354,d*2.938,1.19),.052,'Mill')
        m.box((4.084,d*2.95,3.018),(.746,.638,.592),'Steel')
        m.cyl((ANCHOR[0],d*3.234,ANCHOR[2]),.221,.167,'Grease',28,'Y')
        m.box((5.34,d*2.203,3.747),(.727,.84,.962),'RedScale')
        m.rod((4.693,d*2.116,3.649),(6.449,d*2.136,4.737),.217,'Grease',24)
        m.rod((4.935,d*2.113,3.813),(6.047,d*2.121,4.502),.264,'Nickel',24)
        # Engine compartment, oil filter and open service ladder behind cab.
        m.chamfer((7.276,d*1.137,4.119),(3.492,2.203,1.32),.118,'Jet')
        vent(m,(7.273,d*2.268,4.177),2.893,.961,10,'Steel','Seal',rot(d*pi/2))
        for j in range(3):
            m.cyl((6.223+j*.473,d*2.564,4.068),.199,.802,'Graphite',24)
            for z in (3.842,4.301):m.cyl((6.223+j*.473,d*2.564,z),.219,.089,'Nickel',24)
            m.cyl((6.223+j*.473,d*2.564,4.479),.19,.098,'Burnish',24)
            hardline(m,[(6.25+j*.473,d*2.561,4.544),(6.25+j*.473,d*2.561,4.842),(6.25+j*.473,d*1.616,4.842),(6.25+j*.473,d*1.616,4.692)],.062,'Rubber','Tin',12)
        for z in (3.44,3.592):
            m.rod((5.233,d*2.926,z),(8.884,d*2.926,z),.059,'Steel')
        grill(m,(7.824,d*1.151,4.827),.787)
        for i in range(4):
            x=8.711+i*.196
            m.cyl((x,d*2.376,4.548),.083,2.481,'Nickel',12)
            m.rod((x,d*2.376,5.77),(9.829,d*2.11,5.898),.086,'Rubber')
        side(m,d,[(8.943,3.532),(9.919,3.571),(10.174,5.439),(9.812,5.883),(9.141,5.418)],2.48,2.773,'Mill')
        for z in (3.981,4.284,4.587,4.89,5.187):
            m.box((9.312,d*2.808,z),(.476,.112,.105),'Lead')
        for j in range(8):
            m.box((11.378,d*3.076,1.118+j*.277),(.66,.264,.067),'Steel')
            m.box((11.378,d*3.211,1.117+j*.277),(.612,.021,.047),'Ochre')
        for u in both():
            m.cyl((11.378+u*.328,d*3.101,2.167),.043,2.188,'Lead',12)
            if u==1:m.box((-15.964,d*2.453,1.947),(.133,1.18,1.374),'Rubber')
            if u==1:m.box((-16.028,d*2.453,2.379),(.224,1.226,.421),'Lead')
            m.cyl((-16.166,d*(2.438+u*.287),2.383),.125,.088,'Marker',24,'X')
    m.chamfer((-15.99,0.,1.487),(.448,5.59,.411),.069,'Mill')
    m.box((-16.022,0.,2.193),(.311,3.892,1.614),'Grease')
    atlas(m,19,(-16.182,0.,2.274),(0,-1.427,0),(0,0,.719))
    m.box((15.189,0.,2.46),(.604,5.04,.586),'Lead')
    m.box((15.532,0.,2.395),(.174,4.979,.315),'Mill')
    return m

def tractor():
    # Front equipment cab. The glazing occupies a narrow slice between a
    # sloping roof and the radiator. All lamps are under separate guards.
    m=Mesh()
    rng=random.Random(1936)
    outline=[(9.472,3.195),(14.632,2.998),(16.099,3.719),(16.621,4.988),(15.862,5.614),(14.537,6.169),(10.638,6.181),(9.281,5.389)]
    plate(m,outline,-2.736,2.736,'Mill')
    plate(m,[(14.53,2.995),(15.328,2.895),(16.241,3.624),(16.767,4.976),(16.532,5.145)],-2.724,2.724,'Lead')
    m.chamfer((12.576,0.,6.216),(4.782,5.633,.236),.382,'IcePaint')
    m.chamfer((12.797,0.,6.395),(3.856,4.776,.203),.318,'RimeMetal')
    m.chamfer((11.236,0.,6.476),(1.047,3.447,.287),.148,'Steel')
    m.box((10.893,0.,6.689),(.248,3.438,.116),'Grease')
    for i in range(12):
        m.box((11.347,-1.521+i*.277,6.652),(.735,.156,.117),'Nickel')
    m.cyl((13.133,.38,6.542),.795,.202,'Lead',48)
    m.cyl((13.133,.38,6.686),.655,.136,'Mill',48)
    bolts(m,(13.133,.38,6.774),.538,14,.035,.057,'Nickel')
    m.rod((13.149,.079,6.831),(13.149,.691,6.831),.047,'Ochre',12)
    for d in both():
        side(m,d,[(9.461,3.68),(9.557,5.337),(10.613,6.141),(11.592,6.08),(11.562,3.217),(10.111,3.327)],2.708,3.026,'RimeMetal')
        m.chamfer((10.586,d*3.023,4.63),(1.233,.25,1.877),.078,'Graphite')
        vent(m,(10.563,d*3.177,4.667),.991,1.581,15,'Steel','Jet',rot(d*pi/2))
        side(m,d,[(11.666,3.217),(14.542,3.263),(14.997,4.273),(14.317,5.917),(11.679,5.991)],2.72,2.867,'Baked')
        side(m,d,[(11.794,3.512),(14.377,3.53),(14.794,4.37),(14.241,5.802),(11.827,5.859)],2.798,2.891,'Lead')
        side(m,d,[(12.035,4.693),(14.562,4.651),(14.187,5.684),(12.068,5.688)],2.831,2.916,'Grease')
        side(m,d,[(12.141,4.804),(14.409,4.797),(14.124,5.583),(12.169,5.583)],2.901,2.947,'Windscreen')
        m.beam((12.976,d*2.958,4.692),(12.915,d*2.958,5.661),.069,.071,'Steel')
        side(m,d,[(11.831,3.663),(14.291,3.652),(14.692,4.349),(11.835,4.389)],2.84,2.924,'Mill')
        m.box((13.02,d*2.939,4.459),(2.41,.049,.142),'RedScale')
        m.box((13.201,d*2.942,4.569),(1.983,.069,.059),'OldYellow')
        m.box((12.246,d*2.981,4.217),(.428,.084,.187),'Jet')
        hoist(m,(12.24,d*3.044,4.217),.301,.019,'Nickel',rot(d*pi/2))
        atlas(m,19,(13.472,d*2.931,3.999),(-d*1.038,0.,0.),(0.,0.,.521),'Stencil')
        for x in (11.888,14.338):
            for z in (3.718,4.303):
                m.cyl((x,d*2.979,z),.039,.11,'Nickel',6,'Y')
        for i in range(6):
            m.box((9.762+.218*i,2.956*d,5.813),(.138,.233,.14),'Grease')
        # Triangular cheek plates and covered lamps.
        side(m,d,[(14.612,3.051),(15.11,2.982),(16.229,3.641),(16.734,4.959),(15.709,5.618),(14.458,6.119),(15.231,4.668)],2.731,3.03,'Mill')
        side(m,d,[(14.791,3.103),(15.211,3.174),(16.11,3.783),(16.462,4.751),(15.704,4.837)],2.926,3.119,'RedScale')
        m.box((15.541,d*3.127,4.222),(.688,.094,.483),'Lead',rot(.134,'Y'))
        m.box((15.677,d*3.178,4.248),(.369,.024,.112),'Warm')
        for z in (4.768,5.527):
            m.rod((14.761,d*2.796,z),(15.043,d*3.241,z),.041,'Steel')
        m.chamfer((15.071,d*3.277,5.116),(.212,.264,.924),.081,'Jet')
        m.box((14.958,d*3.279,5.121),(.028,.207,.736),'Windscreen')
        for j in range(4):
            x=10.126+j*1.399
            m.box((x,d*2.653,6.267),(.122,.136,.173),'Grease')
        m.rod((10.112,d*2.693,6.376),(14.514,d*2.693,6.376),.044,'Steel',12)
        lip(m,(12.651,d*2.495,6.325),(4.271,.157,.081),rng)
        m.cyl((11.041,d*2.076,6.542),.169,.126,'Jet',24)
        m.cyl((11.041,d*2.076,6.679),.152,.166,'Honey',24)
        m.cyl((11.041,d*2.076,6.793),.161,.058,'Mill',24)
        m.rod((10.419,d*1.541,6.477),(10.203,d*1.545,7.817),.026,'Nickel',8,.008)
    with m.at(tf((16.544,0.,4.396),ry=-.368)):
        m.chamfer((.051,0.,-.023),(.258,3.506,1.425),.119,'Jet')
        vent(m,(.187,0.,-.013),3.297,1.289,9,'Graphite','Seal')
        for d in both():
            m.box((.249,1.487*d,0.),(.108,.119,1.541),'Steel')
            m.box((.258,1.161*d,-.031),(.091,.073,1.367),'Steel')
            m.box((.238,2.21*d,.0),(.358,1.211,1.458),'RedScale')
            m.box((.416,2.21*d,.0),(.116,1.063,1.289),'Grease')
            for j in range(6):
                m.box((.499,d*2.219,-.517+j*.134),(.094,.919,.053),'Lead')
            for j in (-1,0,1):
                y=d*(2.212+.298*j)
                m.cyl((.492,y,.414),.139,.108,'Nickel',16,'X')
                m.cyl((.552,y,.414),.109,.01,'Halogen' if j<1 else 'Honey',16,'X')
            m.box((.497,d*2.194,.196),(.04,.942,.048),'Warm')
        atlas(m,19,(.337,0.,.044),(0,.961,0),(0,0,.459))
        m.box((.315,0.,.039),(.039,.994,.486),'Jet')
    # Inset windscreen panes mounted to the upper headlight rail.
    with m.at(tf((15.532,0.,5.825),ry=.93)):
        m.box((.036,0.,0.),(.298,5.427,1.86),'Grease')
        for d in both():
            m.box((.209,d*1.264,.033),(.066,2.373,1.448),'Windscreen')
            m.box((.256,d*1.968,.037),(.078,.115,1.663),'Steel')
            m.box((.273,d*2.547,.016),(.082,.151,1.785),'Baked')
            m.rod((.269,d*.217,-.771),(.265,d*1.122,.143),.025,'Lead')
            m.rod((.288,d*.504,.169),(.292,d*1.836,.07),.034,'Rubber')
            for k in range(6):
                m.box((.288,d*(.406+k*.319),.831),(.054,.209,.081),'Warm' if k<4 else 'Honey')
        m.box((.266,0.,.019),(.128,.148,1.814),'Lead')
    return m

def jack(outer):
    # Rod and sleeve have separate plates. The zero point is the pin at
    # the butt of each half. Both local X axes point towards their other end.
    m=Mesh()
    with m.at(rot(pi/2,'X')):
        m.ring(ZERO,.106,.206,.287,'Baked' if outer else 'Steel',32)
        for sign in both():
            m.cyl((0.,0.,.171*sign),.196,.042,'Nickel',32)
            m.cyl((0.,0.,.209*sign),.131,.041,'Grease',12)
            m.cyl((0.,0.,.238*sign),.071,.026,'Nickel',6)
            bolts(m,(0.,0.,.196*sign),.153,9,.014,.032,'Steel')
    if outer:
        m.cyl((.223,0.,0.),.151,.232,'Lead',32,'X',.193)
        with m.at(rot(pi/2,'Y')):
            m.ring((0.,0.,2.673),.121,.184,4.797,'Baked',36)
            for x in (.46,.892,2.533,4.831,5.073):
                m.ring((0.,0.,x),.119,.209,.107,'Nickel' if x>5 else 'Lead',32)
            m.ring((0.,0.,5.148),.115,.182,.058,'Grease',36)
        hardline(m,[(.548,.096,.127),(.551,.138,.206),(4.693,.138,.206),(4.742,.068,.137)],.022,'Steel','Nickel')
    else:
        m.cyl((2.586,0.,0.),.102,4.906,'Tin',32,'X')
        m.cyl((.296,0.,0.),.131,.267,'Steel',32,'X')
        m.cyl((.419,0.,0.),.144,.091,'Grease',32,'X')
    return m
def install(a):
    start=len(a.instances)
    a.one('ServiceDeck',deck(),tr((0.,-13.7,0.)),.011,1,collision='box',movable=True,
          sockets={'Pivot_Bed':BASE,'RamSeat_L':ANCHOR,'RamSeat_R':(ANCHOR[0],-ANCHOR[1],ANCHOR[2])})
    a.one('TipperCab',tractor(),bevel=.017,segments=2,parent='ServiceDeck',collision='box',movable=True)
    a.one('Hopper',body(),tr(BASE),.017,1,parent='ServiceDeck',movable=True,collision='box',
          sockets={'Pivot_L':LUG,'Pivot_R':(LUG[0],-LUG[1],LUG[2])})
    for key,outer in (('Sleeve',True),('Piston',False)):a.part(key,jack(outer),.0039,1)
    for d,sideId in [(-1,'R'),(1,'L')]:
        lower,upper,pitch,_=joint(d,0.)
        for key,p,angle in [('Sleeve',lower,pitch),('Piston',upper,pitch-pi)]:
            a.instance(key,tf(p,ry=-angle),key+'_'+sideId,'ServiceDeck',True)
        for j,x in enumerate(quarry.AXLES):
            tag=f'{j+1:02d}_'+sideId
            carrier=a.instance('Knuckle',tr((x,d*2.46,1.34)),'FleetSteer_'+tag,'ServiceDeck',True)
            a.instance('Tire',rot(1.34*sin(j*1.712-.433*d+.719),'Y'),'FleetRoll_'+tag,carrier,True)
    # The Blender study sits alongside H47. The layout supplies its map transform.
    for inst in a.instances[start:]:inst.update(zone='Fleet',sample=True)

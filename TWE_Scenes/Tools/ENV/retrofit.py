"""Heavy cold-weather retrofit, asymmetric tank packs and a replaceable plough cassette."""
from surface import *

def pod():
    m=Mesh()
    # Vacuum-jacketed heat battery, suspended clear of the deck on a three-point cradle.
    m.chamfer((0,0,.126),(5.064,4.717,.248),.248,'Mill')
    for y in (-1.122,1.122):
        m.cyl((0,y,1.294),1.038,4.444,'Ash',48,'X')
        for s in both():
            m.ball((s*2.173,y,1.294),(.251,1.026,1.025),'RimeMetal',24,16)
            with m.at(tr((s*2.413,y,1.294))@rot(s*pi/2,'Y')):
                m.cyl(ZERO,.451,.118,'Jet',24)
                m.cyl((0,0,.092),.366,.098,'Nickel',24)
                bolts(m,(0,0,.157),.301,12,.027,.059,'Lead')
        for j,(x,w) in enumerate([(-2.068,.111),(-1.602,.149),(-.619,.077),(.608,.077),(1.602,.149),(2.068,.111)]):
            m.cyl((x,y,1.294),1.069,w,'Mill' if j in (1,4) else 'Steel',48,'X')
            for t in both():m.cyl((x+.51*w*t,y,1.294),1.076,.016,'Tin',48,'X')
        m.cyl((0,y,1.294),1.047,.993,'Oxide',48,'X')
        for s in both():m.cyl((s*.48,y,1.294),1.054,.075,'White',48,'X')
        # Affixed insulated ribs and local lifting pads.
        for j in range(-8,9):
            z=1.294+1.044*cos(j*.108)
            yy=y+1.044*sin(j*.108)
            m.rod((-2.151,yy,z),(2.151,yy,z),.015,'Steel',6)
        for x in (-1.149,1.091):
            m.cyl((x,y,2.271),.283,.297,'Mill',24)
            m.cyl((x,y,2.415),.416,.077,'Steel',24)
            bolts(m,(x,y,2.461),.346,12,.024,.041)
    for s in both():
        for j in (-1,1):
            x=j*2.347
            m.chamfer((x,s*2.114,1.358),(.291,.484,2.681),.048,'Steel')
            m.box((x,s*2.374,1.386),(.104,.079,2.58),'Alloy')
            m.beam((j*2.345,s*2.37,.192),(j*1.117,s*2.301,2.62),.091,.088,'Mill')
            for z in (.169,2.468):
                m.chamfer((x,s*2.171,z),(.438,.674,.33),.058,'RimeMetal')
                for v in both():m.cyl((x+j*.116,s*2.517,z+.082*v),.028,.067,'Graphite',6,'Y')
            m.chamfer((x,s*1.852,2.723),(.313,.447,.222),.077,'Graphite')
            m.cyl((x,s*1.852,2.862),.104,.103,'Ochre',12)
        for z in (.26,2.577):
            m.box((0,s*2.264,z),(4.907,.18,.154),'Steel')
            m.box((0,s*2.277,z+.087),(4.938,.242,.043),'Alloy')
        # Pressure manifold and return lines, each terminates in a valve casing.
        for j in range(4):
            z=.526+j*.111
            m.cyl((0,s*2.337,z),.047,4.259,'Burnish' if j==1 else 'Nickel',12,'X')
            for i in range(6):
                m.cyl((-.317+i*.735-1.527,s*2.337,z),.071,.089,'Graphite',10,'X')
        for j in range(3):
            x=1.792-1.786*j
            m.box((x,s*2.321,.632),(.13,.272,.608),'Mill')
            m.cyl((x,s*2.467,.645),.108,.091,'Lead',12,'Y')
            m.cyl((x,s*2.519,.645),.079,.043,'Ochre',8,'Y')
        m.chamfer((.527,s*2.242,1.606),(1.387,.318,.867),.047,'Steel')
        m.box((.528,s*2.414,1.606),(1.293,.051,.796),'Ash')
        atlas(m,20,(.467,s*2.446,1.581),(-s*.783,0,0),(0,0,.384),'Stencil')
        for j in range(4):m.cyl((.091+.306*j,s*2.461,1.898),.022,.031,'Steel',6,'Y')
        m.box((-1.006,s*2.149,1.404),(.982,.346,.541),'Mill')
        vent(m,(-1.009,s*2.338,1.404),.783,.409,7,'Steel','Lead',rot(s*pi*.5))
        for j in range(2):
            x=-1.16+.19*j
            hardline(m,[(x,s*2.284,1.633),(x,s*2.284,2.08+j*.141),(x+.165,s*2.274,2.173+j*.146),(.087,s*2.279,2.173+j*.146),(.236,s*2.281,2.058+j*.139),(.236,s*2.281,1.949)],.036,'Rubber','Mill')
        m.rod((-1.997,s*2.314,2.497),(2.03,s*2.314,2.497),.031,'Nickel')
    for x in (-2.34,-.16,2.34):
        m.box((x,0,2.613),(.146,4.697,.207),'Mill')
        m.box((x,0,2.725),(.176,4.762,.029),'IcePaint')
    m.box((0,0,2.722),(4.868,.872,.104),'Steel')
    for j in range(33):m.box((.14*(j-16),0,2.783),(.074,.814,.028),'Alloy')
    for y in (-.467,.467):
        m.rod((-2.401,y,2.845),(2.401,y,2.845),.037,'Steel',12)
    return m

def additions(a):
    # Cab has angled armour cheeks, a continuous cowl and replaceable lower shoes.
    m=Mesh()
    for s in both():
        with m.at(tr((10.821,s*1.512,1.019))@rot(-s*.114)):
            m.box(ZERO,(.28,2.932,.456),'Mill',rot(-.243,'Y'))
            for j in range(8):
                y=(j-3.5)*.352
                m.chamfer((.132,y,-.137),(.151,.324,.329),.022,'RimeMetal')
                for k in both():m.cyl((.216,y+k*.083,-.093),.029,.035,'Jet',6,'X')
            m.box((.081,0,.226),(.185,2.851,.09),'Alloy')
            m.box((.162,0,-.327),(.153,2.943,.104),'Steel')
        # Tapers interrupt the vertical silhouette of the body.
        m.beam((10.99,s*2.55,1.11),(10.173,s*2.993,2.921),.163,.245,'Storm')
        m.beam((11.111,s*2.695,1.669),(10.858,s*2.679,3.859),.168,.169,'Graphite')
        for j in (0,1,2,3):
            z=1.804+j*.57
            m.cyl((11.145-.061*j,s*2.699,z),.047,.128,'Nickel',6,'X')
        m.chamfer((10.717,s*2.398,2.976),(.577,.773,.147),.065,'Alloy')
        for y in (.266,.511,.786):
            m.box((10.998,y*s,2.197),(.079,.107,.739),'Steel')
        for i in range(9):
            m.box((10.863,s*(.071+i*.152),2.191),(.093,.038,.713),'Steel')
        # Restraint bars on the lamp clusters. Keep the light sources visible.
        for j in range(2):
            m.rod((11.056,s*1.444,2.123+j*.294),(11.056,s*2.601,2.123+j*.294),.018,'Mill',8)
        for j in range(4):
            m.rod((11.056,s*(1.533+j*.33),2.094),(11.056,s*(1.533+j*.33),2.465),.016,'Nickel',8)
        # Side bumper stiffeners and inspection plates.
        m.chamfer((10.36,s*2.718,3.71),(.681,.582,.678),.124,'Mill')
        m.rod((10.733,s*2.874,3.841),(9.11,s*2.974,3.841),.035,'Alloy')
        for j in range(8):
            m.cyl((9.831-.253*j,s*2.97,3.553),.022,.054,'Steel',8,'Y')
        m.rod((9.958,s*2.853,4.12),(9.513,s*2.812,5.593),.048,'Mill')
        m.rod((10.696,s*1.999,4.117),(10.183,s*1.899,5.631),.035,'Steel')
        # Fore windscreen deflectors carry a lower weather lip.
        for j in range(5):
            z=5.142+j*.078
            x=10.603-(z-4.09)*.297
            m.beam((x,s*2.382,z),(x-.363,s*2.792,z),.032,.041,'Steel')
        for j in range(4):
            m.chamfer((6.147+j*.976,s*2.955,5.867),(.926,.221,.322),.081,'Mill')
            m.box((6.148+j*.976,s*3.062,5.931),(.861,.047,.061),'IcePaint')
        # Open lattice below the cargo and orange service walkway.
        for j in range(14):
            x=-10.221+j*1.136
            m.rod((x,s*3.116,3.13),(x+.468,s*3.115,3.977),.031,'Steel',8)
            m.rod((x+.468,s*3.115,3.977),(x+1.136,s*3.116,3.13),.031,'Steel',8)
            m.box((x+.47,s*3.102,3.91),(.158,.075,.143),'Graphite')
            m.cyl((x+.47,s*3.157,3.91),.033,.043,'Alloy',6,'Y')
        m.rod((-10.459,s*3.071,3.958),(5.791,s*3.071,3.958),.041,'Nickel',12)
        for j in range(12):
            x=-10.451+j*1.431
            m.box((x,s*2.87,4.152),(.056,.057,.606),'Steel')
            m.box((x,s*2.87,4.391),(.077,.079,.142),'Graphite')
            m.box((x,s*2.87,4.474),(.073,.081,.022),'White')
        m.cyl((-2.578,s*2.87,4.407),.038,15.916,'Steel',12,'X')
        m.cyl((-2.578,s*2.884,4.159),.021,15.916,'Nickel',10,'X')
        # Irregular toolboxes, quick couplings, hose loops and upright vents.
        for i,x in enumerate((-9.814,-8.152,-6.989,-3.148,1.941,3.282,5.028)):
            z=4.613+(i%3)*.119
            m.chamfer((x,s*2.604,z),(.57,.277,.766),.049,'RimeMetal' if i%2 else 'Mill')
            atlas(m,21 if i%2 else 16,(x,s*2.747,z+.119),(-s*.45,0,0),(0,0,.212))
            for j in both():
                m.cyl((x+j*.117,s*2.772,z-.159),.063,.136,'Graphite',12,'Y')
            hardline(m,[(x-.117,s*2.835,z-.149),(x-.194,s*2.847,z-.269),(x-.248,s*2.888,z-.481),(x-.37,s*2.873,4.102)],.039,'Rubber','Steel',8)
        for i,x in enumerate((-10.346,-7.974,5.28,5.658)):
            y=s*(2.048 if i==3 else 2.489)
            m.cyl((x,y,5.351),.166,2.242,'Mill',16)
            m.cyl((x,y,5.978),.178,.576,'Lead',16)
            hh=.22 if i==1 else .093
            m.cyl((x,y,6.461+hh*.5),.117,hh+.13,'Tin',16)
            m.cyl((x,y,6.571+hh),.16,.049,'Jet',16)
            for j in range(5):m.cyl((x,y,4.35+j*.441),.181,.071,'Nickel',16)
        # Braked cable reels.
        for j,x in enumerate((-9.438,3.77)):
            with m.at(tr((x,s*2.597,5.479))@rot(-s*pi/2,'X')):
                for k in range(6):m.torus((0,0,-.078+k*.043),.352,.027,'Rubber',32)
                for k in both():m.ring((0,0,k*.168),.299,.456,.034,'Mill',32)
                for t in angles(6):
                    with m.at(rot(t)):m.box((.202,0,.184),(.291,.076,.053),'Steel')
                m.cyl(ZERO,.121,.461,'Steel',12)
                m.cyl((0,0,.239),.065,.037,'Alloy',6)
    # Winch drum lives in the central recess.
    m.cyl((11.017,0,1.461),.118,1.02,'Mill',16,'Y')
    for j in range(23):m.cyl((11.017,(j-11)*.036,1.461),.147,.028,'Nickel',12,'Y')
    for s in both():m.box((11.021,s*.479,1.443),(.272,.136,.322),'Lead')
    a.one('Outfit',m,bevel=.006,segments=1,parent='Backbone',movable=True)
    m=Mesh()
    # Emergency access, crane bus and antenna array. Deliberately asymmetric.
    for j in range(18):
        m.rod((-10.791,1.624,1.289+j*.261),(-10.791,2.107,1.289+j*.261),.018,'Nickel',8)
    for y in (1.622,2.107):m.rod((-10.792,y,1.12),(-10.792,y,6.53),.034,'Steel')
    m.chamfer((-9.143,0,6.462),(2.636,1.241,.463),.119,'Steel')
    m.chamfer((-9.527,0,6.766),(1.532,.984,.291),.134,'Graphite')
    m.cyl((-9.527,0,6.937),.392,.12,'Lead',24)
    for j in range(3):m.cyl((-9.527,0,7.063+.06*j),.237-j*.043,.058,'Nickel',24)
    m.box((-9.526,0,7.209),(1.149,.099,.072),'Lead')
    m.cyl((-9.526,.002,7.352),.031,.227,'Nickel',12)
    m.cyl((-9.526,.002,7.485),.05,.077,'Marker',12)
    for j in both():
        m.cyl((2.889,j*2.103,6.717),.079,.822,'Steel',12)
        m.cyl((2.889,j*2.103,7.116),.115,.044,'Jet',12)
        m.cyl((2.889,j*2.103,7.216),.078,.139,'Honey',12)
        for k in range(6):
            m.box((8.817-j*.176,k*.778-1.963,6.076),(.718,.729,.059),'Mill' if k%2 else 'Alloy')
        for q in range(9):
            m.box((10.179,j*(.366+q*.24),5.978),(.329,.088,.111),'Mill')
    # Folding roof access jib, tucked in travel position.
    m.cyl((4.777,-.558,6.371),.63,.53,'Graphite',24)
    m.cyl((4.777,-.558,6.671),.582,.113,'Oxide',24)
    bolts(m,(4.777,-.558,6.741),.52,14,.034,.036)
    for s in both():
        m.beam((4.811,-.56+s*.183,6.794),(1.431,-.56+s*.183,7.191),.228,.273,'Mill')
        m.beam((1.431,-.56+s*.183,7.191),(-2.04,-.56+s*.183,6.944),.229,.209,'Steel')
        m.cyl((1.438,-.56+s*.242,7.196),.148,.32,'Oxide',16,'Y')
        m.cyl((1.438,-.56+s*.429,7.196),.081,.062,'Nickel',12,'Y')
        m.rod((3.897,-.56+s*.332,6.558),(1.421,-.56+s*.332,7.012),.071,'Graphite')
        m.rod((2.437,-.56+s*.332,6.841),(1.423,-.56+s*.332,7.012),.052,'Tin')
    m.chamfer((-2.01,-.56,6.961),(.362,.72,.278),.047,'Oxide')
    a.one('Racks',m,bevel=.007,segments=1,parent='Backbone',movable=True)

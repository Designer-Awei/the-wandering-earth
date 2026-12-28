"""Serviceable inner hatch, soft storage, grab surfaces and exterior vacuum jacket for E3."""
from orbwork import *
palette('Enamel','b3bcbb',.187,.471,wear=.38,ice=0.)
palette('Titanium','8e8d87',.787,.267,wear=.354,ice=0.)
palette('Saturn','342b26',.327,.512,wear=.221,ice=0.)
palette('FlightRed','953f2c',.31,.36,wear=.38,ice=0.)
palette('Comms','28525c',.56,.32,wear=.23,ice=0.)
palette('Velcro','363a3a',.03,.831,wear=.31,ice=0.)
palette('FlightLamp','f6e4bf',0,.68,1.68)
palette('AisleLamp','b5d0de',0,.48,1.31)
palette('SageBag','8c8977',0,.75,ice=0.,wear=.31)
palette('BowWeave','b7b29f',0,.67,shader='Shield',maps={'Field':'T_SH_Field.png'},vector={'Tint':(.367,.336,.282)},scalar={'Metal':.021,'Slope':.675})
def porthole(m,p,r):
    with m.at(tr(p)@rot(pi/2,'Y')):
        for rr,z,h,col in [(1.19,-.009,.047,'Tungsten'),(1.14,.018,.027,'Titanium'),(1.,.036,.026,'Baffle'),(.898,.05,.003,'Smoke'),(.801,.054,.003,'Brine'),(.789,.059,.003,'SmokedLens')]:
            m.cyl((0,0,z),r*rr,h,col,64)
        for rr,z,t,col in [(.927,.057,.011,'Seal'),(.842,.059,.009,'Titanium'),(1.182,.031,.004,'Tungsten')]:
            m.torus((0,0,z),r*rr,t,col,64)
        bolts(m,(0,0,.037),r*1.076,16,.008,.012,'Tungsten')
        m.ring((0,0,.062),r*.509,r*.557,.002,'Alloy',15,2.728,3.763)
def valve(m,p,r,col='FlightRed'):
    # Mechanical override. Handwheel, tab, knurled shaft, quadrant and machined nuts.
    with m.at(tr(p)@rot(pi/2,'Y')):
        for z,rr,h,c in [(0,1.073,.028,'Tungsten'),(.016,1.021,.026,'Enamel'),(.033,.446,.034,'Titanium'),(.052,.372,.021,'Invar'),(.093,.191,.134,'Baffle'),(.127,.255,.06,col),(.162,.163,.036,'Heatpipe'),(.178,.101,.021,'Tungsten')]:
            m.cyl((0,0,z),r*rr,h,c,8 if z>.16 else 36)
        for t in angles(25):
            with m.at(rot(t)):
                m.box((r*.877,0,.031),(.031,.007,.004),'Tungsten')
        for t in angles(5,.16):
            m.rod(circle(r*.17,t,.122),circle(r*.98,t+.139,.154),.011,col,12)
        for t in angles(4):
            m.ring((0,0,.035),r*.548,r*.738,.007,'Baffle' if t>.1 else 'FlightRed',16,t+.079,t+1.45)
        m.torus((0,0,.151),r,.017,col,64,12)
        m.torus((0,0,.044),r*.361,.009,'Invar',36)
        bolts(m,(0,0,.046),r*.297,8,.007,.012,'Heatpipe')
        m.cyl((0,r*.86,.188),.021,.079,'Tungsten',20)
        m.cyl((0,r*.86,.228),.023,.012,'Enamel',16)
def inner(a):
    palette('SmokedLens','587485',.114,.14,.0,opacity=.21)
    m=Mesh()
    with m.at(rot(pi/2,'Y')):
        for rr,r,z,h,c in [(1.283,1.802,-.018,.196,'Lead'),(1.277,1.728,.088,.143,'Enamel'),(1.141,1.413,.133,.108,'Invar'),(1.113,1.313,.182,.086,'Tungsten'),(1.021,1.196,.209,.091,'FrostWhite'),(1.268,1.329,.225,.05,'Tungsten'),(1.36,1.471,.166,.052,'Enamel')]:
            m.ring((0,0,z),rr,r,h,c,96)
        m.torus((0,0,.26),1.044,.023,'Seal',96,12)
        m.torus((0,0,.204),1.404,.022,'Baffle',96,12)
        m.torus((0,0,.167),1.546,.031,'Invar',96,12)
        bolts(m,(0,0,.187),1.527,72,.015,.037,'Tungsten')
        bolts(m,(0,0,.257),1.158,64,.012,.019,'Titanium')
        m.cyl((0,0,.071),1.135,.147,'Tungsten',72)
        m.cyl((0,0,.151),1.068,.099,'Invar',72)
        m.cyl((0,0,.189),1.012,.08,'Enamel',96)
        for r,z,t,c in [(.976,.232,.013,'Titanium'),(.731,.239,.012,'Invar'),(.686,.244,.015,'Invar')]:
            m.torus((0,0,z),r,t,c,96)
        for j,t in enumerate(angles(12,pi/12.)):
            with m.at(rot(t)):
                m.chamfer((1.597,0,.183),(.323,.248,.113),.034,'Graphite')
                m.chamfer((1.574,0,.244),(.273,.16,.057),.028,'Titanium')
                for s in both():
                    m.cyl((1.597,s*.048,.271),.019,.023,'Heatpipe',6)
                if j in (2,3,8,9):
                    m.ring((0,0,.221),1.31,1.344,.031,'AisleLamp',14,-.196,.196)
                # Sliding dogs sit on an annular race, with a cam lever over the leaf.
                m.box((1.12,0,.278),(.38,.173,.087),'Baffle')
                m.chamfer((.913,0,.311),(.501,.134,.091),.051,'Invar')
                m.chamfer((.931,0,.362),(.418,.098,.022),.034,'Titanium')
                m.cyl((.828,0,.376),.051,.026,'Tungsten',24)
                m.cyl((.828,0,.398),.026,.023,'Heatpipe',6)
                m.box((1.098,0,.376),(.046,.103,.006),'FlightRed' if j%3 else 'Binder')
                m.rod((.845,.059,.281),(.612,.233,.248),.014,'Tungsten')
                m.rod((.795,.093,.295),(.708,.169,.267),.021,'Titanium')
                m.cyl((.612,.233,.241),.03,.045,'Invar',20)
                m.cyl((.612,.233,.26),.015,.021,'Tungsten',8)
        for i,t in enumerate((.063,1.394,3.1,4.646)):
            for k in range(8):
                m.ring((0,0,.172),1.613,1.67,.029,'Tungsten' if k%2 else 'Binder',4,t+k*.049,t+k*.049+.048)
    porthole(m,(.232,0,.367),.191)
    valve(m,(.232,0,-.187),.226)
    for side in both():
        for z in (-.24,.21):
            m.box((.257,side*.517,z),(.099,.157,.083),'Titanium')
            m.cyl((.321,side*.517,z),.024,.067,'Baffle',8,'X')
        hardline(m,[(.284,side*.517,-.243),(.387,side*.517,-.243),(.418,side*.517,-.201),(.418,side*.517,.173),(.387,side*.517,.208),(.284,side*.517,.208)],.019,'Binder','Titanium',16)
        m.cyl((.418,side*.517,0),.023,.287,'Velcro',20)
        m.cyl((.419,side*.517,.093),.0239,.034,'Heatpipe',20)
        m.chamfer((.243,side*.427,.331),(.023,.22,.124),.009,'Tungsten')
        atlas(m,17 if side<0 else 18,(.257,side*.427,.331),(0,.208,0),(0,0,.104))
    m.box((.278,0,1.389),(.137,.947,.27),'Baffle')
    atlas(m,29,(.349,0,1.39),(0,.476,0),(0,0,.239),'Lamp')
    for s in both():
        for j in range(3):m.box((.355,s*(.338+j*.031),1.378),(.018,.018,.083),'FlightRed' if j else 'Honey')
    atlas(m,12,(.241,.001,-.531),(0,.356,0),(0,0,.178))
    a.one('Interlock',m,tr((-8.59,0.,1.77)),.0027,1,collision='complex')
def locker(m,i):
    # Ribbed, zippered soft kit in a restrained rack. Front (+X) faces the crew.
    m.chamfer((-.025,0,0),(.068,1.654,.759),.032,'Tungsten')
    m.chamfer((.083,0.,0),(.178,1.586,.71),.063,'SageBag' if i else 'Flax')
    col='BowWeave' if i else 'Beta'
    for t in both():
        cushion(m,(.184,t*.391,0.),(0,.772,0),(0,0,.679),.045,col,47,37,i*26+t)
        m.box((.198,t*.391,.311),(.044,.689,.028),'Velcro')
        m.box((.197,t*.391,-.315),(.034,.685,.033),'Velcro')
        for d in both():
            y=t*.396+d*.258
            points=[(.043,y,-.36),(.18,y,-.36),(.237,y,-.337),(.252,y,-.231),(.259,y,-.119),(.26,y,.091),(.258,y,.229),(.238,y,.331),(.193,y,.364),(.038,y,.364)]
            for l,r in zip(points,points[1:]):
                m.beam(l,r,.014,.05,'Velcro')
            for delta in both():m.rod((.26,y+.022*delta,-.161),(.26,y+.022*delta,.139),.0018,'Flax',5)
            m.box((.258,y,-.072),(.033,.071,.098),'Tungsten')
            m.box((.278,y,-.072),(.011,.058,.077),'Titanium')
            m.box((.286,y,-.072),(.008,.042,.029),'Baffle')
            m.box((.287,y,-.032),(.009,.036,.013),'Binder')
        m.box((.261,t*.388,.139),(.016,.264,.129),'Velcro')
        atlas(m,[21,3,15,22][i*2+(t==1)],(.27,t*.388,.139),(0,.239,0),(0,0,.119))
        m.tube([(.247,t*.392-.089,-.122),(.312,t*.392-.063,-.104),(.313,t*.392+.062,-.105),(.247,t*.392+.086,-.121)],.009,'Strap')
        m.cyl((.31,t*.393,-.101),.015,.106,'Velcro',16,'Y')
        m.cyl((.274,t*.645,.29),.014,.028,'Invar',12)
    for z in (-.374,.374):
        m.cyl((.084,0.,z),.014,1.598,'Invar',12,'Y')
        for t in both():
            m.box((.014,t*.702,z),(.181,.051,.027),'Tungsten')
def equipment(m,i):
    # Recessed branch valve, manifold hoses, terminal strip and diagnostics.
    m.chamfer((0,0,0),(.082,1.591,.814),.031,'Tungsten')
    m.chamfer((.049,0,0),(.022,1.512,.763),.031,'Invar')
    m.chamfer((.086,.356,.021),(.113,.619,.647),.047,'Enamel')
    m.chamfer((.091,-.371,.021),(.138,.681,.65),.041,'Graphite')
    for s in both():
        for d in both():
            m.cyl((.156,.347+s*.262,.014+.29*d),.018,.028,'Titanium',8,'X')
            m.cyl((.172,-.371+s*.303,.014+.279*d),.012,.027,'Titanium',8,'X')
    valve(m,(.14,.351,.037),.156,'FlightRed' if i else 'Binder')
    m.box((.139,.349,.258),(.037,.196,.099),'Tungsten')
    atlas(m,27 if i else 20,(.161,.349,.258),(0,.187,0),(0,0,.093))
    vent(m,(.173,-.351,.216),.502,.133,5,'Titanium','Baffle')
    for j in range(4):
        y=-.543+j*.117
        m.cyl((.181,y,.049),.048,.037,'Tungsten',24,'X')
        m.cyl((.206,y,.049),.041,.024,'Titanium',8,'X')
        m.cyl((.218,y,.049),.029,.054,'Invar',20,'X')
        m.cyl((.236,y,.049),.024,.031,'Comms' if j else 'FlightRed',20,'X')
        m.cyl((.249,y,.049),.021,.029,'Velcro',12,'X')
        m.box((.174,y,-.042),(.018,.052,.011),'Green' if (j+i)%3 else 'Honey')
        hardline(m,[(.256,y,.048),(.308,y,.049),(.334,y,.003),(.346,y+.029,-.091),(.327,y+.11,-.233),(.286,y+.157,-.27),(.16,y+.16,-.271)],.016,'Baffle' if j%3 else 'Binder','Enamel',12)
    for j in range(3):
        y=.176+j*.176
        m.box((.146,y,-.224),(.051,.129,.072),'Tungsten')
        for s in both():
            m.box((.175,y+s*.033,-.221),(.009,.049,.053),'Binder' if s==-1 and not j else 'Baffle')
            m.box((.193,y+s*.033,-.219),(.021,.033,.022),'SageBag')
    for s in both():
        for z in (-.273,.265):
            m.cyl((.117,s*.741,z),.024,.159,'Invar',16,'X')
        m.cyl((.186,s*.741,.0),.02,.566,'Titanium',20)
        m.cyl((.186,s*.741,.0),.021,.382,'Binder',20)
def deflector(m):
    # Ribbed anti-glare guards fitted around the step and ceiling fixtures.
    for s in both():
        m.box((1.819,s*.191,0.),(.117,.023,1.452),'Tungsten')
        m.box((1.773,s*.178,0.),(.036,.013,1.413),'Invar')
        m.box((1.792,s*.077,0.),(.012,.016,1.313),'Titanium')
        for t in both():m.cyl((1.76,s*.186,t*.644),.014,.021,'Titanium',8,'X')
    for k in range(13):
        x=(k-6)*.103
        m.box((1.817,0,x),(.04,.376,.016 if k%4==2 else .008),'Graphite')
        if k%4==2:m.box((1.791,0,x),(.018,.379,.011),'Invar')
    for d in both():
        m.box((1.838,0,d*.673),(.073,.413,.067),'Jet')
        m.box((1.805,0,d*.673),(.017,.237,.024),'Tungsten')
    for t in both():
        for y in (-.361,.364):
            m.cyl((1.862,y,t*.594),.031,.114,'Tungsten',16,'X')
            m.cyl((1.801,y,t*.594),.019,.019,'Titanium',8,'X')
def cabin(a):
    m=Mesh();deflector(m);a.part('Louver',m,.0016,1)
    for i in (2,4,8,10):
        for j in range(4):
            a.instance('Louver',tr((-1.817-2.012*j,0,1.77))@rot(pi/2,'Y')@rot(i*pi/6),f'Louver_{i}_{j}')
    for i in range(2):
        for case,fn in [('Kit',locker),('Manifold',equipment)]:
            m=Mesh();fn(m,i);a.part(case+str(i),m,.00142 if case=='Manifold' else 0,1)
    for s in both():
        for j in range(1,4):
            key=('Kit' if (s==1 and j!=2 or s==-1 and j==2) else 'Manifold')+str((j==1)^(s==1) and 1 or 0)
            a.instance(key,tf((-1.817-j*2.012,s*1.876,1.771),rz=-s*pi/2),f'Locker_{s}_{j}')
    # Ribbed walking surface. The floor clear path is 1.29 m across.
    m=Mesh()
    for s in both():
        # Raised conduits above the racks, supported by stand-off clips.
        for j in range(5):
            z=2.387+j*.063
            y=(1.647-.039*j)*s
            line=[(-.998,(1.558-.039*j)*s,z+.117),(-1.286,y,z),(-2.048,y,z),(-2.635,y,z+.162),(-3.11,y,z+.161),(-3.604,y,z),(-6.922,y,z),(-7.49,y,z-.139),(-7.977,y,z-.112),(-8.23,(1.394-.051*j)*s,z-.201)]
            hardline(m,line,.027 if j!=2 else .041,['Baffle','Enamel','Tungsten','Comms','Binder'][j],'Titanium',12)
        for j in range(6):
            x=-2.023-j*1.008
            with m.at(tf((x,s*1.53,2.506),rx=-s*.564)):
                m.chamfer((0,.034*s,.0),(.077,.143,.419),.023,'Tungsten')
                m.box((0,-.061*s,.0),(.063,.061,.376),'Titanium')
                for t in both():m.cyl((0,-.094*s,.152*t),.021,.022,'Baffle',8,'Y')
        for k in range(3):
            x=-3.827-k*2.012
            m.cyl((x,s*1.417,1.11),.024,1.534,'Binder' if k==0 else 'Titanium',20,'X')
            m.cyl((x,s*1.417,1.11),.026,.446,'Velcro',20,'X')
            for d in both():
                m.cyl((x+.736*d,s*1.417,1.11),.041,.059,'Invar',16,'X')
                m.rod((x+.736*d,s*1.417,1.11),(x+.736*d,s*1.831,1.055),.029,'Titanium',16)
                m.cyl((x+.736*d,s*1.751,1.066),.061,.124,'Baffle',16,'Y')
            with m.at(tr((x,s*.242,3.637))@rot(pi*.5,'X')@rot(-pi*.5)): 
                m.box(ZERO,(.19,1.471,.309),'Tungsten')
                for k2 in range(2):
                    vent(m,(.084,(-.37 if k2 else .37),.043),.621,.187,6,'Invar','Baffle')
        # A low profile plate covers the open flank behind the control pod.
        with m.at(tr((-2.339,1.841*s,1.776))@rot(-s*pi*.5)):
            m.chamfer((0,0,0),(.137,.745,.867),.029,'Tungsten')
            m.chamfer((.067,0,0),(.079,.689,.841),.019,'Titanium')
            m.box((.118,0,0),(.038,.583,.729),'Baffle')
            for k in range(3):
                v=.211-k*.211
                m.box((.145,0,v),(.036,.526,.191),'Enamel' if k%2==0 else 'Invar')
                for d in both():m.cyl((.174,d*.228,v),.016,.027,'Baffle',6,'X')
                if k==0:atlas(m,14 if s==1 else 15,(.166,0,v),(0,.319,0),(0,0,.159))
                elif k==1:vent(m,(.163,0,v),.372,.162,5,'Titanium','Baffle')
                else:
                    for d in range(6):
                        y=-.163+d*.066
                        m.box((.172,y,v),(.035,.052,.121),'Baffle')
                        m.box((.192,y,v-.018),(.031,.038,.056),'Binder' if d in (0,1) else 'Titanium')
                        m.box((.19,y,v+.034),(.009,.031,.013),'FlightLamp' if d==0 else 'Tungsten')
            for j in range(4):
                zoff=.104*j-.166
                hardline(m,[(.063,.197*s,zoff),(.143,.313*s,zoff),(.163,.392*s,zoff+.051),(.188,.481*s,zoff+.057),(.209,.537*s,zoff+.029)],.022,'Baffle' if j%2 else 'Velcro','Titanium')
        for j in range(8):
            x=-1.347-j
            for y in (.577,.826):
                m.box((x,s*y,.171),(.947,.027,.047),'Titanium')
                for t in both():m.cyl((x+t*.415,s*y,.196),.012,.013,'Tungsten',8)
            for k in range(4):
                xx=-1.691-j+.221*k
                for t in range(5):
                    m.box((xx,s*(.191+.067*t),.181),(.059,.036,.009),'Baffle')
    for x in (-2.755,-4.794,-6.806):
        for s in both():m.cyl((x,.117*s,.154),.031,.013,'Titanium',12)
    a.one('Loom',m,bevel=.0016,segments=1)
def bustle(a):
    """Jacket bridges the pressure shell to the real spin-axis socket at x=-15.03 m."""
    m=Mesh()
    with m.at(tr((-14.96,0,1.77))@rot(pi/2,'Y')):
        m.cyl((0,0,3.141),1.939,6.347,'Tungsten',56)
        for z,r,h,c in [(0.,2.392,.226,'Titanium'),(.185,2.218,.163,'Invar'),(.412,2.26,.173,'Tungsten'),(1.553,2.409,.134,'Titanium'),(3.21,2.334,.137,'Titanium'),(4.83,2.46,.131,'Heatpipe'),(5.136,2.476,.414,'Invar'),(5.661,2.628,.693,'FrostWhite'),(5.884,2.795,.119,'Baffle')]:
            m.ring((0,0,z),1.841,r,h,c,64)
        for j in range(20):
            z=.671+j*.22
            m.ring((0,0,z),1.818,2.08,.105,'Baffle' if j%4 else 'Invar',48)
        for k,ang in enumerate(angles(16)):
            with m.at(rot(ang)):
                m.cyl((2.149,0.,2.95),.099,5.661,'Invar',12)
                m.rod((2.191,.051,.218),(2.58,.051,5.711),.062,'FrostWhite',9)
                for i in range(3):
                    z=.947+1.681*i
                    cushion(m,(2.284,.0,z),(0,.842,0),(0,0,1.49),.105,'Mylar' if (k+i)%4 else 'Beta',11,10,k*8+i)
                    m.box((2.403,.406,z),(.057,.034,1.523),'Invar')
                for i in range(3):
                    m.box((2.269,0.,1.55+1.681*i),(.266,.283,.191),'Tungsten')
                if k%4==0:
                    m.cyl((2.68,-.119,3.151),.087,5.23,'Copper',10)
                    m.cyl((2.69,.13,3.151),.096,5.23,'Titanium',12)
                    for i in range(2):
                        m.rod((2.089,0,1.061+i*4.097),(2.675,0,1.081+i*4.097),.104,'Invar')
                    for i in range(7):
                        m.box((2.655,0,.816+i*.767),(.223,.532,.094),'Baffle')
    a.one('Neck',m,collision='complex')
    m=Mesh()
    with m.at(tr((0,0,1.77))@rot(pi/2,'Y')):
        for k,ang in enumerate(angles(18)):
            with m.at(rot(ang)):
                for j in range(5):
                    z=-7.931+j*1.589
                    cushion(m,(2.907,0,z),(0,.986,0),(0,0,1.497),.122,'Beta' if (k+2*j)%7 else 'Mylar',10,10,k*4+j)
                    m.cyl((3.005,-.44,z),.039,1.637,'Heatpipe',8)
                    if (k+j)%8==1:
                        m.chamfer((3.021,0,z),(.194,.803,.46),.063,'Tungsten')
                        atlas(m,12,(3.124,0,z),(0,.699,0),(0,0,.351),'Stencil')
                if k%3:continue
                for d in both():
                    m.cyl((3.195,d*.142,-4.707),.083,8.122,'Invar' if d>0 else 'Flax',12)
                for j in range(8):
                    m.box((3.073,0,-8.331+j*1.023),(.478,.519,.086),'Titanium')
                    m.box((3.339,0,-8.33+j*1.023),(.059,.443,.089),'Tungsten')
        for k in range(6):
            m.ring((0,0,-8.73+k*1.589),2.817,3.062,.077,'Tungsten',64)
        for k,ang in enumerate(angles(16)):
            with m.at(rot(ang)):
                for s in both():
                    y=.232*s
                    m.cyl((2.322,y,1.143),.038,.039,'Baffle',12)
                    m.cyl((2.322,y,1.166),.023,.029,'Invar',6)
                if k not in (4,12):
                    for j in range(4):
                        m.box((2.221+.053*j,.0,1.135),(.026,.38,.014),'Tungsten')
                    m.rod((2.591,-.286,1.089),(2.591,.286,1.089),.068,'Invar')
                    for d in both():m.rod((2.651,d*.271,1.118),(2.805,d*.291,.737),.057,'Titanium')
                if k%2:
                    m.chamfer((2.031,0,1.148),(.158,.531,.091),.036,'Baffle')
                    for j in range(4):m.box((2.051,-.173+.116*j,1.202),(.067,.098,.034),'AisleLamp' if k%5 else 'Binder')
                    m.box((2.484,0,1.136),(.121,.278,.024),'Tungsten')
                    m.card((2.484,0,1.151),(0,.262,0),(-.116,0,0),'Stencil',(.2509,.5009,.4991,.6241))
        m.torus((0,0,1.06),1.836,.031,'Baffle',80)
        m.torus((0,0,1.076),1.816,.014,'Heatpipe',80)
    a.one('Shroud',m)
def handhold(a):
    m=Mesh()
    for s in both():
        with m.at(tr((-1.194,1.416*s,1.684))):
            for d in both():
                for z,r,h,c in [(.225,.047,.027,'Tungsten'),(.246,.048,.014,'Invar'),(.272,.044,.041,'Velcro'),(.305,.046,.012,'Heatpipe')]:
                    m.cyl((0,0,d*z),r,h,c,36)
                for i in range(5):m.cyl((0,0,d*(.317+i*.013)),.0406,.0045,'Tungsten',24)
            for ang in angles(20):
                m.rod(circle(.0405,ang,-.19),circle(.0405,ang+.39,.199),.0015,'Velcro',6)
            for z in (-.567,.731):
                m.cyl((-.068,0,z),.038,.031,'Titanium',16,'X')
                m.cyl((-.087,0,z),.023,.023,'Tungsten',8,'X')
                m.cyl((-.097,0,z),.009,.007,'Invar',8,'X')
            for z,r,h,c in [(.516,.054,.032,'Baffle'),(.537,.051,.011,'Heatpipe'),(.556,.048,.022,'FlightLamp'),(.568,.051,.008,'Baffle'),(.581,.053,.011,'Titanium')]:
                m.cyl((0,0,z),r,h,c,36)
            for j in range(4):
                z=.004+j*.032
                m.cyl((.196,0,z),.047,.102,'Tungsten',16,'X')
                m.cyl((.142,0,z),.032,.028,'Titanium',12,'X')
            m.chamfer((.114,.004,.007),(.024,.161,.269),.016,'Baffle')
            atlas(m,18,(.099,0,.007),(0.,0,-.226),(0.,-.119,0),'Stencil')
        # Pressure exchange dial, recessed under the wrist rail.
        with m.at(tf((-.925,1.329*s,.876),ry=-.212,rz=pi+s*.203)):
            m.box((-.031,0,0),(.157,.39,.316),'Baffle')
            m.chamfer((.069,0,0),(.061,.357,.29),.021,'Invar')
            with m.at(rot(pi/2,'Y')):
                m.cyl((0,0,.122),.133,.072,'Tungsten',40)
                m.cyl((0,0,.151),.116,.023,'Enamel',48)
                m.torus((0,0,.161),.123,.009,'Titanium',48)
                for j in range(29):
                    with m.at(rot(.69+j*.177)):
                        m.box((.092,0,.164),(.029 if j%4==0 else .016,.003,.002),'Tungsten' if j<22 else 'FlightRed')
                m.rod((.021,-.009,.168),(-.086,.044,.168),.0027,'FlightRed',8)
                m.cyl((0,0,.173),.009,.011,'Tungsten',12)
                m.cyl((0,0,.187),.112,.002,'SmokedLens',48)
    a.one('PressureDial',m,bevel=.00068,segments=1)

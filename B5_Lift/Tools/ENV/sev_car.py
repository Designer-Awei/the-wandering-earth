"""SEV-02 pressure shell. Dimensions share the usable 07A capsule and dock.
The flat observation side (+X) retains the real windows. The boarding side
(-X) carries two retractable thermal shutters, underneath a clerestory.
"""
from flightkit import *
from sev_route import *
from math import hypot
import sev_fittings

def coatings():
    for key,rgb,metal,rough,wear in (
            ('Porcelain02','cfd0c3',.17,.395,.33),('Ash02','b2b5ac',.205,.48,.383),
            ('Wash02','9ca7a2',.24,.451,.424),('Film02','626c6a',.482,.395,.423),
            ('Oil02','243039',.564,.381,.674),('Heat02','181d20',.166,.683,.533),
            ('Gimbal02','819092',.79,.294,.287),('Inlet02','080f15',.37,.17,.102),
            ('Gilt02','b4854a',.662,.378,.433),('Signal02','da8e25',.242,.396,.333),
            ('Fibre02','282f32',.559,.343,.221),('Cord02','667477',.803,.317,.184)):
        palette(key,rgb,metal,rough,ice=0.,wear=wear)
    for name in ('Porcelain02','Ash02','Wash02'):
        data=P[name]
        data.update(shader='Ablative02',vector={'CoatColour':data['color']},scalar={'Rough':data['rough']},
                    maps={'Plates':'T_PH_Patina_Color.jpg','Finish':'T_PH_Patina_Mask.jpg',
                          'Runoff':'T_PH_Stain_Color.jpg','Tooling':'T_PH_Patina_Grain.jpg',
                          'Dust':'T_SH_Wear.png'})
    palette('SEVprint','ffffff',.11,.48,0,'T_LFT_SEV_Stencil.png',alpha=True)
    palette('BellFire','ffcc88',0,.27,1.,shader='ArcJet',maps={'Pulse':'T_SH_Field.png'})
    palette('Reaction','ffc886',0,.33,1.,shader='CoreJet')
    palette('Magnet02','ffc77e',0,.3,1.,shader='Inductor')
    palette('Seam02','ffcb7a',0,.34,2.32)

def stencil(m,i,p,w,h,axis='X'):
    # XY handedness is preserved by the FBX importer's -Y map.
    u=.5*(i%2);v=1.-.25*(i//2)
    a,b={'X':((0,w,0),(0,0,h)),'Y':((-w,0,0),(0,0,h)),
         'Z':((0,w,0),(-h,0,0)),'D':((0,-w,0),(-h,0,0))}[axis]
    m.card(p,a,b,'SEVprint',(u+.001,v-.249,u+.499,v-.001))
def span(m,rows,c):
    # Closed, chamfered sections. Each row is (height, half-depth, half-width,
    # chine). The slope changes at each armour belt, not at arbitrary facets.
    vertices=[];faces=[];ids=[]
    for j,(z,x,y,cut) in enumerate(rows):
        vertices.extend((CX+a,b,z) for a,b in octagon(0,0,x,y,cut))
        if j:
            for k in range(8):
                a=j*8+k;b=j*8+(k+1)%8
                faces.append((a-8,b-8,b,a))
                ids.append(c if isinstance(c,str) else c[j-1])
    faces.extend((tuple(reversed(range(8))),tuple(range(8*(len(rows)-1),8*len(rows)))))
    m.add(vertices,faces,ids+[ids[0],ids[-1]])
def profile(m,x0,x1,pts,c):
    with m.at(YZ):m.extrude(pts,x0,x1,c)

def core(a):
    m=Mesh()
    # The clear tunnel is measured from the existing retractable Jetway.
    m.chamfer((CX,0.,-.655),(8.73,13.71,.704),.529,'Oil02')
    m.chamfer((CX,0.,5.646),(8.72,13.624,.372),.46,'Wash02')
    for d in both():
        m.box((-4.875,3.638*d,2.448),(.321,4.276,5.911),'Oil02')
        m.chamfer((CX,6.711*d,2.664),(8.624,.741,5.962),.233,'Oil02')
        m.chamfer((CX,7.101*d,2.776),(7.613,.364,4.461),.114,'Film02')
        m.box((3.531,d*5.84,2.493),(.31,1.427,5.642),'Oil02')
        for i in range(3):
            x=CX+(i-1)*2.367
            cap(m,(x,d*7.293,2.729),(2.307,.231,3.392),'Ash02' if i!=1 else 'Wash02',.109)
    m.box((-4.876,0.,-.349),(.326,3.003,.941),'Oil02')
    m.box((-4.876,0.,4.654),(.326,3.003,2.309),'Oil02')
    for x,w,h,dep,rim,c in [(-4.917,2.974,3.298,.316,.173,'Petrol'),(-5.103,2.874,3.244,.158,.167,'Gimbal02'),(-5.196,2.825,3.214,.061,.098,'CapSeal')]:
        frame8(m,x,0.,1.824,w,h,dep,rim,c,.246,.264)
    a.one('Sled',m,bevel=.018,segments=2,collision='complex')
def roof(a):
    m=Mesh()
    span(m,[(5.302,4.74,7.48,.678),(5.536,4.773,7.46,.684),(6.125,4.106,7.059,.589),
            (6.237,3.816,6.863,.521)],['Wash02','Ash02','Porcelain02'])
    # Pressed shoulders rise on either side of a recessed anti-slip service roof.
    for d in both():
        with m.at(tf((CX,0.,0.),rz=0 if d>0 else pi)):
            profile(m,-3.917,3.917,[(3.447,6.05),(4.122,6.877),(6.283,6.877),(6.943,6.071)],'Porcelain02')
            for k in range(6):
                x=(k-2.5)*1.265
                m.chamfer((x,5.212,6.881),(1.246,2.097,.067),.116,'Ash02' if k==1 else 'Porcelain02')
                for side in both():
                    m.box((x+side*.49,6.,6.917),(.048,.136,.019),'Film02')
            m.chamfer((0.,5.174,6.938),(3.942,1.063,.053),.167,'Film02')
            m.chamfer((0.,5.174,6.975),(3.798,.92,.053),.145,'Oil02')
            for j in range(29):
                m.box(((j-14)*.125,5.174,7.028),(.054,.884,.085),'Wash02',rot(.38,'Y'))
            m.box((0.,6.302,6.79),(6.471,.115,.12),'Gimbal02')
            for i in (-1,1):
                x=i*3.391
                m.chamfer((x,5.826,6.944),(.366,.754,.107),.07,'Film02')
                m.box((x,5.826,7.008),(.263,.603,.045),'Oil02')
                m.box((x,5.826,7.036),(.157,.51,.031),'WhiteTube')
                for delta in (-1.,1.):
                    m.box((x,5.826+.123*delta,7.063),(.264,.032,.05),'Gimbal02')
    m.chamfer((CX,0,6.253),(7.48,7.839,.124),.486,'Oil02')
    for i in range(6):
        for j in range(5):
            x=CX+1.215*(i-2.5); y=1.481*(j-2)
            m.chamfer((x,y,6.331),(1.19,1.46,.081),.059,'Film02' if (i+3*j)%7 else 'Wash02')
            for d in both():
                m.box((x+.471*d,y,6.386),(.046,1.26,.043),'Oil02')
                for h in both():m.cyl((x+.401*d,y+h*.634,6.376),.036,.027,'Gimbal02',8)
    for d in both():
        for i in range(2):
            y=d*(3.369+.162*i)
            m.cyl((CX,y,6.43),.071,7.241,'Gimbal02' if i else 'Oil02',14,'X')
            for j in range(8):m.cyl((CX+j-3.5,y,6.43),.097,.061,'Gilt02',10,'X')
    for d in both():
        with m.at(tf((CX,0.,0.),rz=0 if d>0 else pi)):
            m.chamfer((2.289,0.,6.417),(1.192,5.624,.157),.209,'Ash02')
            m.chamfer((2.289,0.,6.516),(1.054,5.436,.061),.176,'Oil02')
            for i in range(32):
                y=(i-15.5)*.161
                m.box((2.289,y,6.633),(.991,.081,.201),'Wash02',rot(.664,'X'))
    m.chamfer((CX,0.,6.45),(3.151,5.636,.166),.247,'Oil02')
    m.chamfer((CX,0.,6.536),(2.971,5.457,.082),.224,'Ash02')
    stencil(m,0,(CX,.33,6.586),3.461,2.11,'Z')
    m.box((CX,-1.976,6.593),(2.51,.151,.039),'Signal02')
    sev_fittings.roof_services(m)
    a.one('NoseShield',m,bevel=.014,segments=2,collide=False)
def portglass(m,x,y,z,w,h):
    for off,e,c in ((0.,.102,'Wash02'),(.026,.076,'Gimbal02'),(.051,.038,'Heat02'),(.065,.0,'Inlet02')):
        cap(m,(x+off,y,z),(.047,w+e,h+e),c,.05)
    m.box((x+.09,y,z+.359*h),(.012,w*.68,.021),'Film02')
def hashmarks(m,x,y,z,width,n):
    pitch=width/n
    for j in range(n):
        yc=y+(j-(n-1)/2)*pitch
        skew=-.48*pitch if yc>0 else .48*pitch
        profile(m,x,x+.012,[(yc-.21*pitch,z-.073),(yc+.21*pitch,z-.073),
                            (yc+.21*pitch+skew,z+.073),(yc-.21*pitch+skew,z+.073)],'Signal02')

def facades(a):
    m=Mesh()
    for s in both():
        with m.at(tf((CX,0.,0.),rz=pi if s<0 else 0.)):
            # Broad smooth visor over two pressure-window banks. The exterior
            # slopes are modelled; the paint sits on the shallow flat belt.
            cap(m,(4.475,0.,5.087),(.667,13.56,.911),'Ash02',.137)
            cap(m,(4.805,0.,5.206),(.091,12.997,.59),'Porcelain02',.07)
            stencil(m,1,(4.862,-4.466,5.21),1.47,.296)
            stencil(m,4,(4.862,4.617,5.201),1.702,.406)
            for k in (-2.,0.,2.):
                m.box((4.854,k*1.684,5.201),(.012,.017,.543),'Wash02')
            # A clear passenger sight line below this belt on +X.
            cap(m,(4.458,0.,4.049),(.549,12.513,1.231),'Oil02',.13)
            cap(m,(4.701,0.,4.205),(.268,12.619,.904),'Wash02',.074)
            cap(m,(4.816,0.,4.202),(.153,.718,.872),'Porcelain02',.055)
            m.cyl((4.912,0.,4.361),.106,.06,'Oil02',26,'X')
            m.cyl((4.95,0.,4.361),.077,.025,'Inlet02',24,'X')
            m.box((4.909,0.,4.163),(.034,.427,.03),'Gilt02')
            for d in both():
                for j in range(4):
                    y=(.667+.459*j)*d
                    cap(m,(4.846,y,4.204),(.076,.451,.795),'Ash02' if j==0 else 'Porcelain02',.029)
                    portglass(m,4.882,y,4.263,.208,.311)
                    m.box((4.906,y,3.933),(.051,.193,.023),'Wash02')
                for y in (2.472,2.693,3.442):
                    cap(m,(4.852,y*d,4.205),(.111,.208,.83),'Ash02',.032)
                y=d*3.097
                cap(m,(4.932,y,4.006),(.337,.583,1.38),'Oil02',.079)
                cap(m,(5.084,y,4.202),(.088,.464,.807),'Film02',.045)
                m.cyl((5.134,y,4.37),.121,.045,'Heat02',22,'X')
                m.cyl((5.161,y,4.37),.082,.02,'Gimbal02',22,'X')
                m.box((5.153,y,4.017),(.035,.345,.067),'Oil02')
                for j in range(4):
                    yy=(3.876+.627*j)*d
                    cap(m,(4.838,yy,4.211),(.104,.619,.798),'Ash02' if j==0 else 'Porcelain02',.019)
                    for t in both():
                        m.box((4.9,yy+t*.242,4.49),(.024,.054,.083),'Film02')
                        for v in both():m.cyl((4.901,yy+t*.239,4.205+.287*v),.023,.022,'Oil02',8,'X')
                portglass(m,4.904,4.537*d,4.24,.478,.302)
                stencil(m,7,(4.904,5.278*d,4.209),.46,.279)
                cap(m,(4.648,5.98*d,4.147),(.929,.864,.96),'Oil02',.126)
                portglass(m,5.115,5.977*d,4.215,.617,.317)
                for z in (3.914,3.817):m.box((5.142,d*5.964,z),(.097,.603,.051),'Gimbal02')
                for x,y,z,w,h in ((4.592,6.348,5.371,1.969,.856),(4.548,6.823,3.317,1.134,3.637),
                                   (4.319,7.285,2.938,.623,3.527),(4.604,6.127,1.034,2.281,.966)):
                    cap(m,(x,y*d,z),(.684,w,h),'Porcelain02' if h>1 else 'Ash02',.206)
                profile(m,3.922,4.855,[(5.49*d,5.476),(7.296*d,4.113),(7.52*d,5.391),
                                       (6.681*d,6.017),(4.114*d,6.017),(3.726*d,5.434)],'Porcelain02')
                m.box((4.979,6.739*d,3.186),(.107,.134,1.117),'Wash02')
                m.box((5.045,6.742*d,3.464),(.033,.087,.489),'Oil02')
                for k in range(3):
                    m.box((4.969,6.687*d,2.397-.124*k),(.09,.347,.063),'Film02')
                if s<0:
                    cap(m,(4.463,d*4.501,1.988),(.449,3.969,3.001),'Oil02',.106)
                    cap(m,(4.658,d*4.822,2.041),(.204,2.638,2.612),'Wash02',.108)
                    cap(m,(4.733,d*4.704,2.196),(.211,2.076,1.546),'Ash02',.065)
                    cap(m,(4.841,d*4.704,2.192),(.029,1.973,1.451),'Porcelain02',.056)
                    stencil(m,2 if d<0 else 1,(4.864,d*4.721,2.354),1.383,.591 if d<0 else .34)
                    for k in range(3):
                        z=1.032+k*.312
                        m.box((4.83,d*4.861,z),(.151,2.369,.122),'Film02')
                        m.box((4.911,d*4.861,z+.021),(.051,2.353,.044),'Gimbal02')
                    for k in range(2):
                        m.cyl((4.697,d*(2.921+.31*k),2.014),.102,2.621,'Oil02' if k else 'Gilt02',18)
                        for z in (.951,1.394,2.976):m.cyl((4.697,d*(2.921+.31*k),z),.132,.067,'Gimbal02',14)
                    for y in (2.277,5.927):
                        m.box((4.901,d*y,1.821),(.176,.178,2.45),'Wash02')
                        for j in range(12):
                            m.box((4.996,d*y,.887+.166*j),(.019,.116 if j%3==0 else .063,.022),'Oil02')
                    m.box((4.836,d*3.996,.609),(.594,3.922,.539),'Ash02')
                    m.box((5.158,d*4.142,.668),(.058,3.382,.123),'Gimbal02')
                    for j in (-1,1):
                        cap(m,(5.113,d*(3.991+j*1.191),.683),(.343,.321,.391),'Film02',.045)
                else:
                    # No opaque material intrudes between the window and seat 07A.
                    cap(m,(4.609,d*5.884,2.137),(.667,.777,2.981),'Wash02',.087)
                    cap(m,(4.312,d*2.621,.125),(.536,5.376,.429),'Ash02',.059)
                    cap(m,(4.279,d*2.598,3.145),(.413,5.21,.59),'Porcelain02',.046)
                    hashmarks(m,4.497,d*2.492,3.144,3.32,13)
    sev_fittings.portals(m)
    a.one('OuterSkin',m,bevel=.013,segments=2,collide=False)
    # Independent shutters park on either side of the seal when the walkway
    # is occupied. An open centreline is kept for both arrival and departure.
    for d in both():
        m=Mesh()
        with m.at(tf((CX,0.,0.),rz=pi)):
            y=1.085*d
            cap(m,(4.995,y,1.949),(.154,2.158,3.144),'Film02',.037)
            cap(m,(5.086,y,2.031),(.119,2.129,2.824),'Ash02',.061)
            cap(m,(5.147,y,2.077),(.042,2.056,2.696),'Porcelain02',.052)
            for z in (.984,1.421,2.781,3.071):
                m.box((5.172,y,z),(.011,1.959,.018),'Wash02')
            for z in (.746,3.313):
                m.box((5.176,y,z),(.089,2.073,.097),'Signal02' if z>2 else 'Film02')
                m.box((5.211,y,z-.097),(.092,2.089,.079),'Oil02')
            # Split the insignia vertically; no bridge across the opening.
            u=.75
            u0,u1=(u-.239,u) if d<0 else (u,u+.239)
            m.card((5.181,.577*d,2.203),(0.,1.153,0.),(0.,0.,1.039),'SEVprint',(u0,.501,u1,.749))
            hashmarks(m,5.174,y,1.233,1.836,9)
            if d==1:stencil(m,0,(5.18,1.661,2.973),.462,.249)
            for i in range(4):
                m.cyl((5.182,1.926*d,1.218+.427*i),.029,.052,'Gimbal02',10,'X')
            m.box((5.071,y,.557),(.292,2.178,.372),'Ash02')
            cap(m,(5.226,1.891*d,.878),(.134,.411,.452),'Oil02',.039)
            for j in range(4):m.box((5.314,(1.768+.084*j)*d,.896),(.047,.032,.223),'Gimbal02')
            sev_fittings.leaf(m,d)
        a.one('ThermalLeaf'+('L' if d>0 else 'R'),m,tr((0.,-shell_shift(0.)*d,0.)),bevel=.008,segments=2,movable=True,collide=False)

def drives(a):
    # C frames around the four running shoes. Each is open in depth and in
    # elevation. The main bearing is a through-bore, never a solid pin.
    m=Mesh()
    for i in both():
        with m.at(tf((CX,0.,0.),rz=0 if i>0 else pi)):
            for d in both():
                for j in both():
                    x=RX+j*1.206
                    for z,sgn in ((.082,1.),(5.546,-1.)):
                        shape=[(6.717,-.726),(7.554,-.639),(10.98,-.421),(11.53,-.508),
                               (12.873,-.433),(12.871,.592),(11.14,.626),(10.84,.393),
                               (7.847,.518),(7.39,.951),(6.734,.786)]
                        profile(m,x-.38,x+.38,[(y*d,z+sgn*h) for y,h in shape],'Porcelain02')
                        m.beam((x+j*.387,7.381*d,z-sgn*.493),(x+j*.387,11.58*d,z-sgn*.277),.091,.041,'Wash02')
                        for k in range(4):
                            yy=d*(7.64+.963*k)
                            m.box((x+.381*j,yy,z+.027),(.023,.017,.649),'Wash02')
                            for e in both():
                                m.cyl((x+.387*j,yy+.107*d,z+.215*e),.028,.022,'Film02',8,'X')
                    m.box((x,7.361*d,2.807),(.472,.497,5.691),'Ash02')
                    m.box((x,7.678*d,2.821),(.296,.209,3.934),'Oil02')
                    for z in (1.26,2.911,4.39):
                        m.box((x,7.779*d,z),(.36,.244,.238),'Gimbal02')
                # Outer thrust block. The dark toe below continues to the
                # twin bells. The front shoulder reads white against its void.
                cap(m,(RX,12.334*d,2.813),(3.448,2.841,5.793),'Ash02',.284)
                cap(m,(RX,12.511*d,2.886),(3.595,2.347,5.364),'Porcelain02',.26)
                cap(m,(RX,12.158*d,5.687),(3.047,2.714,.421),'Film02',.168)
                m.chamfer((RX,12.18*d,5.936),(2.929,2.311,.172),.387,'Porcelain02')
                m.chamfer((RX,12.171*d,6.048),(2.198,1.736,.166),.309,'Oil02')
                for j in range(8):
                    m.box((RX+(j-3.5)*.24,12.176*d,6.186),(.124,1.613,.176),'Gimbal02',rot(.36,'Y'))
                m.chamfer((RX,12.232*d,.182),(3.609,2.98,.593),.351,'Oil02')
                m.chamfer((RX,12.232*d,.508),(3.633,2.976,.113),.354,'Film02')
                for j in both():
                    x=RX+1.821*j
                    with m.at(tf((x,12.492*d,0.),rz=0 if j>0 else pi)):
                        cap(m,(-.061,0.,3.069),(.211,2.423,4.799),'Porcelain02',.234)
                        stencil(m,0,(.058,0.,4.578),1.19,.728)
                        cap(m,(.077,0.,5.238),(.097,.817,.131),'Oil02',.049)
                        m.box((.138,0.,5.24),(.026,.589,.052),'Seam02')
                        cap(m,(.039,0.,2.079),(.106,.633,2.401),'Wash02',.238)
                        cap(m,(.079,0.,2.079),(.101,.523,2.286),'Film02',.225)
                        cap(m,(.114,0.,2.029),(.078,.463,2.141),'Oil02',.209)
                        cap(m,(.248,0.,1.472),(.354,.527,1.084),'Gimbal02',.147)
                        cap(m,(.389,0.,1.364),(.214,.427,.847),'Ash02',.129)
                        m.cyl((.31,0.,1.981),.224,.161,'Oil02',18)
                        for e in both():
                            m.box((.054,.826*e,2.416),(.021,.026,3.067),'Wash02')
                            for z in (1.05,2.627,3.833):
                                m.box((.072,.826*e,z),(.051,.181,.053),'Film02')
                                m.cyl((.108,.754*e,z),.036,.033,'Gimbal02',10,'X')
                        for e in (-1,0,1):
                            m.box((-.007,e*.539,.356),(.104,.412,.114),'Heat02')
                            m.box((.048,e*.539,.354),(.031,.308,.041),'Warning')
                # Side heat exchanger and painted pressure doors.
                with m.at(tf((RX,d*13.711,2.886),rz=d*pi*.5)):
                    cap(m,(0,0,0),(.124,2.648,4.543),'Wash02',.19)
                    cap(m,(.054,0.,.409),(.069,2.463,3.452),'Porcelain02',.164)
                    stencil(m,4,(.101,0.,1.313),1.781,.724)
                    stencil(m,7,(.101,0.,.477),1.272,.392)
                    for j in range(10):
                        m.box((.113,0.,-1.959+j*.181),(.147,2.094,.073),'Oil02',rot(.476,'Y'))
                # Four open leading wheels. Concentric collars, brake shoes,
                # two graphite bus lines and the individual clevis rods.
                for z,sign in ((.211,1.),(5.276,-1.)):
                    for offset,h,ri,ro,c in ((0.,1.111,.656,.891,'Oil02'),(-.54,.189,.66,.974,'Film02'),
                          (.551,.226,.659,.912,'Gimbal02'),(.721,.106,.671,.818,'Gilt02')):
                        m.ring((RX,d*RY,z+sign*offset),ri,ro,h,c,36)
                    for side in both():
                        x=RX+side*.736
                        m.box((x,10.562*d,z+.76*sign),(.344,.978,.504),'Oil02')
                        m.cyl((x,d*10.29,z+.76*sign),.252,.396,'Gimbal02',18,'X')
                        m.cyl((x,d*10.29,z+.76*sign),.177,.421,'Oil02',18,'X')
                        m.beam((x,d*10.663,z-.14*sign),(x,10.102*d,z+1.038*sign),.164,.187,'Gilt02')
                for z,r,h,c in ((6.18,.95,.382,'Gimbal02'),(6.843,.891,1.012,'Film02'),(7.316,.926,.119,'Gimbal02'),
                                (7.543,.887,.361,'Film02'),(7.741,.838,.091,'Gimbal02'),(7.822,.762,.081,'Oil02')):
                    m.ring((RX,d*RY,z),.643,r,h,c,48)
                for j in both():
                    x=RX+1.037*j
                    m.beam((x,11.78*d,5.71),(x,9.603*d,6.893),.204,.268,'Gilt02')
                    m.cyl((x,9.614*d,6.877),.167,.361,'Gimbal02',18,'X')
                    m.cyl((x,9.614*d,6.877),.111,.41,'Oil02',14,'X')
                    m.rod((x,12.1*d,5.91),(x,9.693*d,7.227),.059,'Gimbal02',12)
                m.cyl((RX,10.699*d,2.791),.145,4.682,'Oil02',18)
                m.cyl((RX,10.413*d,2.748),.082,4.342,'Gilt02',14)
                for z in (1.239,4.216):
                    m.box((RX,10.612*d,z),(1.376,.69,.369),'Oil02')
                    m.cyl((RX,10.498*d,z),.311,1.631,'Film02',24,'X')
                    for j in both():
                        m.cyl((RX+.821*j,10.497*d,z),.254,.123,'Gimbal02',20,'X')
                        m.cyl((RX+.892*j,10.497*d,z),.142,.068,'Oil02',18,'X')
    sev_fittings.running_gear(m)
    a.one('GuidePods',m,bevel=.024,segments=2,collide=False)

def bridge(a):
    m=Mesh()
    for d in both():
        # Longitudinal girders tie the leading and trailing frames into a
        # rigid carriage. The side void is left as a real opening.
        for z in (.277,5.542):
            m.chamfer((CX,7.921*d,z),(9.32,1.251,.617),.33,'Wash02')
            for s in both():
                m.cyl((CX,8.311*d,z+s*.313),.117,8.266,'Gimbal02',18,'X')
                m.cyl((CX,8.629*d,z+s*.157),.092,7.463,'Oil02',14,'X')
            for j in range(7):
                m.box((CX+(j-3)*.934,8.273*d,z),(.136,.783,.856),'Ash02')
            for i in both():
                m.beam((CX,8.123*d,z),(CX+i*RX,d*11.94,z),.52,.41,'Film02')
                m.rod((CX+1.67*i,d*8.41,z),(CX+i*RX,11.731*d,z),.129,'Gimbal02',14)
        for e in (-1,0,1):
            x=CX+1.379*e
            cap(m,(x,7.647*d,2.763),(1.271,.343,3.936),'Ash02',.128)
            for z in (1.19,4.303):
                m.box((x,7.846*d,z),(1.11,.23,.538),'Oil02')
                for j in range(5):m.box((x,7.987*d,z+(j-2)*.1),(.983,.072,.036),'Film02')
            m.cyl((x,7.849*d,2.781),.313,.19,'Film02',22,'Y')
            m.cyl((x,7.967*d,2.781),.219,.131,'Heat02',22,'Y')
    a.one('TractionBridge',m,bevel=.014,segments=1,collide=False)
def locks(a):
    m=Mesh()
    for h in (-1,1):
        z=1.171*h
        cap(m,(0.,.106,z),(.879,.489,.993),'Oil02',.106)
        m.cyl((0.,.21,z),.336,1.153,'Film02',26,'X')
        for x in both():
            m.cyl((.597*x,.21,z),.314,.107,'Gimbal02',22,'X')
            m.cyl((.669*x,.21,z),.178,.093,'Heat02',18,'X')
            m.cyl((.737*x,.21,z),.132,.092,'Gilt02',8,'X')
            m.cyl((.277*x,-.233,z),.092,.514,'Gimbal02',18,'Y')
    m.box((0.,-.096,0.),(.837,.261,2.446),'Film02')
    m.box((0.,.134,0.),(.698,.207,1.827),'Oil02')
    for j in range(7):m.box((0.,.267,.217*(j-3)),(.543,.084,.114),'RailLamp' if j in (0,6) else 'Ash02')
    a.part('Shoe',m,.012,2,sockets={'Lock_Face':[0.,.546,0.]},collision='complex')
    for d in both():
        for k in range(2):
            a.instance('Shoe',tf((CX+(2*k-1)*RX,d*GRIP,2.763),rz=0 if d>0 else pi),
                       f'Lock_{d}_{k}',movable=True)

def undercarriage(a):
    m=Mesh()
    span(m,[(-2.872,3.724,5.674,.97),(-2.597,4.117,6.077,.974),
            (-1.421,4.711,6.917,.819),(-.821,4.988,7.461,.791),
            (-.411,5.159,7.625,.767),(-.231,5.166,7.65,.741),
            (.347,5.037,7.574,.793)],['Heat02','Oil02','Film02','Oil02','Film02','Heat02'])
    for d in both():
        with m.at(tf((CX,0.,0.),rz=0 if d>0 else pi)):
            for j in range(13):
                y=j-6
                cap(m,(4.94,y,.044),(.63,.951,.601),'Oil02' if j%3 else 'Film02',.037)
                m.box((5.27,y,.081),(.081,.869,.084),'Heat02')
                for s in both():m.box((5.268,y+.36*s,.174),(.102,.071,.214),'Film02')
            for j in range(4):
                y=(j-1.5)*2.946
                cap(m,(5.104,y,-.381),(.277,2.811,.353),'Heat02',.057)
                stencil(m,6,(5.251,y,-.36),1.986,.224)
            for i in both():
                profile(m,4.764,5.32,[(5.616*i,.364),(6.11*i,1.032),(6.822*i,1.177),
                    (7.541*i,.327),(7.497*i,-.271),(6.909*i,-.461),(5.632*i,-.216)],'Wash02')
                for j in range(5):
                    y=i*(1.562+j*.966)
                    with m.at(tf((4.632,y,-1.564),ry=.473)):
                        cap(m,ZERO,(.231,.933,1.831),'Heat02' if j%2 else 'Oil02',.06)
                        m.box((.137,0.,.707),(.041,.741,.093),'Film02')
                        for k in range(5):m.box((.124,k*.154-.308,-.426),(.047,.057,.478),'Heat02')
                m.box((3.808,4.627*i,-2.462),(.922,1.241,.991),'Oil02')
                m.box((3.651,4.614*i,-2.938),(.91,1.226,.189),'Film02')
                m.cyl((3.618,4.604*i,-3.056),.342,.131,'Heat02',24)
                m.ring((3.618,4.604*i,-3.14),.237,.343,.087,'Gilt02',24)
            for j in range(10):
                x=(j-4.5)*.647
                m.chamfer((x,5.263,-2.887),(.614,.984,.104),.052,'Film02' if j%4==0 else 'Oil02')
                for s in both():m.box((x+s*.229,5.122,-2.949),(.037,.552,.052),'Heat02')
            # Cross-braced cargo bay. Each numbered hatch lands on a longeron.
            for i in range(3):
                x=(i-1)*2.224
                for y in (1.113,3.429):
                    m.chamfer((x,y,-2.891),(2.146,2.197,.243),.183,'Heat02')
                    m.chamfer((x,y,-3.041),(1.951,2.023,.129),.186,'Film02')
                    m.chamfer((x,y,-3.119),(1.813,1.917,.073),.132,'Oil02')
                    for k in both():
                        m.box((x+.716*k,y,-3.18),(.106,1.626,.089),'Heat02')
                        for j in both():
                            m.cyl((x+.718*k,y+.68*j,-3.244),.088,.106,'Gimbal02',10)
                            m.cyl((x+.718*k,y+.68*j,-3.314),.049,.046,'Heat02',8)
                    if i==1:
                        # Recessed twin channels in the keel. A welded
                        # saddle straddles each junction of the four doors.
                        m.chamfer((x,y,-3.216),(1.207,1.849,.249),.114,'Heat02')
                        for q in both():
                            xp=x+q*.351
                            m.cyl((xp,y,-3.327),.154,2.347,'Oil02',18,'Y')
                            m.cyl((xp+.022*q,y,-3.409),.094,2.317,'Film02',18,'Y')
                            for k in both():
                                m.cyl((xp,y+.691*k,-3.344),.179,.111,'Gimbal02',16,'Y')
                                m.cyl((xp,y+.56*k,-3.344),.182,.093,'Oil02',16,'Y')
                        m.box((x,y,-3.539),(1.457,.451,.197),'Film02')
                        m.box((x,y,-3.647),(.847,.336,.036),'Oil02')
                        for q in both():m.cyl((x+.561*q,y,-3.661),.073,.092,'Gilt02',8)
                    elif y<2.:
                        m.ring((x,y,-3.202),.449,.544,.167,'Film02',24)
                        m.cyl((x,y,-3.254),.389,.181,'Heat02',24)
                        m.cyl((x,y,-3.312),.207,.131,'Gimbal02',12)
                        m.cyl((x,y,-3.399),.112,.076,'Gilt02',8)
                        for phi in angles(10):
                            m.cyl((x+.483*cos(phi),y+.483*sin(phi),-3.298),.037,.06,'Gimbal02',8)
                    else:
                        m.chamfer((x,y,-3.202),(1.227,1.644,.133),.146,'Heat02')
                        for j in range(9):
                            m.box((x,y+(j-4)*.162,-3.296),(1.161,.064,.144),'Film02',rot(.56,'X'))
                        m.rod((x-.534,y-.843,-3.281),(x+.537,y+.845,-3.351),.041,'Gimbal02',10)
            for u in (-1,1):
                m.box((1.123*u,2.47,-3.307),(.19,4.94,.274),'Film02')
                m.cyl((1.171*u,2.47,-3.48),.081,4.849,'Oil02',16,'Y')
                for j in range(6):
                    m.box((1.149*u,.133+j*.819,-3.456),(.263,.147,.161),'Gimbal02')
                m.box((2.186*u,2.274,-3.366),(2.217,.201,.226),'Film02')
                m.box((2.186*u,2.269,-3.511),(1.947,.073,.091),'Oil02')
                for j in both():
                    m.rod((3.11*u,4.411,-3.273),(2.48*u,5.468,-2.997),.079,'Oil02',12)
                    m.rod(((1.174+.11*j)*u,2.43,-3.311),((1.741+.083*j)*u,2.864,-3.353),.044,'Gilt02',9)
            for i in both():
                for j in (-1,1):
                    x=(3.413+.16*j)*i
                    m.cyl((x,2.413,-3.073),.068,4.743,'Gimbal02' if j==1 else 'Gilt02',12,'Y')
                    for k in (0,1,2,3,4):
                        m.cyl((x,.341+1.031*k,-3.073),.096,.127,'Heat02',10,'Y')
                m.box((2.702,5.851*i,-2.632),(1.514,1.172,.129),'Oil02')
                stencil(m,5,(2.702,5.864*i,-2.707),1.067,.779,'D')
            m.box((0.,.128,-3.493),(7.189,.237,.161),'Film02')
    m.chamfer((CX,.0,-3.617),(2.496,1.614,.287),.283,'Heat02')
    m.chamfer((CX,.0,-3.791),(2.201,1.371,.111),.234,'Film02')
    m.cyl((CX,0.,-3.896),.667,.231,'Oil02',32)
    m.ring((CX,0.,-4.049),.46,.574,.131,'Gimbal02',32)
    m.cyl((CX,.0,-4.01),.333,.1,'Heat02',24)
    for i in range(12):m.cyl((CX+.513*cos(i*pi/6),.513*sin(i*pi/6),-4.118),.041,.064,'Oil02',8)
    sev_fittings.belly(m)
    a.one('Bridle',m,bevel=.019,segments=1,collide=False)
def guides(a):
    # The four uninterrupted cable bundles NEVER wrap past the camera.
    # Only the splice ferrules and short longitudinal wear strips recycle.
    m=Mesh()
    for i in both():
        for j,(dx,dy,r) in enumerate(CORDS):
            m.cyl((RX*i+dx,dy,0.),r,5452.,'Fibre02' if j in (0,3) else 'Cord02',20 if not j else 12)
        for phi in angles(12):
            m.cyl((RX*i+cos(phi)*.247,sin(phi)*.247,0.),.018,5452.,'Cord02',6)
    a.part('Ribbon',m)
    m=Mesh()
    for i in both():
        for j,(dx,dy,r) in enumerate(CORDS):
            x=RX*i+dx
            z=2.631 if not j else 3.621+.716*j
            if j and j%2:z+=3.174
            for oz,h,e,c in ((0.,.236,.024,'Oil02'),(.093,.037,.029,'Gimbal02')):
                # Splice wraps only the fibre it lives on.
                m.ring((x,dy,z+oz),r*.956,r+e,h,c,16 if not j else 10)
            if not j:
                m.ring((x,dy,z-.176),r*.97,r+.022,.081,'Gilt02',18)
                for phi in angles(6):
                    m.cyl((x+cos(phi)*.259,dy+sin(phi)*.259,6.),.012,11.86,'Gimbal02',6)
    a.part('Rail',m)
    # The transfer race is held by four extra pairs of fine distant stays.
    # Keep these well outside the passenger car, through the truss rim.
    m=Mesh()
    for s in both():
        m.cyl((s*.244,0.,0.),.074,5691.,'Fibre02',10)
        m.cyl((s*.411,.122,0.),.027,5691.,'Cord02',8)
    a.part('Stay',m)
    for d in both():
        rz=0 if d>0 else pi
        for j in range(-7,8):
            a.instance('Rail',tf((CX,d*RY,-3.4+j*12),rz=rz),f'Mag_{d}_{j}',movable=True,shade=False)
        for s in both():
            a.instance('Ribbon',tf((CX,d*RY,2.6+s*2726.),rz=rz),f'Reach_{d}_{s}',shade=False)
        for j in range(2):
            a.instance('Stay',tr((CX+(2*j-1)*25.2,d*31.2,0.)),f'Outer_{d}_{j}',shade=False)
def bells(a):
    m=Mesh();fire=Mesh();plume=Mesh()
    for n,(x,y) in enumerate(engine_xy()):
        with m.at(tr((x,y,EXIT))):
            m.lathe([(.326,.397),(.451,.143),(.455,.031),(.48,.004),(.529,.004),
                     (.531,.111),(.428,.372),(.424,.536),(.304,.536)],
                    ['Heat02','Film02','Gilt02','Gimbal02','Heat02','Oil02','Film02','Oil02','Heat02'],36)
            for z,r in ((.083,.547),(.214,.502),(.36,.47)):
                m.ring((0.,0.,z),r-.056,r,.035,'Gimbal02' if z>.1 else 'Gilt02',36)
            for th in angles(18):
                m.rod(circle(.518,th,.101),circle(.423,th,.396),.019,'Gilt02' if n%2 else 'Film02',7)
        fire.cyl((x,y,EXIT+.227),.374,.09,'Reaction',32)
        fire.ring((x,y,EXIT+.021),.413,.464,.051,'Reaction',32)
        # Revolved exhaust boundary. The fragment shader reconstructs the
        # optical chord from the view ray and the plume azimuth. No cards.
        verts=[];faces=[];coords=[]
        count=32;steps=54
        for k in range(steps+1):
            u=(k/steps)**1.67
            rad=.457+u*3.481+.916*(1.-exp(-u*19.38))
            for j in range(count):
                phi=tau*j/count
                verts.append((x+rad*cos(phi),y+rad*sin(phi),EXIT+.046-50.*u))
                if k:
                    b=k*count+j;h=k*count+(j+1)%count
                    faces.append((b,h,h-count,b-count))
                    last=((k-1)/steps)**1.67
                    # Separate UV islands identify each nozzle even where the plumes merge.
                    a0=2*n+j/count;a1=2*n+(j+1)/count
                    coords.append([(a0,1.-u),(a1,1.-u),(a1,1.-last),(a0,1.-last)])
        # Closed far end for the steep underslung and upward-looking views.
        faces.append(tuple(steps*count+j for j in reversed(range(count))))
        coords.append([(2*n+.5+.42*cos(tau*j/count),.5+.42*sin(tau*j/count)) for j in reversed(range(count))])
        plume.add(verts,faces,'BellFire',coords,True)
    a.one('VectorBells',m,collide=False)
    a.one('Chambers',fire,shade=False,collide=False)
    a.one('PurgeJets',plume,shade=False,collide=False)
def build_sev(a):
    coatings()
    core(a);roof(a);facades(a);drives(a);bridge(a);locks(a);undercarriage(a);guides(a);bells(a)

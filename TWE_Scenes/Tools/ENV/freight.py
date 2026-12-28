"""Original H-47 polar hauler, heavy equipment. Wheel travel and datum in metres."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from snowkit import *
AXLES=(8.45,5.1,1.75,-1.75,-5.1,-8.45)
TRACK=2.46
R=1.34
SEAT=(8.73,1.04,3.94)
EYE=(8.85,1.04,4.72)
WHEEL=(9.375,1.04,4.27)
def rubber():
    m=Mesh()
    with m.at(rot(-pi/2,'X')):
        m.lathe([(.648,-.53),(.95,-.58),(1.12,-.568),(1.235,-.466),(1.26,-.312),(1.26,.312),(1.235,.466),(1.12,.568),(.95,.58),(.648,.53)],'StudRubber',80)
        for s in both():
            for rr,d in ((.741,.022),(.788,.011),(1.08,.009),(1.14,.012)):
                m.torus((0,0,s*(.564 if rr>1 else .546)),rr,d,'Lead',64,6)
            for j,a in enumerate(angles(44)):
                with m.at(rot(a+s*.011)):
                    m.box((1.280,0,.344*s),(.109,.118,.442),'Rubber',rot(s*.55,'X'))
                    m.box((1.289,.037,.086*s),(.091,.119,.18),'Lead',rot(-s*.38,'X'))
                    m.box((1.225,-.086,.509*s),(.14,.124,.142),'Rubber',rot(-s*.59,'Y'))
                    if j%2==0: m.box((.991,0,s*.576),(.106,.028,.018),'Lead',rot(.45))
                    if j%11==0:
                        m.box((.91,0,s*.59),(.086,.204,.01),'IcePaint')
                        m.box((.91,.128,s*.59),(.086,.021,.012),'Ochre')
            spindrift(m,s)
            m.ring((0,0,s*.524),.515,.703,.09,'Steel')
            m.ring((0,0,s*.563),.651,.697,.022,'Nickel')
            m.ring((0,0,s*.527),.54,.607,.046,'Rescue')
            m.ring((0,0,s*.385),.151,.56,.125,'Tar',48)
            for a in angles(12):
                with m.at(rot(a)):
                    m.box((.425,0,s*.473),(.232,.083,.119),'Lead',rot(.11))
            m.ring((0,0,s*.49),.15,.355,.204,'Graphite',32)
            m.ring((0,0,s*.592),.24,.342,.035,'Alloy',40)
            bolts(m,(0,0,s*.616),.288,12,.028,.055,'Jet')
            bolts(m,(0,0,s*.569),.634,24,.014,.042,'Nickel')
            m.ring((0,0,s*.617),.142,.224,.087,'Cherry',16)
            m.ring((0,0,s*.665),.137,.182,.027,'Lead',24)
            m.ring((0,0,s*.682),.127,.143,.016,'Steel',24)
        m.ring(ZERO,.154,.65,.83,'Graphite',48)
    return m
def drive():
    a=Asset('ICE-01','Vehicles','Hauler')
    m=Mesh()
    # Narrow backbone leaves space for the tire shoulders to swing.
    m.chamfer((0,0,1.67),(20.78,2.14,1.28),.23,'Jet')
    m.chamfer((0,0,2.966),(21.12,5.91,.258),.41,'Graphite')
    m.chamfer((0,0,3.128),(21.41,6.15,.131),.37,'Steel')
    for s in both():
        y=s*3.03
        for j,x in enumerate(AXLES):
            m.box((x,0,2.78),(.39,5.89,.137),'Steel')
            m.chamfer((x,s*2.44,3.18),(3.22,1.40,.18),.21,'IcePaint')
            m.box((x,s*3.104,3.071),(3.02,.132,.198),'Graphite')
            m.box((x,s*3.181,3.111),(2.54,.024,.075),'Mill')
            m.box((x+.93,s*3.198,3.105),(.42,.02,.078),'Honey')
            for k in (-1.26,-.56,.56,1.26):
                m.cyl((x+k,s*3.199,3.035),.031,.033,'Nickel',6,'Y')
            for k in both():
                m.rod((x+k*.57,s*1.02,2.33),(x+k*.22,s*1.506,1.38),.103,'Nickel')
                m.rod((x+k*.57,s*1.02,2.33),(x+k*.36,s*1.361,1.73),.143,'Rescue')
                m.beam((x+k*.55,s*1.02,1.18),(x+k*.08,s*1.523,1.29),.18,.18,'Steel')
            m.cyl((x,s*1.307,R),.206,.653,'Graphite',24,'Y')
            m.cyl((x,s*1.503,R),.252,.17,'Alloy',16,'Y')
            m.box((x,0,1.26),(.57,2.2,.54),'Steel')
        for j in range(21): m.box((j-10,s*1.09,1.96),(.788,.135,.87),'Lead')
        for x in (-6.8,-3.43,0,3.43,6.8):
            m.box((x,s*2.53,2.63),(.118,1.01,.345),'Jet')
            m.box((x,s*3.031,2.68),(.134,.079,.306),'Rescue')
            for z in (2.595,2.73): m.cyl((x,s*3.079,z),.034,.032,'Alloy',8,'Y')
        # End aprons, tapered buffers, shackles and electro-hydraulic fittings.
        with m.at(rot(0 if s>0 else pi)):
            m.chamfer((10.48,0,2.21),(.48,5.653,1.456),.179,'Graphite')
            m.chamfer((10.623,0,1.519),(.52,5.94,.491),.235,'Steel')
            m.chamfer((10.612,0,2.765),(.56,6.1,.24),.221,'IcePaint')
            vent(m,(10.732,0,2.21),2.653,.72,8,'Steel')
            for w in both():
                m.box((10.775,w*2.034,2.251),(.214,1.132,.656),'Jet')
                for v in (-1,0,1):
                    m.cyl((10.901,w*(2.02+v*.325),2.29),.139,.14,'Nickel',12,'X')
                    m.cyl((10.975,w*(2.02+v*.325),2.29),.096,.031,'Halogen' if s>0 else 'Marker',12,'X')
                m.box((10.904,w*2.016,2.024),(.063,1.065,.061),'Honey')
                m.box((10.92,w*1.621,1.474),(.199,.655,.25),'Seal')
                m.box((11.021,w*1.621,1.474),(.042,.587,.191),'Alloy')
                for l in range(4):
                    m.box((11.047,w*1.621+.137*(l-1.5),1.474),(.015,.066,.215),'Cherry',rot(-.41,'X'))
                m.box((10.789,w*2.605,1.448),(.45,.374,.732),'Jet')
                m.box((10.939,w*2.605,1.494),(.181,.376,.191),'Lead')
                m.box((10.267,w*2.417,2.16),(.136,1.138,1.52),'Rubber')
                with m.at(tr((10.963,w*.94,1.452))@rot(pi/2,'X')):
                    m.torus(ZERO,.169,.048,'Rescue',24)
            atlas(m,1,(10.914,0,1.559),(0,.802,0),(0,0,.314))
    snow=random.Random(48191)
    for s in both():
        for x in AXLES:
            lip(m,(x,s*3.073,3.276),(3.09,.062,.044),snow)
    a.one('Backbone',m,bevel=.022,collision='box',movable=True,sockets={'Deck':[0,0,3.2],'FrontBumper':[11.28,0,1.45],'TailClear':[-11.06,0,1.45]})
    a.part('Tire',rubber(),.007,1,collision='none')
    h=Mesh()
    # A non-rolling in-hub carrier. The annular tyre and hubs rotate around it.
    h.cyl(ZERO,.112,1.461,'Graphite',32,'Y')
    for side in both():
        h.cyl((0.,side*.711,0.),.149,.027,'Steel',24,'Y')
        h.cyl((0.,side*.73,0.),.116,.021,'Rescue',12,'Y')
        h.cyl((0.,side*.744,0.),.067,.013,'Jet',12,'Y')
        for theta in angles(9):
            h.cyl((.091*sin(theta),side*.746,.091*cos(theta)),.012,.018,'Nickel',6,'Y')
    a.part('Knuckle',h,.005)
    for j,x in enumerate(AXLES):
        for s in both():
            suffix=f'{j+1:02d}_'+('L' if s==1 else 'R')
            axis=a.instance('Knuckle',tr((x,s*TRACK,R)),'Steer_'+suffix,'Backbone',True)
            a.instance('Tire',rot(1.26*sin(j*7.411-.97*s+2.513),'Y'),'Roll_'+suffix,axis,True)
    # Enclosed power packs with external radiators.
    m=Mesh()
    m.chamfer((-2.12,0,3.521),(16.285,4.972,.73),.39,'Jet')
    for s in both():
        for x,w in ((-8.124,3.441),(-4.255,3.43),(-.405,3.42),(3.671,3.33)):
            m.chamfer((x,s*2.596,3.704),(w,.708,.788),.112,'Steel')
            for v in both():
                m.box((x+v*w*.238,s*2.956,3.692),(w*.433,.048,.629),'Lead')
                m.box((x+v*w*.238,s*2.992,3.692),(w*.401,.032,.568),'Storm')
                hoist(m,(x+v*w*.238,s*3.016,3.81),.248,.016,'Nickel',rot(s*pi/2))
            m.box((x,s*3.02,3.41),(w*.873,.031,.078),'Rescue')
        for z,r in ((4.117,.047),(4.26,.048)):
            m.rod((-10.61,s*2.69,z),(5.762,s*2.69,z),r,'Alloy')
            for i in range(22): m.cyl((-10.22+i*.739,s*2.69,z),r*1.38,.052,'Steel',10,'X')
    for x in (4.27,-9.26):
        m.chamfer((x,0,4.672),(2.77 if x>0 else 2.691,4.79,2.818),.22,'Graphite')
        for s in both():
            vent(m,(x,s*2.399,5.038),2.17,1.352,14,'Alloy','Jet',rot(s*pi/2))
            for d in (-1,1):
                m.cyl((x+d*1.231,s*2.389,5.091),.092,1.79,'Rescue',12)
                for z in (4.451,5.723): m.cyl((x+d*1.231,s*2.389,z),.108,.155,'Nickel',12)
            grill(m,(x,s*1.116,6.11),.961)
            m.chamfer((x,s*2.31,6.181),(2.704,.27,.159),.047,'IcePaint')
        for j in range(12):
            m.box((x,-2.04+j*.37,4.81),(2.795,.078,2.211),'Lead')
    for s in both():
        for j in range(4):
            t=j*.161
            hardline(m,[(5.313,s*(1.29+t),6.11),(5.313,s*(1.29+t),6.39),(5.94,s*(1.29+t),6.39),(6.293,s*(1.29+t),6.03),(6.293,s*(1.29+t),4.5)],.061,'Rubber' if j%2 else 'Nickel',steps=12)
    m.box((-10.702,0,5.02),(.16,2.788,1.89),'Jet')
    for y in (-.68,.68): grill(m,(-10.804,y,5),.619,rot(-pi/2,'Y'))
    a.one('Power',m,bevel=.016,parent='Backbone',movable=True)
    from retrofit import additions,pod
    a.part('Pod',pod(),.006,1)
    for j,x in enumerate((-5.198,.084)): a.instance('Pod',tr((x,0,3.874)),f'Pod_{j+1}','Backbone',True)
    additions(a)
    from haulpit import install
    install(a)
    a.finish(((0.,-6.73,3.74),34.8))
if __name__=='__main__':
    drive();save_palette()

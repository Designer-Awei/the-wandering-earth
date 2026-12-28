"""ORB-01. Two independent pressure shutters, outer ring and padded entry aisle."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface import *
from berth import inner,cabin,bustle,handhold
CENTER=(0,0,1.77)
def airlock():
    a=Asset('ORB-01','Environments','Port')
    m=Mesh()
    with m.at(tr(CENTER)@rot(pi/2,'Y')):
        for r0,r1,z,h,c in [(1.414,2.983,-.48,.391,'Graphite'),(1.365,1.861,-.683,.133,'Alloy'),(1.391,1.576,-.779,.163,'White'),(1.36,1.419,-.856,.043,'Steel'),(1.439,1.491,-.873,.037,'Seal'),(1.475,1.581,-.886,.019,'Nickel'),(1.437,2.853,-.223,.224,'Jet'),(1.385,1.634,-.263,.071,'Ochre'),(1.453,2.91,.523,.566,'IcePaint'),(1.395,1.827,.318,.157,'Graphite'),(1.398,1.519,.49,.094,'Alloy'),(1.359,1.516,.689,.11,'Rescue'),(1.399,1.51,.828,.089,'Lead'),(1.498,1.884,.831,.112,'Storm'),(1.594,1.816,.921,.091,'Steel'),(1.421,1.588,.86,.091,'White'),(1.422,1.484,.914,.032,'Jet'),(1.745,1.832,1.003,.059,'Nickel')]:
            m.ring((0,0,z),r0,r1,h,c,96)
        for z in (-.886,.98):
            bolts(m,(0,0,z),1.54,64,.014,.031,'Graphite')
        m.torus((0,0,-.81),1.641,.062,'Jet',96)
        m.torus((0,0,-.803),1.756,.021,'Ochre',96)
        m.torus((0,0,.891),1.891,.045,'Rubber',96)
        for j,ang in enumerate(angles(16)):
            with m.at(rot(ang)):
                m.ring((0,0,-.645),1.817,2.434,.18,'White' if j%4 else 'Storm',9,-.185,.185)
                m.ring((0,0,-.759),1.867,2.38,.037,'Alloy',10,-.164,.164)
                m.ring((0,0,.947),1.921,2.79,.238,'White' if j%4 else 'Orange',8,-.184,.184)
                m.ring((0,0,1.091),2.077,2.684,.072,'Alloy',8,-.156,.156)
                m.box((1.66,0,-.854),(.213,.168,.176),'Steel')
                m.box((1.665,0,-.952),(.139,.119,.061),'Jet')
                m.cyl((1.665,0,-.994),.049,.04,'Nickel',6)
                m.cyl((1.665,0,-1.021),.023,.014,'Jet',6)
                m.box((2.134,0,-.814),(.319,.328,.077),'Steel')
                for y in (-.08,.08):m.cyl((2.131,y,-.87),.037,.068,'Alloy',8)
                if j not in (4,12):m.box((1.917,0,1.128),(.296,.181,.168),'Graphite')
                if j not in (4,12):m.box((1.917,0,1.222),(.182,.146,.071),'Alloy')
                for z in (-.218,.563):
                    m.box((1.4,0,z),(.036,.426,.067),'Cold' if j%2 else 'Lead')
                for s in both():
                    m.box((1.492,.224*s,-.89),(.043,.094,.022),'Honey' if j%4==1 else 'Jet')
                    m.cyl((2.45,s*.264,1.137),.039,.049,'Graphite',8)
                if j%4==0:
                    for i in range(-3,4):m.box((2.395,i*.067,1.134),(.333,.022,.028),'Steel')
        for j in range(4):
            b=pi*.5*j
            m.ring((0,0,-.929),1.579,1.606,.037,'Warm',10,b+.046,b+.342)
            m.ring((0,0,-.929),1.579,1.606,.037,'Warm',10,b-.342,b-.046)
    # Clear the 285 mm shutter pack at X=68 mm, including the raised
    # seal edges. The pocket covers are outside the entire travel envelope.
    for s in both():
        for x,normal in ((-.199,-1.),(.327,1.)):
            m.chamfer((x,s*2.687,1.77),(.171,1.235,3.621),.053,'Graphite')
            m.chamfer((x+normal*.089,s*2.814,1.77),(.054,.823,3.489),.021,'Storm')
            for k in range(5):
                z=.455+.649*k
                m.chamfer((x+normal*.133,2.831*s,z),(.052,.783,.631),.016,'IcePaint')
                m.box((x+normal*.164,3.131*s,z),(.026,.059,.573),'Seal')
                for end in both():
                    m.cyl((x+normal*.173,3.122*s,z+end*.23),.023,.032,'Nickel',8,'X')
            m.rod((x+normal*.237,s*2.949,.277),(x+normal*.237,s*2.949,3.266),.051,'Alloy',16)
            for z in (.248,1.77,3.28):
                m.box((x+normal*.188,s*2.944,z),(.151,.189,.081),'Steel')
        m.box((.061,s*3.246,1.77),(.527,.114,3.517),'Jet')
        for z in (.044,3.496):
            m.box((.064,s*1.622,z),(.456,3.234,.114),'Seal')
            m.rod((.071,0.,z),(.071,3.014*s,z),.061,'Steel')
        for k in range(6):
            m.box((.058,s*3.342,.319+.579*k),(.468,.083,.542),'Steel')
            m.box((.061,s*3.389,.318+.579*k),(.319,.021,.409),'Jet')
    # Placard hangs above the circular clear opening.
    m.chamfer((-.965,0,3.431),(.106,1.261,.393),.039,'Graphite')
    m.box((-1.028,0,3.431),(.023,1.116,.313),'Lead')
    atlas(m,12,(-1.047,0,3.43),(0,-.726,0),(0,0,.302),'Lamp')
    for s in both():
        m.box((-1.047,.45*s,3.43),(.038,.075,.106),'Green')
        # Release rails 43 cm long on both sides. Socket at each grip centre.
        for z in (1.121,2.413):
            m.box((-.974,1.39*s,z),(.178,.271,.139),'Steel')
            m.rod((-.911,1.431*s,z),(-1.19,1.416*s,z),.039,'Nickel')
            m.cyl((-1.194,1.416*s,z),.069,.171,'Graphite',16)
        m.cyl((-1.194,1.416*s,1.767),.039,1.267,'Ochre',24)
        m.cyl((-1.194,1.416*s,1.684),.041,.421,'Tar',20)
        for k in range(11):
            m.cyl((-1.194,1.416*s,1.494+.038*k),.042,.006,'Steel',16)
        m.cyl((-1.194,1.416*s,2.223),.041,.057,'Invar',24)
        with m.at(tr((1.049,s*1.826,1.761))@rot(pi/2,'Y')):
            m.box((0,0,-.061),(.549,.387,.189),'Navy')
            for edge in both():
                m.cyl((edge*.141,0,.071),.029,.139,'Nickel',12)
                m.cyl((edge*.141,0,.048),.051,.047,'Lead',16)
            m.torus((0,0,.139),.146,.027,'Ochre',96,20)
            bolts(m,(0,0,.044),.19,6,.018,.041)
    a.one('Collar',m,bevel=.004,segments=1,sockets={'Port_01':[-1.194,1.416,1.684],'Port_02':[-1.194,-1.416,1.684],'Tether_01':[1.188,1.826,1.761],'Tether_02':[1.188,-1.826,1.761],'Egress':[1.2,0,1.77]},collision='complex')
    m=Mesh()
    m.chamfer(ZERO,(.212,1.62,3.275),.059,'Storm')
    for s in both():
        m.box((s*.119,-.738,0),(.035,.118,3.189),'Rubber')
        m.box((s*.118,.57,0),(.029,.122,3.09),'Nickel')
        for i in range(5):
            m.box((s*.119,-.003,(i-2)*.615),(.03,1.26,.562),'White')
            for j in range(3):m.box((s*.138,.421-j*.036,(i-2)*.615),(.009,.017,.413),'Graphite')
            m.box((s*.136,-.426,(i-2)*.615),(.01,.156,.561),'Orange')
    a.part('Leaf',m,.006,1,collision='box')
    for s in both(): a.instance('Leaf',tf((.068,s*2.253,1.77),rz=0 if s>0 else pi),'Shutter_L' if s>0 else 'Shutter_R',movable=True)
    m=Mesh()
    # Aisle made from pressure shell panels, with layer separation visible in axial shots.
    with m.at(tr(CENTER)@rot(pi/2,'Y')):
        m.ring((0,0,-4.719),2.287,2.879,8.199,'Jet',64)
        for j,t in enumerate(angles(12)):
            with m.at(rot(t)):
                for k in range(4):
                    z=-1.817-k*2.012
                    color='Storm' if j in (0,1,11) else 'White' if (j+k)%4 else 'IcePaint'
                    m.chamfer((2.104,0,z),(.141,1.111,1.921),.052,color)
                    m.chamfer((2.005,0,z),(.101,.942,1.633),.043,'Graphite')
                    m.chamfer((1.949,0,z),(.06,.893,1.531),.019,color)
                    for sign in both():
                        m.cyl((1.896,.337*sign,z-.709),.023,.081,'Lead',8,'X')
                        m.cyl((1.896,.337*sign,z+.709),.023,.081,'Lead',8,'X')
                        m.cyl((1.977,.513*sign,z),.033,2.012,'Lead',8)
                    if j in (4,8,2,10):
                        m.box((1.904,.0,z),(.12,.356,1.389),'Lead')
                        for s in both():m.box((1.839,s*.071,z),(.029,.073,1.281),'Day' if j>3 and j<9 else 'Float')
                    else:
                        m.box((1.908,-.298,z),(.046,.038,1.249),'Ochre')
                        for side in both():
                            m.box((1.897,.192,z+side*.444),(.041,.159,.061),'Steel')
                for i in range(3):
                    m.cyl((2.239,.546+i*.059,-4.838),.053,8.184,'Burnish' if i==0 else 'Lead',8)
        for z in (-2.801,-4.813,-6.825,-8.837):
            m.ring((0,0,z),1.852,2.353,.138,'Graphite',48)
            m.ring((0,0,z+.061),1.806,1.948,.043,'Alloy',48)
        m.cyl((0,0,-8.84),2.831,.196,'Lead',32)
        m.cyl((0,0,-8.691),1.822,.136,'Storm',32)
        m.torus((0,0,-8.582),1.253,.02,'Lead',64)
    for i in range(8):
        m.box((-1.342-i,0,.061),(.984,1.956,.164),'Graphite')
        for s in both():
            m.box((-1.342-i,.716*s,.153),(.917,.043,.029),'Warm')
            for j in range(4):m.box((-1.691-i+.221*j,.323*s,.162),(.095,.373,.034),'Lead')
    for s in both():
        with m.at(tr((-1.611,1.733*s,1.69))@rot(s*pi*.5+pi)):
            m.box(ZERO,(.231,.569,.819),'Jet')
            m.box((.116,0,0),(.082,.502,.757),'Steel')
            screen(m,5,(.161,0,.198),(0,.466,0),(0,0,.231))
            atlas(m,25,(.164,0,-.124),(0,.396,0),(0,0,.198))
            for k in range(6):
                y=-.169+k*.067
                m.chamfer((.179,y,-.316),(.061,.059,.059),.004,'Tungsten')
                m.cyl((.212,y,-.316),.025,.01,'Invar',20,'X')
                m.cyl((.225,y,-.316),.02,.022,'Binder' if k%3 else 'Comms',20,'X')
                m.cyl((.239,y,-.316),.014,.006,'Honey' if k in (1,2) else 'Green' if k==0 else 'Velcro',20,'X')
        for j in range(5):m.cyl((-1.182,1.709*s,1.151+j*.117),.041,.618,'Rubber',12,'X')
    a.one('Tunnel',m,bevel=.005,segments=1,collision='complex')
    from keepsake import slip
    slip(a)
    inner(a);cabin(a);bustle(a);handhold(a)
    a.finish(((-2,0,1.77),7.15))
if __name__=='__main__':
    airlock();save_palette()

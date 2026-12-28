"""COR-02. Static thrust column, accessible service spine and free coaxial rotors."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wellkit import *
def shell(a):
    m=Mesh()
    # Static outer shaft has a maximum radius of 10.16 m opposite moving hubs.
    zbar(m,0,0,-71.,15.43,8.632,'Magnet',124)
    zbar(m,0,0,13.39,68.,4.241,'Gunmetal',104)
    for i in range(15):
        z=7.71-i*4.661
        annulus(m,8.931,z,.891,.653,'BeltSteel',112)
        annulus(m,9.084,z-.303,.783,.179,'Forging',112)
        annulus(m,9.294,z+.263,.391,.139,'ColdIron',112)
    for i,z in enumerate(THRUST):
        for s in both():
            annulus(m,9.384,z+s*2.211,1.127,1.431,'DarkOil',117)
            annulus(m,9.515,z+s*2.138,1.032,.343,'Forging',111)
            annulus(m,9.512,z+s*2.513,1.216,.127,'Yard',112)
            annulus(m,9.611,z+s*1.517,.808,.128,'Cerium',108)
        annulus(m,9.58,z,.709,3.141,'Cerium',117)
    for r,w,z,h,c in [(8.2,3.127,10.741,2.42,'ColdIron'),(8.48,2.94,12.071,1.48,'Titan'),
              (8.291,2.977,13.366,1.269,'Forging'),(8.491,2.734,14.19,.48,'ColdIron'),
              (8.472,3.27,14.751,.483,'Gunmetal'),(8.561,1.911,15.141,.211,'Ceram'),
              (6.01,3.18,15.117,.776,'Etched'),(5.996,.844,16.481,2.117,'Magnet'),
              (6.193,.972,17.241,.327,'Cerium'),(5.532,2.127,19.451,1.242,'RailGrey')]:
        annulus(m,r,z,w,h,c,117)
    for i in range(10):
        z=20.26+i*4.756
        annulus(m,4.78,z,1.431,.478,'Titan',96)
        annulus(m,5.29,z+.466,.471,.189,'Satin',96)
    zbar(m,0.,0.,-73.,-57.,11.9,'Iron',94)
    annulus(m,12.943,-58.37,3.384,2.311,'Titan',88)
    annulus(m,12.37,-57.176,2.929,.814,'DarkOil',88)
    annulus(m,12.57,-57.,1.417,.319,'Worklight',88)
    a.one('MainSpindle',m,sockets={k:[0.,0.,z] for k,z in zip(KEYS,THRUST)},collision='complex')
def pipebanks(a):
    m=Mesh()
    rng=random.Random(641719)
    # Sixteen banks. Longitudinal busbars terminate at independent thrust races.
    for i in range(4):
        with m.at(rot((i-1.5)*pi/32)):
            for z0,z1 in [(-56.46,-46.28),(-39.979,-28.816),(-22.38,-12.564),(-6.22,11.71)]:
                mid=(z0+z1)*.5;h=z1-z0
                m.box((8.811,0,mid),(.377,.747,h),'ColdIron' if i%2 else 'RailGrey')
                m.box((9.11,0,mid),(.344,.637,h-.37),'Gunmetal' if i in (0,3) else 'Ceramic')
                m.box((9.284,0,mid),(.17,.389,h-.918),'Magnet')
                for d in both():
                    y=d*.271
                    zbar(m,9.356,y,z0+.121,z1-.216,.084,'Busbar' if i%2 else 'Titan',9)
                    for j in range(7):
                        z=z0+.661+j*(h-1.118)/6
                        m.cyl((9.356,y,z),.095,.194,'DarkOil' if j%3 else 'Satin',9)
                for j in range(5):
                    hh=mid+(j-2)*.152*h
                    m.box((9.587,0,hh),(.076,.631,.119),'Forging')
                    if i in (0,3):m.box((9.619,0,hh+.227),(.075,.391,.072),'Yard')
                m.box((9.357,0,z1-.281),(.561,.776,.439),'Titan')
                m.box((9.249,0,z0+.389),(.727,.765,.693),'Petrol')
                m.box((9.638,0,z0+.444),(.121,.486,.274),'Gunmetal')
    for d in both():
        y=d*1.849
        zbar(m,9.113,y,-6.14,10.819,.364,'Etched',16)
        zbar(m,9.509,y,-5.894,10.618,.103,'Cerium',10)
        for j in range(9):
            m.box((9.264,y,-5.514+1.94*j),(.694,.825,.26),'DarkOil')
            m.cyl((9.651,y,-5.516+1.94*j),.109,.168,'Cerium',7,'X')
    for j in range(9):
        with m.at(rot((j-4)*.0413)):
            m.chamfer((9.481,0,12.166),(.913,.357,3.679),.083,'Titan' if j%2 else 'ColdIron')
            m.box((9.764,0.,13.773),(.671,.311,.719),'Forging')
            m.box((9.931,0,12.566),(.125,.279,.917),'Iron')
            for z in (10.637,11.331,14.145):
                m.cyl((10.011,0,z),.097,.192,'Gunmetal',7,'X')
    a.part('LinearGuide',m)
    for i,theta in enumerate(angles(16,pi/16)):
        a.instance('LinearGuide',rot(theta),f'ShaftBay_{i:02d}')
    m=Mesh()
    for i in range(7):
        with m.at(rot((i-3)*.0668)):
            r=rng.uniform(4.681,5.516)
            zbar(m,r,0,15.17,56.832,.179,rng.choice(['Ceram','Busbar','Etched','Gunmetal','Forging']),11)
            for j in range(16):
                z=17.533+2.479*j
                m.cyl((r,0,z),.236,.306,'Petrol',11)
                m.cyl((r,0,z+.18),.231,.071,'Cerium',10)
            if i%2==0:
                m.rod((r,0,16.323),(7.871,0,15.43),.182,'Titan',9)
                m.rod((7.871,0,15.45),(8.109,0,15.63),.22,'Iron',9)
    for s in both():
        y=1.52*s
        m.beam((5.73,y,17.),(5.73,y,54.91),.332,.456,'ColdIron')
        for k in range(6):
            z=17.18+5.741*k
            m.rod((5.906,y,z),(6.891,y,z+2.7),.128,'Forging',8)
            m.rod((5.906,y,z+5.71),(6.891,y,z+2.7),.127,'Etched',8)
            m.box((6.282,y,z+2.7),(2.349,.604,.527),'Gunmetal')
    for i in range(7):
        z=19.981+5.461*i
        x=rng.uniform(5.817,6.471)
        m.chamfer((x,0,z),(1.637,2.611,2.814),.278,'ColdIron')
        m.chamfer((x+.696,0,z),(.64,2.324,2.541),.173,'RailGrey')
        m.box((x+1.023,0,z+.021),(.291,1.933,2.119),'Magnet')
        m.box((x+1.186,0,z+.631),(.077,1.672,.251),'Titan')
        for j in range(6):
            m.box((x+1.193,-.74+.289*j,z-.31),(.081,.131,1.17),'DarkOil' if j%2 else 'Etched')
        for d in both():
            zbar(m,x+1.067,d*1.167,z-1.61,z+1.938,.131,'Titan',8)
            for j in both():
                m.box((x+1.067,d*1.167,z+j*1.212),(.462,.423,.412),'Gunmetal')
        if i%3==0:m.box((x+1.272,-.354,z+.651),(.027,.584,.117),'Lumen')
    a.part('CrownLines',m)
    for i,theta in enumerate(angles(12,.128)):
        a.instance('CrownLines',rot(theta),f'ThrustTower_{i:02d}')
def bearing(a):
    for i,(r,key,z) in enumerate(zip(RADII,KEYS,THRUST)):
        m=Mesh()
        hub=key+'Rotor'
        # All circles share exactly the same centre. Hub bore 10.35, tip r.
        for x,w,h,b,c in [(10.898,1.089,1.827,0.,'BrakeRotor'),(10.9,1.011,.34,1.122,'Cerium'),
                  (11.631,1.337,1.453,0.,'Gunmetal'),(11.774,1.569,.237,.849,'RailGrey'),
                  (12.16,.619,.227,.261,'Magnet'),(12.34,.393,.619,.69,'Etched'),
                  (r-.416,.82,1.671,0.,'ColdIron'),(r-1.616,1.68,2.074,0.,'Gunmetal'),
                  (r-2.552,.816,1.686,0.,'BrakeRotor'),(r-2.892,.733,.933,.593,'Satin'),
                  (r-3.337,.239,.527,.261,'Magnet'),(r-3.498,.231,1.049,.0,'Forging'),
                  (r-2.926,.821,.524,-.771,'Etched'),(r-.161,.288,.139,-.179,'Titan')]:
            annulus(m,x,b,w,h,c,176)
        for offset in (-.916,.91):
            annulus(m,r-.664,offset,1.241,.213,'Cerium',176)
            annulus(m,r-1.981,offset,.479,.301,'Busbar',176)
            annulus(m,11.73,offset,.814,.217,'Cerium',132)
        a.one(hub,m,tr((0,0,z)),sockets={'Axis':[0.,0.,0.],'Witness':[r-.42,0.,1.09]},movable=True,shade=True)
        m=Mesh()
        # Repeated steel vanes, with an open slot for a radial stop between teeth.
        for s in both():
            with m.at(rot(s*.07121)):
                m.chamfer((r-.882,0,1.419),(1.676,.871,1.124),.139,'BrakeRotor')
                m.chamfer((r-.941,0,2.021),(1.417,.789,.137),.117,'Forging')
                for j in both():
                    m.cyl((r-.911+j*.416,.01,2.097),.124,.127,'Titan',6)
                m.box((r-1.876,0,1.371),(.441,.746,.489),'DarkOil')
                m.chamfer((r-2.381,0,1.31),(.726,.839,.596),.122,'ColdIron')
                m.box((r-2.371,0,1.643),(.463,.617,.154),'Yard')
            m.rod((12.123,.894*s,.563),(r-2.991,1.921*s,.208),.141,'Cerium',9)
            m.rod((12.32,.471*s,-.471),(r-2.851,1.984*s,-.571),.139,'Etched',8)
            m.box((11.58,.981*s,1.109),(.961,.388,.197),'Magnet')
            m.cyl((11.637,.966*s,1.239),.121,.174,'Forging',8)
        m.box((r-1.912,0,1.092),(2.171,1.217,.084),'Magnet')
        w=12.12;h=r-3.12;mid=.5*(w+h)
        m.chamfer((mid,0,-.011),(h-w,.991,1.031),.14,'BeltSteel')
        for s in both():
            m.box((mid,s*.487,.174),(h-w+.014,.222,1.097),'ColdIron')
            m.rod((w,s*.39,.632),(h,s*.39,.632),.117,'Cerium',10)
        for j in range(8):
            length=(h-w)/8
            x=w+length*(j+.5)
            m.chamfer((x,0,.612),(length*.91,.693,.194),.063,'Etched' if j%3 else 'Forging')
            m.box((x,0,.717),(length*.62,.453,.082),'Magnet')
            for s in both():m.box((x,s*.141,.771),(length*.611,.081,.044),'Titan')
        for s in both():
            y1=s*.53
            x=mid-1.492
            m.cyl((x,y1,.13),.247,1.537,'Gunmetal',10)
            m.rod((12.891,y1,.38),(x,s*1.774,.514),.147,'Titan',8)
            m.rod((x,s*1.774,.514),(h,s*1.529,.22),.192,'Gunmetal',9)
            m.rod((x,s*1.774,.514),(x,y1,-.211),.174,'Busbar',8)
        for j in range(4):
            with m.at(rot((j-1.5)*.056)):
                m.box((r-3.319,0,.537),(.471,.151,1.267),'ColdIron')
                m.chamfer((r-3.717,.0,.12),(.419,.671,1.367),.098,'Etched')
        vane=key+'Vane'
        a.part(vane,m)
        for j,theta in enumerate(angles(24)):
            a.instance(vane,rot(theta),f'{key}_Wing_{j:02d}',hub,movable=True)
        m=Mesh()
        # Two off-centre marks let a slow rotation remain legible against 24 vanes.
        for j in (0,1,2,4,11):
            with m.at(rot(j*tau/24+.034)):
                m.chamfer((r-2.416,0,1.76),(.813,.381,.113),.067,'Signal')
                m.box((r-2.39,0,1.819),(.667,.116,.019),'Ceram')
        a.one(key+'Index',m,parent=hub,movable=True)
def support(a):
    m=Mesh()
    # Crown trusses are fixed above the upper rotor and clear the service bridge.
    for s in both():
        y=1.216*s
        spar(m,(8.4,y,-3.19),(36.76,y,-2.52),.491,'DarkOil','Gunmetal')
        spar(m,(8.4,y,-5.74),(36.76,y,-4.791),.438,'ColdIron','Titan')
        for j in range(9):
            x=9.331+2.974*j
            h=(x-10.)*.027
            m.beam((x,y,-5.67+h),(x+2.96,y,-3.07+h),.242,.298,'Gunmetal')
            m.beam((x,y,-3.12+h),(x+2.96,y,-5.67+h),.237,.324,'Etched')
            m.box((x,y,-4.361+h),(.396,.478,2.971),'Magnet')
            m.cyl((x,y+.164*s,-3.41+h),.178,.412,'Forging',8,'Y')
        m.rod((10.,s*.713,-2.752),(37.232,s*.713,-2.062),.131,'Busbar',9)
    for j in range(13):
        x=10.39+j*2.127
        m.box((x,.0,-3.02+.028*(x-10)),(1.281,2.571,.211),'ColdIron')
    a.part('FlyingButtress',m)
    for j,theta in enumerate(angles(6,.167)):
        a.instance('FlyingButtress',rot(theta),f'ThrustLink_{j}')
def turbine():
    a=Asset('COR-02','Machinery','Dynamo')
    shell(a);pipebanks(a);bearing(a);support(a)
    a.finish(((0,0,-12.),78.))
if __name__=='__main__':
    turbine();save_palette()

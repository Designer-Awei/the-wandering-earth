"""COR-07. Lamps and bypass stack are fixed, the three pickup rings rotate with their own hub."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wellkit import *
def luminaires(a):
    m=Mesh()
    for rr,z,w,h,c in [(87.964,76.7,1.33,80.76,'ColdIron'),(85.7,36.52,3.,.729,'Gunmetal'),
                        (85.72,37.39,3.88,.718,'Titan'),(86.284,70.,1.84,1.8,'Petrol'),
                        (85.371,72.,2.749,.887,'Forging'),(84.19,93.75,5.43,.96,'ColdIron'),
                        (55.,114.3,69.,2.17,'Petrol'),(12.731,112.2,19.67,3.,'Etched'),
                        (12.43,106.,7.61,11.74,'ColdIron'),(6.182,87.,5.301,44.,'BeltSteel')]:
        annulus(m,rr,z,w,h,c)
    m.cyl((0,0,114.13),5.644,7.,'DarkOil',64)
    for z in (68.1,81.2,102.2):annulus(m,7.87,z,3.67,2.33,'Titan')
    a.one('Drum',m,shade=False)
    m=Mesh()
    for d in both():
        for i in range(6):
            z=40.27+i*11.2
            m.box((86.4,d*3.889,z),(1.136,7.16,10.774),'Gunmetal' if i%3 else 'Etched')
            m.box((85.51,d*6.647,z),(.742,.741,11.221),'Titan')
            m.box((85.51,d*1.364,z),(.612,.742,11.221),'Titan')
            m.box((85.61,d*3.91,z+3.),(.631,3.496,.411),'InvarBay')
        m.box((85.1,d*7.251,57.1),(2.71,.616,96.211),'Magnet')
        m.cyl((83.314,d*7.214,60.13),.326,91.43,'Cerium',10)
        for k in range(13):
            z=9.113+k*7.721
            m.box((84.314,d*7.251,z),(3.44,1.496,.319),'Forging')
            m.rod((84.439,d*7.414,z),(84.439,d*.033,z+7.62),.241,'RailGrey',8)
        # Overhead lighting rail. Lamp boxes register the high wall on lateral views.
        for z in (21.27,38.27,70.161):
            for i in range(5):
                m.box((84.719,d*(1.331+i*1.27),z),(1.61,1.12,.411),'Etched')
                m.box((83.81,d*(1.331+i*1.27),z),(.251,.917,.141),'AisleLampBay' if i!=3 else 'Petrol')
        for z in (38.81,49.811,55.271,73.88,91.687):m.box((85.1,d*3.812,z),(1.337,7.681,.281),'ColdIron')
        for rr in (38.,52.,66.,80.):
            m.box((rr,d*2.,109.4),(.41,4.7,8.31),'Etched')
            m.rod((rr,d*2.,106.),(rr-14.,d*2.,113.),.29,'RailGrey',8)
        m.box((47.,d*1.9,105.783),(71.361,.77,.991),'Forging')
        m.cyl((40.,d*.597,107.161),.46,59.77,'Titan',12,'X')
    a.part('Vault',m)
    for j,theta in enumerate(angles(NSEG)):
        a.instance('Vault',rot(theta),f'Overhead_{j:02d}',shade=False)
    m=Mesh()
    m.box((0,0,.212),(3.01,4.725,.709),'ColdIron')
    for i in range(4):
        y=i*1.116-1.66
        m.box((0,y,-.14),(2.74,1.031,.251),'DarkOil')
        for j in range(3):
            m.box((.837*(j-1),y,-.298),(.728,.953,.089),'ArcLamp')
            for s in both():
                m.box((.837*(j-1),y+.501*s,-.277),(.726,.024,.23),'RailGrey')
    for i in range(11):
        m.box((0,i*.428-2.121,.733),(2.39,.171,.511),'Gunmetal')
    for s in both():
        m.rod((0,2.17*s,.51),(0,1.797*s,4.72),.122,'Forging')
    m.box((0,0,4.67),(.474,4.831,.366),'DarkOil')
    a.part('Luminaire',m)
    m=Mesh()
    m.cyl((0,0,24.),.092,48.,'BeltSteel',8)
    m.cyl((0,.359,24.),.041,48.,'ColdIron',8)
    for i in range(9):m.cyl((0,.142,i*5.437+2.311),.266,.149,'Forging',10)
    a.part('Sling',m)
    for tag,(x,y,z) in [('North',(51.,46.,51.)),('West',(-32.,51.,42.)),('Fresnel',(43.,-17.,61.)),('Maintenance',(-32.,-21.,43.)),('Spill',(-52.,-11.,21.))]:
        a.instance('Luminaire',tr((x,y,z+.77)),tag+'Hood',shade=False)
        a.instance('Sling',tr((x,y,z+5.441))@Matrix.Diagonal((1,1,(113.2-z-5.441)/48.,1)),tag+'Sling',shade=False)
def phases(a):
    for k,(tag,z,r) in enumerate(zip(KEYS,THRUST,RADII)):
        key=tag+'Current'
        palette(key,'ffd1ae',0,.63,1,shader='Radiance',scalar={'Load':.0,'Bypass':.0,'Sector':float(k)})
        m=Mesh()
        for i,t in enumerate(angles(24)):
            with m.at(rot(t)):
                band(m,ZERO,r+.021,.064,.46,'Magnet',-.117,.117,6)
                for j in range(4):
                    b=j*.055-.107
                    band(m,(0.,0.,.012),r+.056,.024,.209,key,b,b+.041 if i%3 else b+.023,3)
                for start in (.101,-.129):
                    band(m,(0.,0.,1.102),r-1.843,.413,.071,'DarkOil',start,start+.027,4)
                    band(m,(0.,0.,1.144),r-1.842,.32,.028,key,start+.002,start+.025,4)
                # Leading edge can be followed from the glazed bay.
                if i not in (0,3,7,11,16,20):continue
                mid=(r+10.)*.5
                for j in range(6):
                    x=mid+(j-2.5)*.576
                    m.box((x,0,1.098),(.479,1.453,.111),'ColdIron')
                    m.box((x,.414,1.17),(.34,.491,.056),key)
                    m.box((x,-.414,1.17),(.34,.491,.056),key)
        a.one(tag+'Filament',m,tr((0.,0.,z)),sample=True,zone='Stator',movable=True,shade=False)
def stack(a):
    palette('Steam','a5b9c5',0,.41,1,shader='Heatsink',maps={'Mist':'T_SH_Field.png'},scalar={'Density':.227,'Heat':.067,'Speed':1.})
    palette('Combustion','eda65c',0,.41,1,shader='Heatsink',maps={'Mist':'T_SH_Field.png'},scalar={'Density':.116,'Heat':.884,'Speed':1.13})
    palette('Refract','ffffff',0,.34,1,shader='Schlieren',maps={'Mist':'T_SH_Field.png'},scalar={'Heat':.741})
    m=Mesh()
    m.cyl((0,0,-.713),.523,1.401,'Forging',24)
    for z,r,h,c in [(-.19,.781,.314,'Petrol'),(.012,.72,.126,'Etched'),(.099,.58,.107,'Cerium')]:
        m.ring((0.,0.,z),.397,r,h,c,24)
    m.cyl((0,0,.072),.415,.036,'DarkOil',24)
    for j in range(7):
        y=(j-3)*.103
        m.box((0,y,.124),(.486+.098*(3-abs(j)),.036,.043),'RailGrey')
    bolts(m,(0,0,.073),.658,14,.034,.066,'Gunmetal')
    a.part('VentStack',m)
    for key,material in [('Vapour','Steam'),('HotMist','Combustion'),('Wake','Refract')]:
        m=Mesh()
        for index,p in enumerate([-.416,1.42]):
            with m.at(rot(p)):
                m.card((0,0,5.87),(0,6.71,0),(.0,.0,11.74),material)
        a.part(key,m)
    for k in range(12):
        theta=(k+.18)*tau/12.
        warm=k%2==0
        r=35.918 if warm else 38.81
        z=-54.951 if warm else -.128
        m=tr(circle(r,theta,z))@rot(theta)
        a.instance('VentStack',m,'ExhaustStack_'+str(k))
        size=1.049+.41*sin(k*33.471)
        a.instance('HotMist' if warm else 'Vapour',m@Matrix.Diagonal((size,size,size*1.114,1)),f'Plumes_{k:02d}',movable=True,shade=False)
        if warm:a.instance('Wake',m@Matrix.Diagonal((size*1.067,size*1.077,size*1.467,1)),f'Thermal_{k:02d}',movable=True,shade=False)
def relief():
    palette('InvarBay','676d71',.751,.364,ice=0.)
    palette('AisleLampBay','b4d2f1',0,.64,3.224)
    a=Asset('COR-07','Environments','Exchanger')
    luminaires(a);phases(a);stack(a)
    a.finish(((0,0,0),191.))
if __name__=='__main__':
    relief()
    save_palette()

"""B4 transfer station. The N37 freight road runs through a pass cut in the south ridge.
All dimensions in metres, ascending vehicle at the origin. Original ground geometry.
"""
from flightkit import *
from pilgrim import emit,PORT
from coast_path import pave
import numpy as np
from pass_layout import HALLS,SILOS,SHEDS

def finishes():
    palette('BasinRock','8d8d8d',0.,.89,1.,shader='Cirque',maps={
        'Yard':'T_LFT_Roads_Mask.png','Grade':'T_LFT_Catchment_Mask.png','Ranges':'T_LFT_Basalt_Mask.png',
        'Schist':'T_PH_Moraine_Color.jpg','Ice':'T_PH_Powder_Color.jpg','Noise':'T_SH_Field.png'})
    for key,c,metal,rough,frost in [
        ('GraphiteRoad','343438',.02,.872,.08),('Gneiss','61636a',.02,.821,.42),
        ('RockCut','3a4044',.016,.91,.14),('SteelCable','383a3c',.513,.408,.08),
        ('LimeDust','83898a',.03,.893,.66),('ApronSnow','9dabb5',.01,.82,.95),
        ('RoadGold','ba7125',.054,.645,.14),('TankCoat','7b8488',.313,.417,.33),
        ('RoofSeal','4d5357',.271,.562,.34),('ShaftRib','373a3c',.481,.471,.16),
        ('CrossBrace','6e4133',.43,.569,.247),('Duct','67635c',.541,.47,.24)]:
        palette(key,c,metal,rough,ice=frost,wear=.836)
    palette('AlpineArc','ecf6ff',0,.21,8.43)
    palette('Sodium','ffc574',0,.32,5.82)
    palette('WindowsLit','ffc589',0,.27,1.677)
    palette('StopLight','ff3216',0,.27,10.65)

def ranges(a):
    zdata=np.load(DATA/'LFT_Valley.npz')
    field=zdata['z'].astype('f')*.1
    # Full survey sampling in the first two kilometres, then two lower detail
    # bands on the same grid. Shared rows keep the horizon free of T-junctions.
    ix=np.r_[np.arange(0,156),np.arange(156,308,2),np.arange(308,512,6),512]
    ix=np.r_[512-ix[-1:0:-1],512+ix]
    n=len(ix)
    axis=(ix-512)*float(zdata['radius'])/512.
    x,y=np.meshgrid(axis,axis)
    h=field[np.ix_(ix,ix)]
    m=Mesh()
    m.v=np.stack((x,y,h),axis=-1).reshape(-1,3).tolist()
    q=(np.arange(n-1)[None,:]+n*np.arange(n-1)[:,None]).reshape(-1)
    m.f=np.stack((q,q+1,q+n+1,q+n),axis=-1).tolist()
    m.ids=[0]*len(m.f);m.slots=['BasinRock'];m.smooth=[True]*len(m.f)
    a.part('District',m)
    emit(a,'District',sh=False)

def podium(a):
    m=Mesh()
    # The entire launch frame sits over a layered caisson and a snow gallery.
    m.chamfer((0,0,-42.16),(42.68,41.6,69.19),5.74,'RockCut')
    for z,w,h,c in [(-46.,48.,15.,'Gneiss'),(-31.,45.,4.,'ShaftRib'),(-16.5,43.,9.,'RockCut'),
               (-11.98,44.9,1.1,'Duct'),(-8.29,43.88,1.469,'Gneiss')]:
        m.chamfer((0,0,z),(w,w,h),w*.139,c)
    for i,theta in enumerate(angles(4)):
        with m.at(rot(theta)):
            for j in range(-4,5):
                y=3.37*j
                m.box((21.58,y,-22.7),(.964,1.65,26.98),'Gneiss')
                m.box((22.07,y,-11.3),(.14,1.3,.47),'RoadGold')
                for k in (-1,1):
                    m.box((22.23,y+.48*k,-10.36),(.26,.124,4.417),'SteelCable')
                    m.box((22.245,y+.48*k,-11.4),(.29,.187,.341),'WindowsLit' if j%3==0 else 'Duct')
                if j%2:
                    m.cyl((22.96,y,-28.3),.63,35.4,'Duct',14)
                    for k in range(6):
                        m.cyl((22.96,y,-10.84-k*5.6),.742,.36,'ShaftRib',14)
                m.box((21.613,y,-7.417),(.5,3.335,.286),'LimeDust')
            for j in range(4):
                m.cyl((21.524+j*.184,0,-9.381-j*.54),.211,34.13,'Duct',11,'Y')
    # Geometric frost ridges where the top faces meet.
    for i in both():
        m.box((0,i*19.88,-7.337),(28.,1.53,.35),'ApronSnow')
        m.box((0,i*19.19,-7.185),(29.,.237,.107),'LimeDust')
    a.part('TerminalFoot',m);emit(a,'TerminalFoot')
    m=Mesh()
    m.ring((0,0,-46.),43.,87.,10.,'Gneiss',84)
    m.ring((0,0,-52.),14.,94.,11.,'RockCut',84)
    m.cyl((0,0,-61.),111.,23.,'Gneiss',84,r2=95.)
    for j in range(5):
        m.ring((0,0,-39.9+j*.137),56.+j*5.1,57.+j*5.1,.83,'SteelCable',96)
    for i,angle in enumerate(angles(32,pi/32)):
        with m.at(rot(angle)):
            m.beam((91.,0,-55.),(75.,0,-37.3),6.7,6.6,'RockCut')
            m.box((74.2,0,-39.9),(12.7,3.72,2.51),'TankCoat')
            m.box((77.,0,-38.21),(3.91,2.68,1.21),'Duct')
            if i%2:m.box((75.8,0,-37.56),(5.,.29,.27),'Sodium')
            for j in both():
                m.rod((75.,2.01*j,-40.3),(86.,2.01*j,-47.),.54,'Duct',8)
    a.part('AnchorPit',m);emit(a,'AnchorPit',tr((PORT[0],PORT[1],0)))
    m=Mesh()
    m.cyl((0,0,-57.12),39.,13.4,'RockCut',54)
    m.ring((0,0,-50.51),15.6,38.71,.267,'LimeDust',54)
    for i in range(3):
        m.ring((0,0,-50.29),23.+.72*i,23.4+.72*i,.124,'RoadGold' if i==1 else 'TankCoat',63)
    for angle in angles(12):
        with m.at(rot(angle)):
            m.box((31.,0,-50.16),(9.8,.28,.27),'RoadGold')
            m.cyl((36.,0,-49.18),.28,2.42,'ShaftRib',10)
            m.cyl((36.,0,-47.76),.291,.59,'AlpineArc',10)
    m.cyl((0,0,-50.36),12.,.481,'GraphiteRoad',53)
    for y in (-10.3,10.3):
        m.box((0,y,-48.31),(7.,2.177,4.19),'ShaftRib')
        m.box((0,y,-46.1),(5.,1.241,.46),'RoadGold')
        for i in both():
            m.rod((3.6*i,y,-48.),(2.*i,y*.301,-44.),.31,'Duct',9)
    a.part('SurveyPad',m);emit(a,'SurveyPad',tr((204.6,32.4,0.)))
    for i,xy in enumerate(((113.,-108.),(191.,-136.))):
        emit(a,'SurveyPad',tr((*xy,0.))@Matrix.Diagonal((.473,.473,1.,1.)),f'ScoutField_{i}')

def trunk(a):
    # North-south crossing at the end of the old pass. A full-size N37
    # passes at eye level as the gantry unlocks. Structural depth below it.
    m=Mesh()
    z=-10.76
    m.box((0,0,z-1.23),(20.6,44.,2.427),'RockCut')
    m.box((0,0,z-.194),(19.95,44.,.418),'GraphiteRoad')
    m.box((0,0,z-3.571),(11.59,44.,3.04),'Gneiss')
    for side in both():
        x=9.96*side
        m.box((x,0,z+.487),(.567,44.,1.067),'LimeDust')
        m.box((x,0,z-.619),(.681,44.,.448),'Iron')
        m.box((x,0,z-.927),(.713,44.,.074),'RoadGold')
        m.box((x,0,z-.295),(.71,44.,.207),'ShaftRib')
        m.box((x,0,z+1.1),(.611,44.,.212),'TankCoat')
        for h in (.279,.846):
            m.cyl((x,0,z+1.14+h),.068,44.,'SteelCable',7,'Y')
        for i in range(8):
            y=-19.25+5.5*i
            m.box((x,y,z+1.447),(.136,.167,1.193),'SteelCable')
            m.box((x+.403*side,y,z-.914),(.161,2.34,.264),'LimeDust' if i%2==0 else 'RoadGold')
            m.box((x,y,z+1.2),(.656,.376,.264),'Sodium' if i%4==1 else 'RoadGold')
            m.beam((side*5.6,y,z-4.156),(x,y,z-1.817),.45,.587,'SteelCable')
            m.box((x,y,z-.977),(.757,.254,2.46),'ShaftRib')
            for j in range(2):
                m.cyl((x-side*(.82+j*.73),y,z-2.336+j*.574),.285,5.51,'Duct' if j else 'SteelCable',9,'Y')
            m.box((.29*side,y,z+.042),(.188,4.63,.052),'RoadGold')
        for k in (1.684,7.55):
            m.box((k*side,0,z+.042),(.171,44.,.048),'LimeDust')
        for k in (-1,1):
            m.box((side*(4.5+k*2.11),0,z+.033),(.84,44.,.022),'RockCut')
        m.beam((side*1.16,0,z-11.17),(side*9.67,0,z-1.978),2.372,1.86,'Gneiss')
    m.chamfer((0,0,z-25.65),(5.193,4.32,45.),.61,'RockCut')
    for dz in (-6.,-12.,-26.,-35.):
        m.chamfer((0,0,z+dz),(5.638,4.893,1.34),.68,'Gneiss')
    a.part('FreightSpan',m)
    for j in range(-10,11):
        if j==-2:continue # clear the lower branch of the switchback
        emit(a,'FreightSpan',tr((65.,j*44.,0.)),f'Trunk_{j}')
    # Bridge the switchback on a deeper transfer span with no intermediate
    # girder pier. The two roadways are at different levels.
    mirror=Mesh()
    mirror.box((65.,-88.,z-1.559),(20.5,44.,3.11),'RockCut')
    mirror.box((65.,-88.,z-.194),(19.95,44.,.418),'GraphiteRoad')
    for sign in both():
        x=65.+sign*9.957
        mirror.box((x,-88.,z+.481),(.612,44.,1.217),'Gneiss')
        mirror.box((x,-88.,z+1.193),(.471,44.,.147),'TankCoat')
        mirror.box((65.+sign*.29,-88.,z+.06),(.17,44.,.061),'RoadGold')
        mirror.box((65.+sign*7.55,-88.,z+.05),(.18,44.,.062),'LimeDust')
    a.part('Overpass',mirror);emit(a,'Overpass')
    m=Mesh()
    for d in both():
        x=9.697*d
        m.cyl((x,0.,z+6.782),.166,13.8,'SteelCable',11,r2=.114)
        m.rod((x,0.,z+11.74),(x-3.89*d,0.,z+14.69),.131,'Duct',9)
        m.beam((x,0.,z+13.62),(x-3.21*d,0.,z+14.17),.088,.17,'SteelCable')
        m.box((x-3.637*d,0.,z+14.564),(1.74,.53,.346),'SteelCable')
        m.box((x-3.637*d,0.,z+14.353),(1.59,.476,.155),'Sodium' if d<0 else 'AlpineArc')
        m.box((x,0.,z+2.327),(.394,.38,1.19),'RoadGold')
    a.part('FreightLamp',m)
    for j in range(-10,11):
        emit(a,'FreightLamp',tr((65.,44.*j+18.,0.)),f'TrunkLit_{j}')
    # Snow sheds at the ends of the excavated road.
    m=Mesh()
    for sign in both():
        y=sign*12.
        m.box((19.,y,-4.581),(49.,3.7,36.),'RockCut')
        m.box((17.,y,10.4),(46.,4.51,7.7),'Gneiss')
        m.beam((-5.,y,1.),(-2.,sign*7.51,11.19),2.1,3.3,'TankCoat')
        m.beam((0.,y,9.4),(13.,y*1.99,-5.),6.23,4.47,'RockCut')
        m.box((-5.71,y,4.89),(.66,.674,8.11),'RoadGold')
        for i in range(6):
            m.box((7.*i-4.9,sign*9.98,4.1),(1.216,1.231,15.),'ShaftRib')
            m.box((7.*i-5.31,sign*9.41,8.),(.941,.353,.45),'Sodium')
    m.box((17.,0.,13.6),(46.,27.,5.1),'LimeDust')
    m.box((18.,0.,16.31),(47.,27.72,1.22),'ApronSnow')
    m.box((-5.952,0.,12.387),(1.001,18.45,2.082),'ShaftRib')
    m.box((31.,0.,1.01),(2.,22.,22.),'Soot')
    for i in range(15):
        m.box((-6.5,-8.24+i*1.18,12.387),(.176,.671,.817),'Sodium' if i in (4,5,9,10) else 'RoadGold')
    a.part('SnowShed',m)
    for d in both():
        emit(a,'SnowShed',tf((65.,445.89*d,z),rz=pi*.5*d),f'EndShed_{d}')
    p=pave(998.)
    emit(a,'SnowShed',tf(p,rz=-.832),'Route37')

def buildings(a):
    # Sawtooth skylights, electrical galleries and deep window recesses are
    # individual volumes. One large irregular bay rather than a tiled city.
    for style,(w,d,h,rows) in enumerate(SHEDS):
        m=Mesh()
        m.chamfer((0,0,h*.5-8.),(w,d,h+16.),1.41,'RockCut')
        m.chamfer((0,0,h-.98),(w+1.86,d+1.59,1.57),1.3,'Gneiss')
        m.chamfer((.26,.14,h-.116),(w+.771,d+.967,.626),1.21,'ApronSnow')
        for sign in both():
            y=sign*d*.5
            for row in range(rows):
                z=h-4.48-row*3.531
                m.box((0,y+.216*sign,z),(w-2.93,.613,1.684),'BlackGlass')
                for i in range(int(w/3)-1):
                    if (i*17+row*49+style*67)%11<3:
                        m.box((3.*i+3.22-w*.5,y+.579*sign,z+.147),(2.489,.121,.823),'WindowsLit' if row%4 else 'Satin')
            for j in range(11):
                x=(j-5)*(w-5.)/10.
                m.box((x,y+.728*sign,h*.5),(1.061,1.179,h),'Gneiss' if j%4 else 'ShaftRib')
                m.box((x,y+1.307*sign,h*.307),(.594,.624,h*.693),'ShaftRib')
            x=sign*w*.5
            for j in both():
                m.box((x+.714*sign,j*d*.22,h*.46),(1.461,d*.336,h*.858),'Gneiss')
                m.box((x+1.541*sign,j*d*.22,h*.341),(1.171,d*.311,h*.67),'ShaftRib')
                m.box((x+1.764*sign,j*d*.22,h*.691),(1.587,d*.257,.533),'AlpineArc' if j>0 else 'Sodium')
                for r in range(9):
                    m.box((x+2.161*sign,j*d*.22,h*.067*(r+1)),(.163,d*.295,.238),'RoofSeal')
            m.cyl((x*.883,-d*.471,h*.986),.687,h*.47,'Duct',11)
            m.cyl((x*.883,-d*.471,h*1.217),.698,1.06,'RoadGold',11)
            m.cyl((x*.883,-d*.471,h*1.217+.69),.35,.627,'StopLight',8)
        for i in range(4):
            y=(i-1.5)*d*.203
            m.box((.088*w,y,h+.86),(w*.624,d*.164,1.963),'ShaftRib')
            m.box((.088*w,y+.13,h+2.341),(w*.649,d*.177,.512),'LimeDust',rot(-.179,'X'))
            for j in range(3):
                m.box(((j-1)*w*.199+w*.084,y-d*.081,h+1.621),(w*.172,.221,.326),'TankCoat')
        for j in range(3):
            x=w*(-.405+.063*j)
            for z,c,r in ((h+.17,'RockCut',1.45),(h+.36,'Duct',1.21),(h+1.87,'Baffle',1.13)):
                m.cyl((x,-d*.311,z),r,2.,c,14)
            m.cyl((x,0,h+1.),.561,d*.663,'Duct',11,'Y')
        key='DepotBay'+str(style)
        a.part(key,m)
    for j,(x,y,r,i) in enumerate(HALLS):
        emit(a,'DepotBay'+str(i),tf((x,y,-53.9),rz=r),f'Industrial_{j}')
    # Heat exchangers grouped along the outside of the approach road.
    m=Mesh()
    m.cyl((0,0,-58.),20.,15.,'Gneiss',19,r2=19.)
    m.cyl((0,0,-36.),14.34,34.,'TankCoat',49)
    m.cyl((0,0,-18.534),14.488,1.29,'LimeDust',48,r2=10.41)
    m.cyl((0,0,-17.819),10.03,.871,'ApronSnow',42,r2=2.8)
    for i in range(8):
        m.cyl((0,0,-19.3-4.53*i),14.52,.27 if i%3 else .91,'ShaftRib' if i!=1 else 'RoadGold',48)
    for k,angle in enumerate(angles(9)):
        with m.at(rot(angle)):
            m.cyl((14.6,0,-37.),.478,33.,'SteelCable',9)
            m.beam((14.69,0,-20.63),(11.61,0,-17.57),.617,.48,'Duct')
            if k%3==0:m.cyl((14.71,0,-20.),.371,.96,'Sodium',8)
    m.ring((0,0,-23.),14.,16.12,.671,'ShaftRib',42)
    m.ring((0,0,-21.571),15.94,16.119,.19,'Duct',42)
    for k in range(12):
        m.cyl(circle(16.,tau*k/12.,-22.25),.124,1.65,'SteelCable',6)
    a.part('ColdStore',m)
    for j,(x,y) in enumerate(SILOS):
        for k in range(3+(j%2)):
            emit(a,'ColdStore',tf((x+k%2*36.,y+k//2*36.,0.),rz=j+k*.37),f'Coolant_{j}_{k}')
    # A single service trunk ties low buildings to the second cable anchor.
    m=Mesh()
    for i in range(4):
        z=-31.71+.62*(i%2)
        m.cyl((0,i*1.33-2.,z),.512,37.42,'Duct' if i!=1 else 'TankCoat',12,'X')
        for j in range(4):
            m.cyl((-18.+j*9.,i*1.33-2.,z),.619,.47,'RoofSeal',9,'X')
    for d in both():
        m.box((0,2.98*d,-33.),(37.61,.411,1.7),'ShaftRib')
        m.box((0,2.98*d,-30.818),(37.61,.121,.164),'SteelCable')
        for j in range(8):m.box((j*4.68-16.38,2.98*d,-31.83),(.131,.136,2.21),'SteelCable')
        m.box((0,1.78*d,-45.1),(2.612,.777,24.),'Gneiss')
        m.beam((0,0.,-41.2),(0,3.63*d,-32.6),.807,.683,'ShaftRib')
    m.box((0,0,-33.41),(37.62,5.98,.642),'TankCoat')
    m.box((0,3.,-31.),(.814,.612,.432),'Sodium')
    a.part('PipeBridge',m)
    for j,(p,q) in enumerate([((-472.,97.),(367.,97.)),((-301.,-172.),(412.,-172.)),((107.,-172.),(107.,97.)),
                ((309.,-172.),(309.,97.)),((-143.,-399.),(-143.,269.)),((366.,97.),(447.,164.)),
                ((642.,-351.),(642.,134.)),((412.,-172.),(755.,-346.))]):
        pa=V((*p,0));pb=V((*q,0)); length=(pb-pa).length
        n=round(length/37.)
        for k in range(n):
            f=frame(pa.lerp(pb,(k+.5)/n),pb-pa)@Matrix.Diagonal((length/(n*37.42),1,1,1))
            emit(a,'PipeBridge',f,f'Thermal_{j}_{k}',sh=False)

def valley(a):
    finishes()
    ranges(a)
    podium(a)
    from west_terminal import concourse
    concourse(a)
    trunk(a)
    buildings(a)
    from west_terminal import condensers
    condensers(a)

"""West approach to B4. The sliding boarding bridge nests into the covered
gallery. The public lifts face downhill towards the N37 interchange."""
from flightkit import *
from pilgrim import emit

def portal(a):
    m=Mesh()
    # The boarding bridge retracts 8.613 metres at departure. Its guard rails,
    # suspension piers and roof each have their own slot behind the facade.
    for s in both():
        y=s*2.863
        m.box((-20.06,y,-1.64),(12.27,1.04,12.25),'Gneiss')
        m.box((-20.16,s*3.42,2.063),(12.318,.151,3.69),'ShaftRib')
        m.box((-20.14,s*3.54,1.982),(12.27,.114,1.927),'BlackGlass')
        for i in range(6):
            x=-15.103-i*2.
            m.box((x,s*3.64,2.24),(1.794,.11,.188),'WindowsLit' if i not in (2,4) else 'TankCoat')
            m.box((x,s*3.65,1.34),(1.813,.091,.095),'Duct')
            m.box((x+.938,s*3.66,1.645),(.114,.31,4.16),'TankCoat')
            m.box((x,s*3.81,3.64),(1.783,.157,.573),'CrossBrace')
            m.beam((x-.946,s*3.69,-6.98),(x+.969,s*3.69,-.636),.32,.473,'ShaftRib')
            for z in (-4.741,-1.34,3.947):
                m.box((x+.954,s*3.92,z),(.351,.269,.312),'SteelCable')
        for z,r,c in ((-.91,.238,'Duct'),(-1.47,.219,'Duct'),(-1.923,.171,'ShaftRib'),(4.276,.14,'TankCoat')):
            m.cyl((-20.139,s*3.809,z),r,12.317,c,12,'X')
            for i in range(8):
                m.cyl((-14.397-i*1.49,s*3.809,z),r*1.289,.125,'SteelCable',12,'X')
        m.box((-13.886,y,-1.29),(.592,1.233,12.38),'Iron')
        m.box((-13.544,y,1.902),(.149,.763,4.336),'TankCoat')
        m.box((-13.42,s*2.489,1.94),(.15,.11,3.81),'Sodium')
        m.box((-13.422,y,1.211),(.138,.589,.33),'RoadGold')
        m.box((-13.43,y,-1.44),(.336,.56,3.888),'ShaftRib')
        for k in range(6):
            m.box((-13.327,y,2.121+.223*k),(.149,.501,.117),'ShaftRib')
        for z in (-6.01,-4.41,-.572,.181,3.837,4.57):
            m.box((-13.538,y,z),(.384,1.176,.246),'SteelCable')
        m.box((-13.752,y,5.217),(.199,.297,.423),'StopLight')
        # Recessed rails run through the portal instead of stopping mid-air.
        m.box((-18.927,s*1.862,-7.181),(12.42,.612,.319),'SteelCable')
        m.box((-20.,s*1.861,-6.955),(12.102,.264,.164),'Duct')
    m.box((-20.038,0,4.566),(12.909,7.281,.736),'ShaftRib')
    m.chamfer((-20.019,0,5.04),(12.488,7.188,.274),.461,'ApronSnow')
    m.box((-13.523,0,4.653),(.268,6.421,1.027),'Iron')
    m.box((-13.364,0,4.238),(.074,4.328,.074),'AlpineArc')
    for i in range(4):
        x=-15.264-i*2.687
        m.box((x,0,5.203),(.156,7.122,.196),'LimeDust')
        m.chamfer((x-1.28,.617,5.266),(1.928,3.127,.276),.169,'RoofSeal')
        for j in range(5):
            m.box((x-.568-j*.356,.617,5.43),(.203,3.031,.083),'LimeDust')
    from passengerkit import decal
    decal(m,17,(-13.381,0,4.748),3.202,'X',-1,lit=True)
    a.part('PierSocket',m,.017,1)
    emit(a,'PierSocket')

def concourse(a):
    portal(a)
    m=Mesh()
    # Long lift shaft to the sheltered road entrance. Set the transverse
    # gallery back from the centreline to preserve a clear aft sightline.
    m.chamfer((-31.59,4.62,-31.63),(14.774,20.55,69.63),1.762,'RockCut')
    m.chamfer((-32.42,4.58,-13.91),(14.646,21.81,14.972),1.27,'Gneiss')
    m.chamfer((-31.76,4.614,-2.47),(15.76,21.53,7.78),1.694,'ShaftRib')
    for j in range(5):
        y=-3.93+j*4.137
        m.box((-24.226,y,-30.),(1.514,.839,54.5),'Gneiss')
        m.box((-39.385,y,-30.),(1.391,.918,54.5),'Gneiss')
        for k in range(8):
            m.box((-23.64,y,-11.564-k*5.671),(.812,1.56,.685),'RoofSeal')
    for d in both():
        y=4.62+d*10.859
        for i in range(5):
            x=-26.37-i*2.762
            m.box((x,y,-26.468),(1.456,1.86,51.318),'Gneiss')
            m.cyl((x,y+d*1.17,-27.328),.463,49.663,'Duct',12)
            for j in range(7):
                m.cyl((x,y+d*1.17,-6.37-j*6.871),.562,.382,'ShaftRib',12)
                if i%2:
                    m.box((x-.89,y+d*1.227,-6.242-j*6.871),(.861,.376,.234),'Sodium')
        for i in range(5):
            z=-4.95-i*10.638
            m.box((-31.615,y+d*1.356,z),(14.271,.938,.73),'RoofSeal')
            m.box((-31.615,y+d*1.927,z+.144),(13.625,.213,.206),'RoadGold')
    # Glazed lift head, roof deck and transverse stairway.
    for z,w,h,c in ((-.26,22.36,1.281,'SteelCable'),(.532,21.41,.443,'LimeDust'),
                   (2.249,21.13,3.971,'BlackGlass'),(4.227,21.96,.261,'RoadGold'),
                   (5.138,22.29,1.39,'RoofSeal'),(6.084,22.82,.438,'ApronSnow')):
        m.chamfer((-31.82,4.57,z),(15.474,w,h),1.79,c)
    for d in both():
        y=4.57+10.799*d
        for j in range(9):
            x=-26.256-1.413*j
            m.box((x,y,2.353),(1.312,.491,3.127),'BlackGlass')
            m.box((x,y+.278*d,2.83),(1.226,.106,.814),'WindowsLit' if j%5 not in (1,2) else 'RoofSeal')
            m.box((x+.674,y+.331*d,2.071),(.113,.334,4.294),'TankCoat')
            m.box((x,y+.481*d,1.01),(1.449,.093,.147),'LimeDust')
            if j%3==1:
                m.beam((x-1.359,y+.389*d,.264),(x+1.337,y+.389*d,4.962),.194,.291,'Duct')
    for i in range(7):
        x=-25.91-1.98*i
        m.box((x,4.38,6.426),(.213,20.791,.286),'LimeDust')
        m.chamfer((x-.746,6.06,6.674),(1.176,8.143,.794),.201,'RoofSeal')
        m.box((x-.749,6.12,7.13),(1.342,8.32,.218),'ApronSnow')
    for i in range(2):
        m.cyl((-34.91,-3.116+i*1.492,7.912),.128,5.662,'SteelCable',9)
        m.cyl((-34.91,-3.116+i*1.492,10.752),.184,.336,'StopLight',9)
    # Portico into the freight interchange beneath the sealed passenger level.
    m.box((-32.6,27.3,-3.27),(7.24,24.91,12.77),'Gneiss')
    m.box((-32.6,27.3,3.368),(7.659,25.18,.721),'ApronSnow')
    for j in range(8):
        y=16.762+j*3.173
        m.box((-28.91,y,1.349),(.312,2.934,2.061),'BlackGlass')
        m.box((-28.74,y,1.68),(.152,2.531,.334),'WindowsLit' if j%4 else 'TankCoat')
        m.beam((-28.811,y-1.483,-4.68),(-28.811,y+1.49,.089),.341,.351,'ShaftRib')
    m.box((-32.71,36.24,-27.48),(10.57,12.81,57.57),'RockCut')
    for j in range(7):
        m.box((-32.71,36.24,-3.31-j*6.921),(11.317,13.644,1.028),'ShaftRib')
    a.part('WestTerminal',m)
    emit(a,'WestTerminal')

def condensers(a):
    # Banks of cold-weather evaporators discharging along the pass.
    # Coordinates refer to the mouth of the tower. A single large plume
    # per cell, with a small cluster of bypass stacks around its rim.
    palette('FlashSteam','c7d5d9',0.,.92,1.,shader='BoilerPlume',
            maps={'Lattice':'T_LFT_Cellular_Mask.png'})
    m=Mesh()
    m.cyl((0,0,-41.61),7.636,43.62,'RockCut',28,r2=5.141)
    m.cyl((0,0,-16.98),5.386,27.93,'ShaftRib',28,r2=3.21)
    m.cyl((0,0,-7.512),3.706,13.737,'TankCoat',37,r2=3.281)
    m.ring((0,0,-.376),2.949,3.614,.764,'Duct',38)
    m.cyl((0,0,-.562),3.086,.184,'Soot',28)
    for j in range(6):
        z=-1.63-j*3.773
        r=3.384+max(0.,-z-2.46)*.072
        m.cyl((0,0,z),r+.257,.691 if j!=2 else 1.834,'CrossBrace' if j in (1,2) else 'ShaftRib',36)
        m.ring((0,0,z-.234),r+.066,r+.339,.184,'TankCoat',36)
    m.ring((0,0,-7.31),3.33,5.81,.478,'ShaftRib',32)
    m.ring((0,0,-6.124),5.638,5.783,.132,'Duct',32)
    for j,h in enumerate(angles(16)):
        with m.at(rot(h)):
            m.cyl((5.701,0,-6.646),.075,1.247,'TankCoat',7)
            m.beam((4.216,0.,-11.487),(5.622,0.,-7.424),.239,.314,'ShaftRib')
            if j%4==1:
                m.cyl((5.675,0.,-5.851),.182,.381,'StopLight',7)
                m.rod((5.819,0.,-33.),(4.79,0.,-7.5),.311,'Duct',9)
                m.box((5.337,0.,-7.48),(.784,.481,.312),'Sodium')
    for i in (0,1):
        y=i*2.762-5.82
        m.cyl((-4.7,y,-23.95),.852,31.13,'ShaftRib',12)
        for j in range(5):
            m.cyl((-4.7,y,-9.73-j*4.564),.977,.471,'LimeDust',13)
        m.rod((-4.7,y,-15.),(-2.,-.59,-13.21),.493,'Duct',9)
    a.part('Condenser',m)
    air=Mesh()
    air.box((0.,-13.,31.),(48.,78.,64.),'FlashSteam')
    a.part('FlashSteam',air)
    for j,p in enumerate(((159.,-52.,-12.7),(176.,-59.,-18.4),(245.,51.,-8.43),
            (276.,53.,-13.08),(353.,-65.,-12.41),(371.,-67.,-17.81),
            (572.,6.,-8.21),(614.,-72.,-4.98),(-113.,-40.,-15.45),(-183.,91.,-9.83))):
        emit(a,'Condenser',tr(p),f'HeatTower_{j}')
        emit(a,'FlashSteam',tr(p),f'TowerCloud_{j}',sh=False)

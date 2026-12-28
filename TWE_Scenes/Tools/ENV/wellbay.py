"""Observation alcoves mounted on a single bridge section. Clearance tubes on the outside."""
from wellkit import *
def gimbal_window(a):
    palette('SightGlass','799499',.16,.184,shader='SightGlass',maps={'Scratches':'T_SH_Wear.png','Packing':'T_SH_Field.png'})
    m=Mesh()
    # Thick multi-ply floor. A separate box is important for reliable foot placement.
    m.box((0,0,-.067),(3.811,3.683,.151),'SightGlass')
    a.part('Laminate',m,collision='box')
    m=Mesh()
    for side in both():
        for z,ch,h,c in [(-.264,2.041,.427,'Etched'),(-.11,2.041,.186,'Gunmetal'),(-.023,1.981,.089,'Titan')]:
            m.box((ch*side,4.61,z),(.231,4.22,h),c)
        m.box((1.893*side,4.58,.018),(.088,3.771,.037),'Iron')
        m.box((1.842*side,4.58,.013),(.034,3.728,.029),'Ceram')
        for j in range(11):
            y=2.821+j*.341
            m.box((2.013*side,y,-.056),(.198,.304,.166),'ColdIron' if j%3 else 'Etched')
            m.cyl((1.966*side,y,.031),.034,.028,'Cerium',8)
            m.cyl((1.966*side,y,.046),.019,.011,'DarkOil',6)
            m.box((2.069*side,y,.034),(.037,.239,.008),'Signal' if j%5<2 else 'Ceram')
        for z,y,h,w,c in [(-.562,4.658,.141,.211,'Titan'),(-.362,4.659,.266,.134,'ColdIron')]:
            m.box((side*2.02,y,z),(w,4.117,h),c)
        m.rod((side*2.019,2.387,-1.718),(side*2.019,6.551,-.451),.111,'Etched',12)
        m.rod((side*1.944,2.387,-1.541),(side*1.944,6.551,-.332),.073,'Cerium',10)
        m.rod((side*2.019,4.46,-1.065),(side*2.019,4.46,-.331),.111,'ColdIron')
        for i in range(4):
            y=2.656+1.294*i
            post(m,side*2.051,y,.035,1.016,i==2)
            m.chamfer((side*2.051,y,.159),(.149,.154,.329),.02,'ForgeRail')
            m.box((side*1.968,y,.213),(.023,.079,.131),'Yard')
            m.box((side*2.051,y,1.082),(.092,.102,.128),'Gunmetal')
            m.cyl((side*2.051,y,1.13),.055,.119,'Cerium',16,'Y')
        for z,r,c in [(.147,.044,'ColdIron'),(.572,.031,'Etched'),(1.131,.044,'Satin')]:
            m.cyl((side*2.051,4.591,z),r,3.982,c,20,'Y')
        m.box((side*1.894,4.609,-.109),(.087,3.317,.06),'TungstenBay')
        m.box((side*1.886,4.609,-.161),(.048,3.179,.057),'AisleBay')
    for y in (2.711,6.465):
        m.box((0,y,-.207),(4.23,.193,.399),'Etched')
        m.box((0,y,.014),(4.199,.234,.033),'Forging')
        for j in range(20):
            x=(j-9.5)*.195
            m.box((x,y,.032),(.131,.129,.009),'Signal' if j%4==0 else 'ColdIron',rot(.321))
        for j in range(10):
            m.cyl(((j-4.5)*.41,y-.086,.036),.016,.021,'Cerium',8)
    for i in (-1,1):
        post(m,i*.669,6.539,.056,.984,True)
        m.box((i*.669,6.539,.624),(.127,.144,.108),'Signal')
        m.box((i*1.346,6.536,.082),(1.272,.124,.139),'Gunmetal')
        m.box((i*1.346,6.481,.082),(1.24,.047,.068),'Signal')
        for j in range(3):
            x=i*(1.111+.231*j)
            m.box((x,6.45,.081),(.112,.033,.043),'AisleBay')
    for z,r,c in [(.147,.041,'Gunmetal'),(.595,.031,'Forging'),(1.131,.043,'Cerium')]:
        m.cyl((0,6.539,z),r,4.17,c,20,'X')
    m.cyl((0,6.539,1.131),.047,1.21,'Rubber',24,'X')
    for x in (-.623,.623):m.cyl((x,6.539,1.131),.051,.077,'Yard',24,'X')
    # Laminated edge retainer and thin expansion mullion just below the transparent walking surface.
    m.box((.0,4.582,-.192),(.113,3.763,.189),'ColdIron')
    m.box((0.,4.582,-.086),(.063,3.759,.054),'Etched')
    for k in range(14):
        m.cyl((0,2.873+k*.263,-.059),.014,.017,'Titan',6)
    a.part('Belvedere',m,.0031,1,collision='complex')
    for s,name in [(1,'North'),(-1,'South')]:
        a.instance('Belvedere',tf((-30.375,0.,3.41),rz=pi if s<0 else 0.),'Bay_'+name)
        a.instance('Laminate',tr((-30.375,4.585*s,3.41)),'Glass_'+name)
palette('ForgeRail','585b5c',.694,.421,wear=.31,ice=0.)
palette('TungstenBay','222834',.66,.468,wear=.32,ice=0.)
palette('AisleBay','ffe4b1',0,.51,2.86)

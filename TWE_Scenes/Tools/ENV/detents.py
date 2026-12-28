"""COR-03. Linear motion, constrained to the local positive X axis of each shoe."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wellkit import *
LOCKS=(0,3,6,9,11,13,15,18,21)
STROKE=1.54
def actuator(a):
    m=Mesh()
    # Datum radius equals the outer radius of the matching wheel. Barrel centre z=1.61.
    for s in both():
        y=s*1.103
        m.chamfer((2.884,y,.61),(4.611,.63,1.199),.141,'ColdIron')
        m.chamfer((3.57,y,1.51),(2.861,.816,1.099),.151,'Gunmetal')
        m.box((2.86,y,.119),(5.133,.916,.238),'Forging')
        m.box((1.291,y,.471),(1.84,.961,.387),'Yard')
        for j in range(4):
            m.box((.667+.389*j,y,.678),(.132,.918,.081),'DarkOil',rot(.371))
        for j in range(6):
            m.cyl((.863+j*.778,y,1.18),.089,.144,'Titan',7)
        m.rod((1.941,y,.771),(4.317,y,1.88),.182,'ColdIron',11)
        m.cyl((3.8,y,1.716),.199,2.933,'Etched',19,'X')
        for k in (2.451,3.16,4.247,5.079):
            m.cyl((k,y,1.716),.248,.162,'Titan',13,'X')
        cable(m,[(3.83,.72*s,1.828),(4.83,1.031*s,2.139),(5.439,1.474*s,1.717),(5.06,1.681*s,.489),(3.443,1.681*s,.281),(2.041,1.658*s,.514),(1.378,1.23*s,.731)],.071,'Rubber','Cerium',5,9,6)
        cable(m,[(2.87,.595*s,1.79),(2.392,.974*s,2.111),(3.863,1.43*s,2.341),(5.414,1.431*s,2.131),(5.517,.815*s,1.411)],.046,'Busbar','Forging',4,9,4)
    m.chamfer((3.667,.0,.294),(4.112,2.271,.571),.211,'Magnet')
    # Clear internal pipe for the moving rod and two narrower guide rods.
    m.chamfer((5.111,0.,1.371),(.316,2.827,1.974),.118,'RailGrey')
    with m.at(tr((3.582,0.,1.619))@rot(pi/2,'Y')):
        m.ring(ZERO,.291,.687,2.961,'BrakeRotor',36)
        for z,r,h,c in [(-1.411,.81,.267,'Forging'),(-1.63,.739,.191,'Yard'),(-1.817,.516,.166,'Cerium'),(-1.937,.431,.081,'DarkOil'),(-.631,.746,.141,'Etched'),(.521,.781,.197,'Gunmetal'),(1.296,.841,.291,'Satin')]:
            m.ring((0,0,z),.283,r,h,c,36)
        for j,theta in enumerate(angles(15)):
            m.cyl(circle(.719,theta,-1.578),.056,.181,'DarkOil',6)
            if j%3==0:m.cyl(circle(.711,theta),.036,2.719,'Cerium',8)
        for i in range(4):
            m.ring((0,0,.846+.082*i),.619,.757,.023,'Signal',28)
    for s in both():
        y=.522*s
        with m.at(tr((2.946,y,.839))@rot(pi/2,'Y')):
            m.ring(ZERO,.096,.147,2.251,'Titan',14)
            m.ring((0,0,-1.096),.097,.154,.146,'Gunmetal',14)
    m.chamfer((3.659,.019,2.339),(1.537,.871,.269),.081,'Petrol')
    m.box((3.661,0.,2.497),(1.313,.781,.063),'RailGrey')
    for j in range(8):m.box((3.121+.147*j,.0,2.547),(.078,.521,.067),'ColdIron')
    m.box((1.123,1.181,1.28),(.782,.623,.236),'Iron')
    m.box((1.123,1.181,1.431),(.534,.286,.066),'Worklight')
    a.part('Caliper',m,.008,1,sockets={'Stroke':[0.,0.,1.619],'Clear':[STROKE,0.,1.619]})
    m=Mesh()
    # The leading face is at -0.812 m when locked, +0.728 m when stowed.
    m.chamfer((-.471,0.,1.62),(.682,.961,.524),.106,'BrakeRotor')
    m.chamfer((-.317,0.,1.921),(.509,.761,.119),.06,'Yard')
    m.chamfer((-.671,0.,1.633),(.217,1.012,.433),.052,'Gunmetal')
    m.box((-.71,0.,1.871),(.179,.511,.081),'Signal')
    m.cyl((-.074,0.,1.619),.328,.214,'DarkOil',24,'X')
    m.cyl((.011,0.,1.619),.279,.089,'Cerium',24,'X')
    m.cyl((1.524,0,1.619),.241,3.01,'Cerium',32,'X')
    for y in (-.522,.522):
        m.cyl((1.27,y,.839),.079,2.317,'Cerium',15,'X')
        m.tube([(-.226,y*.66,1.545),(-.161,y*.88,1.373),(.07,y,1.188),(.089,y,.847)],.068,'Etched',12)
        m.cyl((.093,y,.839),.117,.139,'Gunmetal',13,'X')
    for j in range(6):
        m.cyl((.209+.241*j,.0,1.619),.246,.046,'Magnet',19,'X')
    a.part('Slider',m,.004,1,sockets={'Tip':[-.812,0.,1.619]})
def braces(a):
    for k,(r,z,n) in enumerate(zip(RADII,THRUST,KEYS)):
        m=Mesh()
        end=37.61-r
        for s in both():
            y=s*1.137
            spar(m,(.377,y,-.23),(end,y,-.23),.384,'ColdIron','Titan')
            spar(m,(.451,y,-.162),(end,y,-4.667),.391,'Gunmetal','Forging')
            spar(m,(end,y,.716),(end,y,-4.883),.426,'Etched','Titan')
            m.rod((1.182,y,-.462),(end,y,-1.417),.118,'Titan',9)
            m.rod((2.132,y+.474*s,-.15),(end,y+.474*s,-.15),.155,'Recess',10)
            count=int((end-2.)/1.341)
            for j in range(count):
                x=1.317+j*1.341
                m.box((x,y+.313*s,-.174),(.139,.797,.461),'Etched')
                m.rod((x,y,-.42),(x,y,-.18-x*4.514/end),.077,'Titan',7)
        m.box((.5*end+.246,0.,-.261),(end-.412,2.749,.399),'Gunmetal')
        for j in range(int((end-4.)/.437)):
            x=4.36+j*.437
            m.box((x,0.,.046),(.371,3.221,.196),'ColdIron' if j%2 else 'Etched')
        m.box((end+.377,0,-1.416),(1.722,4.01,4.29),'Magnet')
        m.box((end-.543,0.,-.841),(.39,3.71,3.14),'Etched')
        a.part(n+'Brace',m)
        for j in LOCKS:
            angle=tau*j/24
            root=rot(angle)@tr((r,0.,z))
            label=f'{n}_{j:02d}'
            a.instance(n+'Brace',root,label+'_Support')
            frame=a.instance('Caliper',root,label+'_Caliper')
            a.instance('Slider',I,label+'_Ram',frame,movable=True)
if __name__=='__main__':
    a=Asset('COR-03','Machinery','Detents')
    actuator(a);braces(a);a.finish(((0,0,-15.),82.))
    save_palette()

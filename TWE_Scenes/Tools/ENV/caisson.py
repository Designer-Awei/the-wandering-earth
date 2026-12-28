"""COR-01. Tiled chamber, service galleries, slab foundations, cantilever bridge."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wellkit import *
def rim(a):
    # Structural steel and cast floor run continuously. Separate meshes handle
    # blocking and high-frequency detail, keeping the floor collision simple.
    m=Mesh()
    annulus(m,64.,-.461,48.,.902,'ColdIron',224)
    annulus(m,39.941,-32.761,1.323,64.786,'Magnet',224)
    annulus(m,87.973,-19.,1.77,112.,'ColdIron',192)
    annulus(m,41.1,-73.,92.-12.,1.361,'DarkOil',192)
    m.cyl((0,0,-73.19),3.,.97,'DarkOil',48)
    a.one('Caisson',m,collision='complex')
    m=Mesh()
    for r,z,w,h,c in [(39.38,-1.37,2.47,2.43,'Ceram'),(38.45,-2.341,.336,.722,'Etched'),
    (38.311,-.972,.847,1.842,'RailGrey'),(37.96,-1.771,.237,.444,'Satin'),(38.32,-2.73,.562,.214,'Petrol'),
    (38.22,-3.29,.594,.412,'Titan'),(38.2,-3.692,.891,.281,'ColdIron'),(37.893,-4.012,.391,.214,'Etched'),
    (38.52,-4.936,1.462,.873,'DarkOil'),(38.5,-5.517,1.146,.244,'Ceram'),(37.74,-5.273,.347,.194,'Titan'),
    (39.01,-9.13,.431,.349,'Soot'),(38.741,-11.312,.516,.257,'Satin'),(38.794,-22.716,.451,.347,'Titan'),
    (39.214,-28.48,.81,2.8,'Ceramic'),(38.741,-32.447,.341,.186,'Gunmetal'),(38.813,-39.696,.461,.481,'Satin'),
    (38.4,-48.274,1.453,1.142,'Titan'),(38.234,-51.77,.714,1.277,'Gunmetal'),(37.714,-54.961,1.071,.817,'ColdIron'),
    (37.081,-55.586,1.733,.431,'Forging'),(35.77,-57.63,2.038,4.077,'Magnet'),
    (37.794,-62.57,.474,.412,'Worklight'),(34.541,-59.647,.916,.59,'ColdIron')]:
        annulus(m,r,z,w,h,c)
    # Running rails and trench lips. Raised gratings have a separate ribbed mesh.
    for r,w,z,h,c in [(40.46,1.828,-.022,.473,'Forging'),(42.212,.383,.031,.636,'ColdIron'),
                   (42.725,.164,.119,.129,'Ceram'),(47.131,.551,.227,.561,'Petrol'),(47.543,.31,.171,.578,'Satin'),
                   (49.187,.097,.068,.233,'Titan'),(50.511,.171,.129,.448,'RailGrey'),(54.909,1.216,.127,.387,'ColdIron'),
                   (55.667,.174,.082,.643,'Petrol'),(56.013,.164,.019,.587,'Titan'),(57.033,.29,.124,.387,'Satin'),
                   (64.334,.474,.139,.721,'Titan'),(66.281,.553,.082,.662,'Petrol'),(68.615,.262,.179,.481,'RailGrey'),
                   (71.136,.133,.126,.414,'Forging'),(74.619,.734,.057,.61,'ColdIron'),(78.361,.378,.128,.511,'Etched')]:
        annulus(m,r,z,w,h,c,256)
    a.one('PortRings',m)
    m=Mesh()
    for r,w,c in [(40.1,2.43,'Ceram'),(44.791,3.65,'Etched'),(48.971,1.371,'Soot'),(51.917,3.788,'RailGrey'),
                    (58.61,2.733,'ColdIron'),(62.,3.779,'Etched'),(66.64,4.118,'Forging'),(71.82,5.721,'ColdIron'),
                    (76.7,3.611,'Titan'),(83.61,7.389,'Etched')]:
        section(m,r,-.132,w,.453,c,.00093)
    for j in range(4):
        with m.at(rot((j-1.5)*BETA*.5)):
            m.box((49.791,0,.111),(3.647,.277,.172),'Titan')
            for k in range(11):
                m.box((46.37,k*.187-1.011,.169),(1.32,.11,.142),'Ceramic')
            for k in range(7):
                y=(k-3)*.217
                m.box((55.69,y,.131),(2.983,.081,.214),'Etched')
            m.box((61.743,0,.073),(3.63,2.782,.227),'RailGrey' if j%2 else 'Gunmetal')
            m.box((77.24,0,.112),(6.291,3.7,.206),'BeltSteel')
            m.box((39.881,.873,.139),(2.84,.097,.167),'Forging')
            m.box((39.017,0,.17),(.209,1.986,.073),'Yard')
            for d in both():m.cyl((41.14,d*.794,.14),.081,.134,'Soot',6)
    for s in both():
        with m.at(rot(BETA*s-.0013*s)):
            for r,w in ((44.861,5.771),(51.312,6.413),(60.31,7.22),(71.31,6.87),(82.493,7.77)):
                m.box((r,0,.119),(w,.142,.124),'Recess')
                for q in both():m.box((r,q*.114,.151),(w,.048,.081),'Etched')
    a.part('Inlay',m)
def segment(a):
    m=Mesh()
    # Removable lid, cast trapezoidal side fairings, and colour-coded lifting eyes.
    for d in both():
        m.chamfer((59.,d*2.833,.623),(8.942,1.2,.943),.371,'ColdIron')
        m.box((58.482,d*2.716,1.116),(6.671,.823,.174),'Forging')
        m.chamfer((64.78,d*2.722,.761),(5.427,1.13,1.61),.226,'Etched')
        m.box((64.761,d*2.941,1.672),(4.321,.181,.21),'Titan')
        m.beam((54.5,d*2.617,.23),(58.711,d*2.617,1.532),.413,.684,'Gunmetal')
        m.box((62.41,d*2.12,1.832),(3.118,.154,.191),'Titan')
        for k in range(12):
            x=55.823+.789*k
            m.box((x,d*3.417,.651),(.491,.267,.81),'ColdIron')
            m.rod((x,d*2.753,.033),(x+.63,d*3.817,.658),.123,'Forging',7)
        m.rod((58.22,d*2.171,2.193),(65.12,d*2.171,2.193),.066,'Gunmetal',7)
        for j in range(3):m.cyl((58.29+j*3.4,d*2.178,1.861),.087,.716,'Yard',8)
    m.chamfer((61.66,0,.79),(12.181,5.193,1.579),.689,'RailGrey')
    m.chamfer((61.328,0,1.599),(10.92,5.36,.281),.692,'Forging')
    m.chamfer((61.417,0,1.736),(10.549,4.29,.117),.477,'RailGrey')
    for j in range(9):
        m.box((57.78+.911*j,0,1.863),(.142,3.953,.166),'Etched')
    for x in (55.814,66.416):
        m.chamfer((x,0,1.582),(1.184,4.729,1.045),.316,'BeltSteel')
        for s in both():m.cyl((x,s*1.917,2.191),.157,.247,'Forging',7)
    for j in range(9):
        m.box((55.471,(j-4)*.386,.956),(.336,.251,.516),'Petrol')
        m.box((55.243,(j-4)*.386,1.043),(.137,.147,.293),'Satin')
    m.chamfer((54.93,0,.409),(1.377,4.363,.53),.187,'ColdIron')
    a.part('Shoulder',m)
    m=Mesh()
    for d in both():
        y=1.621*d
        m.rod((57.17,y,.425),(79.,y,.421),.317,'Ceram',13)
        m.rod((57.121,y+d*.789,.436),(78.811,y+d*.769,.436),.184,'Etched',10)
        for j in range(10):
            m.box((58.314+j*1.91,y+d*.445,.491),(.265,1.791,.971),'ColdIron')
        m.rod((74.72,y,.491),(74.72,y,5.98),.621,'Etched',16)
    m.chamfer((69.18,0,.96),(6.329,5.371,1.833),.751,'Slate')
    for j in range(4):
        m.box((69.04,(j-1.5)*1.243,1.886),(5.533,.914,.289),'Gunmetal')
    a.part('Chase',m)
def flume(a):
    m=Mesh()
    for j in range(4):
        with m.at(rot((j-1.5)*BETA*.5)):
            x=38.826
            m.box((x,0,-26.891),(.747,1.734,38.811),'BeltSteel')
            m.box((x-.419,0,-23.367),(.227,1.564,31.439),'ColdIron')
            for d in both():
                m.box((x-.487,d*.739,-26.519),(.227,.134,38.291),'Titan')
            for i in range(4):
                y=(i-1.5)*.312
                zbar(m,x-.513,y,-36.199,-9.844,.113 if i%2 else .126,'RailGrey' if i%2 else 'Gunmetal',7)
                zbar(m,x-.57,y,-51.591,-44.317,.091,'Busbar',7)
            for z in (-6.851,-17.34,-21.781,-31.41,-35.917,-49.281):
                m.box((x-.519,.0,z),(.947,1.771,.99),'Recess')
                m.box((x-.92,.0,z+.431),(.511,1.62,.221),'Forging')
            m.beam((36.321,0,-52.91),(38.46,0,-48.621),.493,.714,'DarkOil')
    for z in (-14.,-31.812,-50.31):
        section(m,37.23,z,2.7,.351,'RailGrey')
        section(m,36.37,z-.361,1.218,.651,'ColdIron')
        bent(m,35.973,z+1.046,.061,'Titan')
        for d in both():
            spar(m,(35.991,d*2.191,z-.234),(38.741,d*2.191,z-3.43),.317)
            zbar(m,35.973,d*2.19,z,z+1.1,.073,'Etched')
        for j in range(7):m.box((36.067,(j-3)*.914,z+.791),(.121,.791,.111),'Satin')
    section(m,37.851,-6.631,1.446,.347,'Titan')
    section(m,37.897,-8.12,1.066,.973,'Iron')
    for d in both():
        m.beam((37.591,d*2.63,-2.447),(38.232,d*2.63,-6.667),.422,.653,'Forging')
        for j in range(3):
            pulse_lamp(m,(37.83,d*2.339,-13.217-j*17.781),.41,'Worklight')
    a.part('VentBay',m)
    m=Mesh()
    ladder(m,36.887,-1.281,-51.42,45.371,.91)
    for i,x in enumerate((36.818,36.871,37.041)):
        y=.212+.49*i
        zbar(m,x,y,-60.,-4.,.217 if i else .241,'Titan' if i%2 else 'DarkOil',9)
        for j in range(15):m.cyl((x,y,-5.92-3.742*j),.274,.307,'Forging',11)
    a.part('VerticalSupply',m)
    m=Mesh()
    m.chamfer((83.,0.,12.34),(4.31,10.82,57.142),.893,'Slate')
    for s in both():
        m.box((81.311,s*5.44,12.34),(3.741,1.24,58.831),'ColdIron')
        m.box((79.19,s*5.22,7.4),(1.317,.612,56.7),'Gunmetal')
        m.rod((68.42,s*5.19,1.116),(80.718,s*5.19,19.717),.479,'RailGrey',10)
        for k in range(4):
            z=5.631+8.776*k
            m.box((80.172,0,z),(4.188,13.469,1.41),'Iron')
            m.box((79.17,0,z+.382),(3.017,13.99,.493),'Titan')
            for j in range(8):
                m.box((78.16,1.201*(j-3.5),z+.108),(.74,.857,.511),'Recess')
        for j in range(5):
            y=1.711*(j-2)
            zbar(m,80.1,y,0.,39.4,.49,'Titan' if j%2 else 'Recess',11)
        m.box((80.026,s*3.4,11.1),(5.713,4.639,2.277),'RailGrey')
        pulse_lamp(m,(77.079,s*3.44,10.847),1.273)
    a.part('Galleries',m)
def gantry(a):
    span=4.25
    start=-11.25
    deck=3.41
    n=17
    # The horizontal plates and the railing use separate collision.
    m=Mesh()
    m.box((0.,0.,-.251),(span,5.446,.502),'ColdIron')
    a.part('Tread',m,collision='box',sockets={'East':[span*.5,0.,0.],'West':[-span*.5,0.,0.]})
    m=Mesh()
    for d in both():
        y=d*2.623
        m.box((0,y,-.241),(span,.278,.641),'Gunmetal')
        m.box((0,y,.11),(span,.18,.17),'Forging')
        m.box((0,d*2.491,.076),(span,.119,.151),'Signal')
        for j in range(3):
            x=-span/2+(j+.1)*span/3
            post(m,x,y,.141,1.047,j==1)
            m.cyl((x,y+.065*d,.492),.039,.101,'Cerium',9,'Y')
            m.box((x,y,.696),(.098,.1,.121),'Signal')
            m.rod((x,d*2.171,-.586),(x,y,.332),.067,'Iron',7)
        for z,r,c in [(.714,.036,'ColdIron'),(1.229,.052,'Cerium'),(.284,.034,'Gunmetal')]:
            m.cyl((0,y,z),r,span,c,13,'X')
        m.box((0,2.744*d,-.093),(span,.079,.247),'ColdIron')
        m.box((0,2.794*d,-.118),(2.742,.032,.082),'RailGrey')
        for k in (-1,0,1):
            m.box((k*.663,2.816*d,-.091),(.481,.018,.039),'Lumen')
    a.part('BridgeRail',m,collision='complex')
    m=Mesh()
    for d in both():
        y=2.41*d
        m.box((0,y,-1.736),(span,.296,.359),'Etched')
        m.box((0,d*2.291,-1.957),(span,.523,.148),'Titan')
        for j in range(3):
            x=-span/2+j*span/3
            spar(m,(x,y,-.441),(x+span/3,y,-1.733),.176)
            spar(m,(x,y,-1.77),(x+span/3,y,-.394),.162)
        m.box((0.,d*1.501,-1.198),(span,1.187,1.137),'ColdIron')
        for i in (0,1,2):
            p=(0.,d*(1.823+.151*i),-.919-.278*i)
            m.cyl(p,.104,span,'Busbar' if i==0 else 'Gunmetal',13,'X')
            for k in both():
                m.cyl((k*1.534,p[1],p[2]),.151,.162,'Titan',12,'X')
        m.box((0.,1.611*d,.009),(span,.481,.017),'Magnet')
        for k in range(35):
            x=(k-17)*.1187
            m.box((x,d*1.611,.019),(.046,.427,.021),'RailGrey')
        for j in range(4):
            x=(j-1.5)*1.0625
            m.box((x,d*2.133,.02),(1.024,.471,.036),'Forging' if j%2 else 'Etched')
            m.box((x,d*2.32,.041),(.97,.044,.018),'ColdIron')
            for k in range(5):
                m.box((x+.166*(k-2),d*2.071,.046),(.066,.208,.018),'Signal' if j==1 else 'DarkOil',rot(-.497))
            for i in both():m.cyl((x+i*.434,d*2.271,.047),.026,.017,'Titan',8)
        for y1 in (.634,1.89):
            m.box((0,y1*d,.023),(span,.031,.013),'Ceram')
        m.box((0,1.249*d,.021),(span,.045,.013),'Yard')
    for y in (-.877,.877,-.223,.223):
        m.cyl((0,y,-.973),.198,span,'Iron' if abs(y)<.5 else 'Etched',12,'X')
    for x in (-1.721,-.393,1.386):
        m.box((x,0,-1.31),(.181,4.732,.17),'Gunmetal')
        m.box((x,0,-1.539),(.229,4.661,.177),'Forging')
    for i in range(4):
        x=(i-1.5)*1.0625
        for j in both():
            m.chamfer((x,j*.645,.01),(1.031,1.217,.017),.067,'RailGrey' if i%3 else 'Forging')
            m.box((x-.473,.631*j,.023),(.028,1.028,.013),'Iron')
            for s in both():
                for k in both():
                    m.cyl((x+.423*s,j*.644+.489*k,.024),.023,.021,'DarkOil',10)
        m.box((x,0,.019),(.434,.037,.016),'Signal' if i%3 else 'Ceram')
    a.part('BridgeTruss',m)
    m=Mesh()
    for d in both():
        spar(m,(0.,d*2.33,0.),(0.,d*2.33,2.034),.559)
        m.chamfer((0,d*2.33,.536),(1.217,1.309,.72),.142,'ColdIron')
        for i in both():
            m.cyl((i*.42,d*2.33,.866),.087,.174,'Titan',7)
            m.rod((0.,d*2.33,.648),(i*1.489,d*2.33,2.712),.137,'BeltSteel',8)
    m.box((0.,0.,1.496),(.817,5.372,.369),'Gunmetal')
    a.part('Trestle',m)
    for i in range(n):
        center=start-span*(i+.5)
        for key in ('Tread','BridgeRail','BridgeTruss'):
            if key=='BridgeRail' and i==4:continue
            a.instance(key,tr((center,0.,deck)),f'{key}_{i:02d}')
        if i>6 and i%2==1:a.instance('Trestle',tr((center,0.,0.)),f'Crossover_{i:02d}')
    m=Mesh()
    m.box((-10.726,0.,3.126),(1.21,5.567,.568),'BeltSteel')
    for s in both():
        m.chamfer((-11.243,2.372*s,4.048),(.549,.574,1.293),.059,'Etched')
        m.box((-11.519,2.378*s,4.047),(.078,.39,.807),'ColdIron')
        m.box((-11.567,2.378*s,4.27),(.018,.34,.083),'Worklight')
    m.cyl((-11.263,0,4.573),.052,5.011,'Titan',12,'Y')
    m.cyl((-11.263,0,4.117),.031,5.011,'Etched',10,'Y')
    for j in range(3):
        m.box((-11.263,(j-1)*1.272,3.994),(.112,.111,1.189),'ColdIron')
    m.box((-11.237,0,4.23),(.089,1.1,.54),'Etched')
    atlas(m,7,(-11.29,0,4.23),(0,-1.067,0),(0,0,.498),'Stencil')
    a.one('StopLine',m,collision='complex')
def bore():
    a=Asset('COR-01','Environments','Shaft')
    rim(a);segment(a);flume(a);gantry(a)
    from wellbay import gimbal_window
    gimbal_window(a)
    for j,t in enumerate(angles(NSEG)):
        for key in ('Inlay','VentBay','Galleries'):
            a.instance(key,rot(t),f'{key}_{j:02d}')
        if j!=16:
            a.instance('Shoulder',rot(t),f'Hatch_{j:02d}')
        if j%2==1:
            a.instance('Chase',rot(t),f'Chase_{j:02d}')
        if j%4==0:
            a.instance('VerticalSupply',rot(t),f'Access_{j:02d}')
    a.finish(((0.,0.,-5.),181.))
if __name__=='__main__':
    bore();save_palette()

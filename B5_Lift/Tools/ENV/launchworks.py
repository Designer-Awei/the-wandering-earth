"""B4 launch caisson. Prefabricated steelwork on the port datum, in metres.
The lift car, current collectors and playable floor do not inherit this transform.
"""
from flightkit import *
from pilgrim import emit

def lattice(m,h,span,base):
    # Four-chord space frame with alternating double Warren trusses.
    dx,dy=span
    for d in both():
        for s in both():
            x=d*dx;y=s*dy
            m.chamfer((x,y,h*.5),(.53,.51,h),.08,'Iron')
            m.box((x-.283,y,h*.5),(.071,.68,h),'Etched')
            m.box((x,y+s*.266,h*.5),(.519,.061,h),'Slate')
            m.cyl((x+.296*d,y-.34*s,h*.5),.095,h,'Inconel',10)
        for j in range(4):
            z=h*.25*j
            u=d*(-1 if j%2 else 1)
            m.rod((dx*d,dy*u,z),(dx*d,-dy*u,z+h*.25),.168,'Satin' if j==1 else 'Iron',10)
            m.beam((dx*u,dy*d,z),(-dx*u,dy*d,z+.25*h),.278,.266,'Slate')
            m.box((d*dx,0.,z),(.477,dy*2.,.281),'Petrol')
            m.box((0.,d*dy,z),(dx*2.,.45,.291),'Petrol')
            for s in both():
                m.chamfer((dx*d,dy*s,z),(.678,.733,.772),.116,'Etched')
                m.box((dx*d-.353,dy*s,z),(.047,.592,.381),'Carmine' if j==1 else 'Iron')
    # Crossties, cable raceways, service ladder with fall-protection hoops.
    for k in range(5):
        y=(k-2)*.326
        x=-dx+.292
        m.cyl((x,y,h*.5),.136 if k%2==0 else .086,h,'Iron' if k%2 else 'Titan',12)
        for j in range(3):
            m.cyl((x,y,h*(j+.62)/3.),.173,.214,'Petrol',12)
    for s in both():m.box((-dx-.324,.237*s,h*.5),(.091,.064,h),'Iron')
    for k in range(int(h/.32)):
        m.cyl((-dx-.324,0.,.16+k*.32),.021,.497,'Safety' if k%8==0 else 'Iron',6,'Y')
    for k in range(9):
        m.ring((-dx-.349,0.,k*h/9+.221),.413,.454,.091,'Titan',12,pi*.5,pi*1.5)
    for j,t in enumerate((.5*pi,.74*pi,pi,1.26*pi,pi*1.5)):
        m.box((-dx-.347+.423*cos(t),.423*sin(t),h*.5),(.044,.044,h),'Safety' if j%2 else 'Etched')
    for k in range(4):
        z=h*(k+.3)/4.
        cap(m,(-dx-.351,-dy,z),(.258,.961,1.471),'Baffle',.146)
        m.box((-dx-.51,-dy,z),(.134,.61,1.337),'Ceramic')
        m.box((-dx-.586,-dy,z),(.022,.492,.393),'BlackGlass')
        m.box((-dx-.604,-dy,z),(.022,.413,.177),'Tube' if k%2 else 'WhiteTube')
        for s in both():
            m.rod((-dx-.337,dy*.88*s,z-.46),(-dx-.337,dy*.88*s,z+.43),.064,'Soot',8)
    # Asymmetrical switch houses leave the spine readable from the cabin.
    if base:
        cap(m,(.771,.0,4.971),(2.313,3.842,6.881),'Slate',.477)
        cap(m,(-.72,.0,4.687),(.763,3.631,6.317),'Iron',.437)
        for j in range(8):
            m.box((-1.159,.0,3.112+j*.531),(.167,3.632,.361),'Ceramic' if j<6 else 'Safety')
        for d in both():
            for j in range(8):
                m.cyl((.41,d*2.204,(j+.7)*1.661),.117,3.194,'Iron',10,'X')
    else:
        for s in both():
            m.box((0.,s*.4,.5*h),(1.499,.584,h),'Slate')
            for z in (.674,6.283,12.731):
                m.chamfer((.0,s*.4,z),(1.713,.626,1.116),.13,'Carmine')
def railings(m,x,y,z,w,joints):
    for i in range(joints+1):
        yy=y+w*(i/joints-.5)
        m.box((x,yy,z+.558),(.049,.053,1.131),'Iron')
        m.box((x,yy,z+.179),(.138,.111,.341),'Etched')
    for k in (.121,.585,1.104):
        m.cyl((x,y,z+k),.038 if k>1 else .027,w+.02,'GripPaint' if k>1 else 'Titan',9,'Y')
def bridge(a):
    # A through gallery. No plate or geometry on the player camera.
    m=Mesh()
    for side in both():
        x=side*1.491
        for z in (-1.156,.891):
            m.box((x,0,z),(.231,19.382,.381),'Iron')
            m.box((x,0,z+.182),(.329,19.382,.042),'Etched')
            m.box((x,0,z-.182),(.329,19.382,.042),'Baffle')
        railings(m,x,0.,1.036,19.31,14)
        for j in range(14):
            y=(j-7)*1.38
            z=.882 if j%2==0 else -1.166
            m.beam((x,y,z),(x,y+1.38,-z-.284),.143,.176,'Satin' if j%6==1 else 'Iron')
            if j%2==0:
                m.box((x,y,-.142),(.319,.242,2.269),'Petrol')
                m.box((0,y,-1.109),(3.232,.214,.219),'Slate')
            if j%4==0:
                m.box((x+side*.23,y,-.953),(.321,.477,.31),'Iron')
                m.box((x+side*.413,y,-.944),(.044,.311,.137),'Tube')
    for j in range(14):
        y=(j-6.5)*1.38
        m.box((0,y,.948),(2.99,1.368,.195),'Etched' if j%6 else 'Slate')
        m.box((0,y,-1.184),(2.99,1.351,.155),'Petrol')
        for d in both():
            m.box((d*1.709,y,.716),(.112,1.314,.379),'Safety' if j in (2,3,10,11) else 'Ceramic')
    for i in range(6):
        x=(i-2.5)*.491
        m.cyl((x,0,-.664),.184 if i>3 else .239,19.72,'Titan' if i%3 else 'Bonded',12,'Y')
        for j in range(6):m.cyl((x,(j-2.5)*3.1,-.664),.277,.111,'Iron',10,'Y')
    for i in range(3):
        x=-1.437+i*.096
        cable(m,[(x,-9.41,-1.34),(x,-5.,-1.81-i*.16),(x,0.,-1.312),(x,4.791,-1.954-i*.24),(x,9.5,-1.314)],.039,'Soot','Etched',7,7,4)
    a.part('CrossGallery',m,.013,1)
    m=Mesh()
    for j in range(22):
        y=(j-10.5)*.871
        m.box((0,y,-.134),(3.271,.855,.19),'Iron' if j%7 else 'Slate')
        m.box((-.418,y,-.03),(2.367,.814,.051),'Ceramic')
        m.box((-1.572,y,-.003),(.076,.861,.016),'Safety')
        m.box((1.459,y,-.044),(.201,.855,.052),'Safety' if j%2==0 else 'Petrol')
        if j%3==0:
            m.box((0.,y,-.419),(3.711,.191,.401),'Iron')
            for d in both():m.rod((.741,y,-1.61),(.37+1.368*d,y,-.339),.101,'Etched',10)
    for x in (-1.543,1.57):
        m.box((x,0,-.271),(.31,19.451,.414),'Iron')
        m.box((x-.157,0,-.273),(.03,19.451,.081),'Inconel')
    railings(m,1.527,0.,0.,19.277,16)
    for d in both():
        railings(m,-1.557,d*6.619,0.,5.806,6)
        for y in (1.091,2.131,4.431,7.381):
            m.box((-1.68,d*y,-.24),(.157,.53,.234),'Petrol')
            m.box((-1.767,d*y,-.214),(.049,.394,.121),'Tube')
    for j in range(3):
        m.cyl((.61*j-.841,0.,-.927),.184,19.77,'Iron' if j!=1 else 'Etched',12,'Y')
    a.part('Apron',m,.006,1)

def arms(a,d):
    # Two independent heads. The pistons slide into the fixed service cylinders.
    m=Mesh()
    for j in range(3):
        z=.584*(j-1)
        x=.223 if j==1 else .148
        m.cyl((x,3.656*d,z),.301 if j==1 else .187,6.21,'Inconel' if j==1 else 'Titan',22,'Y')
        m.cyl((x,.913*d,z),.381 if j==1 else .241,.521,'Etched',22,'Y')
        for k in range(5):
            m.cyl((x,d*(.896+.076*k),z),.397 if j==1 else .266,.043,'Petrol',20,'Y')
    for s in both():
        m.box((.226,d*3.421,.934*s),(.46,5.67,.144),'Iron')
        m.box((-.047,d*3.442,.937*s),(.091,5.666,.171),'Etched')
        for i in range(8):
            m.box((-.096,d*(i*.544+1.566),.937*s),(.037,.373,.097),'GripPaint' if i<4 else 'Satin')
    cap(m,(.0,.56*d,0),(.966,1.197,2.412),'Baffle',.187)
    cap(m,(-.471,.624*d,0),(.501,1.294,2.184),'FlightMetal',.241)
    cap(m,(-.694,.714*d,.083),(.237,1.186,1.521),'Bonded',.163)
    cap(m,(-.816,.694*d,.023),(.079,1.053,1.293),'Baffle',.093)
    for s in both():
        m.box((-.864,.682*d,.536*s),(.081,.839,.12),'Iron')
        for j in range(4):
            y=(.392+.199*j)*d
            m.box((-.911,y,.541*s),(.052,.138,.053),'Tube' if s<0 else 'Warning')
        m.cyl((-.52,.621*d,.887*s),.216,.561,'Petrol',24,'X')
        m.cyl((-.814,.621*d,.887*s),.192,.077,'Etched',24,'X')
        m.cyl((-.873,.621*d,.887*s),.127,.069,'CapSeal',24,'X')
        m.cyl((-.924,.621*d,.887*s),.061,.057,'Titan',8,'X')
        for j in range(4):
            y=(.212+.282*j)*d
            sockethead(m,(-.744,y,.796*s),.031,'Iron')
    for j in range(4):
        y=d*(.366+.207*j)
        m.box((-.888,y,-.319),(.099,.139,.131),'Etched')
    placard(m,6 if d<0 else 7,(-.872,.698*d,.081),.947)
    m.box((-.429,1.427*d,.02),(.388,.567,1.44),'Iron')
    for j in range(6):
        m.box((-.636,1.452*d,-.529+j*.227),(.083,.423,.163),'Safety' if j%3 else 'Petrol',rot(-.36*d,'X'))
    for k in range(3):
        xs=-.388-.192*k
        cable(m,[(xs,1.026*d,-.331),(xs,1.626*d,-.79),(xs-.2,1.934*d,-1.136-.086*k),
            (xs-.18,2.731*d,-1.274-.127*k),(xs,3.628*d,-.914),(xs+.013,3.987*d,-.187)],
            .067 if k==0 else .041,'Soot' if k!=1 else 'GripPaint','Titan',6,10,5)
        m.cyl((xs,3.987*d,-.048),.091,.423,'Petrol',18)
    for s in both():
        m.box((-.211,3.88*d,.0),(.297,.291,1.958),'Etched')
        m.rod((-.311,3.943*d,.119),(-.093,1.473*d,.931*s),.068,'Iron',10)
        m.rod((-.311,3.943*d,.119),(-.093,5.943*d,.931*s),.068,'Iron',10)
    n='FeedHead_'+('L' if d>0 else 'R')
    from launch_fittings import fit_head
    fit_head(m,d)
    a.part(n,m,.007,1)
    m=Mesh()
    for j in range(3):
        z=.584*(j-1)
        x=.223 if j==1 else .148
        m.cyl((x,2.628*d,z),.438 if j==1 else .274,5.256,'Petrol',22,'Y')
        for v in (.14,.353,.88,2.11,4.94):
            m.cyl((x,d*v,z),.464 if j==1 else .297,.157,'Iron' if v!=.353 else 'GripPaint',18,'Y')
    for s in both():
        m.box((.179,2.718*d,1.177*s),(1.316,5.512,.367),'Iron')
        m.box((-.512,2.718*d,1.177*s),(.189,5.512,.122),'Carmine')
    for j in range(4):
        y=d*(.566+1.369*j)
        cap(m,(.163,y,0),(1.671,.381,3.227),'Slate',.189)
        for s in both():
            m.cyl((.046,y,1.356*s),.201,1.737,'Etched',14,'X')
            m.cyl((-.89,y,1.356*s),.109,.177,'Baffle',8,'X')
        m.box((-.713,y,.169),(.149,.329,1.827),'Iron')
        m.box((-.798,y,.817),(.063,.316,.273),'Tube' if j==0 else 'Carmine')
    m.box((2.31,2.617*d,-.437),(3.671,.739,.961),'Petrol')
    for s in both():
        m.beam((.55,.307*d,.974*s),(3.921,2.353*d,.397*s),.234,.244,'Etched')
    a.part(n+'_Sleeve',m,.01,1)
    y=d*(1.606 if d>0 else 2.036)
    emit(a,n,tr((7.82,y,1.327)),zone='Launch')
    emit(a,n+'_Sleeve',tr((7.82,y+4.138*d,1.327)),zone='Launch')

def gantry(a):
    bridge(a)
    for base in (True,False):
        m=Mesh()
        lattice(m,16.,(1.611,1.361),base)
        a.part('QuayBase' if base else 'QuayFrame',m,.014,1)
    for d in both():
        arms(a,d)
        y=9.53*d-1.374
        x=11.87+.39*d
        for j in range(8 if d>0 else 5):
            emit(a,'QuayBase' if j==0 else 'QuayFrame',tr((x,y,-6.+16.*j)),f'Mast_{d}_{j}',zone='Launch')
    for j,z in enumerate((-4.71,8.43,61.98)):
        emit(a,'CrossGallery',tf((11.87,-1.374,z),rz=-.041),f'DepartureDeck_{j}',zone='Launch')
    emit(a,'Apron',tr((8.077,-1.374,-.774)),zone='Launch')

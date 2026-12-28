"""A real flower in 07B's service pocket. One outer corolla leaf can detach."""
from passengerkit import *
from ride_spec import FLOWER,NEIGHBOUR
palette('WineVelvet','a50b14',.01,.6,0.,shader='Scarlet',scalar={'Open':.84})
palette('RedVelvet','ce1820',.01,.57,0.,shader='Scarlet',scalar={'Open':1.})
palette('RoseHearts','701219',.0,.59,0.,shader='Scarlet',scalar={'Open':.583})
palette('WetLeaf','303e21',.02,.611,ice=0.,wear=.171)
palette('LeafRib','677030',.02,.532,ice=0.,wear=.09)
palette('Bryony','55502d',.07,.546,ice=0.,wear=.112)
palette('RosaryPin','b9a572',.821,.314,ice=0.,wear=.061)

def sheet(m,fn,w,h,mat):
    vs=[];faces=[];uv=[]
    for i in range(h+1):
        for j in range(w+1):
            vs.append(fn(2.*j/w-1.,i/h))
            n=i*(w+1)+j
            if not (i and j):continue
            face=(n-w-2,n-w-1,n,n-1)
            faces.append(face)
            uv.append([((k%(w+1))/w,(k//(w+1))/h) for k in face])
    m.add(vs,faces,mat,uv,True)

def lamina(m,phase,width,length,opening,mat):
    # A cupped blade with two rolled corners and a slightly split distal edge.
    def point(u,v):
        v0=v
        crimp=.037*sin(3.1*u+phase)+.021*cos(7.4*u-phase*1.1)+.011*sin(17.3*u+phase)
        crease=exp(-((u-.22*sin(phase*1.37))/.113)**2)
        v*=1.+(crimp-.065*crease-.087*u**4)*v**5
        w=width*(.124+.912*max(.0,sin(v*.724*pi))**.791)
        aft=.214*(u+.207*cos(phase))**2*min(1.,v*2.)
        cupping=.314*v+.233*sin(v*pi*.791)+opening*v**2.81
        kink=.127*sin(phase+u*2.4)*v*v
        ridge=.034*sin(7.62*u+phase+v)*v**3+.024*cos(15.1*u-1.44*v)*v*v
        x=length*(cupping-aft+kink+ridge)
        y=w*(u+.134*sin(phase)*v*v)
        z=length*(v-.228*v**5*opening-.082*sin(3.*u+phase)*v**3+.112*(1.-u*u)*v**2+.043*cos(phase)*u)
        return (x,y,z)
    sheet(m,point,20,17,mat)

def bracts(m):
    for j,al in enumerate(angles(5,.231)):
        with m.at(rot(al)):
            def pointed(u,v):
                return (.003+.042*v**1.41,.0071*u*(.3+sin(v*pi)**.89)*(1.-v**3),.014*v-.035*v**4-.002*u*u)
            sheet(m,pointed,7,12,'WetLeaf')
            m.tube([pointed(0,k/10.) for k in range(11)],.00076,'LeafRib',6)

def bud(a):
    m=Mesh();loose=Mesh()
    rng=random.Random(30187)
    axis=tf(ZERO,rx=-.622,ry=.643,rz=.245)
    # Irregular phyllotaxis, tight central knot and a curled outer lip.
    layout=[(5,.0358,.064,.436,.003,'RedVelvet'),(7,.0328,.069,.266,.012,'RedVelvet'),
        (6,.0287,.063,.149,.019,'WineVelvet'),(6,.023,.058,.048,.026,'RedVelvet'),
        (5,.0177,.048,-.082,.034,'WineVelvet'),(4,.014,.039,-.129,.042,'RoseHearts'),
        (4,.0097,.029,-.197,.05,'WineVelvet'),(3,.006,.019,-.269,.058,'RoseHearts')]
    for i,(n,w,h,c,z,mat) in enumerate(layout):
        for j,angle in enumerate(angles(n,i*2.39996+.044)):
            blade=loose if (i,j)==(0,0) else m
            theta=angle+.061*sin(i+j*3.71)
            with blade.at(axis@rot(theta)@tf((.0027,.0,z),rx=.191+.067*sin(j*1.679),ry=-.047*i)):
                lamina(blade,i*2.174+j*1.68,w*rng.uniform(.971,1.059),h*rng.uniform(.957,1.047),c,mat)
    with m.at(axis):
        bracts(m)
        m.ball((0,0,-.001),(.009,.0095,.016),'WetLeaf',18,11)
        m.ball((.001,.001,.066),(.0039,.004,.013),'RoseHearts',21,11)
    a.one('WindowRose',m,tr(FLOWER),sockets={'Bud':ZERO},collide=False)
    a.one('LoosePetal',loose,tr(FLOWER),movable=True,collide=False,
          sockets={'Blade':(.045,.026,.019)})

def leaflet(m,root,tip,width,spin):
    delta=V(tip)-V(root)
    with m.at(frame(root,delta)@rot(spin,'X')):
        def point(u,t):
            v=max(.0001,sin(t*pi))**.772
            barb=.91+.14*sin(t*27.*pi+u*1.48)
            return (t*delta.length-.0017*u*u,v*width*u*barb,.0072*v*(1.-u*u)-.008*t*t+.0013*sin(6.*u+13.*t))
        sheet(m,point,6,32,'WetLeaf')
        sheet(m,lambda u,t:point(-u,t),6,32,'WetLeaf')
        m.tube([point(0,k/16.) for k in range(17)],.00065,'LeafRib',6)
        for d in both():
            for j in range(6):
                v=.041+.124*j
                m.rod(point(0,v),point(d*.831,v+.137),.00029,'LeafRib',5)

def keepsake(a):
    m=Mesh()
    stem=[(.614,-.877,.812),(.625,-.874,.934),(.613,-.881,1.061),(.609,-.868,1.153),
          (.617,-.851,1.244),(.617,-.841,1.273),FLOWER]
    m.tube(spline(stem,5),.00361,'WetLeaf',12)
    for i,(leaf,tip,w,spin) in enumerate([(stem[2],(.631,-.783,1.125),.023,.417),(stem[2],(.576,-.953,1.095),.021,-.43),
              (stem[3],(.646,-.982,1.186),.028,-.184),(stem[3],(.637,-.796,1.242),.022,.736),
              ((.613,-.86,1.204),(.54,-.889,1.231),.016,-.76)]):
        leaflet(m,leaf,tip,w,spin)
    with m.at(tf((NEIGHBOUR[0]+.422,-.875,.862),ry=.072)):
        m.chamfer((-.061,0.,.0),(.086,.327,.284),.017,'Petrol')
        cushion(m,(0.,0.,0.),(.045,.157,.158),'StrapDark',.484,38,21,.0021,seam='Backpad')
        cushion(m,(.013,0.,.144),(.031,.126,.017),'UpholsterySide',.591,24,14,.001)
        m.box((.048,0.,.117),(.014,.284,.022),'Backpad')
        m.box((.051,0.,-.121),(.014,.282,.022),'HarnessBand')
        for s in both():
            stitch(m,(.052,s*.119,-.11),(.052,s*.119,.104),'Twine',.001,23)
            m.cyl((.053,s*.12,.123),.007,.009,'RosaryPin',13,'X')
            m.box((.049,s*.134,-.007),(.023,.017,.24),'CapSeal')
        with m.at(rot(pi)):
            m.box((-.056,0.,.012),(.01,.198,.065),'SuitTape')
            decal(m,14,(-.063,0.,.012),.183)
    a.one('Pocket_07B',m,bevel=.00078,segments=1,collide=False)
    bud(a)

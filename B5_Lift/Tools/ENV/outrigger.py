"""Outside details of B4. All solid parts are in car coordinates, in metres."""
from flightkit import *

def apron_paint():
    palette('Porcelain','b6b4a8',.241,.498,wear=.597)
    palette('Forecourt','69655c',.24,.598,wear=.621)
    palette('Spine','8d918d',.47,.391,wear=.731)
    palette('SignalGold','e89136',.19,.47,wear=.617)
    palette('GateMark','ffffff',.0,.35,.594,'T_LFT_Boarding_Panel.png')
def casing(a):
    apron_paint()
    m=Mesh()
    # Pressure door and raised service frame. The bay remains open all the way
    # to the two leaves. Nothing on this mesh narrows the playable entrance.
    frame8(m,-5.36,0.,1.824,3.37,3.694,.361,.137,'Recess',.57,.56)
    frame8(m,-5.556,0.,1.824,3.46,3.772,.081,.069,'Spine',.57,.56)
    frame8(m,-5.58,0.,1.824,3.69,3.99,.13,.041,'Inconel',.57,.56)
    for d in both():
        m.box((-5.561,d*1.683,1.93),(.081,.072,2.168),'Iron')
        for j in range(4):
            m.box((-5.606,d*1.683,1.182+.516*j),(.027,.031,.416),'Tube')
        m.cyl((-5.43,d*1.958,2.155),.081,5.923,'Spine',16)
        # One vertical process tank per corner. Straps and conduit returns
        # interrupt the old uninterrupted, rectangular black outline.
        with m.at(tr((-4.13,5.681*d,2.51))):
            for x,y,r,mat in ((-.772,-.093,.447,'Spine'),(-.193,.358,.264,'Porcelain')):
                with m.at(tr((x,y*d,0.))):
                    m.lathe([(.045,-3.47),(.64*r,-3.36),(.921*r,-3.231),(r,-3.063),(r,2.81),(.96*r,3.036),(.74*r,3.29),(.276*r,3.461),(.018,3.49)],mat,24,closed=False)
                    for z in (-2.872,-2.516,-.693,.673,2.549,2.861):
                        m.cyl((0,0,z),r+.031,.128,'Iron',24)
                        m.cyl((0,0,z+.069),r+.041,.036,'Titan',24)
                    m.cyl((0,0,-1.76),r+.017,.237,'SignalGold',24)
            for z in (-2.76,-.692,.672,2.591):
                cap(m,(-.564,.051*d,z),(1.449,1.541,.194),'Etched',.21)
                m.box((-1.317,.14*d,z),(.055,.61,.104),'Tube' if z>2. or z<-2. else 'Carmine')
        for j in range(4):
            x=-5.53-.033*(j%2)
            y=(2.189+.114*j)*d
            m.cyl((x,y,2.392),.045,5.982,'Inconel' if j<2 else 'Satin',12)
            for z in (.043,1.145,2.532,3.776,4.477):
                m.cyl((x,y,z),.064,.079,'Petrol',12)
        for j in range(2):
            for level in range(2):
                y=(3.154+j*1.178)*d
                z=1.093+level*3.069
                cap(m,(-5.408,y,z),(.139,1.098,2.914),'Spine' if (level+j)%2 else 'Porcelain',.16)
                frame8(m,-5.472,y,z,1.057,2.828,.087,.038,'Titan',.18,.18)
                ventZ=z+(.441 if level==1 else -.435)
                cap(m,(-5.487,y,ventZ),(.035,.881,1.721),'Petrol',.078)
                for i in range(12):
                    m.box((-5.54,y,ventZ+(i-5.5)*.134),(.095,.766,.063),'Etched',rot(.31,'Y'))
                for j0 in both():
                    for k in both():
                        m.cyl((-5.497,y+j0*.392,z+k*1.247),.038,.043,'Iron',9,'X')
                m.box((-5.506,y,z-.585*(1 if level else -1)),(.04,.791,.184),'Carmine' if j else 'GripPaint')
                if j:placard(m,6,(-5.515,y,z-.911*(1 if level else -1)),.57,'X',1,.26)
        for z in (-.831,5.853):
            cap(m,(-5.033,3.59*d,z),(.969,4.32,.414),'Petrol',.14)
            m.box((-5.544,3.69*d,z),(.11,3.67,.211),'Etched')
            for j in range(3):
                m.box((-5.619,(2.733+j*1.167)*d,z),(.061,.763,.067),'WhiteTube')
        for j in range(2):
            p=(-5.683,5.782*d,-.612+6.189*j)
            m.cyl(p,.192,.217,'Recess',16,'X')
            m.cyl((p[0]-.125,p[1],p[2]),.114,.101,'Warning',16,'X')
    cap(m,(-5.445,0.,4.843),(.211,3.754,1.739),'Iron',.239)
    cap(m,(-5.579,0.,4.743),(.094,3.52,1.011),'Recess',.121)
    m.card((-5.638,0,4.74),(0,-3.376,0),(0,0,.844),'GateMark',(.0003,.8758,.2497,.9992))
    for j in range(11):
        m.box((-5.52,(j-5)*.291,5.531),(.266,.227,.136),'Satin')
    # Two radiators on the roof with four curved returns, perimeter tube
    # manifolds, removable thermal blankets and hoist lugs. Expose both fans.
    for d in both():
        for i in both():
            x=-.52+i*3.056
            for j in range(3):
                dx=(j-1)*.119
                m.cyl((x+dx,3.639*d,7.379),.05,4.39,'Inconel' if j==2 else 'Satin',12,'Y')
            for j in range(6):
                m.box((x,d*(1.737+.746*j),7.369),(.472,.081,.268),'Iron')
        for j in range(4):
            y=(1.459+j*1.307)*d
            for i in both():
                for k in range(2):
                    x=-.52+i*(.786+1.312*k)
                    m.chamfer((x,y,7.279),(1.242,1.081,.177),.117,'Spine' if k==0 else 'Porcelain')
                    m.chamfer((x,y,7.379),(1.097,.876,.063),.073,'Iron')
                    for l in range(7):
                        m.box((x,y+.115*(l-3),7.43),(1.022,.057,.118),'Satin' if (j+k)%3 else 'Titan',rot(-.31,'X'))
                    m.box((x-.488*i,y,7.474),(.056,.873,.083),'Forecourt')
            m.cyl((-.52,y,7.418),.088,1.281,'Inconel',12,'Y')
        with m.at(tr((-.521,d*5.828,7.074))):
            m.cyl((0.,0.,0.),.237,5.947,'Spine',20,'X')
            for j in range(9):
                m.cyl((.68*(j-4),0.,0.),.273,.063,'Iron',16,'X')
            for j in both():
                m.box((j*2.683,0.,.251),(.518,.267,.176),'SignalGold')
                m.box((j*2.683,0.,.377),(.338,.148,.073),'WhiteTube')
        for i in both():
            x=-3.684 if i<0 else 2.391
            y=2.247*d
            with m.at(tr((x,y,-2.781))):
                m.lathe([(.136,.439),(.303,.411),(.294,.279),(.244,.194),(.268,.072),(.327,-.138),(.293,-.152),(.176,.069)],'Titan',24)
                m.ring((0,0,-.137),.313,.341,.043,'Inconel',24)
                m.ring((0,0,-.141),.207,.254,.032,'Tube',24)
    a.one('OuterSkin',m,bevel=.009,segments=1,shade=True,collide=False)

def impellers(a):
    # Four pressure vents in the belly. Mesh UVs carry axial travel and width.
    # Turbulence and lifetime are driven by the same clock as the guide shoes.
    palette('BrakeWash','ffdcb2',0,.41,1.,shader='Blowdown',maps={'Mist':'T_SH_Field.png'})
    m=Mesh()
    for i in both():
        for side in both():
            x=-3.684 if i<0 else 2.391
            y=side*2.247
            for k in range(3):
                q=k*pi/3
                pts=[];faces=[];uv=[]
                for j in range(31):
                    t=j/30.
                    width=.382+3.71*t
                    pts.extend([(x+cos(q)*width*d+i*.69*t*t,y+sin(q)*width*d+side*2.39*t*t,-2.892-34.1*t) for d in both()])
                    if j:
                        n=2*j
                        faces.append((n-2,n,n+1,n-1))
                        uv.append([((j-1)/30.,0.),(t,0.),(t,1.),((j-1)/30.,1.)])
                m.add(pts,faces,'BrakeWash',uv,True)
    a.one('PurgeJets',m,shade=False,collide=False)

def caisson(a):
    from pilgrim import emit
    # Transfer head on the stepped concrete footing at -7.565.
    m=Mesh()
    for d in both():
        for row in range(2):
            x=4.+(9.83+row*4.38)*d
            for j in range(5):
                y=(j-2)*7.741
                m.chamfer((x,y,-7.476),(4.214,7.631,.137),.296,'Forecourt' if (j+row)%3 else 'Ceramic')
                for i in both():
                    m.box((x+1.96*i,y,-7.394),(.089,7.56,.036),'Porcelain')
                    m.box((x,y+3.51*i,-7.391),(3.94,.149,.039),'SignalGold')
                for k in range(3):
                    m.box((x+.469*(k-1),y,-7.41),(.278,6.923,.041),'Iron')
        for t in range(2):
            y=(14.63+3.01*t)*d
            for j in range(9):
                x=-11.31+3.684*j
                m.chamfer((x,y,-7.461),(3.53,2.903,.176),.249,'Etched' if j%3 else 'Iron')
                for l in range(4):m.box((x+.777*(l-1.5),y,-7.3),(.641,2.668,.154),'Spine')
        # Armoured power ducts, perimeter guards, maintenance trucks.
        for k in range(5):
            m.cyl((4.,(17.87+.479*k)*d,-6.822),.218,32.194,'Inconel' if k%2 else 'Spine',14,'X')
        for j in range(10):
            x=-11.73+3.51*j
            m.box((x,18.79*d,-6.81),(.271,2.74,.671),'Iron')
            m.box((x,18.79*d,-6.448),(.141,1.47,.086),'Tube')
        for k in range(3):
            x=-7.31+7.061*k
            y=13.16*d
            m.chamfer((x,y,-6.28),(5.389,2.611,2.377),.247,'Slate')
            for i in range(12):
                m.box((x-.438*(i-5.5),y,-5.029),(.383,2.314,.14),'Satin' if k%2 else 'Iron')
            m.box((x-1.93,y,-4.911),(.476,2.419,.166),'SignalGold')
        for j in range(19):
            ang=(j-9)*.141
            x=9.53*sin(ang)
            y=d*9.53*cos(ang)
            with m.at(tf((x,y,-7.438),rz=-ang*d)):
                m.box(ZERO,(1.104,.416,.104),'SignalGold')
                if j%2==0:m.box((0,.497*d,.079),(.483,.217,.113),'WhiteTube')
        for i in both():
            x=4.+i*17.32
            m.cyl((x,15.243*d,-5.996),1.941,3.211,'Spine',32)
            m.cyl((x,15.243*d,-4.316),1.726,.267,'Iron',32)
            m.ring((x,15.243*d,-4.153),1.168,1.468,.137,'GripPaint',32)
            m.cyl((x,15.243*d,-4.067),.527,.259,'Titan',24)
    m.ring((0,0,-7.495),7.583,8.342,.146,'Spine',64)
    m.ring((0,0,-7.456),6.983,7.566,.134,'Recess',64)
    for y in range(-6,7):
        m.box((0,y,-7.483),(2.*sqrt(46.-y*y),.874,.137),'Petrol')
    a.part('GantryWorks',m,.016,1)
    emit(a,'GantryWorks')

def dress(a):
    apron_paint();caisson(a)

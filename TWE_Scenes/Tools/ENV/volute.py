"""ICE-08 | sixteen radial compressor sectors under a wind-packed shoulder.
Use the same meshes at the surface of COR-08.
"""
from surface import *
from mathutils import noise
ENGINE=(412.,46.,-4.)
NOZZLE=164.4
def thrust_bearing(a):
    palette('VaneSkin','65707e',.577,.521,ice=.537,wear=.931)
    palette('FlangeLip','92959a',.517,.462,ice=.89,wear=.897)
    palette('Mica','334051',.554,.441,ice=.323,wear=.822)
    palette('IceLine','bbcad9',.091,.39,1.69)
    palette('BlueFire','7ec3ff',0.,.24,2.44)
    m=Mesh()
    # Concentric terraced piers, steps down to the rock apron.
    for bottom,top,h0,h1,c in [
        (173.,143.,-6.,22.,'Graphite'),(141.,119.,21.8,35.,'Mica'),
        (112.,86.,35.,56.,'Steel'),(82.,73.,55.,68.,'Lead'),
        (74.,49.,68.,94.,'Mica'),(48.,43.,90.,107.,'Graphite'),
        (47.,68.,103.,117.5,'Jet'),(67.9,59.,117.41,127.,'VaneSkin'),
        (41.,35.,125.,141.,'Navy'),(36.,31.,139.,150.,'Mica'),
        (30.,26.,149.,160.,'Steel'),(26.1,20.3,157.,163.,'Jet')]:
        m.cyl((0,0,(h0+h1)/2),bottom,h1-h0,c,96,'Z',top)
    for r,h,t,c in ((145.,21.,1.1,'FlangeLip'),(127.,26.,2.,'VaneSkin'),(124.,33.,.7,'IcePaint'),
        (119.,35.,.42,'Mica'),(86.,56.,1.6,'FlangeLip'),(84.,58.,.39,'Lead'),(74.,66.,2.3,'Mica'),
        (69.,77.,1.,'VaneSkin'),(54.,92.,1.26,'Steel'),(52.,94.,.437,'FlangeLip'),(48.5,103.,.89,'Lead'),
        (56.,107.,.73,'FlangeLip'),(62.,111.,1.33,'Mill'),(68.,119.,.91,'Graphite'),
        (69.,121.,1.45,'Mica'),(66.,126.,.82,'FlangeLip'),(55.,128.,1.79,'Steel'),
        (46.,132.,.93,'Mica'),(39.,139.,1.,'VaneSkin'),(40.,143.,.65,'IcePaint'),
        (34.,151.,1.618,'Steel'),(29.,155.,1.9,'Jet'),(29.6,158.,.47,'RimeMetal'),
        (24.,160.,.4,'BlueFire'),(19.7,164.,1.443,'Steel'),(15.4,164.5,.668,'BlueFire')):
        m.ring((0.,0.,h),max(1.,r-10.),r,t,c,96)
    m.cyl((0,0,164.1),14.4,.42,'BlueFire',72)
    a.part('Stack',m)
    a.instance('Stack',tr(ENGINE),'Engine')
    # Thin crenellated rings. The top vanes carry light in the gaps.
    m=Mesh()
    for i in range(6):
        with m.at(rot((i-2.5)*tau/96)):
            for j,(r,z,w,h,deep) in enumerate(((145.,19.35,8.,2.47,10.),(121.,31.,6.94,4.63,7.),(84.,56.8,4.34,5.4,6.1),(55.,89.6,3.05,4.422,5.73),(52.,103.7,2.953,5.87,10.),(66.,119.7,3.688,9.3,11.46),(43.1,131.,2.961,7.481,11.),(37.,141.,2.304,7.,9.68),(27.98,155.,1.47,9.227,4.411))):
                m.box((r,0.,z),(deep,w,h),'VaneSkin' if (i+j)%3 else 'Mica',rot(.18 if j<4 else -.22 if j==4 else .177,'Y'))
                m.box((r+deep*.46,.0,z),(.827,w*.762,h*.72),'Jet')
                for k in range(3):
                    m.box((r+deep*.51,w*(k-1)*.23,z),(.522,w*.064,h*.681),'FlangeLip' if k==1 else 'Steel')
                if (i+j*3)%7==0:
                    m.box((r+deep*.57,.017,z-.476*h),(.291,w*.636,.141),'Warm' if (i+j)%2 else 'IceLine')
                m.box((r+deep*.269,.013,z+h*.509),(deep*.51,w*.96,.132),'FlangeLip')
            for j in range(4):
                m.box((36.+j*6.43,0.,129.51),(5.931,2.268+j*.431,1.472),'Mill' if (j+i)%3 else 'Steel')
            m.beam((37.93,.0,135.),(27.41,.0,161.),1.528,1.421,'RimeMetal' if i%2 else 'VaneSkin')
            m.beam((32.73,0.,150.),(15.7,0.,164.71),.876,.859,'Steel')
            m.rod((18.41,.0,161.),(18.77,.0,165.17),.321,'BlueFire',8)
            if i%3==0:
                top=166.27+4.35*(i==3)
                m.cyl((31.,0.,154.),.268,17.,'Steel',8)
                m.cyl((31.,0.,162.),.091,(top-162.)*2.,'Mill',6)
                m.cyl((31.,0.,top),.148,.442,'Marker',8)
            # Sloped feed manifolds at the lower terraces.
            for j in range(3):
                m.rod((165.,-2.75+j*2.75,15.75),(114.,-1.811+j*1.811,37.8),.691,'RimeMetal',8)
                m.rod((109.,-1.731+j*1.731,42.),(82.,-1.328+j*1.328,65.1),.844,'Lead',8)
                m.rod((73.,-1.148+j*1.148,70.8),(49.81,-.962+j*.962,99.519),.483,'Nickel',8)
    for i,t in enumerate((-pi/23,pi/23)):
        with m.at(rot(t)):
            m.beam((47.2,0,99.336),(73.,0.,125.),1.45,2.46,'Steel')
            m.beam((59.7,0,117.),(71.7,0.,125.),2.7,3.1,'RimeMetal')
            m.box((71.7,0.,125.79),(6.7,4.881,1.964),'Mica')
            m.box((71.78,0.,126.881),(6.8,4.863,.27),'IcePaint')
            for j in range(11):
                h=113.+j*1.126
                m.box((57.461+j*1.237,0.,h),(.542,3.331,.878),'VaneSkin')
            m.cyl((72.9,0.,129.),.129,5.1,'Alloy',8)
            m.cyl((72.9,0.,131.79),.217,.487,'Marker',8)
    a.part('Fins',m)
    for i,t in enumerate(angles(16)):a.instance('Fins',tf(ENGINE,rz=t),f'Portion_{i:02d}')

def foundations(a):
    # Radial cooling tunnels break the slope. They meet corresponding ribs on the stack.
    m=Mesh()
    for k in range(2):
        sign=(-1.,1.)[k]
        with m.at(rot(sign*.09817477)):
            for j,(x1,z1,x2,z2,w) in enumerate(((211.,-2.,136.,29.,13.41),(133.,27.14,83.,62.,11.41),(79.,61.,49.,95.,7.22))):
                m.beam((x1,0,z1),(x2,0.,z2),4.71,w,'Mica')
                m.beam((x1+.019,0.,z1+2.3),(x2,0.,z2+2.3),.765,w*.913,'RimeMetal')
                for i in range(9):
                    t=(i+.5)/9
                    x=x1*(1.-t)+x2*t
                    z=z1*(1.-t)+z2*t
                    tilt=atan2(z2-z1,x1-x2)
                    with m.at(tf((x,0,z+3.5),ry=tilt)):
                        span=(x1-x2)/8.51
                        m.box((0,0,.0),(span,w*.873,1.39),'VaneSkin')
                        for g in both():
                            m.box((.0,w*.389*g,1.06),(span*1.003,.943,.659),'IcePaint')
                            m.box((.0,w*.329*g,.741),(span*.473,.191,.201),'IceLine' if (i+j)%4==0 else 'FlangeLip')
                        for f in range(5):
                            m.box(((f-2)*span/5.,0,.893),(span*.123,w*.603,.261),'Mill')
                for g in both():
                    m.beam((x1+1.,w*g*.47,z1),(x2+.32,w*g*.48,z2+3.),3.21,1.566,'Steel')
                    m.rod((x1+2.,w*g*.57,z1),(x2+.66,w*g*.57,z2+2.),.599,'FlangeLip',9)
            m.chamfer((141.,0.,19.512),(23.23,17.142,9.473),1.914,'Mica')
            m.chamfer((142.,0.,24.421),(22.92,16.883,1.62),1.929,'IcePaint')
            m.box((151.711,0,21.577),(2.935,13.68,3.142),'Jet')
            for i in range(11):
                m.box((153.437,(i-5)*1.247,21.811),(.858,.491,2.922),'RimeMetal')
                if i%3:m.box((153.597,(i-5)*1.247,19.846),(.891,.735,.143),'Warm')
    a.part('Inlets',m)
    for i,t in enumerate(angles(16)):
        a.instance('Inlets',tf(ENGINE,rz=t),f'Cooler_{i:02d}')
    # Snow follows the relief of the installation. Boundary points are periodic.
    m=Mesh()
    nx,ny=640,104
    vertices=[];faces=[]
    for j in range(ny+1):
        v=j/ny
        r=51.+v*196.
        for i in range(nx):
            theta=tau*i/nx
            x,y,z=circle(r,theta,0.)
            p=V((x*.038,y*.038,4.783))
            channel=abs(cos(theta*16.))
            fn=noise.ridged_multi_fractal(p,.956,2.121,5,.97,1.887)
            sub=noise.fractal(p*4.,.86,2.16,3)
            gross=noise.noise(p*.592)
            h=91.*(1.-v)**1.886-7.862
            h+=(4.211*fn+1.141*sub+gross*7.614)*(.41+sin(pi*v))
            h-=7.32*(1.-smooth(.024,.864,channel))
            h+=smooth(.54,.85,channel)*2.417*sin(pi*v)
            h=min(h,98.1-76.*v)
            h-=(1.-smooth(0.,.146,v))*23.+33.*smooth(.89,.99,v)
            vertices.append((x,y,h))
            if j:
                l=(j-1)*nx+i;n=(j-1)*nx+(i+1)%nx
                faces.append((l,l+nx,n+nx,n))
    m.add(vertices,faces,'Schist',smooth=True)
    a.one('Firn',m,tr(ENGINE))
def smooth(a,b,x):
    x=max(0.,min(1.,(x-a)/(b-a)))
    return x*x*(3.-2.*x)
def shaft(a):
    palette('StormCrown','768cb9',0,.32,shader='Overcast',maps={'Lattice':'T_LFT_Cellular_Mask.png'},scalar={'Load':1.,'Density':.981})
    m=Mesh()
    m.box(ZERO,(724.,724.,252.),'StormCrown')
    m.f=[tuple(reversed(f)) for f in m.f]
    a.one('Vortex',m,tr((ENGINE[0],ENGINE[1],ENGINE[2]+242.)),shade=False)
    profile=[(10.071,0.),(11.142,2.774),(11.583,5.729),(11.19,9.513),(11.108,14.169),
             (11.214,20.),(12.41,26.),(12.862,35.),(13.813,44.),(14.296,56.),(15.53,69.),
             (16.731,88.),(18.772,109.),(19.633,129.),(22.31,157.),(24.182,188.),(27.82,221.),
             (32.614,276.),(38.6,341.),(45.419,431.),(49.39,539.)]
    p=(ENGINE[0],ENGINE[1],ENGINE[2]+NOZZLE)
    m=Mesh();m.lathe(profile,'Plume',96,closed=False)
    a.one('Stream',m,tr(p),shade=False)
    m=Mesh();m.lathe([(r*(2.13+1.791*smooth(0.,102.,h)),h) for r,h in profile],'Airglow',96,closed=False)
    a.one('Exhaust',m,tr(p),shade=False)
def engine(a):
    thrust_bearing(a)
    spire(a)
    foundations(a)
    shaft(a)
def spire(a):
    # Pressurised galleries, annexes and a pair of offset tower cranes.
    m=Mesh()
    rng=random.Random(941359)
    for i,t in enumerate((2.377,2.601,2.814,3.114,3.287,3.431,4.181,5.64,.413,1.16,1.34)):
        with m.at(rot(t)):
            r=52.14+(i%3)*4.019
            w=5.96+2.017*(i%2)
            h=rng.choice([5.17,6.23,13.68,16.26,11.31])
            m.chamfer((r,0,126.51+h*.5),(18.619,w,h),1.147,'VaneSkin' if i%4 else 'Lead')
            m.chamfer((r+.192,.07,126.58+h),(19.18,w+.39,.784),1.143,'FlangeLip')
            m.chamfer((r-2.927,.49,127.39+h),(7.47,4.481,1.756),.739,'Steel')
            m.chamfer((r-2.927,.49,128.319+h),(7.69,4.573,.391),.751,'IcePaint')
            m.chamfer((r+4.63,.0,127.471+h),(3.796,3.691,2.319),.373,'Mica')
            for j in range(max(1,int(h/2.46))):
                z=128.171+j*2.493
                m.box((r+9.572,0.,z),(.76,w*.886,.904),'Jet')
                m.box((r+9.851,0.,z-.581),(.76,w*.964,.367),'Steel')
                for k in range(6):
                    m.box((r+9.993,w*(k-2.5)*.137,z),(.169,.612,.467),rng.choice(['IceLine','Warm','Steel','Smoke','Storm']))
                for side in both():
                    m.box((r,side*w*.506,z),(15.927,.512,1.209),'Jet')
                    m.box((r,side*w*.553,z-.373),(13.711,.39,.278),'Nickel')
                    for k in range(6):
                        m.box((r+(k-2.5)*2.213,side*w*.553,z+.164),(1.718,.39,.436),rng.choice(['Smoke','Mill','Lead','Warm']))
            if i%3!=2:
                m.cyl((r+4.73,-.236,132.771+h),.156,9.37,'Mill',8)
                m.cyl((r+4.73,-.236,137.48+h),.231,.341,'Marker',8)
            for j in range(4):
                m.box((r-4.95+j*1.52,.313,128.941+h),(.911,3.679,1.37),'VaneSkin')
    for i,t in enumerate((2.376,2.863,4.564,.122)):
        with m.at(rot(t)@tr((48.,0,125.872))@rot(.79-.27*i)):
            m.cyl((0,0,11.544),1.57,23.059,'Steel',12)
            m.box((0.,0.,23.611),(4.7,4.42,3.974),'Mica')
            for side in both():
                for z in (24.41,27.669):m.rod((-10.,side*1.276,z),(32.467,side*1.276,z),.214,'RimeMetal',8)
                m.rod((0.,side*1.276,24.),(.08,side*1.276,37.3),.276,'Steel',8)
                for j in range(12):
                    x=-9.89+j*3.511
                    m.rod((x,side*1.276,24.39),(x+3.476,side*1.276,27.664),.173,'FlangeLip',8)
                    m.rod((x,side*1.276,27.664),(x+3.476,side*1.276,24.39),.136,'Steel',8)
                for x in (-10.,15.,30.):m.rod((.01,side*1.276,37.3),(x,side*1.276,27.7),.093,'Steel',6)
                m.rod((26.,side*.867,24.731),(26.,side*.867,15.219),.097,'Alloy',6)
            m.box((26.,0.,14.64),(2.618,3.183,1.884),'Oxide')
            m.box((-8.264,0.,23.731),(5.611,5.27,4.826),'Graphite')
            m.box((-8.264,0.,26.187),(5.872,5.324,.724),'FlangeLip')
            m.cyl((0.,0.,37.33),.301,.447,'Marker',8)
    # Stacked transport hatches close the gaps along the two-tier ring road.
    for i in range(32):
        with m.at(rot(i*tau/32)):
            x=104.92+rng.uniform(-3.4,3.4)
            h=46.36-(x-104.)*.793
            m.chamfer((x,0.,h),(13.674,11.602,9.7),1.323,'VaneSkin' if i%4 else 'Mica')
            m.chamfer((x,0.,h+5.036),(13.754,11.927,.952),1.134,'FlangeLip')
            m.box((x+6.897,.0,h),(.69,8.911,7.431),'Jet')
            for j in range(7):
                m.box((x+7.192,.0,h+(j-3)*.928),(.74,8.587,.637),'Steel' if j!=5 else 'VaneSkin')
                if j%2!=0:m.box((x+7.611,.0,h+(j-3)*.928+.344),(.134,6.29,.102),'IceLine')
            for d in both():
                m.rod((x+7.531,d*4.836,h+1.324),(x+18.826,d*5.179,h-8.571),.517,'Mill',8)
    a.one('Annex',m,tr(ENGINE))

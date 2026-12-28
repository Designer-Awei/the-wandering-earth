"""Wind slab, ice cut, elevated transfer works. Procedural site for ICE-08."""
from surface import *
from mathutils import noise

def strip(m,nx,ny,eval_cell,material,smooth):
    pts=[]
    for j in range(ny+1):
        pts.extend([eval_cell(i/nx,j/ny) for i in range(nx+1)])
    t=[]
    for j in range(ny):
        for i in range(nx):
            k=j*(nx+1)+i;t.append((k,k+1,k+nx+2,k+nx+1))
    m.add(pts,t,material,smooth=smooth)
def edge(a):
    # Ditch and windrows are sculpted strips layered on top of a continuous ice shelf.
    def shelf(u,v):
        x=(u-.5)*96.
        p=V((x*.157,v*3.7,12.9))
        b=noise.fractal(p,.88,2.12,5)
        c=noise.fractal(p*.31,.98,2.,4)
        drift=exp(-((v-.469)/.288)**2)*(.81+.47*c+.23*b)
        fragments=.091*noise.ridged_multi_fractal(p*2.1,.87,2.1,4,.9,1.56)
        y=v*8.4+9.81+.591*b+.397*c
        h=-.122+sin(v*pi)**.62*(drift+fragments)
        return x,y,h
    m=Mesh();strip(m,156,28,shelf,'Schist',True)
    a.part('DriftLip',m)
    for s in both():
        for i in range(-1,4):
            a.instance('DriftLip',tf((96*i,0,-.037),rz=0 if s>0 else pi)@Matrix.Diagonal((1,1,1+.16*sin(i*14+s),1)),f'Lip_{i}_{s}')
    def swale(u,v):
        x=(u-.5)*140.
        y=31+v*79
        p=V((.035*x,.041*y,7.6))
        y+=noise.noise(p*1.3)*5.
        mass=4.6+11.7*noise.ridged_multi_fractal(p,.971,2.195,6,1.14,1.961)+3.71*noise.noise(p)
        h=-.751+mass*max(0.,sin(pi*v))**1.196+.91*noise.noise(p*6.2)
        return x,y,h
    m=Mesh();strip(m,156,103,swale,'Schist',True)
    a.part('Moraine',m)
    for s in both():
        for i in range(-2,4):
            a.instance('Moraine',tf((i*135,s*(4+6*sin(i*7+s)),-1.06),rz=0 if s>0 else pi)@Matrix.Diagonal((1,1,.37+.34*abs(sin(i*4.+s)),1)),f'Cut_{i}_{s}')
    m=Mesh()
    rng=random.Random(190)
    for j in range(525):
        x=rng.uniform(-22,22); y=rng.uniform(8.11,13.95)
        rad=rng.uniform(.031,.181)*(y-7.91)/5.39
        with m.at(tf((x,y,-.031),rng.uniform(-.32,.26),rng.uniform(-.551,.319),rng.random()*tau)):
            m.chamfer(ZERO,(rad*2.48,rad*1.14,rad*.91),rad*.33,'Snow' if j%4 else 'Polar')
    a.part('Granite',m)
    for s in both():
        for i in range(-1,4): a.instance('Granite',tf((43*i,0,0),rz=pi if s<0 else 0),f'Grit_{i}_{s}')
def lift(a):
    m=Mesh()
    # Lattice pylons, not generic occupied floors. Catwalk at a legible maintenance scale.
    for sx in both():
        for sy in both():
            x,y=sx*3.14,sy*3.281
            m.chamfer((x,y,2.87),(2.631,2.634,8.141),.351,'Concrete')
            m.chamfer((x,y,7.051),(2.017,2.136,.364),.221,'Mill')
            m.box((x,y,23.741),(.657,.768,33.776),'Steel')
            m.box((x+.423*sx,y,23.759),(.187,.984,33.441),'RimeMetal')
            for j in range(6):
                z=7.26+5.43*j
                m.beam((x,y,z),(-x,y,z+5.42),.341,.259,'Graphite')
                m.beam((x,y,z),(x,-y,z+5.42),.189,.163,'Mill')
                m.box((x,y,z+.272),(1.052,1.059,.785),'Ash')
                for k in range(2):m.box((x+.526*sx,y,z+.149+k*.196),(.079,.933,.079),'Nickel')
            m.cyl((x-sx*.689,y-sy*.17,23.671),.174,33.39,'Steel',12)
            for j in range(18):
                m.cyl((x-sx*.689,y-sy*.17,7.774+j*1.754),.196,.158,'Mill',12)
            # Cable conduit clamps.
            m.rod((x,y,36.491),(x*.667,y*1.829,42.6),.207,'Graphite')
            for j in range(4):
                m.cyl((x+sx*.256,y+sy*.581,38.13+j*.233),.137,.217,'Nickel',12)
        m.box((sx*1.816,.421,27.791),(.073,.162,18.768),'Ochre')
    for j in range(7):
        z=7.23+j*5.43
        for s in both():
            m.box((0,s*3.28,z),(6.32,.397,.359),'Steel')
            m.box((s*3.14,0,z),(.368,6.56,.296),'Graphite')
        if j%2==1:
            m.box((0,0,z+.318),(8.515,8.694,.332),'Mill')
            for k in range(13):
                y=k*.646-3.861
                for s in both():
                    m.box((4.163*s,y,z+.986),(.043,.056,1.057),'Graphite')
                    m.box((y,4.217*s,z+.986),(.051,.057,1.057),'Graphite')
            for s in both():
                for k in (.95,1.44):
                    m.box((s*4.163,0,z+k),(.058,8.451,.057),'Alloy')
                    m.box((0,s*4.217,z+k),(8.351,.058,.057),'Alloy')
                m.box((s*4.02,0,z+.13),(.178,2.071,.111),'Warm')
    # Balancing head, hoist room, antenna truss and service runs.
    m.chamfer((0,0,39.956),(9.32,13.111,1.711),.421,'Graphite')
    m.chamfer((0,0,42.079),(8.66,10.941,2.779),.431,'Mill')
    for s in both():
        for i in range(12):
            m.box((s*4.356,-4.759+i*.865,42.49),(.096,.643,.677),'Smoke' if i%5 or s==1 else 'Warm')
        m.box((s*4.518,0,43.154),(.643,10.5,.284),'IcePaint')
        m.box((s*4.5,0,41.727),(.206,10.941,.134),'Oxide')
        for j in range(2):
            x=s*(2.788+j*.923)
            m.cyl((x,2.74,45.689),.092,4.771,'Alloy',8)
            m.cyl((x,2.74,48.062),.119,.243,'Marker',8)
    m.chamfer((0,0,43.661),(9.412,11.53,.394),.415,'Ash')
    for y in (-3,1,3):
        m.box((0,y,44.64),(4.629,1.597,1.697),'Steel')
        for j in range(9):m.box((-1.825+j*.466,y,45.502),(.33,1.423,.236),'Alloy')
    m.cyl((.35,-2.33,48.331),.108,7.718,'Lead')
    for q in range(4):m.box((.36,-2.33,48.319+q*1.076),(.105,4.31-.44*q,.091),'Storm')
    m.cyl((.35,-2.33,52.318),.149,.397,'Marker')
    a.part('Carrier',m)
    for i in range(9):a.instance('Carrier',tr((-123+i*48.,47.,-2.01)),f'Way_{i:02d}')
    m=Mesh()
    for side in both():
        for j in range(2):
            pts=[(k*2.0,side*(2.155+.883*j),39.8-5.017*math.sin(pi*k/24)) for k in range(25)]
            for i in range(24):m.rod(pts[i],pts[i+1],.049 if j else .089,'Lead',6)
    a.part('Catenary',m)
    for i in range(8):a.instance('Catenary',tr((-123+i*48.,47.,-2.01)),f'Cable_{i:02d}')
    # Pipe bridge in the right middle distance.
    m=Mesh()
    for y in (-1.87,1.87):
        for z in (3.21,6.182):m.box((12,y,z),(24,.182,.224),'Steel')
        for k in range(8):
            m.beam((3*k,y,3.2),(3*(k+1),y,6.173),.096,.095,'Nickel')
            m.beam((3*k,y,6.173),(3*(k+1),y,3.2),.096,.095,'Mill')
        for x in (.126,12.12):
            m.box((x,y,1.562),(.727,.727,3.468),'Concrete')
            m.box((x,y,3.25),(.99,.914,.35),'Alloy')
    for i in range(3):
        y=-1.011+i*1.044
        m.cyl((12,y,4.367),.524,24,'Steel' if i!=1 else 'Oxide',12,'X')
        for j in range(6):m.cyl((1+j*4,y,4.367),.591,.331,'Graphite',12,'X')
    a.part('Lineway',m)
    for j in range(12):
        a.instance('Lineway',tr((j*24.-102,-39.,-.391)),f'Main_{j:02d}')
def integrate(a):
    edge(a);lift(a)

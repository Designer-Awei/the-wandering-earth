"""ICE-08. Wind-carved moraine, modular port, outlying convoy, and exhaust stack."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface import *
from volute import smooth,engine
from mathutils import noise
def grid(m,nx,ny,fn,col,smooth=True):
    v=[fn(i/nx,j/ny) for j in range(ny+1) for i in range(nx+1)]
    f=[]
    for j in range(ny):
        for i in range(nx):
            k=j*(nx+1)+i
            if (i+j)%2: f.extend([(k,k+1,k+nx+1),(k+nx+1,k+1,k+nx+2)])
            else: f.extend([(k,k+1,k+nx+2),(k,k+nx+2,k+nx+1)])
    m.add(v,f,col,smooth=smooth)
def panorama(u,v):
    # One continuous circumpolar range. A non-uniform root radius keeps the
    # silhouettes at the cardinals unrelated. First derivative continuous at 0/360.
    theta=(1.-u)*tau+.158
    r=263.+v*394.+13.*cos(3*theta+.482)+21.*cos(5*theta+2.375)
    x=61.+cos(theta)*r
    y=sin(theta)*r
    p=V((x*.0073,y*.0099,4.317))
    x+=5.319*noise.noise(p*1.892)
    y+=4.396*noise.noise(p*2.19)
    p.y+=noise.noise(p*1.74)*.31
    p.x+=noise.noise(p*2.011)*.31
    ramp=max(.0,sin(pi*v))**1.06
    saw=noise.ridged_multi_fractal(p,.944,2.107,8,1.02,2.032)
    rock=noise.fractal(p*5.6,1.174,2.104,4)
    shelf=31.+32.*noise.noise(p*.633)+sin(theta*3.+2.5)*18.+94.*saw+5.134*rock
    shelf*=1.+.22*sin(2*theta-1.06)+.164*cos(5*theta)
    saddle=smooth(.621,.948,cos(theta-.136))
    return x,y,shelf*ramp*(1.-.836*saddle)-9.117
def cirque(a):
    # Eight unique high-resolution arcs. Adjacent sections share boundary samples.
    for i in range(8):
        m=Mesh()
        grid(m,216,161,lambda u,v:panorama((u+i)/8.,v),'Schist')
        a.one(f'Range{i:02d}',m)
def bank(u,v):
    x=u*123.-61.5
    y=14*v
    p=V((x*.1,y*.143,3.565))
    dune=noise.fractal(p,.88,2.096,4)
    crust=noise.noise(p*5.)*.11
    h=(.58+.74*dune+crust)*(.35+1.5*v)+.89*v
    pos=y+12.243+noise.noise(p*.64)*1.621
    return (x,pos,max(-.233,h*(min(1,v*3.3))-.217))
def peak(a):
    cirque(a)
    m=Mesh();grid(m,166,24,bank,'Schist')
    a.part('Berm',m)
    for j in range(-1,4):
        for s in both():
            a.instance('Berm',tf((123*j,0,-.04),rz=0 if s==1 else pi),f'Berm_{j+1}_{s}')
    m=Mesh();m.box((70,0,-2.619),(1230,1056,5),'Snow')
    a.one('Shelf',m,collision='box')
    rng=random.Random(1145)
    m=Mesh()
    for k in range(136):
        x=rng.uniform(-22,22);y=rng.uniform(.18,3.5);r=rng.uniform(.065,.312)
        with m.at(tf((x,y,.093),rng.uniform(-.28,.28),rng.uniform(-.32,.32),rng.random()*tau)):
            m.chamfer(ZERO,(r*1.41,r*.89,r*.451),.18*r,'Snow' if k%5 else 'Polar')
    a.part('Crust',m)
    for s in both():
        for i in range(6): a.instance('Crust',tf((i*42-54,(12.954 if s>0 else -13.791),-.081),rz=0 if s>0 else pi),f'Crust_{i}_{s}')
def port(a):
    rng=random.Random(411)
    m=Mesh()
    m.chamfer((0,0,12),(15.531,19.92,24),1.13,'Graphite')
    m.chamfer((0,0,24.531),(16.399,20.632,1.342),.931,'Polar')
    m.chamfer((-3,2,27.163),(7.13,13.52,4.13),.76,'Steel')
    m.chamfer((-3,2,29.374),(7.29,13.71,.38),.71,'Snow')
    for side in both():
        for q in range(7):
            m.box((side*7.85,-8.595+q*2.87,11.241),(.621,.661,22.821),'Alloy')
        for q in range(5):
            m.box((-5.85+q*2.93,side*10.014,11.429),(.467,.64,22.939),'Steel')
        for q in range(7):
            z=2.131+3.11*q
            m.box((0,side*10.08,z),(14.332,.337,1.38),'Smoke')
            m.box((0,side*10.26,z-.726),(14.39,.372,.233),'Alloy')
            m.box((side*7.91,0,z),( .491,18.572,1.17),'Jet')
            m.box((side*8.071,0,z-.746),(.497,18.427,.236),'IcePaint')
            for k in range(7):
                m.box((-5.826+1.94*k,side*10.39,z),(1.51,.14,1.019),rng.choice(['Smoke','Storm','Jet','Lead','Steel','Warm','Graphite'] if q>3 else ['Steel','Jet']))
                if rng.random()>.64:m.box((side*8.294,-7.726+2.5*k,z),(.161,1.021,.721),'Warm' if rng.random()>.6 else 'Steel')
        m.cyl((6.49*side,8.65*side,26),.117,7,'Nickel',8)
        m.cyl((6.49*side,8.65*side,29.56),.19,.448,'Marker',8)
        m.cyl((-5.99,7.13*side,16),.72,26,'Graphite',12)
        for k in range(7):m.cyl((-5.99,7.13*side,7.25+3.389*k),.84,.701,'IcePaint',12)
    a.part('Depot',m)
    for s in both():
        for j in range(15):
            x=rng.uniform(-217,278);y=s*rng.uniform(168,289)
            h=rng.uniform(.79,2.96)
            a.instance('Depot',tf((x,y,-3),0,rng.uniform(-.09,.07),rng.uniform(-.179,.257))@Matrix.Diagonal((1.126,1.537,h,1)),f'Port_{s}_{j:02d}')
    for j,(x,y,h,turn) in enumerate([(182,120,.76,.112),(152,126,1.44,-.097),(126,135,.91,.122),(-136,-107,.87,-.021)]):
        a.instance('Depot',tf((x,y,-2.25),rz=turn)@Matrix.Diagonal((1.23,1.32,h,1)),f'Dock_{j:02d}')
    m=Mesh()
    for side in both():
        for j in both():
            m.box((j*1.739,side*2.31,14.34),(.56,.61,28.68),'Steel')
            m.box((j*1.739,side*2.31,26.77),(.59,.64,2.182),'Rescue')
            for k in range(6):
                m.beam((j*1.741,side*2.31,k*4.46),(-j*1.741,side*2.31,k*4.46+4.46),.231,.216,'Graphite')
                m.beam((j*1.741,side*2.31,k*4.46),(j*1.741,-side*2.31,k*4.46+4.46),.231,.216,'Alloy')
                if j==1:m.box((1.78,side*2.674,k*4.46),(.183,.176,.446),'Warm')
    for k in range(7):
        m.box((0,0,k*4.46),(4.42,5.46,.41),'Graphite')
    m.chamfer((0,0,28.83),(6.86,6.721,.571),.37,'IcePaint')
    m.cyl((0,0,29.49),2.66,1.32,'Steel',16)
    m.box((0,0,31.42),(4.731,12.641,2.631),'Rescue')
    m.box((0,-3.631,33.69),(3.979,3.81,2.32),'Alloy')
    for s in both():
        m.box((s*2.39,0,31.42),(.11,9.11,.87),'Graphite')
        m.box((s*1.41,3.89,36.53),(.36,.47,9.68),'Graphite')
        m.cyl((s*1.41,3.89,41.63),.248,.681,'Marker',8)
        m.rod((s*1.37,3.89,41.13),(s*1.37,-13.738,35.09),.064,'Jet',6)
        m.rod((s*1.37,3.89,41.13),(s*1.37,-26.4,35.09),.064,'Jet',6)
        for k in range(15):
            m.beam((s*1.372,5-k*2.21,32.81),(s*1.372,5-(k+1)*2.21,35.),.163,.162,'Alloy')
            m.beam((s*1.372,5-k*2.21,35.),(s*1.372,5-(k+1)*2.21,32.81),.164,.151,'Steel')
        m.box((s*1.372,-11.55,32.81),(.296,33.23,.253),'Steel')
        m.box((s*1.372,-11.55,35.05),(.296,33.23,.293),'IcePaint')
        m.rod((s*.728,-23,32.81),(s*.728,-23,22.01),.041,'Jet',8)
    m.box((0,-23,21.82),(2.295,.792,.793),'Ochre')
    m.box((0,-27.92,33.92),(2.93,.791,2.49),'Cherry')
    m.box((0,-27.92,35.37),(2.93,.791,.216),'Marker')
    a.part('Crane',m)
    for j,(x,y,ang,size) in enumerate([(121,94,-.46,.73),(189,-72,3.28,1.017),(-112,-107,3.72,.91)]):
        a.instance('Crane',tf((x,y,-2.121),rz=ang)@Matrix.Scale(size,4),f'Lifter_{j:02d}')
def convoy(a):
    m=Mesh()
    m.chamfer((0,0,2.9),(21.2,5.87,.512),.3,'Steel')
    m.chamfer((.06,0,3.795),(20.23,5.52,1.236),.4,'Graphite')
    m.chamfer((8.256,0,3.898),(4.63,5.87,1.384),.38,'Orange')
    m.chamfer((8.219,0,4.938),(4.13,5.614,1.607),.39,'Smoke')
    m.chamfer((8.11,0,5.854),(4.66,5.99,.342),.26,'Snow')
    m.box((10.573,0,3.14),(.132,5.911,1.419),'Graphite')
    m.box((10.592,0,1.863),(.377,5.817,.951),'Lead')
    m.box((10.806,0,1.723),(.138,5.789,.226),'Alloy')
    m.box((10.632,0,4.1),(.129,5.319,.262),'White')
    m.beam((10.527,0,4.076),(10.346,0,5.821),.156,.174,'Steel')
    vent(m,(10.674,0,2.744),2.816,1.023,7,'Nickel','Jet')
    atlas(m,0,(10.665,0,3.654),(0,1.11,0),(0,0,.545))
    for s in both():
        m.beam((10.527,2.376*s,4.076),(10.346,2.331*s,5.821),.172,.19,'White')
        m.box((10.665,2.014*s,3.587),(.083,1.464,.613),'Orange')
        m.box((10.707,2.082*s,2.7),(.209,1.427,.654),'Jet')
        m.box((10.874,s*2.19,2.733),(.184,1.04,.241),'Day')
        m.box((10.924,s*2.19,2.485),(.056,1.182,.046),'Warm')
        m.box((10.703,s*2.752,2.69),(.25,.16,2.59),'Steel')
        m.box((10.688,s*2.634,2.037),(.357,.392,.363),'Ochre')
        m.box((-.842,s*2.881,3.745),(17.922,.145,.751),'Navy')
        for x in (8.45,5.1,1.75,-1.75,-5.1,-8.45):
            m.box((x,s*2.979,3.689),(2.824,.09,.681),'Steel')
            m.box((x,s*2.989,3.906),(2.467,.102,.111),'Alloy')
        m.box((10.486,s*1.54,5.791),(.236,.832,.124),'Warm')
        for x in (8.45,5.1,1.75,-1.75,-5.1,-8.45):
            m.cyl((x,s*2.35,1.311),1.319,1.07,'Rubber',16,'Y')
            m.cyl((x,s*2.917,1.311),.632,.099,'Steel',12,'Y')
            m.box((x,s*2.949,3.176),(.421,.126,.149),'Warm')
    for x in (-7.632,-2.137,3.252):
        m.chamfer((x,0,5.074),(5.232,4.597,2.592),.32,'Storm')
        m.chamfer((x,0,6.461),(5.281,4.72,.254),.396,'Polar')
        for s in both():
            for j in range(6):m.box((x-1.934+.762*j,s*2.334,5.163),(.149,.192,2.082),'Rescue')
    a.part('Freighter',m)
    for j,(x,y,r) in enumerate([(159,30,pi),(194,30,pi),(-134,-23,0),(-173,-24,-.014)]):
        a.instance('Freighter',tf((x,y,-.177),rz=r),f'Convoy_{j:02d}')
if __name__=='__main__':
    palette('Schist','8393a0',0,.84,shader='Schist',maps={'Field':'T_SH_Field.png'})
    palette('Airglow','8ec2ec',0,.32,1,shader='Airglow',maps={'Field':'T_SH_Field.png'})
    palette('Plume','66ceff',0,.32,1,shader='Plume',maps={'Field':'T_SH_Field.png'})
    a=Asset('ICE-08','Environments','Iceport')
    from outpost import integrate
    peak(a);engine(a);port(a);convoy(a);integrate(a)
    a.finish(((92,0,31),425));save_palette()

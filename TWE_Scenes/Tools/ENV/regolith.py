"""Ejecta volume built from sheared geodesic rocks, impact shards, granular dust.
All bodies, fragments and plumes operate independently of the observation camera.
"""
from surface import *
from mathutils import noise
FOV=2.*math.tan(radians(57*.5))
def position(x,y,d):return (d,d*FOV*(.5-x),d*FOV*.5625*(.5-y))
def geodesic(level):
    bm=bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=level,radius=1.)
    bm.verts.index_update()
    vertices=[v.co.copy() for v in bm.verts]
    faces=[tuple(a.index for a in f.verts) for f in bm.faces]
    bm.free()
    return vertices,faces
def vein(pattern,rng):
    points,faces=pattern
    offset=V([rng.uniform(-7,7) for i in range(3)])
    factors=[rng.uniform(.65,1.19),rng.uniform(.73,1.48),rng.uniform(.136,.892)]
    directions=[(V([rng.uniform(-1.,1.) for j in range(3)]).normalized(),rng.uniform(.45,.93)) for i in range(6)]
    model=[]
    for u in points:
        v=u.copy()
        for plane,limit in directions:
            above=v.dot(plane)-limit
            if above>0.:v-=plane*above*.914
        coarse=noise.fractal(offset+v*2.021,.792,2.47,3)
        rough=abs(noise.noise(offset+v*7.31))**.721
        ridge=noise.fractal(offset+v*16.84,.869,2.46,3)
        v*=1.+coarse*.317-rough*.144+ridge*.061
        v.z+=.086*v.x+.061*v.y
        model.append(tuple(v[j]*factors[j] for j in range(3)))
    return model,faces
def cloud(a):
    palette('EjectaDust','b5c7cb',0,.86,.352)
    palette('EjectaSnow','ccdedc',0,.86,.867)
    palette('EjectaAsh','747978',0,.84,.619)
    base=dict(Stone='T_PH_Moraine_Color.jpg',Grit='T_PH_Grit_Color.jpg',Rough='T_PH_Grit_Grain.jpg',Field='T_SH_Field.png')
    for k,gain,fac in [('Chondrite',.611,.538),('MagmaRock',.241,.179),('Basalt',.442,.333),('Silicate',.776,.746),('Quartzite',1.43,1.)]:
        palette(k,'5a6062',0,.854,shader='Shard',maps=base,scalar=dict(Gain=gain,Facets=fac),vector={'Solar':(-.23,.687,.38)})
    for name,g,t in [('Granules',.138,.77),('BeltHaze',.261,1.911),('LunarHaze',.214,2.128)]:
        palette(name,'60777f',0,1,1,shader='Ejecta',maps={'Field':'T_SH_Field.png'},scalar=dict(Density=g,Halo=t))
    rng=random.Random(34217)
    library=[]
    for level in (1,2,3,4):
        shape=geodesic(level)
        library.append([vein(shape,rng) for j in range(13)])
    tint=['Chondrite']*2+['MagmaRock']*3+['Basalt']*4+['Silicate']*3+['Quartzite']
    samples=[(.348,.426,109.,.0093),(.432,.502,121.,.0112),(.493,.676,38.,.024),(.563,.476,86.,.012),(.583,.359,29.,.027),(.803,.71,32.,.03),(.861,.347,36.,.0211),(.965,.539,63.,.031),(.774,.938,113.,.021),(.117,.796,191.,.01),(.068,.668,75.,.011),(.64,.809,83.,.017),(.41,.764,65.,.012),(.564,.937,67.,.015),(.94,.302,47.,.014)]
    for i in range(6):
        m=Mesh()
        v,f=library[3][i]
        m.add(v,f,('Basalt','Chondrite','MagmaRock','Silicate','MagmaRock','Basalt')[i])
        a.part('Shard'+str(i),m)
    for i,(x,y,d,r) in enumerate(samples):
        pose=tf(position(x,y,d),*[rng.uniform(-pi,pi) for k in range(3)])
        a.instance('Shard'+str(i%6),pose@Matrix.Scale(d*r*FOV,4),f'Wreck_{i:02d}',movable=True,sample=True,zone='Ejecta',shade=False)
    for index,(lo,hi,count,rmin,rmax) in enumerate([(55.,218.,109,.00224,.00928),(200.,472.,711,.0009,.00461),(421.,724.,1723,.000514,.00274),(712.,953.,3634,.000324,.00137)]):
        m=Mesh()
        for j in range(count):
            x=rng.uniform(-.17,1.15)
            if rng.random()<.117:
                y=rng.uniform(-.1,1.12)
            else:
                y=rng.gauss(.945-.596*x,.138+.072*x)
            if x<.32 and y<.69 and rng.random()<.911:continue
            d=rng.uniform(lo,hi)
            r=rmin+(rmax-rmin)*(rng.random()**3.7)
            pose=tf(position(x,y,d),*[rng.uniform(-pi,pi) for k in range(3)])
            level=2 if r>.0046 else 1 if r>.00142 else 0
            v,f=rng.choice(library[level])
            with m.at(pose@Matrix.Scale(r*FOV*d,4)):
                m.add(v,f,rng.choice(tint))
        a.one(f'FragmentBand{index}',m,movable=True,sample=True,zone='Ejecta',shade=False)
    m=Mesh()
    for j in range(38428):
        x=rng.uniform(-.17,1.17)
        y=rng.gauss(.981-.512*x,rng.uniform(.078,.209))
        if y>1.13 or (x<.341 and y<.69):continue
        d=rng.uniform(897.,1198.)
        r=FOV*d*(.000213+.00139*rng.random()**4.147)
        v=V(position(x,y,d))
        pts=[v+V((0,r*cos(t),r*sin(t))) for t in angles(3,rng.uniform(0,pi))]
        m.add(pts,[(0,2,1)],rng.choice(['EjectaAsh']*2+['MagmaRock','EjectaSnow','EjectaDust','Basalt','Basalt']))
    a.one('Crystals',m,movable=True,sample=True,zone='Ejecta',shade=False)
    for i,(p,w,h,theta,key) in enumerate([((518.,-86.,-33.),957.,264.,.346,'BeltHaze'),((878.,-236.,21.),1623.,363.,.38,'Granules'),((686.,-174.,142.),620.,263.,.6,'LunarHaze')]):
        m=Mesh()
        m.card(ZERO,(0,-w,0),(0,0,h),key)
        a.one('Dust'+str(i),m,tf(p,rx=-theta),movable=True,sample=True,zone='Ejecta',shade=False)
def material_luna(a):
    for key in ('Terra','Cirrus','Atmos'):
        scalar={'Terra':{'SeaGain':1.529,'BlueHour':1.},'Cirrus':{'Coverage':1.221},'Atmos':{'Limb':1.171,'BlueHour':1.}}[key]
        palette('Tides'+key,'ffffff',0,.6,1,shader=key,maps=P[key]['maps'],vector={'Sun':(-.047,.949,.336)},scalar=scalar)
    palette('AshField','ffffff',0,.5,1,shader='Field',maps=P['Field']['maps'],scalar=dict(StarPower=.794,Night=.761,DustMass=1.),vector={'Sun':(.173,-.993,.46)})
    palette('Penumbral','ffffff',0,.5,1,shader='Spectral',maps=P['Spectral']['maps'],scalar=dict(Glare=.021,Veil=.5,GreenCast=1.),vector={'GlareSource':(.391,-.817,.329)})
    palette('LavaRock','87898a',0,.772,shader='Luna',maps={'Albedo':'T_ORB_Lunar.tif','Field':'T_SH_Field.png','Relief':'T_ORB_Altimetry_Mask.tif'},scalar=dict(Impact=1.,Terrain=1.,Spin=.014))
def impact_body(a):
    # The equirectangular UVs are untouched. The additional displacement is the
    # fictional impact, independent of the relief from LOLA in the material.
    m=Mesh()
    m.ball(ZERO,(100,100,100),'LavaRock',624,312)
    n=V((-.457485,.887013,-.062581)).normalized()
    main=n.cross(V(Z)).normalized()
    vert=n.cross(main)
    for k,p in enumerate(m.v):
        q=V(p)*.01
        if q.dot(n)<.765:continue
        x=q.dot(main);y=q.dot(vert)
        a1=atan2(y,x)
        z=noise.fractal(q*45.,.694,2.1,3)
        r=sqrt(x*x+y*y)*(1.+.08*sin(a1*7.)+.069*sin(a1*13.))+.0024*z
        rim=exp(-((r-.059)/.0081)**2)
        eject=exp(-r*6.13)
        spokes=max(0.,sin(a1*33.+z*.853+2.19*sin(a1*6.49)))**4.21
        structure=-1.438*exp(-((r/.048)**4))+.419*rim+.381*exp(-(r/.017)**2)
        rubble=eject*(.244*z+.231*spokes*min(1.,r*18.))
        m.v[k]=tuple(q*(100.+structure+rubble))
    a.one('LunarBody',m,shade=False,movable=True,sample=True,zone='Mare')
def curtain(a):
    # Two separate, receding sheets of fine regolith and grains around the
    # attraction axis. All coordinates are in metres when exported.
    palette('DebrisVeil','838787',0,.91,1,shader='Accretion',maps={'Noise':'T_SH_Field.png'},scalar=dict(Depth=.316))
    m=Mesh()
    for i,depth in enumerate((916.,1082.,1171.)):
        pts=[];uv=[];faces=[]
        un=41;vn=13
        for k in range(un+1):
            t=k/un
            x=.278+t*(.428+.02*i)
            high=.483-.559*(t**2.714)+.031*sin(t*3.61+i)
            low=.491+.211*t+.015*sin(t*3.972+i)
            for j in range(vn+1):
                f=j/vn
                d=depth*(1.+.136*t-.089*sin(pi*f)+.041*sin(pi*t))
                pts.append(position(x,high+(low-high)*f,d))
                if k==un or j==vn:continue
                ix=k*(vn+1)+j
                faces.append((ix,ix+1,ix+vn+2,ix+vn+1))
                uv.append([(t,1.-f),(t,1.-f-1/vn),(t+1/un,1.-f-1/vn),(t+1/un,1.-f)])
        m.add(pts,faces,'DebrisVeil',uv,True)
    a.one('EjectaCone',m,shade=False,movable=True,sample=True,zone='Ejecta')
    rng=random.Random(120613)
    m=Mesh()
    for j in range(18641):
        t=rng.random()**.631
        x=.378+.621*t
        y=rng.gauss(.761-.35*t,.112+.079*t)
        if y<.06 or y>1.12:continue
        d=rng.uniform(427.,734.)
        r=FOV*d*(.000193+.001243*rng.random()**4.48)
        v=V(position(x,y,d))
        pts=[v+V((0,r*cos(th),r*sin(th))) for th in angles(3,rng.uniform(-pi,pi))]
        m.add(pts,[(0,2,1)],rng.choice(['EjectaAsh','MagmaRock','EjectaAsh','EjectaDust','Basalt','Basalt']))
    a.one('GlassDust',m,movable=True,sample=True,zone='Ejecta',shade=False)
def lunar(a):
    cloud(a)
    material_luna(a)
    impact_body(a)
    curtain(a)

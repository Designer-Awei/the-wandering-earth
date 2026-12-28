"""COR-08. Polar observation deck, tangent ice sheet and ion jets."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from snowkit import *
from relay_datum import *
from mathutils import noise
def polar(a):
    m=Mesh()
    # The rim of the patch dives into the globe below its tangent plane.
    # Keep a plain interior below the nozzle to avoid fringing in the distance.
    sector=416;steps=167
    v=[(0,0,-.481)];f=[]
    for j in range(1,steps+1):
        r=j/steps
        for i in range(sector):
            theta=tau*i/sector
            rr=1711.*r**1.21
            x,y=rr*cos(theta),rr*sin(theta)
            z=sqrt(RADIUS**2-rr**2)-RADIUS-.424
            p=V((x*.0131,.0189*y,1.787))
            fog=noise.noise(p*.529)
            broad=noise.fractal(p*.231,.964,2.14,5)
            grain=noise.ridged_multi_fractal(p,.921,2.113,6,.973,1.989)
            talus=noise.fractal(p*2.71,.884,2.174,4)
            swell=smooth(228.,391.,rr)
            ridges=smooth(383.,894.,rr)*smooth(1589.,1152.,rr)
            around=1.-smooth(.107,.347,abs(sin(theta*.999)))
            slope=(.467+grain*1.073+1.27*broad)*(.687+.268*sin(theta*7.+.341)+fog*.235)
            rim=(1.-smooth(1507.,1711.,rr))
            z+=swell*rim*(1.41+2.7*grain+2.54*broad+.743*talus)
            z+=ridges*max(.0,slope)*(55.6-39.*around)+5.38*ridges*talus
            z-=23.*smooth(919.,1371.,rr+151.*sin(theta*4.)+129.*sin(theta*14.)+98.*talus)
            v.append((x,y,z))
            lo=(j-1)*sector+1
            next=lo+(i+1)%sector
            if j>1:
                f.append((lo+i-sector,lo+i,next,next-sector))
            else:f.append((0,lo+i,next))
    m.add(v,f,'Glacial',smooth=True)
    a.one('Caldera',m,shade=False)
def smooth(lo,hi,v):
    x=min(1.,max(0.,(v-lo)/(hi-lo)))
    return x*x*(3.-2.*x)
def observatory(a):
    # A walkable five-metre catwalk. The forward rail doubles as a
    # photographic sight. Collision is limited to the load-bearing members.
    m=Mesh()
    m.chamfer(ZERO,(5.32,9.18,.27),.367,'Mill')
    a.one('Walkway',m,tr(DECK),bevel=.027,collision='box',
          sockets={'Lookout':(.26,-.27,1.802),'TrimPoint':(1.87,.146,1.15)})
    m=Mesh()
    for d in both():
        for i in range(7):
            if i==3 and d<0:continue
            x=d*2.547
            y=(i-3)*1.457
            m.cyl((x,y,.716),.056,1.218,'Steel',12)
            m.box((x,y,.303),(.148,.217,.389),'BakedRail')
            m.box((x,y,.349),(.168,.123,.041),'IceLine')
        for z in (.677,1.307):
            if d<0:
                for u in both():
                    m.rod((d*2.548,u*.917,z),(d*2.548,u*4.407,z),.049,'Mill',12)
            else:
                m.rod((d*2.548,-4.407,z),(d*2.548,4.407,z),.049,'BakedRail' if z>1. else 'Mill',12)
            m.rod((-2.551,d*4.415,z),(2.548,d*4.415,z),.049,'IcePaint',12)
        for i in range(-2,3):m.cyl((i*1.147,4.413*d,.687),.046,1.217,'Steel',12)
    a.one('Kerb',m,tr(DECK),collision='complex')
    m=Mesh()
    rng=random.Random(7218)
    for i in range(14):
        y=.621*(i-6.5)
        for s in both():
            m.box((s*1.243,y,.142),(2.45,.607,.021),'Lead' if i%3 else 'Steel')
            for j in range(13):m.box((s*(.104+.191*j),y,.156),(.066,.543,.012),'Seal')
            m.box((s*2.345,y,.17),(.107,.587,.031),'Oxide')
            for x in (.11,2.221):
                m.cyl((s*x,y+.218,.169),.032,.013,'Nickel',6)
    for s in both():
        for d in both():
            x=s*1.66; y=d*3.764
            m.box((x,y,-26.4),(.66,.693,53.1),'Steel')
            for i in range(9):
                z=-6.*i
                m.beam((x,y,z),(x,-y,z-6.),.311,.291,'Graphite')
                m.beam((x,y,z),(-x,y,z-6.),.311,.291,'RimeMetal')
                m.box((x,y,z-.51),(.817,.898,.657),'Mill')
            m.rod((x,y,-3.51),(s*2.51,d*4.06,-.21),.149,'RimeMetal')
        m.box((2.547,s*2.837,1.009),(.21,1.269,.384),'Mill')
        m.box((2.426,s*2.837,1.007),(.073,1.116,.296),'Graphite')
        atlas(m,9,(2.387,s*2.837,.998),(0,-.573,0),(0,0,.272),'Stencil')
        m.box((2.426,3.285*s,1.017),(.082,.133,.086),'Warm')
        m.rod((s*1.733,-4.539,-.463),(s*1.733,4.539,-.463),.149,'IcePaint')
    with m.at(tf((2.553,-3.984,2.071),rz=-.127)):
        m.cyl((0.,0.,.841),.111,6.319,'Steel',16)
        for j in range(11):
            m.cyl((0.,0.,-.724+.443*j),.136,.086,'Jet',16)
            m.box((.0,.0,2.546+j*.134),(.061,.762-.041*j,.043),'Alloy')
        m.cyl((.0,.0,4.054),.136,.173,'Marker')
        m.box((-.11,0.,.079),(.245,.712,.611),'Mill')
        m.box((-.251,0.,.079),(.056,.645,.521),'Lead')
        m.box((-.29,.0,.21),(.047,.54,.092),'Warm')
        atlas(m,23,(-.283,.0,.022),(0,-.261,0),(0,0,.127),'Stencil')
    # Cable tray and compressed snow.
    for k in range(3):
        hardline(m,[(-2.418,-4.134,.248+k*.097),(2.119,-4.134,.248+k*.097),
                   (2.342,-3.839,.239+k*.097),(2.392,-3.122,.239+k*.097),
                   (2.392,-2.862,.622+k*.097)],.039,'Rubber','RimeMetal',12)
    for k in range(79):
        x=rng.choice((-1,1))*rng.uniform(2.13,2.57)
        y=rng.uniform(-4.372,4.371)
        clump(m,(x,y,.157),(rng.uniform(.068,.221),rng.uniform(.06,.171),rng.uniform(.036,.139)),'Sinter',rng)
    a.one('Footings',m,tr(DECK),bevel=.006,segments=1)

def lightshaft(a):
    palette('ReturnJet','80c5ff',0.,.23,1.,shader='CoreBeam',maps={'Field':'T_SH_Field.png'},
            scalar={'Load':.0,'Density':.871})
    palette('ReturnCorona','74aeef',0.,.28,1.,shader='CoreBeam',maps={'Field':'T_SH_Field.png'},
            scalar={'Load':.0,'Density':.621,'Spread':1.})
    palette('SnowDawn','9ea5ce',0.,.4,1.,shader='SolarDisk',
            maps={'Field':'T_SH_Field.png','Sky':'T_ORB_Starfield.png','Sunfall':'T_PH_Dusk.hdr'},
            vector={'Sun':SOLAR})
    for name,mat,halo in [('Jet','ReturnJet',False),('Glow','ReturnCorona',True)]:
        m=Mesh()
        rows=73
        profile=[]
        for i in range(rows):
            t=i/(rows-1)
            z=t*t*11360.
            width=12.74+sqrt(z)*.57+z*.0097+2.17*sin(.015*z)
            if halo:width*=5.41+3.79*exp(-z*.0037)
            profile.append((width,z))
        m.lathe(profile,mat,96,closed=False)
        a.one(name,m,tr((0.,0.,EMITTER)),shade=False,
              sockets={'Nozzle':ZERO,'BeamEnd':(0,0,11360.)} if not halo else {})
    # Material instances with local controls, never affect the driving scene.
    for name,shader in [('PolarFire','Plume'),('PolarHalo','Airglow'),('PolarStorm','Overcast')]:
        maps={'Field':'T_SH_Field.png','Granule':'T_ICE_Field.png'} if shader!='Overcast' else {'Lattice':'T_LFT_Cellular_Mask.png'}
        args={'Load':0.}
        if shader=='Overcast':args['Density']=.792
        palette(name,'97abdf',.0,.43,1.,shader=shader,maps=maps,scalar=args)
    for key in ('Terra','Cirrus','Atmos'):
        maps={'CloudMap':'T_ORB_Clouds_Mask.jpg','Wisps':'T_ORB_Cloud_Field.png'} if key!='Atmos' else {}
        if key=='Terra':maps.update({'SurfaceMap':'T_ORB_Earth.jpg','CityMap':'T_ORB_Night.jpg'})
        palette('Polar'+key,'7598bd',0,.48,1.,shader=key,maps=maps,vector={'Sun':SOLAR},
                scalar={'Terra':{'SeaGain':1.636},'Cirrus':{'Coverage':1.2},'Atmos':{'Limb':1.259,'Arc':.456}}[key])
        P['Polar'+key]['scalar']['Polar']=1.
    m=Mesh()
    m.ball(ZERO,(100.,100.,100.),'SnowDawn',144,72,True)
    a.one('UpperSky',m,Matrix.Scale(343.,4),shade=False)
def build():
    a=Asset('COR-08','Environments','Summit')
    palette('BakedRail','bc7242',.462,.51,ice=.59,wear=.89)
    palette('IceLine','bbcad9',.091,.39,1.69)
    palette('Glacial','879999',0,.53,shader='Ridgeline',
            maps={'Field':'T_SH_Field.png','Cliff':'T_PH_Moraine_Color.jpg',
                  'Chalk':'T_PH_Powder_Color.jpg','Grain':'T_PH_Powder_Grain.jpg'})
    palette('DeckMist','98accc',0.,.4,1.,shader='PolarAir',maps={'Field':'T_SH_Field.png'},
            vector={'Sun':SOLAR},scalar={'Load':0.,'Density':.817})
    m=Mesh()
    m.ball(ZERO,(100.,100.,100.),'DeckMist',64,32,True)
    a.one('Boundary',m,Matrix.Scale(39.,4),shade=False)
    polar(a)
    observatory(a)
    lightshaft(a)
    a.finish((DECK,17.3))
if __name__=='__main__':
    build();save_palette()

"""LFT-03, LFT-08. Height-dependent atmosphere and optional beacon cabinet."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import *
def ascent():
    a=Asset('LFT-03','Environments','Stratosphere')
    palette('Stratos','598eb3',0,.84,shader='Stratos',maps={'CloudMap':'T_ORB_Clouds_Mask.jpg','Earth':'T_ORB_Earth.jpg','CloudFlow':'T_ORB_Cloud_Field.png','Catalog':'T_ORB_Starfield.png','Noise':'T_SH_Field.png','Sunfall':'T_PH_Dusk.hdr'},scalar={'Height':.032,'DuskAngle':.511})
    palette('TransitGlass','ffdab4',0,.6,shader='TransitGlass',maps={'Field':'T_SH_Field.png'},scalar={'Gain':1.16,'Height':.032})
    palette('Apricot','c89153',0,.47,shader='Stratos',maps=P['Stratos']['maps'],scalar={'Height':.032,'DuskAngle':.511})
    palette('Stratum','c89153',0,.47,shader='Stratum',maps={'Lattice':'T_LFT_Cellular_Mask.png'},scalar={'Opacity':1.057,'Height':.032,'Haze':.821})
    palette('Cumulus','c89153',0,.47,shader='Stratum',maps=P['Stratum']['maps'],scalar={'Opacity':1.071,'Height':.032,'Haze':.831})
    palette('Afterglow','ddad73',0,.6,1,shader='Spectral',maps={'Field':'T_SH_Field.png'},scalar={'Glare':.391,'Veil':1.641,'Amber':1.,'Print':.29},vector={'GlareSource':(.981,.034,.121)})
    palette('VeilCloud','cadae8',0,.81,shader='VeilCloud',maps={'Field':'T_SH_Field.png'},scalar={'Opacity':.174})
    m=Mesh()
    m.ball(ZERO,(100,100,100),'Stratos',96,48,True)
    a.one('Stratosphere',m,Matrix.Scale(110.,4),shade=False,movable=True)
    m=Mesh()
    m.ball(ZERO,(100,100,100),'Stratum',64,24,True)
    a.one('Cumulus',m,Matrix.Scale(27.,4),shade=False,movable=True)
    m=Mesh()
    m.card(ZERO,(0,-1,0),(0,0,1),'VeilCloud')
    a.part('Condensation',m)
    rng=random.Random(7813)
    for i in range(32):
        ang=tau*i/32.
        r=rng.uniform(42,113)
        p=circle(r,ang,-r*rng.uniform(.152,.401))
        w=rng.uniform(72,137);h=rng.uniform(19,39)
        a.instance('Condensation',tf(p,rz=ang+rng.uniform(-.392,.391))@Matrix.Diagonal((1,w,h,1)),f'Bank_{i:02d}',shade=False,movable=True)
    a.finish(((0,0,-28),139.))
def dust():
    a=Asset('LFT-08','Environments','Fault')
    palette('Fault','fa3019',0,.22,5,shader='Fault',scalar={'Alarm':0.})
    palette('Embers','ffc473',0,.37,shader='Embers',scalar={'Alarm':0.})
    m=Mesh()
    for s in both():
        for j in (0,1):
            y=s*(3.731+j*.538)
            m.box((2.022,y,4.506),(.176,.487,.186),'Soot')
            m.box((1.94,y,4.497),(.123,.421,.109),'Fault')
            for k in range(4):m.box((1.869,y+.114*(k-1.5),4.488),(.022,.013,.167),'Titan')
        for x in (-3.822,-.344):
            y=5.033*s
            m.box((x,y,3.637),(.652,.121,.23),'Recess')
            m.box((x,y-s*.079,3.641),(.574,.081,.113),'Fault')
            for i in range(6):m.box((x+.098*(i-2.5),y-s*.127,3.641),(.022,.038,.161),'Etched')
    a.one('Emergency',m,shade=False)
    m=Mesh()
    rng=random.Random(42)
    for i in range(130):
        x,y,z=[rng.uniform(-.031,.031) for _ in range(3)]
        r=rng.uniform(.002,.008)
        st=2.*rng.randrange(11,529);v=2.*rng.randrange(9,206)
        m.card((x,y,z),(r*.692,-r*.431,r*.117),(r*2.01,r*2.21,r*4.761),'Embers',(st,v,st+1,v+1))
    a.one('Burst',m,tr((1.609,-.302,.448)),shade=False,movable=True)
    # A thin layer of unconstrained motes, biased toward the lit window.
    palette('DustMotes','d8dedf',0,.75,shader='DustMotes',scalar={'Density':.747})
    m=Mesh()
    for i in range(1185):
        x=rng.uniform(-3.771,2.04);y=rng.uniform(-4.78,4.78);z=rng.uniform(.19,4.87)
        r=rng.uniform(.0011,.0057)*(1.1 if i%4 else 1.36)
        u=2.*rng.randrange(128);v=2.*rng.randrange(251)
        with m.at(tf((x,y,z),rx=rng.uniform(0,pi),rz=rng.uniform(-.95,.95))):
            m.card(ZERO,(0,-r*2.01,0),(0,0,r*1.71),'DustMotes',(u,v,u+1,v+1))
    a.one('SuspendedDust',m,shade=False,movable=True)
    a.finish(((0,0,2.36),9.41))
if __name__=='__main__':
    ascent();dust();save_palette()

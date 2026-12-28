"""Shared dimensions and industrial language for the deep rotary brake."""
from atelier import *
# The bridge passes over each moving stage and ends against the static collar.
THRUST=(-43.1,-25.6,-9.39)
RADII=(30.8,27.1,21.4)
WALL=39.6
NSEG=32
BETA=pi/NSEG
KEYS=('Base','Middle','Upper')
def zbar(m,x,y,z0,z1,r,c,n=8):
    m.cyl((x,y,(z0+z1)*.5),r,z1-z0,c,n)
def band(m,p,r,w,h,c,a0=-BETA,a1=BETA,n=9):
    m.ring(p,r-w*.5,r+w*.5,h,c,n,a0,a1)
def annulus(m,r,z,width,depth,c,n=192):band(m,(0,0,z),r,width,depth,c,0,tau,n)
def section(m,r,z,width,depth,c,off=0,n=8):
    band(m,(0,0,z),r,width,depth,c,-BETA+off,BETA-off,n)
def bent(m,r,z0,dia,c,a0=-BETA,a1=BETA,n=11):
    pts=[circle(r,a0+(a1-a0)*k/n,z0) for k in range(n+1)]
    for p,q in zip(pts,pts[1:]):m.rod(p,q,dia,c,9)
def post(m,x,y,z,s,down=False):
    # Four-sided upright with cast base, upper and lower rails supplied by the owner.
    h=.956*s
    m.chamfer((x,y,z+.083*s),(.158*s,.166*s,.166*s),.021*s,'ColdIron')
    m.box((x,y,z+.096*s),(.117*s,.187*s,.061*s),'Yard')
    m.box((x,y,z+.552*s),(.065*s,.076*s,h),'Gunmetal')
    m.box((x,y,z+1.028*s),(.073*s,.098*s,.105*s),'Signal' if down else 'Titan')
def spar(m,p,q,w,c='Gunmetal',cap='Forging'):
    m.beam(p,q,w*.43,w,c)
    with m.at(align_z(p,q)):
        for d in both():m.box((0,d*w*.477,0),(w*.896,w*.143,(V(q)-V(p)).length),cap)
def tread(m,x,y,z,sx,sy,paint='Forging'):
    m.chamfer((x,y,z-.08),(sx,sy,.147),min(.061,sy*.15),paint)
    for d in both():m.box((x,y+d*(sy*.5-.043),z-.008),(sx-.04,.057,.013),'Smoke')
def ladder(m,x,y,z,h,w=.65):
    for d in both():
        yy=y+d*w*.5
        m.rod((x,yy,z),(x,yy,z+h),.041,'Forging',8)
        for j in range(1+int(h/2.5)):m.rod((x,yy,z+j*2.5),(x+.31,yy,z+j*2.5),.037,'Yard',7)
    for k in range(int(h/.381)):
        hh=z+.381*(k+1)
        m.rod((x,y-w*.5,hh),(x,y+w*.5,hh),.033,'Gunmetal',7)
def pulse_lamp(m,p,r=1.,key='Lumen'):
    with m.at(tr(p)):
        m.box(ZERO,(.259*r,1.847*r,.307*r),'Smoke')
        m.box((-.141*r,0,0),(.07*r,1.641*r,.24*r),key)
        for i in range(6):
            m.box((-.21*r,(i-2.5)*.298*r,0),(.059*r,.037*r,.273*r),'Gunmetal')
def motley(rng):
    return rng.choice(['ColdIron','Etched','Forging','Etched','Titan','Gunmetal','RailGrey'])
for key,code,metal,rough,wear in [
    ('ColdIron','363d42',.51,.491,.521),('Forging','81898d',.587,.367,.731),('Gunmetal','4e5355',.717,.343,.571),
    ('RailGrey','828586',.413,.467,.697),('DarkOil','2c2929',.64,.497,.623),('Magnet','292d34',.423,.37,.231),
    ('Signal','ce6524',.373,.512,.452),('Yard','af8046',.41,.379,.746),('Ceram','bac3c5',.49,.391,.733),
    ('BrakeRotor','535965',.764,.287,.651),('Cerium','999694',.827,.237,.371),
    ('Busbar','844938',.743,.364,.353),('BeltSteel','4b4d51',.541,.441,.68)]:
    palette(key,code,metal,rough,ice=0,wear=wear)
palette('Lumen','b1e2ff',0,.37,4.92)
palette('Worklight','ffcf92',0,.378,6.738)
palette('CoilHeat','ff5c24',0,.33,3.147)
palette('ArcLamp','d8edff',0,.31,14.674)

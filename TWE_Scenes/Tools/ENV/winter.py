"""ICE-04 | layered, animated cold front. No external textures."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface import *
def weather():
    a=Asset('ICE-04','Environments','ColdFront')
    for tag in ('Ceiling','Drift','Spindrift'):
        palette(tag,'dce9f6',0,.39,shader=tag,maps={'Field':'T_SH_Field.png'})
    palette('Hoarfrost','a6b3bf',0,.39,shader='Hoarfrost',maps={'Field':'T_SH_Field.png','Fronds':'T_ICE_Rime_Mask.png','Grit':'T_ICE_Field.png'},scalar={'Stroke':0.,'Wiped':1.,'Density':.791,'Melt':.361})
    m=Mesh();m.ball(ZERO,(50,50,50),'Ceiling',72,36,True)
    a.one('Sky',m,Matrix.Scale(80.,4),shade=False)
    m=Mesh();m.card(ZERO,(0,-1,0),(0,0,1),'Drift')
    a.part('Veil',m)
    for j,(x,y,z,w,h,yaw) in enumerate([(-65,0,7,150,28,-8),(32,4,2.8,76,9,-12),(79,0,4.1,139,15,10),(123,18,9,147,39,-7),(250,-12,36,392,148,11),(29,28,3.7,107,12,88),(68,-20,6,192,21,107),(-54,45,18,185,95,56),(29,-62,18,239,77,101),(160,101,22,240,85,68),(12,9,.46,56,2.1,59),(42,-5,.93,101,3.14,-47),(0,-13,2.071,82,7.67,89),(86,17,2.83,172,11.,106),(187,-31,16.61,296,106,-17),(-22,4,1.4,47,4.071,-4)]):
        a.instance('Veil',tf((x,y,z),rz=radians(yaw))@Matrix.Diagonal((1,w,h,1)),f'Gust_{j:02d}',shade=False)
    m=Mesh()
    rng=random.Random(1229)
    for j in range(5780):
        x=rng.uniform(-18,18);y=rng.uniform(-18,18);z=rng.uniform(.13,16.1);size=rng.uniform(.011,.037)
        u=2*rng.randrange(401);v=2*rng.randrange(219)
        m.card((x,y,z),(0,size*3.28,-size*1.027),(size*.716,0,size*.72),'Spindrift',(u,v,u+1,v+1))
    a.part('Flurry',m)
    for i in range(6): a.instance('Flurry',tr((-22+i*36,0,0)),f'Fall_{i}',shade=False)
    m=Mesh()
    for side in both():
        m.quad([(10.592,side*.066,4.097),(10.592,side*2.395,4.097),(10.152,side*2.301,5.597),(10.152,side*.066,5.597)],'Hoarfrost',flip=side<0)
        m.quad([(10.218,side*2.845,4.097),(7.671,side*2.845,4.097),(7.671,side*2.742,5.597),(9.775,side*2.742,5.597)],'Hoarfrost',(2,0,3,1),flip=side<0)
    a.one('Rime',m,shade=False,movable=True)
    palette('Beam','ffdec5',0,.24,1,shader='Beam')
    m=Mesh()
    # Lens diffraction tied to practical housings in both directions.
    for s in both():
        for k in both():
            m.card((11.096*s,k*2.017,2.284),(0,s*4.38,0),(0,0,1.821),'Beam')
        m.card((10.693,s*1.173,5.752),(0,3.46,0),(0,0,.774),'Beam')
    a.one('HeadGlass',m,shade=False,movable=True)
    a.finish(((25,0,3),100))
if __name__=='__main__':
    weather();save_palette()

"""Framing studies. U,V measured in fractions of title-safe framing area, down is positive."""
import umbilical as u
from azimuth import *
from scipy.optimize import brentq
from scipy.spatial.transform import Rotation
SOLAR=unit((.111,.98,.223))
def basis(d,s):
    x=unit(s-d*np.dot(s,d))
    return np.column_stack((x,np.cross(d,x),d))
def pose(x,y,lens,alt,phi,sun,eye,roll,ground=None):
    a=6371/(6371+alt)
    dia=np.arcsin(a)
    dy=dia+np.deg2rad(sun)
    gamma=brentq(lambda t: -np.dot(v(0.,sin(t),cos(t)),SOLAR)-cos(dy),-1.79,-.033)
    normal=v(0.,sin(gamma),cos(gamma))
    pos=v(eye)
    cam=Lens(pos,pos+v(0.,1.,0.),lens,roll,near=.31,far=12467.,focus=max(12.,-eye[1]),iris=.0015)
    f=cam.tangent*2.
    def direction(x,y):
        return unit(((x-.5)*f,(.5-y)*f*27/64,1.))
    point=direction(x,y)
    shp=np.radians(phi)
    along=unit(np.cross((0.,1.,0.),point))
    across=np.cross(point,along)
    ref=along*cos(shp)+across*sin(shp)
    axis0=basis(-normal,SOLAR)@np.diag([1.,-1.,1.])@basis(point,ref).T
    axis=axis0@np.column_stack((cam.right,cam.up,cam.forward)).T
    N=normal*(6371.+alt)
    assert np.linalg.det(axis)>.999
    return cam,axis,N
cases=[
# centre U,V    F      altitude    phi   sunoffset    eye        bank
(.147,1.12,55.,14500.,60.,.44,(-161.,-632.,128.),-46.),
(.075,1.08,57.,11650.,51.,.38,(-148.,-604.,113.),-40.),
(.166,1.13,53.,14200.,51.,.28,(-151.,-666.,112.),-47.),
(.136,1.35,54.,13100.,62.,-.13,(-178.,-622.,128.),-41.),
(.121,1.14,59.,12300.,69.,.43,(-166.,-572.,129.),-45.),
(.141,1.06,57.,14400.,61.,.52,(-164.,-639.,124.),-48.),
(.111,1.21,58.,12700.,54.,-.11,(-140.,-564.,88.),-43.),
(.149,1.17,56.,13200.,54.,.62,(-154.,-550.,126.),-47.),
(.087,.85,55.,11900.,52.,1.18,(-174.,-622.,96.),-32.),
(.132,1.07,51.,15400.,64.,.67,(-136.,-635.,72.),-38.),
(.058,.785,54.,14100.,44.,-.08,(-159.,-597.,82.),-35.),
(.08,.72,55.,15600.,39.,.31,(-164.,-599.,81.),-32.)
]
def run(name,samples=7,w=1280):
    out=ROOT/'Review'/name;out.mkdir(exist_ok=True,parents=True)
    factory=u.optics
    def f(n):
        s=factory(n)
        if n=='print.glsl':
            s=s.replace('.394+.015','.338+.006').replace('.283,.815','.225,.743')
        return s
    r,decor=u.rise.build(u.Skyway,f,'orbit',w,1)
    for i,C in enumerate(cases):
        u.layout=lambda t:pose(*C)
        pic=r.render(decor,52.,samples,shutter=.254)
        assert r.ctx.error=='GL_NO_ERROR'
        pic.save(out/('%06.2f.png'%float(i)))
        print(i,np.round(np.mean(np.asarray(pic)),2),flush=True)
    r.ctx.release()
if __name__=='__main__':run(sys.argv[1],*map(int,sys.argv[2:]))

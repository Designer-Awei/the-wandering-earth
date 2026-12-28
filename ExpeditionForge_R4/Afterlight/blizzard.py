"""Camera unit A. A practical road and the same distant engine as the climb.
The path is specified in metres in the ICE yard for 0-8.7 s, then in stack coordinates.
"""
from lens import *
from kiln import heavy,crown,Climb
from yard import districts,wiring,serial
SITE=v(3650.,-120.,0.)
R=rz(-85*pi/180)
def trucking(t):return 17.96*t+.065*t*t-83.6
def pan(points,kind=PchipInterpolator):
    data=v(points)
    return kind(data[:,0],data[:,1:],axis=0)
class Dolly:
    def __init__(self):
        self.tower=Climb()
        self.tracking=pan([
         # Local camera, point on truck, field, roll, lens
         [-.2,3.44,-4.6,.625,5.72,-2.54,1.25,76.,4.4,.0093],
         [.53,5.85,-5.29,.66,7.24,-2.37,1.38,73.,3.8,.0065],
         [1.61,11.45,-6.8,.93,7.41,-1.5,2.24,70.,1.2,.0043],
         [2.8,18.76,-9.87,1.67,6.42,-.37,3.12,67.,-.21,.003],
         [3.88,15.67,-19.46,3.95,3.21,.21,3.91,65.,-3.6,.001],
         [5.2,-4.91,-27.95,7.83,1.46,.66,3.22,64.,-2.11,0.],
         [6.09,-24.45,-20.1,10.65,4.8,-.63,4.33,64.,.47,0.],
         [6.88,-39.87,-6.66,14.7,19.,-1.74,7.91,63.,3.1,0.],
         [7.61,-40.24,.18,23.,65.,-1.,19.,64.,4.41,0.],
         [8.8,-28.,1.,35.,322.,-1.,38.,66.,4.85,0.]],CubicSpline)
        approach=[[6.34,-.44,-16.,11.97],[6.87,3.78,-6.76,14.76],[7.3,20.,-.91,25.21],
                  [7.82,107.,7.,75.],[8.18,258.,.36,180.],[8.49,531.,-75.,313.]]
        for t in [8.75,8.869,9.01,9.31,9.6]:
            approach.append([t,*(SITE+R@self.tower.at(t).eye)])
        self.flight=pan(approach)
    def at(self,t):
        x,y,z,a,b,c,fov,roll,fstop=self.tracking(t)
        weight=1.-smooth(1.,5.86,t)
        p=trucking(t)
        q=v(x,y,z)
        shake=v(.009*sin(t*7.7),.019*sin(26.*t)+.015*sin(8.58*t),.013*sin(t*16.)+.02*sin(t*9.31))*weight
        right=unit(v(a,b,c)-q+shake*.5)
        pos=q+v(p,0.,0.)+shake
        t1=smooth(6.35,7.13,t)
        pos=mix(pos,self.flight(max(t,6.34)),t1)
        top=self.tower.at(max(8.,t))
        if t>=8.75:pos=SITE+R@top.eye
        t2=smooth(6.78,8.67,t)
        bank=np.degrees(np.arcsin(top.right[2]))
        axis=unit(mix(right,R@top.forward,t2))
        roll=mix(roll,bank,t2)
        fov=mix(fov,math.degrees(math.atan(top.tangent))*2,t2)
        return Lens(pos,pos+axis,fov,roll,near=.111+smooth(6.,8.5,t)*2.189,far=22000.,
                    focus=np.linalg.norm(v(a,b,c)-q),iris=max(.0,fstop))
def works(pal):
    k=Kit(pal)
    rng=np.random.default_rng(7380);pick=rng.choice
    k.box((590.,0.,-.238),(4129.,2880.,.451),'Ground')
    for i in range(-17,52):
        x=i*9.
        for side in (-1,1):
            y=side*9.77
            k.box((x,y,.76),(.22,.24,1.79),'ColdSteel')
            k.box((x,y,1.57),(.235,.253,.37),'Orange')
            k.box((x,y,1.833),(.216,.245,.17),'Sodium' if i%3==1 else 'Amber')
            k.beam((x,y,.72),(x+8.81,y,.72),.105,'Steel',.31)
            k.beam((x,y,.42),(x+8.81,y,.42),.08,'Black',.13)
    # Transformer towers and the bridge that wipes the crane move.
    for no,x in enumerate([-122.,-87.,44.,108.,214.,418.]):
        height=[21.,15.,34.,45.,54.,79.][no]
        for s in (-1,1):
            y=18.61*s
            k.box((x,y,2.),(4.,3.41,5.4),'Steel')
            for i in (-1,1):
                for j in (-1,1):
                    k.box((x+1.21*i,y+j,height*.5),(.316,.346,height),'ColdSteel')
                for q in range(int(height/2.6)):
                    k.beam((x-1.21*i,y+1.,q*2.6),(x+1.21*i,y+1.,q*2.6+2.6),.124,'Steel')
                    k.beam((x+1.21*i,y+1.,q*2.6),(x+1.21*i,y-1.,q*2.6+2.6),.174,'ColdSteel')
                k.tube((x+1.51*i,y-1.,1.),(x+1.51*i,y-1.,height+1),.274,'Orange' if i==1 else 'Steel',12)
            k.box((x,y,height),(4.8,5.3,1.3),'ColdSteel')
            k.box((x,y,height+.62),(3.7,3.7,.3),'Snow')
            k.cyl((x,y,height+1.46),.076,1.87,'Steel',seg=7)
            k.cyl((x,y,height+2.6),.195,.454,'Warning',seg=8)
            for ix in (-1,1):
                for dy in (-1.,-.51,0.,.51,1.):
                   k.box((x+ix*2.4,y+dy,height-.41),(.075,.37,.25),'WhiteLamp' if ix==-1 else 'Sodium')
            if no<5:
                nxt=[-87.,44.,108.,214.,418.][no]
                top=[15.,34.,45.,54.,79.][no]
                for j in (-1,0,1):
                    def wire(u):return v(mix(x,nxt,u),y+j*1.12,mix(height,top,u)-sin(pi*u)*(nxt-x)*(.05+.005*j)-1.)
                    for m in range(22):
                       k.beam(wire(m/22),wire((m+1)/22),.077,'Black')
        for sign in (-1,1):
            for u in (height,height-2.5):
                k.box((x+1.35*sign,0,u),(.25,38.,.3),'ColdSteel')
            k.box((x+1.35*sign,0,height+.156),(.32,38.,.095),'Snow')
            for j in range(15):
                u=(j-7.5)*2.5
                k.beam((x+sign*1.35,u,height),(x+sign*1.35,u+2.5,height-2.5),.181,'Steel')
                k.beam((x+sign*1.35,u,height-2.5),(x+sign*1.35,u+2.5,height),.121,'ColdSteel')
                k.box((x,u,height-2.6),(3.6,.34,.31),'Steel')
                if j%2==0:k.box((x+1.51*sign,u,height-2.6),(.282,.282,.19),'Sodium')
    return k.get()
class Crossing:
    def __init__(self,r):
        self.r=r;self.dolly=Dolly()
        m=Model('ICE_01',r.pal)
        cab=Model('ICE_02',r.pal)
        truck=m.get([0,34,37,38,39,40]+list(range(56,68)))
        self.rig=r.add(assemble(truck,cab.get(),wiring(r.pal)))
        r.texture('serialTex',serial())
        self.wheels=[(r.add(m.get([j])),v(m.obj[j]['origin']))for j in range(41,53)]
        self.park=r.add(m.get(list(range(1,34))+[35,36,53,54,55,68]),transform((-20.,40.3,.98)),(1,))
        del m,cab
        city=Model('ICE_08',r.pal)
        material=city.get(select=lambda o:not o['name'].startswith(('Annex','Cooler','Engine','Exhaust','Firn','Portion','Shelf','Stream','Vortex')))
        self.quay=r.add(material,shadow=(1,))
        self.works=r.add(works(r.pal))
        self.foot=r.add(districts(r.pal,SITE),shadow=(1,))
        self.skyline=r.add(assemble(heavy(r.pal),crown(r.pal)),transform(SITE,R),(1,))
        self.objs=r.objects.copy()
        self.p=r.ctx.program(vertex_shader=glsl("flakes.vert"),fragment_shader=glsl("flakes.frag"))
        self.particles=314625
        self.dots=r.ctx.buffer(np.random.default_rng(4719).random((self.particles,4),dtype='f4').tobytes())
        self.flakes=r.ctx.vertex_array(self.p,[(self.dots,'4f /i','seed')])
        r.particles=self.snow
        r.sky()
    def snow(self,cam,t):
        if t>7.5:return
        r=self.r
        r.atmos.use();r.ctx.enable_only(gl.BLEND);r.ctx.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        for k,a in r.globals.items():put(self.p,k,a)
        tprev=t-.213/24.
        put(self.p,'vp',cam.vp(r.ar,(0.,0.)))
        put(self.p,'preVP',self.dolly.at(tprev).vp(r.ar,(0.,0.)))
        put(self.p,'previous',float(tprev))
        tex(self.p,'depth',r.depth,0)
        self.flakes.render(vertices=6,instances=self.particles)
        r.ctx.disable(gl.BLEND)
    def animate(self,t):
        r=self.r
        s=trucking(t)
        pos=v(s,0.,-.076)
        body=transform(pos+v(0.,0.,.023*sin(5.4*t)),rx(.0044*sin(3.36*t))@ry(.0026*sin(t*6.2)))
        self.rig.model=body
        for item,pivot in self.wheels:
            item.model=transform(pos+pivot,ry(s/1.34))@transform(-pivot)
        cam=self.dolly.at(t)
        r.objects=self.objs if t<7.64 else [self.quay,self.works,self.foot,self.skyline]
        sun=mix(unit((-.596,.773,.267)),R@unit((-.76,.483,.43)),smooth(5.68,8.8,t))
        r.globals.update(sun=unit(sun),rig=pos,exposure=.93+.08*(1.-smooth(.7,2.,t))-.02*smooth(6.,8.65,t))
        r.matrixlight(0,pos+v(2.,0.,2.5),17.,112.)
        r.matrixlight(1,pos+v(12.,0.,26.) if t<7.74 else SITE+v(0.,0.,1136.),171. if t<7.74 else 2460.,625. if t<7.74 else 4310.)
        return cam

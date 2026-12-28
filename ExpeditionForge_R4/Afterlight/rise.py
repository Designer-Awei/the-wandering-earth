"""Unbroken road, cooling clouds, burn, ion front and flight through the column."""
import blizzard as ice, lens, re
from lens import *
import wire_shades as ws
from azimuth import continuum
D=ROOT/'Vector'
def shader(n):return (D/n).read_text(encoding='utf8')
def corona(s):
    s=shift(s,'void main(){',shader('corona.glsl')+'\nvoid main(){')
    return shift(s,'color=vec4(c,1.);','color=vec4(glare(c,uv),1.);')
def shift(s,k,b):
    assert s.count(k)==1,(k,s.count(k))
    return s.replace(k,b)
# The path is in the frame of the pressure vessel. A floating origin is used for orbital units only.
BURN=continuum([
    # metre radius, height, look radial, look height, bearing, look offset, HFOV, roll
    [11.15,1523.,1219.,654.,1583.,-56.7,10.,81.,-17.6],
    [12.6,1160.,1799.,574.,2071.,-34.,22.,81.,-19.],
    [14.1,1290.,2615.,361.,2378.,-7.,11.,73.,-12.],
    [15.55,1736.,3504.,20.,2265.,18.5,3.,62.,-6.],
    [16.75,1915.,4031.,-22.,2248.,39.,1.,58.,-3.],
    [17.65,2117.,4094.,-17.,2356.,53.,.3,58.,-2.],
    [18.04,2350.,4155.,-15.,2420.,59.,0.,60.,-1.],
    [18.47,2625.,4108.,5.,2686.,66.,0.,64.,1.],
    [19.17,2584.,4603.,-9.,3011.,78.,-1.,69.,5.],
    [19.84,2116.,5357.,1.,3257.,89.,-.1,71.,9.],
    [20.47,1491.,6198.,0.,3873.,100.,0.,67.,12.],
    [20.98,809.,7095.,-139.,5232.,109.,0.,65.,9.],
    [21.42,268.,8105.,-285.,6912.,116.,0.,64.,5.],
    [21.76,54.,9058.,-421.,8051.,121.,0.,64.,2.],
    [22.3,-55.,10933.,-561.,10077.,129.,0.,66.,0.]
],CubicSpline)
def ignition(t):return (t-17.79)*2298.+max(t-17.79,0.)**2*518.
def kick(t):
    a=np.exp(-((t-18.031)/.278)**2)
    b=np.exp(-((t-21.34)/.36)**2)
    return .5*a+.15*b
def aim(t):
    dist,z,r,h,a,off,fov,roll=BURN(t)
    sh=kick(t)
    roll+=sh*(.37*math.sin(37.*t)+.748*math.sin(22.43*t))
    a+=sh*.139*math.sin(35.89*t)
    off+=sh*.126*math.sin(31.26*t)
    h+=sh*(8.4*math.cos(54.*t)+6.2*math.sin(36.17*t))
    an=math.radians(a)
    p=ice.SITE+ice.R@v(cos(an)*dist,sin(an)*dist,z)
    theta=math.radians(a+off)
    q=ice.SITE+ice.R@v(cos(theta)*r,sin(theta)*r,h)
    return Lens(p,q,fov,roll,near=2.3,far=32700.)
def roll0(c):return math.degrees(math.atan2(c.right[2],c.up[2]))
def fov0(c):return math.degrees(math.atan(c.tangent))*2.
def unify(a,b,z):
    p=mix(a.eye,b.eye,z)
    return Lens(p,p+unit(mix(a.forward,b.forward,z)),mix(fov0(a),fov0(b),z),mix(roll0(a),roll0(b),z),
        near=mix(a.near,b.near,z),far=mix(a.far,b.far,z),focus=mix(a.focus,b.focus,z),iris=mix(a.iris,b.iris,z))
class GroundLens(ice.Dolly):
    def __init__(self):
        super().__init__()
        # A single differentiable tracking path from the guardrail to the tower.
        t0=self.flight.x
        pts=self.flight(t0)
        # Open up the vertical clearance above the truss at x=44.
        # The traveller sees the crossbeam slide under them rather than filling the lens.
        pts[:,2]+=6.92*np.exp(-np.square((t0-7.46)/.332))
        self.flight=CubicSpline(t0,pts,axis=0)
    def at(self,t):
        if t<7.94:return super().at(t)
        if t<=13.47:
            a=self.tower.at(t)
            c=Lens(ice.SITE+ice.R@a.eye,ice.SITE+ice.R@a.aim,fov0(a),roll0(a),near=2.3,far=32700.)
            if t<8.7:return unify(super().at(t),c,smooth(7.97,8.70,t))
            if t<=11.55:return c
            return unify(c,aim(t),smooth(11.55,13.46,t))
        return aim(t)
def atmosphere(tag):
    s=ws.source(tag)
    if tag=='scatter.glsl':
        # Retain the same advected cloud volume and its seeds as the truck recedes.
        s=s[:s.index('vec4 torch(')]+ws.read('snow.glsl')+shader('pressure.glsl')
    if tag=='steel.glsl':
        head,body=s.split('void main(){',1)
        body=body.replace('scene','terrain')
        body=body.replace('length(wp.xy)','length(stack.xy)').replace('atan(wp.y,wp.x)','atan(stack.y,stack.x)')
        body=body.replace('vec3(0.,0.,2430.)-wp','yard+vec3(0.,0.,2430.)-wp')
        body=body.replace('smoothstep(18.,21.,clock)','smoothstep(17.76,18.41,clock)')
        body=shift(body,'emission*=.038+.112*smoothstep(14.,18.,clock);','emission*=.012+.135*smoothstep(14.,17.85,clock);')
        body=shift(body,'emission*=(.176+.512*bands+.51*prime+2.9*sweep);',r'''
        emission*=(.17+.41*bands+.52*prime+2.87*sweep);
        float arrival=17.72+length(stack.xy)*.00046;
        float wave=gauss((clock-arrival)*7.46);
        float ion=smoothstep(arrival-.06,arrival+.24,clock);
        emission=mix(emission,vec3(.153,.631,1.57)*luma(emission)*1.521,ion)*(1.+2.5*wave);''')
        body=shift(body,'if(terrain==0){\n    float a=length',r'''
 if(terrain==1){
     float sqr=length(stack.xy);
     float k=smoothstep(17.78,18.34,clock);
     vec3 emit=normalize(vec3(-stack.xy,2485.-stack.z));
     float pool=(.23+.77*clamp(dot(toShaft*n,emit),.0,1.))*gauss((stack.z-2298.)*.00155);
     vec3 halo=vec3(.123,.369,.97)*(k+crownPulse*.64);
     c+=albedo*pool*halo*exp(-sqr*.0008);
 }
 if(terrain==0){
    float a=length''')
        s=head+'\nuniform mat3 toShaft;uniform vec3 yard;uniform float crownPulse;\nvoid main(){\n  vec3 stack=toShaft*(wp-yard); int terrain=length(stack.xy)<1840.?1:0;\n'+body
    if tag=='print.glsl':
        s=shift(s,'if(scene==1)c=mix(c,pow(c,vec3(1.203,1.226,1.214)),smoothstep(8.91,11.26,clock)*(1.-smoothstep(20.,22.,clock)));',
            'c=mix(c,pow(c,vec3(1.203,1.226,1.214)),smoothstep(8.23,11.26,clock)*(1.-smoothstep(20.,21.54,clock)));')
        s=s.replace('c+=grain(gl_FragCoord.xy)*.0047;', 'c+=grain(gl_FragCoord.xy)*.0015;')
        s=corona(s)
    if tag=='spatial.glsl':
        s=s.replace('scene==1?2.:.08','mix(.08,2.,smoothstep(6.7,8.45,clock))')
        s=s.replace('scene==1?115.:scene==2?8.:4.3','mix(4.3,115.,smoothstep(6.7,8.45,clock))')
    return s
class Ascent(ice.Crossing):
    def __init__(self,r):
        super().__init__(r)
        self.dolly=GroundLens()
        self.fixed=False
        r.globals.update(yard=ice.SITE,toShaft=ice.R.T)
    def animate(self,t):
        r=self.r
        s=ice.trucking(t)
        pos=v(s,0.,-.076)
        if t<=8.27:
            self.rig.model=transform(pos+v(0.,0.,.023*sin(5.4*t)),rx(.0044*sin(3.36*t))@ry(.0026*sin(t*6.2)))
            for part,pivot in self.wheels:part.model=transform(pos+pivot,ry(s/1.34))@transform(-pivot)
        cam=self.dolly.at(t)
        r.objects=self.objs if t<8.26 else [self.quay,self.works,self.foot,self.skyline]
        sun=mix(unit((-.596,.773,.267)),ice.R@unit((-.76,.483,.43)),smooth(5.68,8.79,t))
        ev=.93+.08*(1.-smooth(.7,2.,t))-.02*smooth(6.,8.65,t)-.35*smooth(13.17,16.47,t)-.225*smooth(17.93,18.86,t)-.074*smooth(20.,20.87,t)+.438*smooth(21.34,21.63,t)
        r.globals.update(sun=unit(sun),rig=pos,exposure=float(ev),frontTop=ignition(t),
             liftIgnition=smooth(17.734,17.922,t),crownPulse=float(np.exp(-((t-18.047)/.29)**2)))
        if not self.fixed:
            z=smooth(6.9,8.77,t)
            r.matrixlight(0,mix(pos+v(2.,0.,2.5),ice.SITE+v(0.,0.,2224.),z),mix(17.,965.,z),mix(112.,3700.,z))
            z=smooth(7.18,8.57,t)
            r.matrixlight(1,mix(pos+v(12.,0.,26.),ice.SITE+v(0.,0.,1136.),z),mix(171.,2460.,z),mix(625.,4310.,z))
            self.fixed=t>8.792
        return cam
def build(variant,shade,mode,w,q):
    backup=lens.glsl
    try:
        lens.glsl=shade
        r=Renderer(w,2*round(w*27/128),q,mode)
    finally:lens.glsl=backup
    return r,variant(r)
def stage(w,q):return build(Ascent,atmosphere,'ice',w,q)
def review(factory,label,times,w=960,n=3,quality=0):
    out=ROOT/'Review'/label;out.mkdir(exist_ok=True,parents=True)
    r,decor=factory(w,quality)
    for t in sorted(times):
        st=time.perf_counter()
        pic=r.render(decor,t,n,shutter=.254)
        assert r.ctx.error=='GL_NO_ERROR'
        pic.save(out/('%06.2f.png'%t))
        print('t=%5.2f mean=%.2f %.3f s'%(t,np.mean(np.asarray(pic)),time.perf_counter()-st),flush=True)
    r.ctx.release()
def main(factory):
    review(factory,sys.argv[1],list(map(float,sys.argv[5:])),*map(int,sys.argv[2:5]))
if __name__=='__main__':main(stage)

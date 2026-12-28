"""Accelerating alongside B4. Match the actual scale and angular velocity of the passing rings."""
import wire
from wire import *
import rise
BRIDGE=21.65
FALL=35.4
START=21.51
# Sled frame, positive Z. First we see only the twin rails, then the crown, then the shoe motors.
knots=[
 [21.28,64.,-17.,104.,99.,5.7,65.,-1.],
 [21.65,57.,-17.,63.,61.,5.7,65.,-1.],
 [21.96,51.,-17.8,32.5,32.,5.2,64.,-1.9],
 [22.145,47.,-18.3,14.1,15.5,3.8,64.,-2.7],
 [22.315,43.6,-19.2,.74,2.3,.59,66.,-4.],
 [22.51,41.5,-20.5,-9.2,-1.64,-4.6,68.,-5.1],
 [22.77,39.,-21.6,-12.,.46,-8.9,66.,-6.2],
 [23.18,34.,-21.5,-6.21,2.46,-9.,60.,-6.5],
 [23.66,28.1,-16.4,1.,2.4,-1.5,58.,-4.83],
 [24.,24.,-9.7,3.6,2.62,4.17,61.,-3.],
 [24.26,*DOLLY(24.26)],[24.56,*DOLLY(24.56)],[24.87,*DOLLY(24.87)]
]
sweep=continuum(knots,CubicSpline)
reference=wire.DOLLY
def movement(t):
    if t>=24.45:return reference(t)
    curve=sweep(t)
    if t>=24.13:curve=mix(curve,reference(t),smooth(24.13,24.45,t))
    # One controlled wake as the vehicle crosses our sightline, then settle into the chase.
    j=math.exp(-((t-22.446)/.226)**2)
    curve[3]+=j*.16*sin((t-22.4)*33.)
    curve[4]+=j*.47*sin((t-22.4)*28.31)
    return curve
wire.DOLLY=movement
def optics(n):
    s=wire_shades.code(n)
    if n=='scatter.glsl':
        s=rise.shift(s,'float veil=1.-smoothstep(22.22,24.42,clock);','float veil=.307*(1.-smoothstep(21.94,23.21,clock));')
        s=rise.shift(s,'float splash=gauss((clock-26.01)*4.75);','float splash=gauss((clock-26.01)*4.75)+.612*gauss((clock-32.09)*5.2);')
        s=rise.shift(s,'float flare=gauss((clock-21.93)*2.51);','float flare=.275*gauss((clock-21.72)*4.95);')
        s=rise.shift(s,'float b=smoothstep(21.79,22.6,clock)','float b=smoothstep(21.53,22.11,clock)')
        s=rise.shift(s,'c=throughAir(c,dir,d,z);',r'''
        c=throughAir(c,dir,d,z);
        float near0=1.-smoothstep(21.88,22.52,clock);
        vec2 cell=uv-.5;
        float b=cell.x-.088*cell.y;
        float strength=gauss((b+.064)*4.1)*.38+gauss(b*4.03)*.19;
        c+=vec3(.151,.54,.91)*strength*near0*(.74+.26*sin(54.*b));
        c+=vec3(.067,.122,.224)*near0;
        if(z<1.) {
            float passing=(gauss((clock-32.08)*5.57)+gauss((clock-25.65)*5.32));
            c+=vec3(.056,.127,.234)*passing*(1.-smoothstep(8.,48.,d));
        }
        ''')
    if n=='print.glsl':
        s=rise.corona(s.replace('c+=grain(gl_FragCoord.xy)*.0047;','c+=grain(gl_FragCoord.xy)*.0015;'))
    return s
class Sprint(Wire):
    def animate(self,t):
        cam=super().animate(t)
        g=self.r.globals
        g['drive']+=.385*math.exp(-((t-22.674)/.494)**2)
        g['exposure']+=.091*math.exp(-((t-22.76)/1.14)**2)
        return cam
def stage(w,q):return rise.build(Sprint,optics,'orbit',w,q)
def audit():
    times=np.arange(21.588,35.65,.002)
    pos=np.array([wire.frame(t)[0].eye for t in times])
    radius=np.linalg.norm(pos[:,:2]-np.array([-.68,0.]),axis=-1)
    z=pos[:,2]+travelled(times)
    def edge(level,k):
        vv=np.load(HOME/(k+'.npz'))['v'][:,:3]
        dist=np.linalg.norm(vv[:,:2],axis=1).max()
        return np.hypot(np.maximum(0.,radius-dist),np.maximum(0.,abs(z-level)-abs(vv[:,2]).max()))
    offsets=[np.hypot(pos[:,0]-x,pos[:,1]-y)-.55 for x in (-25.88,24.52)for y in (-31.2,31.2)]
    test={'stay':min(i.min()for i in offsets),'sled':(-pos[:,0]).min()-7.275,
            'exchange':edge(520.478,'Exchange').min(),'tier':edge(1530.52,'InductionTier').min()}
    print(test)
    assert min(test.values())>2.2
    (ROOT/'Review/VectorClearance.json').write_text(json.dumps(dict(samples=len(z),units='m',**test),indent=1),encoding='utf8')
if __name__=='__main__':
    if sys.argv[1]=='audit':audit()
    else:rise.main(stage)

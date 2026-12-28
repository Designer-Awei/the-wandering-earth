"""An Earth in kilometres, ship in metres. The two cameras share one optical centre and orientation."""
from lens import *
from dock import garnish,titles
def continuum(knots,kind=PchipInterpolator):
    a=v(knots)
    return kind(a[:,0],a[:,1:],axis=0)
PATH=continuum([
# seconds  altitude   longitude  depression yaw  bank  field
 [21.25,14.,-.00136,62.,0.,9.,56.],
 [21.72,19.,-.00172,58.,0.,7.,56.],
 [22.46,38.,-.00327,49.,0.,5.,57.],
 [23.80,81.,-.00776,31.,0.,3.,61.],
 [25.40,130.,-.0126,17.,0.,-4.,69.],
 [26.55,179.,-.019,11.,0.,-6.,73.],
 [28.08,360.,-.023,25.,.0,-4.,70.],
 [29.57,706.,-.07,43.,-1.,0.,63.],
 [31.,1630.,-.217,53.,-.86,3.,58.],
 [32.55,5590.,-.443,67.,2.54,4.,56.],
 [34.5,16700.,-.865,84.,7.5,2.1,55.],
 [36.4,35100.,-1.281,89.,11.,.99,57.],
 [38.3,43700.,-1.574,91.,13.,.4,59.],
 [41.,47600.,-1.703,92.2,13.5,.22,59.],
 [44.6,49200.,-1.749,92.8,13.75,.06,59.]])
TRACK=continuum([
 [31.,-13.,570.,32.,22.],
 [34.,-29.,168.,23.,12.],
 [35.3,-33.,58.,19.,7.],
 [35.89,-36.,.5,17.,4.],
 [36.85,-42.,-88.,12.,-.3],
 [38.5,-55.,-243.,5.,-4.],
 [41.,-87.,-419.,-2.,-7.],
 [44.6,-111.,-520.,-6.,-8.] ],CubicSpline)
def CLOSE(t):
    path=TRACK(t)
    path[...,2]+=7.*np.exp(-((np.asarray(t)-36.14)/1.4)**2)
    return path
def engines():
    rng=np.random.default_rng(17046)
    field=[[0.,0.,1.,11.,203.,17.1]]
    for i in range(1,2872):
        rad=(sqrt(i)*96.+rng.uniform(-33.,37.))
        a=2.3999632297*i+.84*rng.random()/(sqrt(i))
        if rad>312. and (rng.uniform(2541,6801)<rad or sin(rad*.005+2.*a)*sin(rad*.009-3.*a)>.57):continue
        u=rad/6371.
        station=[sin(u)*cos(a),sin(u)*sin(a),cos(u)]
        # The stations closer to the sea only carry one engine.
        count=1 if rad<304. else rng.choice([1,2,3,4],p=[.78,.13,.055,.035])
        for j in range(count):
            phi=a+.4+j*1.2566
            point=unit(v(station)+(v(cos(phi),sin(phi),0.)*.0026 if j else 0.))
            height=rng.uniform(57.,149.)*(.68 if j else 1.)
            t=21.04+.157*sqrt(rad)+.715*rng.random()-.15*sin(a*7.)+.13*j
            field.append([*point,rng.uniform(6.3,8.7),height,t])
    return np.array(field,'f4')
class Orbit:
    def __init__(self,r):
        self.r=r
        for key,file in [('planetTex','Earth.jpg'),('spaceTex','Starfield.png'),('weatherTex','Clouds_Mask.jpg'),('nightTex','Night.jpg')]:
            r.texture(key,TEX/('T_ORB_'+file),mono=key=='weatherTex')
        self.solar=unit((.111,.98,.223))
        self.p=r.ctx.program(vertex_shader=glsl("plumes.vert"),fragment_shader=glsl("plumes.frag"))
        columns=engines()
        self.b=r.ctx.buffer(columns.tobytes())
        self.mesh=r.ctx.vertex_array(self.p,[(self.b,'3f 3f /i','foot','attr')])
        self.n=len(columns)
        r.particles=self.plumes
        craft=Model('ORB_02',r.pal)
        hull=moved(craft.get(select=lambda o:o['low'][1]>183),transform(r=rz(-.83))@transform((0.,-360.,0.)))
        self.station=r.add(assemble(hull,garnish(r.pal)))
        r.texture('typeface',titles())
        self.visible=list(r.objects)
        r.sky()
    def plumes(self,cam,t):
        if t>=39:return
        r=self.r
        r.atmos.use();r.ctx.enable_only(gl.BLEND);r.ctx.blend_func=gl.ONE,gl.ONE
        for k,a in r.globals.items():put(self.p,k,a)
        self.mesh.render(vertices=6,instances=self.n)
        r.ctx.disable(gl.BLEND)
    def animate(self,t):
        r=self.r
        height,theta,depression,skew,bank,fov=PATH(t)
        dip,yaw,phi=np.radians([depression,skew,bank])
        N=v(0.,sin(theta),cos(theta));T=v(0.,cos(theta),-sin(theta));R=v(1.,0.,0.)
        forward=cos(dip)*T-sin(dip)*N
        vert=np.cross(R,forward)
        F=forward*cos(yaw)+R*sin(yaw)
        side=R*cos(yaw)-forward*sin(yaw)
        X=cos(phi)*side+sin(phi)*vert
        Y=cos(phi)*vert-sin(phi)*side
        x,y,z,roll=CLOSE(max(t,31.))
        at=v(x,y,z)
        cam=Lens(at,at+v(0.,1.,0.),fov,roll,near=.16,far=2400.,focus=max(12.,abs(y)),iris=.0015)
        axis=np.column_stack((X,Y,F))@np.column_stack((cam.right,cam.up,cam.forward)).T
        ev=.575+.295*smooth(28.,35.,t)
        r.globals.update(axis=axis,planetEye=N*(6371.+height),solar=self.solar,sun=axis.T@self.solar,exposure=ev)
        self.station.model=transform(r=rz(.52)@rx(.215)@ry(-.12+(t-38.)*.034))
        r.objects=self.visible if t>33.25 else []
        if r.objects:
            r.matrixlight(0,(x,0,z),46.,420.)
            r.matrixlight(1,(0.,0.,0.),173.,412.)
        return cam

"""Homecoming. One uninterrupted orbital swing around the team's ORB_02."""
from azimuth import *
import rise, clearance
from wire_shades import source
def optics(n):
    s=source(n)
    if n=='print.glsl':
        s=s.replace('clock','(clock-10.)').replace('float (clock-10.),','float clock,').replace('fclip,(clock-10.),','fclip,clock,')
        s=s.replace('.394+.015','.331+.008').replace('.283,.815','.225,.743')
        s=s.replace('c+=grain(gl_FragCoord.xy)*.0047;','c+=grain(gl_FragCoord.xy)*.0015;')
    if n=='scatter.glsl':
        s=rise.shift(s,'float t=smoothstep(22.,33.,clock);','float t=smoothstep(32.,43.,clock);')
        s=rise.shift(s,'vec2 surface=sphereHit(planetEye,dir,R);','vec2 surface=sphereHit(planetEye,dir,R); if(surface.x<0.)surface=vec2(1.e9,-1.e9);')
        s=rise.shift(s,'float sunD=length(d-solar);','float sunD=length(d-solar); b*=1.-.38*smoothstep(36.,46.,clock);')
        s=rise.shift(s,'c=land(n,dir,mip);',r'''
        c=land(n,dir,mip);
        // Diffuse moonlight on ice and clouds on the night side.
        float limb=1.-sat(dot(n,-dir));
        vec2 lat=chart(n);
        vec3 orig=textureLod(planetTex,lat,mip).xyz;
        float snow=clamp(orig.r*2.71-.126,.0,1.);
        float rain=textureLod(weatherTex,lat,mip+.44).x;
        vec3 nightLight=textureLod(nightTex,lat,mip+.12).rgb;
        float b=sat(.095+snow*.327+rain*.829);
        float a=smoothstep(4400.,10400.,dist);
        vec3 earthcol=vec3(.029,.082,.19)*b*(.195+.46*limb+.71*limb*limb);
        float rim=pow(limb,3.);
        earthcol+=vec3(.0031,.021,.076)*rim;
        earthcol+=pow(nightLight,vec3(1.9))*vec3(1.49,.648,.169)*(.43+1.06*limb);
        earthcol+=(.56+.44*rain)*vec3(.49,.289,.16)*gauss(length(dir-solar)*5.77)*rim;
        c+=a*earthcol*(1.-smoothstep(-.126,.07,dot(solar,n)));
        ''')
        s=rise.shift(s,'if(upper.y<.0)return c;',r'''
        float edge=length(cross(planetEye,dir))-R;
        float diffuse=gauss(edge/356.)*.0848+.225*gauss(edge/143.)+.016*gauss(edge/910.);
        float daylight=pow(sat(dot(dir,solar)),24.);
        float radius=length(dir-solar);
        float rr=smoothstep(4470.,10156.,length(planetEye)-R);
        vec3 halo=vec3(.048,.258,.636)*diffuse*(.46+.69*daylight)*rr;
        halo+=gauss(radius*9.63)*vec3(1.,.523,.168)*rr*(.621*gauss(edge/74.)+.23*gauss(edge/157.)+.036*gauss(edge/345.));
        if(upper.y<.0)return c+halo;''')
        s=rise.shift(s,'float around=smoothstep','c+=halo;float around=smoothstep')
        s=rise.shift(s,'color=vec4(c+vec3(2.26,3.04,4.1)*flare,1.);','color=vec4(c,1.);')
    if n=='steel.glsl':
        s=rise.shift(s,'if(matid==9)emission*=.097+1.76*gauss(sin(clock*2.76)*7.5);',r'''
        c+=edge*pow(sat(dot(n,sun)*.5+.5),4.)*vec3(.364,.184,.097);
        c*=vec3(1.104,1.045,.968);
        if(matid==9)emission*=.118+1.46*gauss(sin(clock*2.39)*3.5);
        ''')
    return s
def mount(t):
    return rz(.52)@rx(.215)@ry(-.12+(t-38.)*.034)
ROUTE=continuum([
 [28.08,360.,-.023,25.,.0,-4.,70.],
 [29.57,706.,-.07,43.,-1.,0.,63.],
 [31.,1630.,-.217,53.,-.86,3.,58.],
 [32.55,4420.,-.443,62.8,2.54,4.,56.],
 [34.5,7460.,-.867,72.,7.5,4.71,55.],
 [36.4,9768.,-1.255,75.,11.,7.83,56.],
 [38.3,10900.,-1.476,73.,14.4,13.3,56.55],
 [39.83,11354.,-1.493,70.4,16.9,17.7,56.9],
 [41.9,11650.,-1.4427,68.356,18.269,21.761,57.],
 [44.6,11840.,-1.4198,67.71,18.66,23.45,57.12]])
def flight(t):
    if t<28.08:return PATH(t)
    a=smooth(28.08,30.1,t)
    return (1.-a)*PATH(t)+a*ROUTE(t)
FALLBACK=continuum([
 [36.,-36.4,-12.,18.,3.9],
 [36.85,-42.,-88.,16.,-.3],
 [38.5,-68.,-286.,49.,-17.2],
 [40.4,-115.,-492.,91.,-32.2],
 [41.9,-141.,-600.,107.,-40.],
 [44.6,-160.,-687.,119.,-43.3]],CubicSpline)
def track(t):
    if t<36.75:return CLOSE(t)
    a=smooth(36.75,38.9,t)
    return (1.-a)*CLOSE(t)+a*FALLBACK(t)
def layout(t):
    h,theta,dip,yaw,bank,fov=flight(t)
    dip,yaw,bank=np.radians((dip,yaw,bank))
    normal=v(0.,sin(theta),cos(theta))
    fw=cos(dip)*v(0.,cos(theta),-sin(theta))-sin(dip)*normal
    x=v(1.,0.,0.);up=np.cross(x,fw)
    forward=fw*cos(yaw)+x*sin(yaw);side=x*cos(yaw)-fw*sin(yaw)
    X=cos(bank)*side+sin(bank)*up
    Y=cos(bank)*up-sin(bank)*side
    px,py,pz,roll=track(max(t,31.))
    pos=v(px,py,pz)
    cam=Lens(pos,pos+v(0.,1.,0.),fov,roll,near=.16,far=3902.,focus=max(12.,abs(py)),iris=.0015)
    axis=np.column_stack((X,Y,forward))@np.column_stack((cam.right,cam.up,cam.forward)).T
    return cam,axis,normal*(6371.+h)
def radiators(pal):
    # The ORB_02 three pairs of long booms. Shade the deployable radiator banks along
    # the existing booms, leaving the end clear for the navigation lights.
    k=Kit(pal)
    for j in range(3):
        m=ry(-1.426+j*tau/3.)
        def p(x,y,z):return m@v(37.56+.0376*(y-196.)+x,y,z)
        def box(x,y,z,w,l,h,material):
            k.box(p(x,y,z),(w,l,h),material,m@rz(-.03758))
        for y in [74.,104.,126.,151.8,177.55,195.41]:
            box(0.,y,0.,1.24,1.3,11.72,'Invar')
            box(-.74,y,0.,.28,.69,8.5,'Black')
            for side in (-1.,1.):
                box(0.,y,side*5.25,2.8,3.4,2.3,'ColdSteel')
                box(1.5,y,side*5.25,.33,2.32,1.75,'Bone')
                box(0.,y+.12,side*5.25,3.042,.32,2.63,'Copper')
                if y>195:box(0.,y+1.81,side*5.25,1.59,1.27,1.21,'Warning')
        for y in [88.9,115.2,139.,164.64]:
            for z in [-1.,1.]:
                box(0.,y,z*2.33,.443,21.59,4.23,'Tungsten')
                box(-.19,y,z*2.33,.22,20.3,4.03,'Cells')
                box(.22,y,z*2.33,.22,20.3,4.03,'Cells')
                for i in range(11):
                    box(0.,y-10.16+i*2.032,z*2.33,.751,.101,4.202,'Invar')
                box(0.,y,z*4.51,.839,21.53,.14,'Kapton')
        box(0.,136.,0.,.954,120.,.5,'BrightAlloy')
        for z in [-1.,1.]:
            k.tube(p(.71,178.,0.),p(.71,195.,5.24*z),.262,'Steel',8)
        box(.0,195.4,0.,3.12,2.91,4.4,'Ivory')
        box(.0,197.1,0.,1.88,1.13,2.67,'Invar')
        box(.0,197.8,0.,.37,.56,2.54,'Amber')
    return k.get()
class Skyway(Orbit):
    def __init__(self,r):
        super().__init__(r)
        self.banks=r.add(radiators(r.pal))
        self.visible=r.objects[:]

    def plumes(self,cam,t):
        if t>=45:return
        r=self.r
        r.atmos.use();r.ctx.enable_only(gl.BLEND);r.ctx.blend_func=gl.ONE,gl.ONE
        for k,a in r.globals.items():put(self.p,k,a)
        put(self.p,'clock',float(t-10.))
        self.mesh.render(vertices=6,instances=self.n)
        r.ctx.disable(gl.BLEND)
    def animate(self,t):
        s=t-10.
        r=self.r
        cam,A,N=layout(s)
        rot0=mount(s)
        self.station.model=self.banks.model=transform(r=rot0)
        ev=.575+.295*smooth(28.,35.,s)
        r.globals.update(planetEye=N,axis=A,solar=self.solar,sun=A.T@self.solar,exposure=ev)
        r.objects=self.visible if s>33.25 else []
        if r.objects:
            r.matrixlight(0,(cam.eye[0],0.,cam.eye[2]),46.,420.)
            r.matrixlight(1,(0.,6.,0.),204.,487.)
        return cam
def stage(w,q):return rise.build(Skyway,optics,'orbit',w,q)
def audit():
    g=clearance.geometry()
    t=np.arange(33.19,44.,.004)
    xyz=np.stack([layout(q)[0].eye for q in t])
    pal=Palette()
    Model('ORB_02',pal)
    vtx,idx=radiators(pal)
    tri=vtx[idx,:3].astype('d');cent=tri.mean(axis=1)
    r=np.linalg.norm(tri-cent[:,None],axis=-1).max(axis=1)
    for lo,hi in [(-.1,2.),(2.,15.),(15.,100.)]:
        sel=(r>lo)&(r<=hi)
        if sel.any():g.append([hi,clearance.cKDTree(cent[sel]),tri[sel]])
    base=clearance.measure(t,xyz,g,bound=6.8)
    info=dict(steps=len(t),station=float(np.min(base)),t=float(t[np.argmin(base)]))
    print(info)
    assert info['station']>1.5
    (ROOT/'Review/HarborClearance.json').write_text(json.dumps(info,indent=1),encoding='utf8')
if __name__=='__main__':
    if sys.argv[1]=='audit':audit()
    else:rise.main(stage)

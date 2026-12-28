"""Flexible crew restraint and detachable insulated replenishment cassette.

All dimensions are centimetres in the spine_03 socket, +X anterior, +Y starboard.
Each part is a physically sculpted arrangement of sewn pads, webbings and hardware.
No input mesh, bake, external texture, scene setting or random state is modified.
"""
from hardkit import *

CAN='PS_Canvas'
TAP='PS_Tape'
DRK='PS_Dark'
X=np.array((1.,0.,0.))
Y=np.array((0.,1.,0.))
Z=np.array((0.,0.,1.))
arr=lambda a:np.asarray(a,dtype=float)
sn,cs,ex=np.sin,np.cos,np.exp

def ease(a):
    a=np.clip(a,0.,1.)
    return a*a*(3.-2.*a)
def gauss(a):return ex(-(a*a))
def delta(a,i=0,closed=False):
    d=np.roll(a,-1,i)-a
    if not closed:
        d=np.moveaxis(d,i,0);d[-1]=d[-2];d=np.moveaxis(d,0,i)
    d=norm(d)
    j=np.roll(d,1,i)
    if not closed:
        j=np.moveaxis(j,i,0);j[0]=j[1];j=np.moveaxis(j,0,i)
    return norm(d+j)
def source_shape(m,pts,tris,normal,k,flip=False):
    # A unit normal per loop is shared only across truly continuous surfaces.
    p=arr(pts).reshape(-1,3);f=np.asarray(tris,'i').reshape(-1,3)
    if flip:f=f[:,::-1]
    vec=p[f]
    area=np.cross(vec[:,1]-vec[:,0],vec[:,2]-vec[:,0])
    good=np.sum(area*area,axis=1)>4.e-12
    if not np.all(good):f=f[good];area=area[good]
    fn=norm(area)
    if normal is None:
        n=np.repeat(fn[:,None],3,1)
    else:
        n=norm(arr(normal).reshape(-1,3))[f]*(-1. if flip else 1.)
        n=np.where(np.sum(n*fn[:,None],axis=2,keepdims=True)>.19,n,fn[:,None])
    off=len(m.points)
    m.points.extend(p.tolist());m.tris.extend((f+off).tolist())
    m.nos.extend(n.tolist());m.tones.extend([swatch(k)]*len(f))
    m.labels.extend([slot(k)]*len(f));m.parts+=1
def grid(m,a,k,ring=False,loop=False,reverse=False,caps=False):
    # Row is longitudinal. The perimeter runs CCW as viewed from the far end.
    a=arr(a);r,w,_=a.shape
    n=np.cross(delta(a,1,ring),delta(a,0,loop))
    ii=np.arange(r*w).reshape(r,w)
    jj=ii if ring else ii[:,:-1]
    aa=jj if loop else jj[:-1]
    bb=aa-aa%w+(aa+1)%w
    cc=(bb+w)%(r*w);dd=(aa+w)%(r*w)
    f=np.stack([aa,bb,cc,cc,dd,aa],-1).reshape(-1,3)
    source_shape(m,a,f,n,k,reverse)
    if caps and ring and not loop:
        for i in (0,-1):
            edge=a[i];c=edge.mean(0)
            ff=np.stack([np.full(w,w),np.arange(w),np.roll(np.arange(w),-1)],-1)
            source_shape(m,np.vstack([edge,c]),ff,None,k,(i==0)^reverse)
def path(keys,n,recursive=False):
    """Arc-length-sampled Hermite curve. Repeated points are ignored."""
    k=arr(keys);q=np.linalg.norm(np.diff(k,axis=0),axis=1)
    k=k[np.r_[True,q>1e-5]]
    if len(k)<2:raise ValueError(keys)
    v=np.diff(k,axis=0)
    d=np.linalg.norm(v,axis=1);s=np.r_[0.,np.cumsum(d)]
    dv=norm(v);t=np.vstack([dv[0],(dv[1:]+dv[:-1])*.5,dv[-1]])
    a=np.linspace(0.,s[-1],n)
    p=np.clip(np.searchsorted(s,a)-1,0,len(k)-2)
    u=((a-s[p])/d[p])[:,None];h=d[p,None]
    m=ease(u)
    return (1.-m)*k[p]+m*k[p+1]+h*(u*(1.-u)**2*t[p]-(1.-u)*u*u*t[p+1])
def axes(a,u=Y,closed=False):
    # Project a known fabric warp axis onto the normal plane at each knot.
    t=delta(a,0,closed)
    u=arr(u)
    v=norm(np.cross(t,u))
    if np.min(np.linalg.norm(v,axis=1))<.05:
        # Non-planar sections need a continuous transported normal.
        b=np.zeros_like(t);b[0]=C(t[0]).orthogonal().normalized()
        for i in range(1,len(b)):
            b[i]=C(t[i-1]).rotation_difference(C(t[i]))@C(b[i-1])
        v=norm(np.cross(t,b))
    return np.cross(v,t),v,t
def hose(m,a,r,k,n=6,closed=False,u=None,flat=1.):
    # Slim rubber seals and piping, using parallel transport at corners.
    a=arr(a)
    if u is None:
        t=delta(a,0,closed);u=np.zeros_like(t)
        u[0]=C(t[0]).orthogonal().normalized()
        for i in range(1,len(t)):
            u[i]=C(t[i-1]).rotation_difference(C(t[i]))@C(u[i-1])
    b,c,t=axes(a,u,closed)
    theta=np.arange(n)*tau/n
    g=a[:,None,:]+np.broadcast_to(arr(r),(len(a),))[:,None,None]*(cs(theta)[None,:,None]*b[:,None,:]+flat*sn(theta)[None,:,None]*c[:,None,:])
    grid(m,g,k,True,closed,caps=not closed)
def turned(m,p,d,section,k,n=16,solid=True,closed=False,u=None):
    """Profile lathe. Section pairs are (axial offset, radius)."""
    p=arr(p);t=norm(arr(d));q=arr(section)
    b=arr(C(t).orthogonal().normalized()) if u is None else norm(np.cross(np.cross(t,u),t))
    c=np.cross(t,b)
    theta=np.arange(n)*tau/n
    g=p+q[:,0,None,None]*t+q[:,1,None,None]*(cs(theta)[:,None]*b+sn(theta)[:,None]*c)
    grid(m,g,k,True,closed,caps=solid and not closed)
def annulus(m,p,d,ri,ro,th,k,n=20,edge=.0,u=None):
    a=th*.5;b=min(edge,(ro-ri)*.38,th*.43)
    q=[(-a,ri),(-a,ro),(a,ro),(a,ri)] if b<.001 else [
        (-a,ri+b),(-a,ro-b),(-a+b,ro),(a-b,ro),(a,ro-b),(a,ri+b),(a-b,ri),(-a+b,ri)]
    turned(m,p,d,q,k,n,False,True,u)
def screw(m,p,d=X,r=.217,bright='edge',star=False):
    # Recessed socket inside a turned shoulder, never overlay coplanar caps.
    p=arr(p);d=norm(arr(d))
    turned(m,p,d,[(-.32*r,r*.98),(.012*r,r),(.11*r,r*.86),(.13*r,.53*r)],bright,10)
    turned(m,p,d,[(.13*r,r*.51),(.149*r,r*.4)],'mute',6)
    if star:
        u=arr(C(d).orthogonal().normalized())*.27*r
        for a in [u,np.cross(d,u)]:
            c=p+d*.16*r
            hose(m,[c-a,c+a],r*.053,'steel',4,u=d)
def along(p,normal=X,up=Z):
    n=norm(arr(normal));u=norm(np.cross(arr(up),n));v=np.cross(n,u)
    b=arr(p)
    def pt(x=0.,y=0.,z=0.):return b+arr(x)[...,None]*n+arr(y)[...,None]*u+arr(z)[...,None]*v
    return pt,n,u,v
def basis(n,u,v):return Matrix(np.stack([n,u,v],axis=1).tolist())
def plaque(m,p,d,up,w,h,name):
    f,n,u,v=along(p,d,up)
    m.plaque(arr(p),-u*w,v*h,name,'PS_Patch')
def edge_points(a):
    return np.concatenate([a[0,:-1],a[:-1,-1],a[-1,:0:-1],a[:0:-1,0]])
def smooth_corner(x,y,w,h,r):
    if not r:return x,y
    a=np.clip((abs(x)-w+r)/r,0.,1.);b=np.clip((abs(y)-h+r)/r,0.,1.)
    return x-np.sign(x)*r*a*(1.-np.sqrt(1.-.5*b*b)),y-np.sign(y)*r*b*(1.-np.sqrt(1.-.5*a*a))
def softfold(x,y,w,h,seed,amount=1.,anchors=()):
    # Small dart folds radiate obliquely from actual fastening points.
    rng=np.random.default_rng(int(seed))
    z=.029*sn(x*1.29+.67*y+seed)*cs(y*1.88+.8*sn(x*.79))+.022*cs(y*2.3-x*1.31+seed)
    for i in range(4):
        a,b=(y,x) if i>=2 else (x,y)
        half,span=(h,w)if i>=2 else(w,h)
        dist=half-a*(1 if i%2==0 else -1)
        d=b+seed*2.1+i
        z+=(.049*cs(3.63*d+.7*sn(2.*d)+dist*.9)+.036*cs(d*5.19-dist*1.67))*ex(-dist*.97)
        for j in range(max(2,int(span*.42))):
            t0=rng.uniform(-.88,.88)*span
            width=rng.uniform(.21,.62)
            pitch=rng.uniform(-.85,.85)
            length=min(half*1.4,rng.uniform(1.2,5.5))
            height=rng.uniform(.09,.27)
            rate=rng.uniform(-1.,1.)
            t=(b-t0+pitch*dist+.19*sn(rate*dist))/(width+.105*dist)
            z+=height*(.65*gauss(t+1.43)-gauss(t)+.24*gauss(t-1.7))*gauss(dist/length)
    for ax,ay,ang,length,height in anchors:
        s,c=sin(ang),cos(ang)
        for rr in (-.3,.03,.21):
            q=(x-ax)*c+(y-ay)*s
            t=((y-ay)*c-(x-ax)*s+q*rr+.08*sn(q*1.8+seed))/(.22+.11*abs(q))
            z+=height*(gauss(t+1.17)-gauss(t))*gauss(q/length)*ease(q+.8)
    return z*amount
def pad(m,p,w,h,depth,k=CAN,n=X,up=Z,r=.72,turn=.25,seam=.067,seed=19,
        density=1.55,puff=.25,relief=.67,warp=None,anchors=(),stitch=0,reverse_k=None):
    """A sewn soft case. p lies on the front seam plane. Depth goes inward.
    The custom warp can tailor the entire bag, including its piping and sides.
    """
    pt,n,u,v=along(p,n,up)
    half=w*.5;high=h*.5
    r=min(r,half*.96,high*.96)
    b=min(turn,depth*.43,r*.74)
    nx=max(6,int(round(w*density)));ny=max(6,int(round(h*density)))
    x,y=np.meshgrid(np.linspace(-half,half,nx+1),np.linspace(-high,high,ny+1))
    s=x/half;t=y/high
    q=puff*(1.-s*s)*(1.-t*t)+softfold(x,y,half,high,seed,relief,anchors)
    x,y=smooth_corner(x,y,half,high,r)
    def point(a,b,c):
        if warp:a,b,c=warp(a,b,c)
        return pt(a,b,c)
    face=point(q,x,y)
    grid(m,face,k)
    exx,eyy,eq=edge_points(x),edge_points(y),edge_points(q)
    # Sewn radius, shallow tuck under the welt and yielding side gussets.
    dx=(exx-np.clip(exx,-half+r,half-r))/max(r,.001)
    dy=(eyy-np.clip(eyy,-high+r,high-r))/max(r,.001)
    j=np.arange(len(dx));wav=.055*relief*sn(j*2.17+seed)
    def curve(z,shift,factor):
        return point(z+factor*eq,exx+dx*shift,eyy+dy*shift)
    rings=[curve(-depth,.0,.0),curve(-depth+b,.88*b+wav,.18),curve(-b,b+wav,.77),
           curve(-.28*b,b*.71,.95),edge_points(face)]
    grid(m,rings,k,True)
    if seam:
        binds=curve(-.26*b,.69*b,.98)
        hose(m,binds,seam,k,5,True,n)
    if stitch:
        a=curve(.004,-stitch,1.)
        hose(m,a,.022,reverse_k or TAP,4,True,n)
    # Hidden backing is planar, the rest follow the curved wearer.
    back=rings[0]
    i=np.arange(len(back))
    source_shape(m,np.vstack([back,np.mean(back,0)]),np.stack([i,np.full(len(i),len(i)),np.roll(i,-1)],1),None,reverse_k or k)
    return face
def braid(m,a,w,th,k=CAN,u=Y,hem=0.,edge=None,seed=7,fac=.023,closed=False,lock=False):
    """Rounded woven strip with a tension ridge, edge return and two yarns."""
    a=arr(a)
    b,c,t=axes(a,u,closed)
    count=len(a);s=np.arange(count,dtype=float)
    f=lambda x:np.broadcast_to(arr(x),(count,))
    w=f(w)*.5;h=f(th)*.5
    s=s*(tau/count if closed else 1.)
    v=.7*sn(s*(9. if closed else 1.05)+seed)+.27*cs(s*(17. if closed else 2.)+seed*.61)
    delta=fac*v
    b0=np.minimum(w*.15,h*.76)
    def pt(x,y):
        return a+b*f(x)[:,None]+c*f(y)[:,None]
    sec=[pt(w-b0,-h),pt(w,-h+b0),pt(w,h-b0),pt(w-b0,h+delta*.66),
         pt(.42*w,1.09*h+delta),pt(-.47*w,1.09*h-delta*.62),pt(-w+b0,h-delta*.48),
         pt(-w,h-b0),pt(-w,-h+b0),pt(-w+b0,-h)]
    grid(m,np.stack(sec,1),k,True,closed,caps=not closed)
    if hem:
        for side in (-1.,1.):
            y=h+delta*(.65 if side>0 else -.51)
            track=pt((w-b0-hem*1.18)*side,y)
            hose(m,track,hem,edge or k,4,closed,b)
            if lock:
                xline=(w-b0-hem*2.-.129)*side
                out=norm(c.mean(0))
                running(m,pt(xline,y+.033),out,TAP if k==CAN else CAN,.39,.056)
                if lock==2:running(m,pt(xline-.157*side,y+.041),out,TAP if k==CAN else CAN,.371,.053)
    return b,c,t
def outline(w,h,s):
    # Asymmetric machined rectangle with chamfers ordered BL, BR, TR, TL.
    a,b=w*.5,h*.5;c=np.broadcast_to(arr(s),(4,))
    return [(-a+c[0],-b),(a-c[1],-b),(a,-b+c[1]),(a,b-c[2]),(a-c[2],b),(-a+c[3],b),(-a,b-c[3]),(-a,-b+c[0])]
def plate(m,p,w,h,d,k,c=.29,e=.055,n=X,up=Z):
    pt,n,u,v=along(p,n,up)
    m.prism(arr(p),outline(w,h,c),d,k,e,'z',basis(u,v,n))
def opening(m,p,w,h,wd,hd,dep,k,c=.23,e=.04,n=X,up=Z,offset=(0.,0.)):
    # Through-opening surrounded by a bevelled structural rim.
    pt,n,u,v=along(p,n,up)
    a=outline(w,h,c);b=outline(wd,hd,min(.13,hd*.3,wd*.3))
    b=[(x+offset[0],y+offset[1])for x,y in b]
    z=dep*.5;verts=[(d,x,y)for d,poly in ((-z,b),(-z,a),(z,a),(z,b)) for x,y in poly]
    faces=[]
    for i in range(4):
        for j in range(8):
            jj=(j+1)%8;l=i*8;o=(i+1)%4*8
            faces.append((l+j,l+jj,o+jj,o+j))
    m.append(p,verts,faces,k,e,2,basis(n,u,v))

def needle(m,a,b,up=X,k=TAP,pitch=.34,r=.021):
    # Visible lockstitches are separate segments captured by the casting light.
    a,b=arr(a),arr(b);q=b-a
    count=max(2,int(np.linalg.norm(q)/pitch))
    t=norm(q);v=norm(np.cross(t,arr(up)));u=np.cross(v,t)
    d=q/count
    for i in range(count):
        l=a+(i+.09)*d;r0=a+(i+.8)*d
        tri=np.stack([u+v*.21,-u*.35+v*.82,-u*.35-v*.82])*r
        grid(m,[l+tri,r0+tri],k,True)
def pull(m,p,w,h,d,n=X,up=Z,k='steel'):
    # Thin aperture with inward rolled edges. For belt guides and handle holes.
    pt,n,u,v=along(p,n,up)
    opening(m,p,w,h,w-.77,h-.51,d,k,.219,.064,n,up)
    m.cyl(pt(-.09,0.,-.028),u,h*.21,w-.49,'grip',10)
def softer(m,p,w,h,z,n=X,up=Z,kind='collar',frame=TAP,k='cream'):
    pt,n,u,v=along(p,n,up)
    m.box(p,(z,w,h),frame,min(.09,z*.38),basis(n,u,v))
    m.box(pt(z*.5+.023),( .054,w-.27,h-.25),k,.022,basis(n,u,v),1)
    plaque(m,pt(z*.5+.058),n,v,w-.32,h-.246,kind)
def neck(m):
    a=np.arange(139)*tau/139
    steps=np.array([
        [8.86,9.24,9.66,.02],[10.35,12.77,11.92,.10],
        [11.61,13.61,12.52,.18],[12.05,13.54,12.69,.21],
        [12.72,13.59,12.82,.25],[13.24,13.09,12.51,.26],
        [13.62,12.99,12.20,.23],[13.92,13.16,12.31,.24],
        [14.55,13.05,12.18,.23],[15.28,12.97,12.02,.21],
        [15.76,12.76,11.90,.165],[16.11,12.49,11.64,.11],
        [16.61,12.29,11.23,.053],[16.84,12.10,11.12,.016],
        [16.83,9.66,8.94,.005],[14.25,9.28,8.87,.007]])
    z,x,y,h=[t[:,None]for t in steps.T];a=a[None]
    p=sn(a*33.+z*.71+1.54*sn(a*9.-z*.21))+.54*cs(a*19.-z*.47)+.23*sn(a*43.+z*.4)
    w=h*(1.39*p+.67*sn(a*6.+z*.88)+.37*sn(a*43.-.55*z))
    g=np.stack([2.56+(x+w)*cs(a),.33+(y+w)*sn(a),z+.41*h*cs(a*17.+z)+.26*h*p],2)
    grid(m,g,CAN,True,True)
    for i,r,k in [(3,.124,CAN),(9,.088,TAP)]:
        hose(m,g[i],r,k,6,True,Z)
    # Textile shadow inside rotating pressure cuff.
    a=np.arange(68)*tau/68
    route=np.stack([2.56+12.03*cs(a),.33+11.13*sn(a),np.full_like(a,16.67)],1)
    hose(m,route,.27,DRK,7,True,Z)
def rearward(m):
    def warp(q,u,v):
        z=v-.45
        q=q-.97*(u/15.7)**4-2.1*ease((-z-9.)/12.)-.55*ease((z-14.)/6.)
        u=u*(1.-.082*ease((-z-9.)/9.)-.052*ease((z-14.)/4.))
        return q,u,v
    pad(m,(-20.47,0.,-.45),31.5,37.65,4.75,CAN,-X,r=2.23,turn=.56,
        seam=.106,seed=731,density=1.08,puff=.23,relief=1.79,warp=warp)
    # High carry cushion curls toward the neck. It is continuous with the back
    # when the removable cassette is stowed.
    def roll(q,u,v):
        return (q-.64*(u/13.)**4-.83*(v/4.)**2,u,v)
    pad(m,(-15.94,.0,21.11),25.5,9.81,5.5,CAN,Z,-X,1.44,.55,.094,
        71,1.67,.49,1.28,roll)
    # Soft docking bed and sharply defined retaining rails.
    plate(m,(-20.61,0.,-.49),20.4,25.6,1.04,'grip',(2.2,2.2,2.9,2.9),.21,-X)
    plate(m,(-21.05,0.,-.54),18.86,24.3,.63,'shell',(2.11,2.11,2.55,2.55),.158,-X)
    pad(m,(-21.51,0.,-.06),13.78,20.91,.94,CAN,-X,r=1.69,turn=.29,seam=.097,
        seed=11,density=1.29,puff=.28,relief=.6)
    for s in (-1.,1.):
        for z in (-9.43,8.7):
            y=11.42*s
            plate(m,(-20.49,y,z),4.44,6.1,1.04,'char',(.72,.72,.47,.47),.114,-X)
            plate(m,(-20.96,y,z),3.12,4.94,.91,'steel',.68,.115,-X)
            opening(m,(-21.35,y,z),2.51,3.01,1.34,1.89,.69,'edge',.41,.075,-X)
            m.box((-21.36,y,z),(.25,.96,2.15),'coal',.081)
            for dz in (-1.95,1.95):screw(m,(-21.428,y,z+dz),-X,.193)
            m.box((-21.76,y+.811*s,z),(.084,.302,1.08),'warm',.029,s=1)
        m.box((-21.43,s*8.57,-.32),(.47,.89,17.11),'steel',.17)
        for z in (-5.51,-.32,4.86):screw(m,(-21.675,s*8.57,z),-X,.196)
        # Soft shoulder/pack transition flange with a captured hinge.
        x=-15.96;y=s*15.921
        m.prism((x,y,14.27),[(-3.59,-3.78),(-1.83,-4.59),(1.68,-1.46),(3.07,2.53),
                        (2.01,3.7),(-2.49,2.39),(-3.71,1.03)],1.4,'steel',.14)
        m.prism((x,y+s*.74,14.27),[(-3.02,-3.34),(-1.74,-3.52),(1.44,-.76),(2.45,2.19),(-2.91,1.43)],.28,'grip',.082)
        for dx,dz in [(-1.83,-2.26),(1.29,1.34),(-2.25,1.01)]:
            turned(m,(x+dx,y+s*.84,14.27+dz),s*Y,[(0.,.46),(.235,.46),(.301,.386)],'edge',10)
            screw(m,(x+dx,y+s*1.156,14.27+dz),s*Y,.28,'steel')
    softer(m,(-21.99,0.,3.15),7.19,3.5,.19,-X,Z,'service',CAN)
    # The lower caddy folds over the rear end of the corset.
    pad(m,(-19.81,.0,-19.24),14.267,9.871,1.863,CAN,-X,Z,.939,.296,.081,
        224,1.49,.176,1.031,lambda q,u,v:(q+.102*v-.023*u*u,u,v))
    for z in (-17.29,-21.417):
        y=np.linspace(6.85,-6.85,17)
        tape=np.stack([-20.216-.102*(z+19.24)+.023*y*y,y,z+.131*cs(y*.83+z)],1)
        braid(m,tape,2.363,.216,CAN,Z,.049,lock=True)
    for s in (-1.,1.):
        y=s*13.283
        m.box((-20.385,y,-.492),(.561,.692,8.891),'char',.167)
        for z in (-3.619,2.481):
            screw(m,(-20.692,y,z),-X,.179,'edge')
        m.box((-20.719,y,-.509),(.136,.337,1.173),'warm',.042)
        q=path([(-20.317,8.531*s,14.414),(-20.912,8.563*s,15.274),
            (-21.341,8.589*s,16.21),(-21.468,8.591*s,17.282),(-21.538,8.618*s,18.467),
            (-21.397,8.653*s,19.384),(-20.954,8.731*s,20.203),(-20.126,8.744*s,20.571),
            (-18.388,8.714*s,20.973),(-17.254,8.731*s,21.019)],23)
        braid(m,q,2.116,.237,CAN,Y,.043,lock=True)
    for dz in (-7.7,-5.,-2.3):
        braid(m,path([(-21.6,-6.49,dz),(-21.92,-4.18,dz+.065),(-21.93,2.,dz-.04),(-21.52,6.49,dz)],13),1.63,.22,CAN,Z,.035)
def shoulder(m,s):
    # A shorter swept left route clears the near arm across the sternum.
    left=s<0
    nodes=[(-18.12,s*13.24,10.66),(-16.81,s*13.05,15.01),(-12.9,s*13.51,18.9),
         (-8.,s*14.48,20.46),(-3.6,s*15.05,21.43),(1.4,s*15.31,21.21),(5.9,s*14.13,19.65)]
    if left:nodes.extend([(8.56,-12.61,17.32),(10.67,-9.71,14.19),(12.34,-6.51,11.93),(13.79,-4.25,9.),(14.56,-3.81,8.23)])
    else:nodes.extend([(9.75,12.95,17.01),(12.02,11.85,13.94),(13.97,10.89,10.43),(14.93,10.19,7.89),(15.01,10.42,6.179)])
    a=path(nodes,84);u,v,t=axes(a)
    # Gathered bolster with a flattened bearing surface at the underside.
    f=np.linspace(0.,1.,len(a))
    w=2.85+.18*cs(12.*f+s)-(.92 if left else .35)*ease((f-.69)/.21)
    z=1.19+.22*sn(f*8.-1.)
    q=np.arange(20)[None]*tau/20
    g=f[:,None]
    rr=.15*sn(71.*g+2.31*sn(g*13.+q)+.9*sn(4.*q-g*6.)+s)+.1*cs(45.*g+q*3.-s)
    rr+=.084*sn(q*7.-g*14.)+.076*cs(q*5.+g*7.)
    rr+=.093*sn(g*117.+q*2.+.7*sn(q*3.+g*16.))
    rr=rr*1.49-.19*gauss((g-.29)/.019)-.22*gauss((g-.711)/.022)
    rr*=1.-.559*ease((g-.9)/.08)
    wrap=a[:,None]+u[:,None]*((w[:,None]+rr)*cs(q))[...,None]+v[:,None]*((z[:,None]+rr)*sn(q))[...,None]
    for ix in [1,9]:hose(m,wrap[:,ix],.076,CAN,5,u=u)
    # Bound end and soft overlap above the slider.
    hose(m,wrap[-1],.132,CAN,6,True,t[-1])
    a0=wrap[-1];center=a[-1]
    end=np.stack([center+.203*t[-1]+.867*(a0-center),center+.279*t[-1]+.449*(a0-center)])
    grid(m,np.concatenate([wrap,end]),CAN,True,caps=True)
    # Taffeta cuff turns over the upper seam, leaving the pleated ends exposed.
    for ia,ib in ((19,27),(50,59),(77,84)):
        q=wrap[ia:ib]
        g=q+.125*norm(q-a[ia:ib,None])
        grid(m,g,TAP if ia==19 else CAN,True)
        for edge in (0,-1):hose(m,g[edge],.084,CAN,5,True,t[ia+edge])
    start=28;end=51;strip=wrap[start:end,5]+v[start:end]*.14
    braid(m,strip,w[start:end]*1.4,.31,CAN,u[start:end],.047,lock=True)
def breast(m):
    # Bias-cut bib follows the different arm sweeps. The front and flank share
    # the same tension field so the visible stitched border sits flush.
    def shape(q,u,v):
        z=v-.92
        left=-12.41+6.87*gauss((z-2.28)/7.57)
        right=13.77+.66*sn(z*.241)
        y=left+(u+13.)/26.*(right-left)
        depth=.0213*(y-.18)**2+.0267*np.maximum(.0,z+1.09)**2
        return q-depth,y,v
    pad(m,(17.68,0.,-.92),26.,24.7,2.47,CAN,X,Z,1.83,.39,.098,207,2.,.23,1.71,shape,
        [(-3.,9.,-1.,5.,.158),(8.9,3.2,1.81,8.,.24),(-4.2,-6.8,2.43,4.,.19)])
    # Flank braces are slid under the removable face and secured to the webbing.
    for z in (-7.81,-3.25,1.4,6.22):
        for s in (-1,1):
            if s<0 and z>-4.:continue
            y1=(12.87+sn(.241*z)*.5 if s>0 else 11.83-6.9*gauss((z-2.28)/7.57))*s
            b=np.linspace(2.84*s,y1,14)
            a=np.stack([18.022-.0213*(b-.18)**2-.0267*max(.0,z+1.09)**2+.11*cs(b*1.4),b,
                z+.17*sn((b+z)*.28)],1)
            braid(m,a if s>0 else a[::-1],1.91,.19,CAN,Z,.036)
    # Lower pressure vest is a broad curved panel, not a rigid plate.
    def curve(q,u,v):
        return q-.0185*u*u+.045*v-.034*sn(u+v),u,v+.43*(u/13.4)**2
    pad(m,(17.24,.37,-18.53),26.81,14.21,2.41,CAN,X,Z,1.3,.45,.097,56,1.91,.32,1.31,curve)
    # Side corset follows the tapered waist. Two concentric plies, broad
    # horizontal restraint bands with half-hidden vertical loops.
    a=np.arange(72)*tau/72
    def waist(a,z,extra):
        t=ease((-z-13.)/12.)
        return np.stack([-.91+(17.56-1.2*t+extra)*cs(a)-1.35*ease(-cs(a))+.128*sn(a*11.-.25*z),
            (18.71-.36*t+extra)*sn(a)+.144*cs(a*13.+.55*z),z+.27*cs(a*2.37)+.21*sn(a)],-1)
    for i in range(11):
        z=-24.43+i*1.42;t=np.full_like(a,z)
        q=waist(a,t,.15*sn(i*1.76+a*7.)+.12*cs(i*2.+a*13.))
        if i==0:surface=[]
        surface.append(q)
    grid(m,surface,CAN,True)
    for edge in (0,-1):
        hose(m,surface[edge],.193,CAN,6,True,Z)
    for iz,z in enumerate((-14.08,-18.31,-22.69)):
        w=np.linspace(-12.76,12.76,34)
        # Gentle seam-to-seam scallop from the transverse bar tacks.
        rate=(w+12.76)*tau/4.259
        x=17.91-.0185*w*w+.045*(z+18.5)-.11*cs(rate)+.264*gauss((abs(w)-7.44)/2.13)
        x-=.153*np.maximum(abs(w)-11.39,.0)**2
        p=np.stack([x,w+.37,z+.073*sn(w*1.29+iz)+.43*(w/13.4)**2],1)
        braid(m,p,2.72,.225,CAN,Z,.044,lock=2)
        for u in w[::6]:
            xp=17.91-.0185*u*u+.045*(z+18.5)
            zp=z+.43*(u/13.4)**2
            needle(m,(xp+.137,u+.36,zp-1.06),(xp+.137,u+.36,zp+1.06),X,TAP,.398,.017)
        for side in (-1.,1.):
            ang=np.linspace(.665,2.77,30)*side
            q=waist(ang,np.full_like(ang,z),.32+.084*sn(ang*19.+iz))
            braid(m,q if side>0 else q[::-1],2.88,.246,CAN,Z,.046)
    for s in (-1.,1.):
        for ang in (1.45,2.15,2.52):
            z=np.linspace(-23.39,-11.89,18)
            p=waist(np.full_like(z,s*ang),z,.52+.136*sn(z*1.5))
            braid(m,p,2.64,.142,TAP if ang>2.5 else CAN,(sin(ang*s),-cos(ang*s),.0),.039)

def shoulders(m):
    for s in (-1,1):shoulder(m,s)

def harness_lock(m,p,normal,up,width=3.76):
    # Two stamped guides share a tapered connector and a transverse latch.
    pt,n,u,v=along(p,normal,up);rot=basis(n,u,v)
    x=width*.5
    for s in (-1.,1.):
        opening(m,pt(0.,0.,1.33*s),width,1.74,width-.796,.89,.413,
            'steel' if s<0 else 'edge',.26,.076,n,v,(.0,s*.074))
        turned(m,pt(-.032,0.,1.382*s),u,[(-x+.2,.183),(-x+.57,.264),(x-.57,.264),(x-.2,.183)],'grip',11)
    outline0=[(-x+.05,-.64),(x-.05,-.64),(x-.05,.21),(x-.34,.43),
        (x-.66,.43),(x-.73,.59),(-x+.73,.59),(-x+.66,.43),(-x+.34,.43),(-x+.05,.21)]
    m.prism(pt(.0,0.,.0),outline0,.51,'char',.055,'z',basis(u,v,n))
    plate(m,pt(.243,0.,-.031),width-.942,.812,.168,'steel',.21,.041,n,v)
    for s in (-1.,1.):screw(m,pt(.26,(x-.415)*s,-.14),n,.132)
    m.box(pt(.346,0.,-.006),(.1,width*.351,.3),'grip',.044,rot)
    m.box(pt(.401,0.,-.006),(.039,width*.131,.102),'warm',.015,rot,1)
    for s in (-1.,1.):
        # Twill folds around the roller and disappears behind the bridge.
        a=np.stack([pt(x,0.,s*z) for x,z in [(-.31,2.31),(-.29,1.62),(-.156,1.28),
             (.031,1.162),(.227,1.279),(.287,1.642),(.223,2.395)]])
        braid(m,a,width-1.041,.172,TAP,u,fac=.011)
def webbing(m):
    # Folded risers have distinct anchor points below the sealed bib.
    for s in (-1.,1.):
        if s>0:
            p=(16.929,8.117,1.58);n=(.921,.341,.175);up=(-.16,.199,.96)
            width=3.206
            route=[(16.935,7.905,.061),(17.012,7.822,-1.01),(17.086,7.857,-1.77),
                  (17.186,8.079,-3.74),(17.264,8.042,-5.16),(17.307,7.827,-6.58),(17.95,7.29,-8.97)]
            feed=[(16.665,8.569,3.32),(16.119,9.102,4.64),(15.531,9.906,6.1),
                  (14.68,10.91,7.79),(13.97,11.29,9.41),(13.57,11.52,10.9)]
        else:
            p=(16.11,-3.25,5.34);n=(.934,-.186,.273);up=(-.25,-.047,.969)
            width=2.92
            route=[(16.43,-2.76,6.18),(17.127,-2.586,4.95),(17.57,-2.603,2.02),(17.72,-2.778,.77),
                (17.78,-2.943,-.95),(17.811,-3.251,-2.71),(17.86,-3.633,-4.86),
                (17.86,-4.33,-6.77),(18.091,-4.484,-9.51)]
            feed=[(16.481,-2.815,6.073),(15.723,-3.532,8.148),(14.77,-4.601,10.41),(13.47,-5.72,11.65)]
        u=norm(np.cross(up,n))
        braid(m,path(route,20),width-.97,.249,TAP,u,.049,lock=2)
        braid(m,path(feed[::-1],15),width-.97,.241,TAP,u,.047,lock=True)
        if s>0:harness_lock(m,p,n,up,width)
        else:
            # The low port-side route uses a flexible keeper under the arm.
            keeper=path([(16.113,-4.291,4.729),(16.613,-3.382,4.707),
                (16.962,-2.31,4.628),(17.091,-1.249,4.641)],13)
            braid(m,keeper,1.743,.227,CAN,Z,.057,lock=True)
        # Lower slings thread behind the horizontal rows.
        yy=7.41 if s>0 else -4.491
        z=np.linspace(-9.23,-23.42,31)
        yy0=yy+s*(z[0]-z)*(.075 if s>0 else .258)
        x=17.723-.0185*(yy0-.37)**2+.045*(z+18.5)+.34*ease((z+12.94)/1.31)
        a=np.stack([x,yy0,z],1)
        braid(m,a,2.76,.189,TAP,(s*-.237,1.,.0),.031,lock=True)
        fast=(17.91 if s>0 else 18.188,yy+.317*s if s>0 else yy,-11.76 if s>0 else -11.047)
        plate(m,fast,2.11,1.27,.21,'char',.183,.054,X+.192*s*Y,Z)
        annulus(m,arr(fast)+X*.169,X+.192*s*Y,.223,.444,.16,'edge',12,.033)
        screw(m,arr(fast)+X*.189,X+.192*s*Y,.221,'char')
    # Reinforced lower pocket at the centre of the three horizontal rows.
    pad(m,(18.15,.12,-14.35),6.53,3.43,.49,CAN,r=.41,turn=.136,seam=.058,
        seed=25,density=1.815,puff=.048,relief=.34)
    softer(m,(18.206,.12,-14.35),5.97,3.01,.165,X,Z,'carrier',TAP,'cream')
    for s in (-1.,1.):
        needle(m,(18.243,-2.88*s,-12.87),(18.243,-2.88*s,-15.72),X,TAP,.294,.027)
    # Narrow relief elastics from the dorsal pocket into the waist.
    for s in (-1.,1.):
        p=path([(-18.102,s*15.374,-9.254),(-16.972,s*16.113,-10.52),(-13.47,s*16.863,-11.131),
                (-8.37,s*18.244,-11.63),(-3.773,s*18.894,-11.761),(.0,s*19.027,-11.943),
                (1.151,s*18.836,-12.55),(1.201,s*18.511,-13.327)],29)
        hose(m,p,.327,DRK,8,u=Z,flat=.86)
        for i in (7,9,11):turned(m,p[i],p[i+1]-p[i-1],[(-.11,.38),(.13,.38)],'steel',8)
        a=path([(-8.101,17.77*s,-10.91),(-8.119,18.479*s,-11.142),(-8.179,18.709*s,-11.711),
               (-8.268,18.266*s,-12.287),(-8.347,17.807*s,-12.734)],13)
        braid(m,a,1.173,.159,CAN,-s*X,.047)
def console(m):
    # Small chest-mounted service module with an impact cover to port and
    # machined connection bay to starboard. All cable seats are below the rim.
    start=len(m.points);start_t=len(m.tris)
    plate(m,(17.86,2.118,-.44),8.99,13.17,2.37,'grip',(1.08,.92,1.07,1.21),.25)
    plate(m,(18.99,1.741,-.47),9.092,12.28,1.75,'shell',(.76,.68,1.19,1.54),.197)
    plate(m,(19.75,1.619,-.52),9.091,11.9,.58,'char',(.83,.83,.95,.92),.095)
    plate(m,(20.11,1.431,-.44),8.879,11.31,.431,'steel',(.8,1.07,.56,.92),.089)
    # The raised padded end seals contain the bracket rather than hovering above it.
    for s in (-1.,1.):
        z=5.602 if s>0 else -6.396
        pad(m,(21.309,1.182,z),9.98,1.488,4.911,CAN,X,Z,.595,.31,.074,211+int(s),
            density=2.955,puff=.083,relief=.737)
        top=z+s*.95
        def curve(q,u,v):return q-.083*cs(u*1.1+v),u,v
        pad(m,(18.89,1.182,top),9.36,4.24,.78,CAN,s*Z,-s*X,
            .56,.233,.083,73+int(s),2.,.106,.545,curve)
    # Pressure controls and the centre hinge plate are separate real layers.
    plate(m,(20.544,3.86,-.257),4.27,9.229,.84,'coal',(.426,.655,.83,.472),.12)
    plate(m,(20.933,3.964,-.26),3.695,8.781,.399,'steel',.51,.094)
    plate(m,(21.175,3.851,-.386),2.933,7.989,.232,'char',.442,.052)
    plate(m,(21.324,3.231,-.234),1.644,6.583,.247,'shell',.312,.056)
    plate(m,(21.422,3.196,.727),1.236,3.994,.115,'coal',.165,.046)
    # Small potentiometer, travel index and open protective cage.
    turned(m,(21.564,3.151,1.794),X,[(-.095,.473),(.14,.471),(.239,.37)],'edge',17)
    screw(m,(21.797,3.151,1.794),X,.302,'grip',True)
    for j in range(5):
        m.box((21.527,3.19,-.771+j*.305),(.124,.82,.114),'steel' if j!=1 else 'warning',.034,s=1)
    plate(m,(21.491,3.231,-2.342),1.362,1.464,.121,'char',.144,.042)
    for y in (2.46,4.425):
        for z in (3.61,-4.067):
            screw(m,(21.254,y,z),X,.201,'edge')
    for z in (-3.372,.01,3.338):
        screw(m,(21.332,4.83,z),X,.185,'edge')
    m.box((21.301,4.99,-.198),(.296,.52,7.71),'steel',.096)
    # The outer keyed retaining strip has open scallops and diagonals.
    for z in (-1.915,1.493):
        opening(m,(21.202,1.985,z),.973,3.16,.483,2.53,.531,'steel',.19,.049)
        m.span((21.521,1.719,z-1.121),(21.521,2.193,z+1.121),.137,.119,'edge',.038)
    # Soft pressure shield, wrapped upward onto the case and fixed with tapes.
    def roll(q,u,v):
        return q-.249*(u/2.15)**4,u,v
    pad(m,(21.58,-.609,-.485),4.42,9.476,2.018,CAN,X,Z,.39,.231,.067,
        311,3.21,.152,.728,roll)
    pad(m,(21.96,-.609,2.127),4.43,4.133,.63,CAN,X,Z,.482,.21,.055,
        320,3.05,.082,.482,roll)
    softer(m,(22.078,-.609,2.158),4.067,2.24,.192,X,Z,'collar',TAP)
    for z in (-1.194,-2.691,-4.192):
        a=np.linspace(-1.818,1.818,11)
        wc=np.stack([21.946-.264*(a/1.837)**2+.038*cs(a*4.+z),-.609+a,z+.054*cs(a*1.28+z)],1)
        braid(m,wc,.933,.155,TAP,Z,.035,lock=True)
    # Low relief vertical fold and short recoil-resistant hinge.
    m.box((20.387,-3.243,-.548),(.753,.669,7.769),'steel',.189)
    for z in (2.251,.142,-1.967):
        turned(m,(20.753,-3.243,z),Z,[(-.937,.309),(-.824,.419),(.794,.419),(.89,.337)],'edge',14)
        annulus(m,(20.753,-3.243,z+.464),Z,.33,.439,.105,'char',12)
    screw(m,(20.836,-3.243,-3.798),X,.209)
    # Beacon interrupter on the top, protected by a low bail.
    for y in (-.286,2.881):
        turned(m,(19.009,y,6.752),Z,[(-.397,.742),(.113,.735),(.147,.576)],'char',19)
        annulus(m,(19.009,y,6.958),Z,.294,.538,.135,'edge',17,.026)
        turned(m,(19.009,y,7.107),Z,[(-.23,.262),(.143,.271),(.35,.245)],'warning' if y<0. else 'brass',11)
    hose(m,path([(18.21,-1.342,6.601),(18.211,-1.325,7.295),(18.213,-1.061,7.537),
            (18.304,3.565,7.537),(18.301,3.993,7.281),(18.301,4.099,6.604)],18),.131,'edge',8,u=X)
    for i,z in enumerate((2.519,.016,-2.424)):
        y=5.799;x=20.61
        m.box((x-.298,y,z),(.981,1.351,2.208),'steel',.127)
        turned(m,(x+.13,y,z),X,[(-.153,.754),(.074,.751),(.181,.653)],'edge',8)
        annulus(m,(x+.331,y,z),X,.291,.57,.247,'grip',14,.037)
        if i==2:
            turned(m,(x+.483,y,z),X,[(.0,.406),(.22,.403),(.28,.302)],'brass',14)
            screw(m,(x+.768,y,z),X,.263,'steel')
        for off in (-.827,.827):screw(m,(x+.218,y-.457,z+off),X,.101)
    for side in (-1.,1.):
        for k in (.0,.147):
            yy=-.609+side*(1.883-k)
            running(m,[(21.897,yy,.266),(21.996,yy,1.47),(21.977,yy,3.171),(21.926,yy,3.95)],X,TAP,.318,.054)
    # The port-side hinge and the entire thermal flap share the shorter width.
    # Apply the inverse-transpose to the normals before handing over to FBX.
    v=arr(m.points[start:]);y=v[:,1].copy()
    scale=1.-.789/4.213
    v[:,1]+=.789*np.clip((1.724-y)/4.213,.0,1.)
    n=arr(m.nos[start_t:])
    ids=np.array(m.tris[start_t:])-start
    n[:,:,1]/=np.where((y[ids]<1.724)&(y[ids]>-2.489),scale,1.)
    m.points[start:]=v.tolist();m.nos[start_t:]=norm(n).tolist()
def fabric_line(m,nodes,radius,seed,steps=102,count=15,links=(),second=False):
    p=path(nodes,steps);u,v,t=axes(p,(.0,1.,.02))
    length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    d=length[:,None];f=d/d.max();a=(np.arange(count)*tau/count)[None]
    wave=.66*sn(4.296*d+1.03*cs(.83*d+seed)+1.508*sn(a*2.-d*.642+seed))
    wave+=.536*cs(2.773*d+.74*sn(1.192*d+a*3.)+a*2.+.45*seed)
    wave+=.241*sn(5.368*d+.72*cs(2.04*d+a)+2.*a-seed)
    wave+=.256*cs(5.*a-.71*d)+.315*sn(1.111*d-2.*a+seed)
    # Every tie physically compresses the sleeving instead of resting above it.
    rt=1.-.29*ease((f-.814)/.17)-.33*ease((.083-f)/.082)
    for pos in links:
        center=length[int(pos*(steps-1))]
        rt-=.162*gauss((d-center)/1.4)
    if len(links)==2:rt-=.199*gauss((d-length[139])/1.149)
    fold=radius*(rt+.162*wave*(1.-.31*ease((f-.899)/.1)))
    g=p[:,None]+u[:,None]*(fold*cs(a))[...,None]+v[:,None]*(fold*sn(a))[...,None]
    grid(m,g,CAN,True,caps=True)
    if not second:
        edge=int(round(count*.15))
        hose(m,g[:,edge],.063,CAN,5,u=u)
    for pos in links:
        ix=int(pos*(steps-1));r=radius*.971*(1.-.26*ease((pos-.821)/.19))
        turned(m,p[ix],t[ix],[(-.647,r*.982),(-.545,r*1.02),(.559,r*1.01),(.638,r*.969)],
            TAP if pos<.65 else 'steel',13,False)
        if not second:
            for h in (-.52,.52):annulus(m,p[ix]+h*t[ix],t[ix],r*.947,r*1.04,.096,'edge',14)
            n=v[ix]
            m.box(p[ix]+n*r,(.121,.793,1.507),'steel',.042,basis(n,u[ix],-t[ix]))
            screw(m,p[ix]+n*(r+.067),n,.184)
    return p,u,v,t
def elbow(m,a,b,rad=.53,tip='steel'):
    a=arr(a);b=arr(b);d=norm(b-a)
    n=arr(C(d).orthogonal().normalized());e=np.cross(d,n)
    length=np.linalg.norm(b-a)
    turned(m,a,d,[(-.104,rad*1.23),(.097,rad*1.31),(.163,rad*1.23),
        (length*.43,rad*1.136),(length*.57,rad*.833),(length*.94,rad*.86),(length,rad*.728)],tip,14)
    turned(m,a+d*.08,d,[(0.,rad*1.28),(.164,rad*1.44),(.48,rad*1.44),(.61,rad*1.21)],'edge',8)
    for t in (.636,.786):
        annulus(m,a+d*(length*t),d,rad*.831,rad*.921,.111,'char',12)
    # Captive ridged union nut where the pressure tube enters its sleeve.
    for j in range(11):
        theta=j*tau/11.
        dir=n*cos(theta)+e*sin(theta)
        x=a+dir*(rad*.966)+d*length*.786
        hose(m,[x,x+.157*d],.036,'edge',4,u=dir)
def umbilicals(m):
    # Left low-profile return and dual insulated right delivery. Internal
    # routes are kept anterior to the collar seal and lateral to the visor.
    for s in (-1.,1.):
        left=s<0
        a=[(-16.58,13.394*s,16.69),(-14.253,13.537*s,18.819),(-10.479,14.93*s,21.27),
          (-5.23,15.47*s,22.939),(.136,15.74*s,23.072),(5.834,14.91*s,21.414)]
        if left:
            a.extend([(9.371,-13.61,19.821),(13.44,-11.079,17.762),(15.898,-7.372,15.622),
             (17.578,-4.323,12.723),(18.14,-2.731,10.051),(18.309,-1.967,7.941)])
        else:
            a.extend([(9.881,14.051,19.241),(13.114,12.481,16.515),(15.551,10.39,13.14),
                (17.794,8.449,10.645),(19.521,7.25,8.291),(20.598,6.476,5.911),(20.927,5.959,4.454)])
        r=1.223 if left else 1.282
        p,u,v,t=fabric_line(m,a,r,42 if left else 71,173,18,(.113,.481)if left else(.113,.535,.782))
        # Rounded rear ferrule and broad biaxial shoulder clamp.
        click=p[0];dir=t[0]
        turned(m,click,dir,[(-.881,.87),(-.717,1.188),(.394,1.206),(.53,1.116)],'char',16)
        annulus(m,click+.59*dir,dir,.739,1.134,.221,'edge',16,.036)
        if left:
            plate(m,(18.32,-1.811,6.042),1.646,1.45,1.081,'steel',.26,.127,Z,Y)
            elbow(m,(18.26,-1.793,6.205),p[-1],.612)
            i=139
            turned(m,p[i],t[i],[(-.672,1.257),(-.581,1.369),(.573,1.373),(.671,1.257)],TAP,19,False)
            for h in (-.49,.49):annulus(m,p[i]+t[i]*h,t[i],1.278,1.409,.097,CAN,19)
        else:
            elbow(m,(20.916,5.584,2.56),p[-1],.507)
            turned(m,(21.054,5.689,2.514),X,[(-.589,.438),(.397,.496),(.49,.354)],'steel',11)
            screw(m,(21.547,5.682,2.523),X,.237,'grip')
            spine=[(-15.336,14.826,16.587),(-10.34,16.592,19.907),(-4.34,17.321,21.705),
                (1.68,17.487,21.566),(5.862,16.481,20.421),(10.155,15.683,18.155),
                (13.71,13.918,15.607),(16.284,11.739,12.633),(19.23,9.53,9.139),
                (20.712,8.19,6.377),(21.189,7.001,3.761),(21.042,6.34,1.979)]
            p2,_,_,_=fabric_line(m,spine,.622,95,146,12,(.124,.53,.789),True)
            elbow(m,(20.961,5.612,.016),p2[-1],.463)
            turned(m,(20.969,5.737,.053),X,[(-.497,.43),(.37,.44),(.479,.311)],'steel',11)
            screw(m,(21.461,5.743,.059),X,.226,'grip')
        # Arced inboard shield prevents contact against the neck seam.
        ix=int(len(p)*.335)
        g=p[ix-6:ix+7]+v[ix-6:ix+7]*1.155
        braid(m,g,2.047,.256,CAN,u[ix-6:ix+7],.045)
def brace(m):
    # A low bridge carries load to the two sling pivots. Narrow openings,
    # edge flanges and undercuts separate the bracket from the fabric.
    z=-9.213
    plate(m,(18.19,1.341,z),12.66,2.531,1.551,'grip',(.297,.297,.491,.491),.113)
    plate(m,(18.854,1.341,z),13.023,2.089,.618,'steel',(.211,.211,.593,.593),.104)
    plate(m,(19.159,1.341,z-.079),11.76,1.601,.211,'char',.183,.067)
    for dz in (-.889,.698):
        m.box((19.249,1.341,z+dz),(.32,11.27,.121),'edge',.047,s=1)
    for i in range(-5,6):
        y=1.341+i*.951;R=.407 if abs(i)==2 else .271 if abs(i)==5 else .184
        annulus(m,(19.318,y,z-.143),X,.71*R,R,.106,'edge' if abs(i) in (2,5) else 'steel',12,.017)
        turned(m,(19.288,y,z-.143),X,[(-.106,R*.69),(.028,R*.691)],'mute',10)
        if abs(i)==2:screw(m,(19.356,y,z-.143),X,.227,'char')
    for s in (-1.,1.):
        y=1.34+5.78*s
        opening(m,(18.109,y,z-.035),2.742,2.557,1.43,1.396,.447,'char',.339,.095,Y*s,Z)
        m.box((18.402,y,z-.645),(1.663,1.427,2.52),'steel',.263)
        # Reinforcement exits a machined clevis below the pivot axle.
        drop=1.978 if s>0 else 1.336
        turned(m,(18.214,y,z-drop),X,[(-.818,.684),(-.467,.901),(.681,.893),(.92,.803)],'steel',16)
        annulus(m,(19.171,y,z-drop),X,.328,.663,.178,'edge',16,.025)
        screw(m,(19.265,y,z-drop),X,.343,'char')
        for side in (-1.,1.):
            x=18.619
            profile=[(-1.139,-.561),(.541,-.591),(.898,-.222),(.92,.543),(.532,1.089),
                     (-.721,1.787),(-1.37,1.781),(-1.681,1.413),(-.716,.697),(-.619,.394),(-1.139,.382)]
            m.prism((x,y+side*.711,z+.081),profile,.333,'edge',.061)
        m.box((17.694,y,z+1.72),(.793,1.611,.392),'steel',.091)
        for j in range(4):m.box((17.423+.146*j,y,z+1.948),(.068,1.254,.083),'edge',.024,s=1)
        turned(m,(18.759,y,z+.027),Y,[(-1.017,.363),(.967,.36)],'char',14)
        annulus(m,(18.754,y+1.047*s,z+.019),s*Y,.176,.365,.127,'edge',12,.018)
        screw(m,(18.754,y+1.117*s,z+.019),s*Y,.177,'grip')

def running(m,curve,out,k=TAP,pitch=.41,diam=.051):
    """An actual row of raised backstitch sections with rolled yarn."""
    a=arr(curve)
    d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
    count=int(d[-1]/pitch)
    if count<2:return
    offsets=(np.arange(count)[:,None]+np.array([.081,.78]))*d[-1]/count
    source=np.stack([np.interp(offsets,d,c) for c in a.T],2)
    e=source[:,1]-source[:,0];t=norm(e);v=norm(np.cross(t,arr(out)));u=np.cross(v,t)
    rings=np.stack([-v*.53-u*.15,v*.53-u*.15,u*.49],1)*diam
    pts=(source[:,:,None]+rings[:,None]).reshape(-1,3)
    ff=np.array([[0,3,4],[0,4,1],[1,4,5],[1,5,2],[2,5,3],[2,3,0]])
    faces=(ff[None]+6*np.arange(count)[:,None,None]).reshape(-1,3)
    source_shape(m,pts,faces,None,k)
def tape_join(m,a,out,wide=.19,k=CAN,fork=True):
    # Matching double fold and adjacent running stitch using the same sample path.
    a=arr(a);u=norm(np.cross(out,delta(a,0)))
    hose(m,a,wide*.493,k,5,u=u,flat=.884)
    if fork:
        edge=a+u*(wide*1.351)
        grid(m,[a-.012*arr(out),.5*(a+edge)+.039*arr(out),edge],k)
        hose(m,edge,wide*.331,k,4,u=u)
        running(m,edge+wide*.267*arr(out),out,TAP,.384,.068)
        running(m,a+wide*.427*arr(out),out,TAP,.378,.059)
def upper_slot(y,z):
    return (1.-ease((abs(y)-5.93)/1.59))*ease((z-13.015)/1.347)
def corner_slot(y,z):
    a=1.-ease((abs(z-10.109)-2.147)/.923)
    b=1.-ease((abs(z+10.923)-2.147)/.923)
    return (a+b)*ease((abs(y)-11.856)/1.758)
def back_extent(z):
    # The underside slopes clear of the pelvis, including in a crouch.
    return np.interp(z,[-25.606,-25.29,-24.74,-19.13,-18.55,-18.15,-17.57,-16.29,
        17.74,18.48,19.11,19.79,20.107,20.33],
        [-23.08,-24.42,-25.95,-36.94,-37.92,-38.38,-38.67,-38.81,
        -38.81,-38.746,-38.523,-38.028,-37.529,-36.743])
def dart(y,z,oy,oz,angle,duration,height,width=.42):
    y=y-oy;z=z-oz
    s=sin(angle);c=cos(angle)
    a=y*c+z*s
    b=(z*c-y*s+.165*sn(a*.859+oz))/(width+abs(a)*.041)
    return height*(gauss(b+1.153)*.641-gauss(b)+.212*gauss(b-1.63))*ease(a+.84)*gauss(a/duration)
def envelope(y,z):
    """Shape the front insulation in one continuous chart. At each clasp the
    cloth turns into a real pocket, not a dark patch painted onto a cube.
    """
    ay=abs(y);q=corner_slot(y,z);gate=upper_slot(y,z)
    bottom=ease((-z-16.79)/3.85)
    # Broad, sparse directional tension, not a noise displacement.
    l=.131*sn(.721*y+z*.157+.434*sn(y*.351))+.13*cs(1.53*y-z*.168+.45*cs(z*.59))
    l+=.042*cs(2.119*y+1.244*z+.864*sn(y*1.374))+.024*sn(3.38*z+.5*sn(2.31*y))
    l+=dart(y,z,-7.481,7.928,-.898,8.04,.336,.432)
    l+=dart(y,z,-8.126,7.983,-1.487,7.16,.431,.477)
    l+=dart(y,z,1.675,-4.179,1.199,7.254,.214,.618)
    l+=.183*cs(.299*z-.277*y)*sn(.443*y+.616)
    weight=.731+.41*ease((ay-8.4)/5.)
    l*=weight
    for s in (-1.,1.):
        # Long diagonal tension fans propagate from the service well corners.
        for ez in (7.69,12.61,-8.42,-13.41):
            ex0=12.61*s
            angle=pi+.41*sn(ez*.27+s*.48) if s>0 else -.46*sn(ez*.28+s*.27)
            for j,h in [(-1,.307),(0,.427),(1,.232)]:
                l+=dart(y,z,ex0,ez,angle+j*.36,5.79+.63*cs(ez+j),h,.296)
        l+=dart(y,z,s*6.867,13.79,(-1.57-.349*s),12.63,.53,.401)
        l+=dart(y,z,s*6.731,13.61,-1.57-.741*s,10.71,.315,.372)
        l+=dart(y,z,s*10.37,-4.69,(-2.81 if s>0 else -.67),6.331,.287,.438)
        l+=dart(y,z,s*14.17,19.002,(-1.331 if s>0 else -2.238),3.99,.303,.409)
    # Edge gathers and compressed rows of thread, with local shear.
    l+=.186*gauss((ay-16.84)/1.52)*cs(3.69*z+1.061*sn(.937*z)+y*.493)
    l+=.159*gauss((ay-11.313)/1.22)*sn(3.217*z+.949*cs(.97*z)-.661*y)
    for seam in [-4.661,-12.267,13.233]:
        strength=1. if seam<0. else (1.-ease((ay-6.3)/1.9))
        l+=strength*gauss((z-seam)/1.48)*(.162*sn(3.391*y+.613*z+.392*cs(2.72*y))-.16*gauss((z-seam)/.421))
    l+=.28*cs(y*2.749+z*.741+.524*cs(.653*y))*gauss((z-19.357)/1.66)
    # Compression folds on the undercut run out from a hand-gathered welt.
    pleat=.209*sn(1.428*y+.923*z)+.141*cs(2.1*y-.872*z+sn(y*.941))
    for k in range(-4,5):
        t=-1.659-.231*k
        pleat+=dart(y,z,1.06+2.517*k,-17.907,t,9.251,.722,.413)
    for k in (-2.35,-1.31,-.67,.42,1.63):
        pleat+=dart(y,z,1.872+.497*k,-25.219,1.594-.461*k,11.361,.453,.41)
    pleat+=.275*cs(y*2.749+z*.741+.524*cs(.653*y))*gauss((z+18.619)/1.39)
    l=l*(1.-bottom*.559)+bottom*pleat
    rim=ease((ay-16.061)/1.378)
    l*=(1.-.702*q)*(1.-.612*gate)*(1.-.146*rim)
    flank=.127*sn(z*.733+y*.131)+.1*cs(z*2.17+y*1.07+.42*cs(z*1.84))
    x=back_extent(z)+4.446*q+3.593*gate+rim*.941-l*(1.-.55*bottom)
    dr=ease((-z-15.42)/10.213)*.918+ease((z-17.107)/3.253)*.719
    y=y+np.sign(y)*ease((ay-13.)/4.485)*(flank-dr)
    z=z-(.921*l)*bottom+.067*cs(y*.77+z*.439)+.04*sn(1.89*y-z*.41)
    z=z+.574*ease((-z-22.769)/2.93)*ease((ay-14.438)/2.773)
    return np.stack([x,y,z],-1)
def shellgrid():
    # Increased sampling around gathered seams, lower rake and fastener pockets.
    yy=np.linspace(-17.418,17.418,95)
    zz=np.concatenate([np.linspace(-25.606,-18.09,31)[:-1],np.linspace(-18.09,20.33,101)])
    y,z=np.meshgrid(yy,zz)
    g=envelope(y,z)
    return yy,zz,g
def cassette(m):
    # The pressure-bearing caddy is visible only in the turned-in apertures.
    rail=[(-21.45,-22.982),(-23.927,-23.864),(-35.312,-17.966),(-36.307,-16.127),
        (-36.297,16.588),(-34.689,18.273),(-22.889,18.477),(-21.457,16.859)]
    m.prism((0.,0.,0.),rail,23.224,'grip',.406)
    plate(m,(-21.565,0.,-.652),29.737,34.43,1.463,'char',(2.17,2.17,.92,.92),.312,X)
    plate(m,(-20.928,0.,-.574),24.349,31.214,1.022,'steel',(1.5,1.5,1.41,1.41),.174,X)
    yy,zz,g=shellgrid()
    grid(m,g,CAN,reverse=True)
    # Both side covers are cut from a separate gore but share the corner rim.
    for s in (-1.,1.):
        edge=g[:,0 if s<0 else -1]
        f=np.linspace(0.,1.,37)[None,:,None]
        back=np.stack([-21.317+.37*ease((-zz-13.7)/9.4),
            s*(16.396-.633*ease((-zz-19.)/5.)),zz],1)
        side=edge[:,None]*(1.-f)+back[:,None]*f
        x=side[...,0];z=side[...,2];e=f[...,0]
        height=.391*sn(e*pi)+.361*sn(e*pi*1.52)+.417*ease(e/.102)-.207*ease((e-.895)/.105)
        width=ease((z+25.606)/4.37)*ease((20.52-z)/2.44)
        phase=.69*sn(.483*x+.551*z)+.483*cs(.791*x-.414*z+.51*s)
        dl=.112*sn(1.591*x-.287*z+phase)+.06*cs(2.337*x+.099*z+phase*1.31)+.036*cs(1.333*z+1.251*x)
        dl+=.116*sn(2.712*z+2.52*e+1.212*sn(z*1.664))*gauss((e-.91)/.162)
        dl+=.19*cs(2.569*x+.729*z)*gauss((z+4.66)/1.475)
        dl+=.183*cs(3.643*x+.366*z+.761*sn(x*2.51))*gauss((z-19.)/2.4)
        for ox,oz,angle,w in [(-30.,7.624,.83,6.82),(-29.01,7.57,-.64,8.19),(-29.31,7.461,-.11,7.82),
             (-29.87,7.195,-2.11,7.3),(-30.41,7.428,2.723,8.216),(-32.71,-11.28,-1.654,6.997),
             (-26.17,-15.934,.71,7.1),(-31.42,-15.127,-.92,7.71)]:
            dl+=dart(x,z,ox,oz,angle,w,.356,.427)
        dl+=.233*sn(2.13*x-z*1.107+.36*cs(2.33*z))*gauss((z+20.613)/3.758)
        side[...,1]+=s*(height+dl*ease(e/.144))*width
        grid(m,side,CAN,reverse=s>0)
        for mark in (-4.66,-12.267):
            j=np.argmin(abs(zz-mark));tape_join(m,side[j],s*Y,.153,CAN,mark>-7.)
        tape_join(m,side[:,-2],s*Y,.157,CAN,False)
        hose(m,side[:,-1],.167,DRK,6,u=s*Y)
        # A dark, folded lip is captured against the rigid back frame.
        line=side.copy()[:,[-1]]
        line=np.concatenate([line,line+arr((.483,s*-.461,.0)),line+arr((.615,s*-1.839,.0))],1)
        grid(m,line,DRK,reverse=s>0)
        tape_join(m,edge,s*Y-X,.185,CAN,False)
    # Side seams and the lower utility flap are sewn directly on the shell.
    for s in (-1.,1.):
        j=np.argmin(abs(yy-s*10.75))
        tape_join(m,g[:,j],-X,.205,CAN,True)
    for z in [-4.66,-12.267]:
        j=np.argmin(abs(zz-z))
        tape_join(m,g[j],-X,.191,CAN,True)
    j=np.argmin(abs(zz+18.09))
    tape_join(m,g[j],norm(-X-Z),.122,CAN,False)
    for s in (-1.,1.):
        j=np.argmin(abs(yy-s*5.648))
        i0=np.argmin(abs(zz+12.267));i1=np.argmin(abs(zz+4.66))
        tape_join(m,g[i0:i1+1,j],-X,.165,CAN,False)
    # Reinforcing tapes inside lower and upper banks follow the real fold.
    for j in [0,-1]:hose(m,g[j],.137,CAN,5,u=Z)
def endcaps(m):
    yy,zz,layer=shellgrid()
    for high in (-1.,1.):
        top=high>0;edge=layer[-1]if top else layer[0]
        u=np.linspace(0.,1.,35 if top else 6)[:,None,None]
        back=np.stack([np.full_like(yy,-21.317 if top else -20.947),
            yy*((16.396 if top else 15.763)/17.418),np.full_like(yy,20.33 if top else -25.606)],1)
        surface=(1.-u)*edge[None]+u*back[None]
        x=surface[...,0];y=surface[...,1];f=u[...,0]
        if top:
            lift=.397+.249*sn(y*.731+1.133*f)+.142*cs(.914*x+.937*y)
            lift+=.119*sn(3.137*y+.727*x)*gauss((f-.123)/.231)
            lift+=.153*cs(2.238*y+1.821*x+.911*cs(x*1.627))
            for s in (-1.,1.):
                lift+=dart(y,x,7.313*s,-32.896,.741 if s>0 else 2.37,8.622,.581,.474)
                lift+=dart(y,x,7.683*s,-32.1,1.451 if s>0 else 1.63,7.663,.374,.429)
            lift*=ease(f/.153)*ease((1.-f)/.173)*(1.-ease((abs(y)-14.41)/2.241))
            surface[...,2]+=lift
        else:surface[...,2]-=.081*sn(2.136*y+3.72*f)*sn(pi*f)
        grid(m,surface,CAN,reverse=top)
        if top:
            for s in (-1.,1.):
                j=np.argmin(abs(yy-s*10.75))
                tape_join(m,surface[:,j],Z,.163,CAN,True)
            j=np.argmin(abs(u[:,0,0]-.758))
            tape_join(m,surface[j],Z,.141,CAN,False)
            hose(m,surface[-1],.149,DRK,6,u=Z)
    # Sealed shield facing the wearer's back, including the exposed suspension.
    m.prism((-21.317,0.,-2.637),outline(31.521,44.815,(2.09,2.09,1.37,1.37)),.607,'shell',.153,'z',basis(Y,Z,X))
    for s in (-1.,1.):
        for z in (-9.43,8.7):
            y=11.42*s
            plate(m,(-21.411,y,z),4.94,5.7,1.16,'steel',.63,.156)
            plate(m,(-20.858,y,z),2.847,3.532,1.558,'char',.592,.106)
            turned(m,(-20.217,y,z),X,[(-.21,.765),(.404,.759),(.67,.548)],'edge',14)
        for z in (-19.257,16.606):
            m.box((-20.949,s*10.793,z),(.645,7.27,2.185),'grip',.241)
            for i in (-1.,1.):screw(m,(-20.614,s*10.793+i*2.21,z),X,.296,'edge')
    for y in (-10.31,-5.7,-1.21,3.67,8.17):
        m.box((-20.969,y,-23.046),(.305,2.34,.653),'steel',.12)

def service_port(m,p,n=-X,up=Z,r=1.96,clock=0.,highlight=False):
    """A sealed inspection connector on its gathered annular patch."""
    pt,n,u,v=along(p,n,up)
    a=np.arange(44)*tau/44
    q=np.array([(.05,.754),(.158,.901),(.236,1.079),(.132,1.211),(-.094,1.304),(-.536,1.29)])
    w=cs(9.*a+1.324*sn(a*4.+clock))+.494*sn(a*14.+.831*cs(a*11.))+.237*cs(a*5.-clock)
    x=q[:,0,None]*r+.125*w[None]
    rr=q[:,1,None]*r+.054*sn(a*5.)
    g=pt(x,rr*cs(a),rr*sn(a))
    grid(m,g,CAN,True,reverse=True)
    hose(m,g[3],.071,CAN,5,True,n)
    turned(m,p,n,[(-.33,r*1.058),(.238,r*1.082),(.342,r*1.017),(.367,r*.922)],'char',32)
    annulus(m,pt(.384),n,r*.881,r*1.021,.159,'edge',32,.036)
    annulus(m,pt(.472),n,r*.541,r*.887,.183,'steel',28,.034)
    annulus(m,pt(.551),n,r*.381,r*.594,.218,'coal',24,.044)
    for ix in range(8):
        t=ix*tau/8+clock
        screw(m,pt(.572,r*.761*cos(t),r*.761*sin(t)),n,.128,'edge')
    turned(m,pt(.524),n,[(0.,r*.536),(.179,r*.522),(.251,r*.435)],'brass' if highlight else 'steel',10,u=u)
    turned(m,pt(.718),n,[(0.,r*.337),(.112,r*.328)],'char',14,u=u)
    if highlight:
        # A warm oxidised metal lug and a narrow detent, no emissive surface.
        m.box(pt(.904),(.201,.36*r,.177*r),'edge',.065,basis(n,u,v))
        for side in (-1.,1.):
            screw(m,pt(.808,.21*r*side,.013),n,.142,'steel')
    else:
        annulus(m,pt(.853),n,r*.165,r*.332,.081,'edge',16,.019)
        screw(m,pt(.941),n,r*.179,'grip',True)
    dir=u*cos(clock)+v*sin(clock)
    m.box(arr(p)+n*.622+dir*(r*.735),(.059,.137*r,.105*r),'warning',.015,basis(n,dir,np.cross(n,dir)),1)
def channel(m,p,w,h,n,up,style=0):
    """Narrow service keeper, retained by flush spanner screws."""
    pt,n,u,v=along(p,n,up)
    rotate=basis(n,u,v)
    plate(m,p,w,h,.512,'grip',.162,.098,n,v)
    plate(m,pt(.255),w-.128,h-.124,.153,'shell',.131,.044,n,v)
    plate(m,pt(.337),w-.574,h-.522,.097,'steel',.101,.031,n,v)
    half=.466*w
    if style:
        for s in (-1.,1.):
            m.box(pt(.411,s*.194*w),(.061,w*.356,h*.461),'char',.025,rotate,1)
            m.box(pt(.454,s*.194*w),(.071,w*.279,h*.277),'edge',.028,rotate)
        m.box(pt(.456),(.135,.182,h*.687),'warm',.053,rotate)
    else:
        m.box(pt(.402),(.077,w*.777,h*.497),'grip',.025,rotate,1)
        for d in (-1.,1.):
            for y in (-.184*w,.183*w):
                y0=.194*d
                m.box(pt(.469,y,y0),(.076,w*.321,.071),'edge',.029,rotate,1)
        m.box(pt(.522,-.037*w),(.192,w*.254,h*.392),'steel',.039,rotate)
        m.box(pt(.633,-.037*w),(.079,w*.09,h*.248),'warning',.026,rotate,1)
    for s in (-1.,1.):screw(m,pt(.355,(half-.065)*s),n,.124,'edge')
def deck(m):
    # Semi-recessed transport handle. Two diagonal end supports leave a dark
    # finger gap on either side of a short replaceable grip.
    plate(m,(-35.988,0.,16.347),13.22,5.746,1.228,'char',(.84,.84,.47,.47),.155,-X)
    plate(m,(-36.577,0.,16.26),11.69,4.511,.373,'mute',.93,.147,-X)
    plate(m,(-36.79,0.,16.21),10.198,3.859,.315,'grip',.692,.096,-X)
    for s in (-1.,1.):
        y=5.221*s
        blade=[(-38.426,15.332),(-37.483,14.986),(-36.14,15.234),(-35.83,18.287),
               (-36.432,18.864),(-37.927,18.208),(-38.483,17.882),(-38.671,16.849)]
        m.prism((.0,y,.0),blade,1.25,'steel',.166)
        plate(m,(-38.31,y,16.703),1.41,2.722,.55,'edge',.21,.111,-X)
        for z in (15.921,17.463):screw(m,(-38.608,y,z),-X,.183,'steel')
        m.box((-38.051,s*4.143,17.093),(1.601,.928,1.529),'char',.225)
        annulus(m,(-38.191,3.751*s,17.091),s*Y,.493,.814,.213,'brass',17,.042)
    turned(m,(-38.191,.0,17.091),Y,[(-4.613,.529),(-4.093,.591),(4.091,.591),(4.61,.528)],'edge',18)
    turned(m,(-38.191,.0,17.091),Y,[(-3.53,.644),(-3.233,.837),(3.221,.837),(3.53,.644)],'grip',18)
    for q in np.linspace(-3.121,3.121,15):
        annulus(m,(-38.191,q,17.091),Y,.779,.869,.149,'matte',14,.029)
    q=path([(-38.294,-2.566,16.671),(-38.924,-2.17,16.319),(-39.052,.0,16.268),(-38.924,2.17,16.319),(-38.294,2.566,16.671)],13)
    braid(m,q,.729,.137,TAP,Z,.039)
    # Double rows of gasket trim frame the grip recess.
    y=np.linspace(-6.527,6.527,35)
    q=envelope(y,np.full_like(y,13.286))-.05*X
    tape_join(m,q,-X,.153,CAN,True)
    # The broad cover stays visually quiet. Fittings are concentrated at the
    # perimeter and remain legible from the player's shoulder camera.
    service_port(m,(-38.917,-8.007,8.53),-X,Z,1.698,.238,True)
    for s in (-1.,1.):
        y=s*11.837
        channel(m,(-39.071,y,16.312),6.741,1.86,-X,Z,1)
        channel(m,(-39.164,y,-15.614),6.977,1.756,-X,Z,0)
        # Polar access loops are anchored to the hard frame below the fabric.
        base=(-25.334,13.917*s,20.774)
        plate(m,base,3.138,4.998,.947,'steel',.649,.173,Z,-X)
        plate(m,(-25.334,13.917*s,21.28),2.487,3.181,.575,'char',.391,.121,Z,-X)
        pts=[(-26.72,13.917*s,21.16),(-26.616,13.917*s,22.321),(-26.161,13.917*s,22.779),
             (-24.387,13.917*s,22.779),(-23.999,13.917*s,22.413),(-23.98,13.917*s,21.073)]
        hose(m,path(pts,19),.249,'edge',8,u=Y)
        for x in (-27.104,-23.641):screw(m,(x,13.917*s,21.259),Z,.196,'char')
        m.box((-25.334,14.387*s,21.451),(1.097,.528,.271),'warm',.129)
    # Sewn service label, attached to the inspection seam on three sides.
    pad(m,(-39.349,0.,-8.498),10.037,5.735,1.073,CAN,-X,Z,.627,.223,.056,
        277,2.24,.136,.687)
    softer(m,(-39.553,0.,-8.498),8.498,4.376,.223,-X,Z,'service',TAP)
    for z in (-11.187,-5.828):
        running(m,[(-39.463,-4.623,z),(-39.483,4.623,z)],-X,TAP,.334,.057)
    for s in (-1.,1.):
        running(m,[(-39.467,s*4.712,-11.03),(-39.457,s*4.712,-5.82)],-X,TAP,.351,.052)
    # Tapered top pad and a separate, narrow crosswise reinforcement.
    pad(m,(-26.566,0.,21.567),13.637,6.864,1.641,CAN,Z,-X,.622,.293,.087,103,
        2.011,.192,1.093,None,[(5.161,-2.638,2.167,5.843,.217)])
    softer(m,(-26.577,.0,21.865),5.62,2.857,.181,Z,-X,'oxygen',TAP)
    for s in (-1.,1.):
        q=path([(-22.211,8.694*s,20.164),(-22.816,8.623*s,20.874),(-25.781,8.617*s,21.428),
            (-29.074,8.799*s,21.419),(-33.697,8.853*s,21.367),(-36.11,8.932*s,20.949),
            (-37.872,8.951*s,20.328),(-38.642,8.984*s,19.313),(-39.031,8.967*s,17.368),
            (-39.03,8.961*s,16.743)],41)
        braid(m,q,2.149,.403,CAN,-Y,.062,fac=.036,lock=2)
def clamps(m):
    # Four open corner cassettes. A transverse clevis is supported at both
    # ends. The release flag is captive inside the two small dovetails.
    for s in (-1.,1.):
        for iz,z in enumerate([10.109,-10.923]):
            y=15.378*s;d=s*Y
            plate(m,(-34.94,y,z),4.637,4.877,1.306,'char',.531,.152,-X)
            plate(m,(-35.608,y,z),3.89,4.231,.514,'matte',.311,.071,-X)
            plate(m,(-36.024,y,z),3.271,3.974,.425,'coal',.346,.069,-X)
            m.box((-37.103,13.876*s,z),(3.895,.639,4.452),'steel',.148)
            # 3-sided recessed frame, open toward the outside, then a pinned
            # roller spanning the returned edges. Its centre is not a decal.
            xy=[(11.864,-1.681),(12.567,-2.282),(17.454,-2.282),(17.581,-1.673),
                (13.731,-1.673),(13.609,-1.51),(13.609,1.52),(13.752,1.702),(17.578,1.702),
                (17.455,2.283),(12.563,2.283),(11.864,1.663)]
            m.prism((-39.018,.0,z),[(yy*s,zz)for yy,zz in xy],.522,'shell',.101,'z',basis(Y,Z,X))
            for sign in (-1.,1.):
                zz=z+sign*1.993
                sym=[(-39.18,13.27),(-39.19,17.11),(-38.71,17.601),(-35.69,17.58),(-34.619,16.591),(-34.659,13.242)]
                m.prism((.0,.0,zz),[(x,y*s)for x,y in sym],.454,'steel',.112,'z')
                screw(m,(-39.288,12.783*s,z+sign*1.049),-X,.274,'steel')
                annulus(m,(-37.908,16.916*s,z+sign*1.519),Z,.279,.593,.291,'edge',14,.053)
                m.box((-37.437,17.62*s,zz),(2.72,.118,.22),'shell',.043,s=1)
                m.box((-38.324,17.693*s,zz),(.47,.073,.124),'orange',.014,s=1)
            center=(-37.908,16.916*s,z)
            turned(m,center,Z,[(-1.838,.371),(-1.312,.447),(1.312,.447),(1.838,.371)],'edge',16)
            turned(m,center,Z,[(-1.146,.477),(-.972,.558),(.972,.558),(1.146,.477)],'steel',16)
            for h in (-.947,.947):
                annulus(m,arr(center)+Z*h,Z,.534,.581,.091,'brass',14)
                screw(m,(-38.377,17.566*s,z+1.91*h),d,.139,'char')
            # Retained flag and safety slider sit deep in the pocket.
            plate(m,(-36.594,15.255*s,z),1.57,2.407,.584,'steel',.292,.091,-X)
            m.box((-36.965,15.221*s,z),(.326,.767,1.889),'grip',.079)
            m.box((-37.133,15.221*s,z+.432),(.073,.711,.184),'warning',.026,s=1)
            for off in (-.649,-.357,-.066):
                m.box((-37.151,15.221*s,z+off),(.101,.646,.081),'edge',.018,s=1)
            # Sewn facing follows the cut-out in the surrounding blanket.
            p=path([(-38.187,17.377*s,z-2.716),(-38.837,16.899*s,z-2.654),(-39.068,13.059*s,z-2.641),
                (-39.106,12.028*s,z-2.453),(-39.142,11.584*s,z-1.667),(-39.144,11.534*s,z+1.638),
                (-39.037,12.029*s,z+2.419),(-39.058,13.073*s,z+2.626),(-38.956,16.134*s,z+2.668),
                (-38.213,17.423*s,z+2.689)],39)
            # Turn the cut edge under the metal throat, preserving its depth.
            n=norm(np.cross(-X,delta(p)))
            if n[0,2]>.0:n*=-1.
            q=p+n*.521
            under=envelope(q[:,1],q[:,2])+.11*X
            g=np.stack([under,.57*under+.43*p-.051*X,p,p+.296*X-.143*n])
            grid(m,g,CAN,reverse=s<0)
            tape_join(m,p,-X,.168,CAN,True)
def utilities(m):
    for s in (-1.,1.):
        side=Y*s
        service_port(m,(-29.615,18.298*s,7.651),side,Z,2.516,.257*s,s<0)
        # Two different readings share a size, mounting and field of view.
        pad(m,(-29.143,18.321*s,14.473),7.864,4.291,1.66,CAN,side,Z,.623,.287,.065,71+int(s),
            2.071,.089,.81)
        plate(m,(-29.162,18.568*s,14.474),6.779,3.124,.277,'steel',.249,.082,side,Z)
        plate(m,(-29.173,18.753*s,14.474),6.361,2.807,.196,'char',.197,.066,side,Z)
        plaque(m,(-29.161,18.868*s,14.474),side,Z,5.291,2.492,'battery' if s>0 else 'hang')
        for x in (-31.981,-26.32):
            for z in (15.321,13.667):screw(m,(x,18.857*s,z),side,.122,'edge')
        # The insulated cover wraps under a hard service latch near the waist.
        channel(m,(-28.404,18.348*s,-14.895),6.632,2.014,side,Z,0)
        idler=(-29.663,18.447*s,-8.399)
        plate(m,idler,7.517,3.273,.493,'shell',.558,.147,side,Z)
        plate(m,arr(idler)+.239*side,6.812,2.198,.265,'char',.365,.081,side,Z)
        for i in range(6):
            x=-31.947+i*.928
            m.box((x,18.928*s,-8.459),(.625,.277,1.549),'steel',.092,(.0,-6.078*s,.0))
            m.box((x,19.057*s,-8.449),(.329,.153,1.201),'grip',.056,(.0,-6.078*s,.0))
        for x in (-32.621,-26.718):screw(m,(x,18.847*s,-8.418),side,.168,'edge')
        # The aft hardpoint registers with the yoke's triangular support.
        poly=[(-23.416,10.612),(-22.498,9.221),(-21.04,9.073),(-18.062,12.673),
              (-16.903,16.799),(-17.191,18.337),(-22.79,18.41),(-23.206,17.647)]
        m.prism((.0,s*16.034,.0),poly,1.539,'steel',.217)
        m.prism((.0,s*16.717,.0),[(-22.531,10.954),(-21.684,10.069),(-18.589,13.583),
               (-17.4,17.712),(-22.558,17.632)],.411,'char',.079)
        for x,z in [(-21.847,11.549),(-21.818,16.577),(-18.919,16.559)]:
            turned(m,(x,s*17.02,z),side,[(-.176,.517),(.143,.511),(.224,.465)],'edge',12)
            screw(m,(x,s*17.254,z),side,.236,'steel')
        opening(m,(-19.986,16.945*s,14.906),2.8,1.167,1.892,.563,.337,'shell',.213,.054,side,Z)
        m.box((-20.004,17.171*s,14.909),(.713,.151,.345),'warm',.046)

def run():
    m=Model('Yoke')
    for build in (rearward,neck,breast,shoulders,webbing,console,umbilicals,brace):
        build(m)
    m.commit()
    m=Model('Jet')
    for build in (cassette,endcaps,deck,clamps,utilities):
        build(m)
    m.commit()

"""Crown 07 / full pressure enclosure. All construction in centimetres about the head socket."""
from hardkit import *

# The optical face is a single analytic ellipsoid. Its rear hemisphere contracts
# into a shallower occipital shell, with C2 continuity through the equator.
CX,RX,RY,CZ,RZ,ARC=1.05,16.22,12.94,5.05,15.02,1.372
X,Y,Z=np.eye(3)
S=np.sin
K=np.cos
V=np.asarray
lin=np.linspace
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-13)
def v3(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def per(v,k):return v*V(k)[...,None]
def ease(x):
    u=np.clip(x,0.,1.)
    return u*u*(3.-2.*u)
def ramp(x,a,b):return ease((x-a)/(b-a))
def mix(a,b,v):return a+per(b-a,v)
def grid(a,b):return np.meshgrid(a,b,indexing='ij')
def delta(p,i,loop):
    if loop:return np.roll(p,-1,i)-np.roll(p,1,i)
    return np.gradient(p,axis=i,edge_order=2 if p.shape[i]>2 else 1)
def patch(m,points,k,ref=None,loops=(False,False),explicit=None,flip=False,uv=None):
    """Rectangular parametric chart, optionally closed around either direction."""
    p=V(points,dtype='d')
    a,b=p.shape[:2]
    nu,nv=a if loops[0]else a-1,b if loops[1]else b-1
    i,j=grid(np.arange(nu),np.arange(nv))
    h=i*b+j;l=((i+1)%a)*b+j;u=i*b+(j+1)%b;r=((i+1)%a)*b+(j+1)%b
    ix=np.stack((h,l,r,h,r,u),axis=-1).reshape(-1,3)
    n=unit(np.cross(delta(p,0,loops[0]),delta(p,1,loops[1])))
    if ref is not None:
        flip=np.sum(n*ref)<0.
    if flip:ix=ix[:,::-1];n=-n
    if explicit is not None:n=unit(explicit)
    pts=p.reshape(-1,3);s=n.reshape(-1,3)
    p0,p1,p2=pts[ix].transpose(1,0,2)
    ft=np.cross(p1-p0,p2-p0)
    good=(ft*ft).sum(1)>4.e-12
    ix=ix[good];ft=unit(ft[good])
    sn=s[ix]
    hard=(sn*ft[:,None,:]).sum(-1)<.12
    sn=np.where(hard[...,None],ft[:,None,:],sn)
    if uv is not None:
        coords=np.asarray(uv).reshape(-1,2)[ix].tolist()
        m.overrides.extend(zip(range(len(m.tris),len(m.tris)+len(ix)),coords))
    start=len(m.points);m.parts+=1
    m.points.extend(pts.tolist());m.tris.extend((ix+start).tolist())
    m.nos.extend(sn.tolist());m.labels.extend([slot(k)]*len(ix));m.tones.extend([swatch(k)]*len(ix))
def sweep(m,path,right,up,profile,k,closed=False,ring=True):
    """Sweep a shaped, closed section along a path. right and up need not be global axes."""
    xy=V(profile,dtype='d')
    p=path[:,None]+V(right).reshape(-1,1,3)*xy[:,0,None]+V(up).reshape(-1,1,3)*xy[:,1,None]
    ref=p-p.mean(1,keepdims=True)if ring else V(up).reshape(-1,1,3)
    patch(m,p,k,ref,(closed,ring))
def pipe(m,path,d,k,n=8,closed=False,normal=None):
    pts=V(path,dtype='d')
    t=unit(delta(pts,0,closed))
    if normal is None:
        initial=V((0.,0.,1.)) if abs(t[0,2])<.88 else V((0.,1.,0.))
        r=[unit(np.cross(t[0],initial))]
        for q in t[1:]:r.append(unit(r[-1]-q*(q@r[-1])))
        r=V(r)
    else:r=unit(np.cross(normal,t))
    u=np.cross(t,r)
    phase=lin(0,tau,n,endpoint=False)
    if np.isscalar(d):d=np.full(len(pts),d)
    p=pts[:,None,:]+per(per(r[:,None,:],K(phase))+per(u[:,None,:],S(phase)),V(d)[:,None])
    patch(m,p,k,p-pts[:,None,:],(closed,True))
def thread(m,path,k='cream',interval=.388,width=.026,normal=Z,offset=.0):
    """A shallow, individual lockstitch at each feed interval, tangent to the fabric."""
    p=V(path)
    seg=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    d=np.arange(interval*.34,seg[-1]-.27*interval,interval)
    if len(d)==0:return
    def at(v,q):return np.stack([np.interp(v,seg,c)for c in q.T],axis=1)
    a,b=at(d-.295*interval,p),at(d+.295*interval,p)
    side=unit(np.cross(at(d,normal)if np.ndim(normal)>1 else normal,unit(b-a)))
    out=unit(np.cross(b-a,side));a+=per(out,offset);b+=per(out,offset)
    p=np.stack([a-side*width,b-side*width,b+side*width,a+side*width,(a+b)*.5+out*width],axis=1)
    ix=V([[0,1,4],[1,2,4],[2,3,4],[3,0,4]])
    n=np.stack([unit(out-side*.67),unit(out-side*.67),unit(out+side*.67),unit(out+side*.67),out],axis=1)
    ids=(np.arange(len(a))[:,None,None]*5+ix[None]).reshape(-1,3)
    start=len(m.points)
    m.parts+=1;m.points.extend(p.reshape(-1,3).tolist());m.tris.extend((ids+start).tolist())
    m.nos.extend(n.reshape(-1,3)[ids].tolist());m.labels.extend([slot(k)]*len(ids));m.tones.extend([swatch(k)]*len(ids))
def bezier(a,b,c,d,n=21):
    t=lin(0,1,n)[:,None];u=1-t
    return u*u*u*V(a)+3*u*u*t*V(b)+3*u*t*t*V(c)+t*t*t*V(d)
def rounded(w,h,r,e=4):
    points=[]
    for i,(x,y)in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for q in lin(i*pi/2,(i+1)*pi/2,e+1):
            points.append([x*(w*.5-r)+r*cos(q),y*(h*.5-r)+r*sin(q)])
    return V(points)
def upright(p,n,ref=Z):
    h=unit(np.cross(ref,n));v=unit(np.cross(n,h))
    return Matrix(np.stack([h,v,n],1))
def fastener(m,p,n,d=.136,metal='edge',drive='black',count=10):
    n=unit(V(n,dtype='d'));p=V(p)
    m.cyl(p+n*.011,n,d*1.14,.064,'coal',count)
    m.cyl(p+n*.048,n,d,.065,metal,count)
    m.cyl(p+n*.083,n,d*.51,.011,drive,6)
def face(a,z,d=0.,ret=False):
    c=K(a);s=S(a);rear=np.minimum(c,0.)
    x=RX*c-1.83*rear**3;y=RY*s
    v=np.clip((z-CZ)/RZ,-1.,1.);u=np.sqrt(np.maximum(0.,1.-v*v))
    p=v3(CX+u*x,u*y,z)
    du=v3(-(RX-5.49*rear*rear)*s,RY*c,0.)
    dv=v3(-x*v,-y*v,RZ*u)
    normal=unit(np.cross(du,dv))
    p=p+per(normal,d)
    return (p,normal)if ret else p
def phiz(phi):return CZ+RZ*S(phi)
def phi(z):return np.arcsin(np.clip((z-CZ)/RZ,-1.,1.))
def low(a):
    v=np.minimum(1.,np.abs(np.arctan2(S(a),K(a)))/ARC)
    return -5.91+1.14*v**2+6.31*v**4+.68*v**8
def high(a):
    v=np.minimum(1.,np.abs(np.arctan2(S(a),K(a)))/ARC)
    return 11.41+.395*S(pi*v)**2-2.38*v**2-.48*v**6
def coverline(a):
    angle=np.abs(np.arctan2(S(a),K(a)))
    return 15.41-1.34*ramp(angle,.27,1.03)-3.32*ramp(angle,1.,1.77)-3.83*ramp(angle,1.55,2.73)
def contour(q,t,d=0.,ret=False):
    a=q*ARC;z=low(a)+(high(a)-low(a))*t
    return face(a,z,d,ret)
def gasket(m):
    # The visor itself has exact analytic vertex normals, including the perimeter.
    q,t=grid(lin(-1.003,1.003,101),lin(-.003,1.003,47))
    p,n=contour(q,t,0.,True)
    patch(m,p,'PS_Gold',n,explicit=n,uv=np.stack([.5-q*.5,t],-1))
    # A pressure gasket, shallow chamfered split bezel and rolled eye seal surround the optical area.
    a=lin(-.935,.935,66)
    u=lin(0,1,8,endpoint=False)*pi/2
    side=lin(.88,.12,17)
    def part(v,w):return np.stack(np.broadcast_arrays(v,w),1)
    path=np.vstack([part(a[:-1],1.),part(.935+.065*S(u),.88+.12*K(u)),
        part(1.,side[:-1]),part(.935+.065*K(u),.12-.12*S(u)),
        part(a[:0:-1],0.),part(-.935-.065*S(u),.12-.12*K(u)),
        part(-1.,side[:0:-1]),part(-.935-.065*K(u),.88+.12*S(u))])
    p,n=contour(path[:,0],path[:,1],0.,True)
    r=unit(np.cross(n,unit(delta(p,0,True))))
    sweep(m,p,r,n,[(-.087,-.165),(.72,-.185),(.75,.083),(.57,.187),(.093,.171),(-.065,.111)],'tire',True)
    sweep(m,p,r,n,[(-.205,-.045),(-.074,-.116),(.185,-.071),(.169,.18),(.091,.258),(-.124,.223),(-.199,.145)],'char',True)
    sweep(m,p,r,n,[(-.106,.226),(.050,.23),(.045,.259),(-.080,.26)],'edge',True)
    pipe(m,p-.219*r+.06*n,.048,'black',6,True,n)
    # Shadow volume behind all pressure seams.
    a,h=grid(lin(0,tau,56,endpoint=False),lin(0.,1.,10))
    z=-7.35+(coverline(a)+8.02)*h
    p,n=face(a,z,-.55,True)
    patch(m,p,'mute',n,(True,False),n)
    for sig in (-1,1):
        for x in (.34,.64,.814,.93):
            a=sig*ARC*x
            edge=low(a)
            p,n=face(a,edge+.05,.249,True)
            fastener(m,p,n,.115,'edge')
        for j in (.18,.75):
            p,n=contour(float(sig),j,.233,True)
            fastener(m,p,n,.115,'steel')

def decal(m,k,points,norms):
    u,v,w,h=atlas(k)
    x,y=grid(lin(1.,0.,points.shape[0]),lin(0.,1.,points.shape[1]))
    patch(m,points,'PS_Patch',norms,uv=np.stack([u+x*w,v-h+y*h],-1))
def ring(a,r,z):return v3(.15+r*K(a),r*(11.8/12.9)*S(a),z)
def clamp_ring(m):
    a=lin(0,tau,80,endpoint=False)
    f=v3(K(a),11.8/12.9*S(a),0.)
    for profile,col in [
      ([(10.41,-8.95),(12.18,-8.95),(12.27,-8.85),(12.27,-7.53),(12.12,-7.21),(10.41,-7.21)],'tire'),
      ([(11.44,-8.63),(12.72,-8.63),(12.86,-8.51),(12.86,-8.32),(12.8,-8.26),(11.44,-8.25)],'char'),
      ([(11.06,-8.16),(12.805,-8.16),(12.9,-8.09),(12.9,-7.68),(12.79,-7.54),(11.06,-7.54)],'steel'),
      ([(11.18,-7.5),(12.61,-7.5),(12.72,-7.42),(12.66,-7.27),(12.58,-7.18),(11.18,-7.18)],'edge')]:
        pts=v3(.15+0.*a,0.,0.)
        sweep(m,pts,f,Z,profile,col,closed=True)
    for i in range(18):
        t=(i+.5)*tau/18.
        n=unit(v3(K(t),S(t)/.9147,0.))
        fastener(m,ring(t,12.9,-7.876),n,.127,'edge',count=8)
        if i%3==1:
            m.box(ring(t,12.91,-8.391),(.67,.173,.18),'orange',.035,upright(None,n))
    m.prism((12.93,0.,-7.845),[(-1.835,-.89),(1.835,-.89),(2.37,-.47),(2.37,.61),(1.93,.85),(-1.94,.85),(-2.37,.60),(-2.37,-.47)],.613,'coal',.098,'z',upright(None,X))
    m.box((13.34,0.,-7.694),(.48,3.91,1.24),'edge',.152)
    m.box((13.558,0.,-7.775),(.38,2.34,1.03),'tire',.116)
    m.box((13.76,0.,-7.686),(.26,1.87,.87),'orange',.089)
    for j in range(-3,4):
        m.box((13.901,j*.214,-7.67),(.037,.059,.487),'copper',.013)
    for j in (-1,1):
        fastener(m,V([13.575,1.516*j,-7.711]),X,.202,'steel')
        a=j*1.244;n=unit(v3(K(a),S(a)/.9147,0.))
        m.box(ring(a,12.92,-8.074),(2.84,1.,.24),'char',.11,upright(None,n))
        m.box(ring(a,13.06,-8.09),(1.7,.67,.18),'shell',.088,upright(None,n))
        for k in (-.079,.079):fastener(m,ring(a+k,13.165,-8.126),n,.123)
def folds(s,t,frequency=1.):
    # Two families of asymmetric ridges from compression, with shorter side branches.
    b=s*frequency+.117*S(t*2.46+s*.414)+.33*S(s*.72-t*.381)
    h=t+.129*S(1.384*s+t*.78)+.12*S(s*2.1-t*.454)
    p=4.76*b+.771*h+.54*S(2.742*h-1.310*b)+.79*S(1.383*b-1.12*h)
    q=2.867*h-1.03*b+.82*S(1.78*b-.545*h)
    w=(-.084*S(p)-.052*S(1.83*p+.43*h)+.035*K(8.17*b-2.58*h))
    fine=.017*K(5.12*b+6.873*h+.2*S(t*6.))+ .013*K(9.9*b-7.6*h+.7*K(4.*h))
    return w*(.64+.29*S(b*.84+h*1.557))+.049*K(q)+.024*S(2.2*q)+fine
def skirt(a,t,d=0.,ret=False):
    foot=ring(a,12.455,-7.32)
    rim,n=face(a,low(a),.007,True)
    ua=V(a)
    u=np.abs(np.arctan2(S(ua),K(ua)))
    canvas=ramp(u,.726,1.27)
    p=mix(foot,rim,t)
    h=unit(v3(K(a),S(a),-.158+.134*t))
    # Keep the chin bridge rigid while allowing the gaiter to bunch under the side ratchets.
    s=(a-pi)*12.641
    k=2.29*s+.82*S(.77*s)+.53*S(.99*s+.67*t)+1.17*S(5.1*t+.32*s)+2.274*t
    pleat=(.11-.254*np.exp(-((1.1+K(k))/.73)**2))*(.87+.32*S(1.37*s-.92*t))
    score=.37+.081*S(1.24*s)+.049*S(1.54*s-.46)
    gather=.137*K(7*t+.71*s)-.098*np.exp(-((t-score)/.065)**2)
    gather+=.028*K(19.*t+1.38*s)+.041*K(18.*t-.798*s+S(2.*s))
    r=.21*4*t*(1.-t)+canvas*(.231+.438*(4.*t*(1.-t))**.82+1.27*pleat+gather+.61*folds(s,4.*t))
    p=p+per(h,r+d)
    return (p,h)if ret else p
def bottom(m):
    a,t=grid(lin(0,tau,72,endpoint=False),lin(0.,1.,7))
    z,n=skirt(a,t,-.51,True)
    patch(m,z,'char',n,(True,False))
    a,t=grid(lin(-.78,.78,63),lin(.03,.955,7))
    z,n=skirt(a,t,.054,True)
    patch(m,z,'shell',n)
    for e,col,width in [(.155,'edge',.055),(.846,'tire',.077)]:
        a=lin(-.783,.783,47);p,n=skirt(a,e,.056,True)
        pipe(m,p,width,col,6,False,n)
    for s in (-1,1):
        for ang in [.259,.624]:
            p,n=skirt(s*ang,.536,.069,True)
            fastener(m,p,n,.143)
    a,t=grid(lin(.702,tau-.702,179),lin(.041,.992,23))
    z,n=skirt(a,t,.054,True)
    patch(m,z,'PS_Canvas',n)
    for v0,d in [(.072,.108),(.962,.119)]:
        a=lin(.7,tau-.7,131)
        p,n=skirt(a,v0,.072,True)
        pipe(m,p,d,'PS_Canvas',6,False,n)
    for s in (-1,1):
        a=.731 if s>0 else tau-.731
        t=lin(.078,.965,15);p,n=skirt(a,t,.046,True)
        pipe(m,p,.139,'PS_Tape',7,False,n)
        u=lin(0.,1.,36)
        a=(.782+.66*u)if s>0 else tau-(.782+.66*u)
        v=.19+.362*u
        p,n=skirt(a,v,.054,True)
        pipe(m,p,.066,'PS_Canvas',6,False,n)
        thread(m,p,'warm',normal=n,offset=.067)
def roof(a,t,plus=0.,ret=False):
    # A single vacuum-formed bow and a ceramic outer fairing.
    lo=high(a)-.019
    hi=coverline(a)+.77
    z=lo+(hi-lo)*t
    d=.36+.55*(1.-t)**2+.128*S(pi*t)
    return face(a,z,d+plus,ret)
def brim(m):
    u=lin(-1.719,1.719,83)
    a,t=grid(u,lin(0.,1.,11))
    p,n=roof(a,t,0.,True)
    patch(m,p,'chalk',n)
    # Rolled edge, dark sun-trap and undulating undersill over the glass.
    edge,nu=roof(u,0.,0.,True)
    out=unit(np.cross(nu,unit(delta(edge,0,False))))
    sweep(m,edge,out,nu,[(-.481,-.912),(-.522,-.636),(-.518,-.303),(-.443,-.141),(-.256,-.064),(.11,-.235),(.12,-.877)],'tire')
    sweep(m,edge,out,nu,[(-.36,-.51),(-.437,-.247),(-.415,-.148),(-.291,.013),(-.113,.036),(.163,-.026),(.172,-.18)],'shell')
    pipe(m,edge-.297*out+.005*nu,.064,'edge',6,False,nu)
    # The rain shadow is a milled graphite groove in the ceramic lip.
    p,n=roof(u,.073,.014,True)
    pipe(m,p,.027,'slate',5,False,n)
    for h in [-1.,1.]:
        sp=lin(.136,.905,16)
        for a0 in [.625,1.053]:
            a=h*(a0+.106*sp+.029*ramp(sp,.39,.45))
            p,n=roof(a,sp,.013,True)
            pipe(m,p,.029,'slate',5,False,n)
            for f in (1,12):fastener(m,p[f]+n[f]*.014,n[f],.113)
        for a0 in (.193,.744,.859,1.24):
            p,n=roof(h*a0,.187,.019,True)
            fastener(m,p,n,.115,'steel')
        # Inlaid panels follow both principal radii of the brow.
        a,t=grid(lin(h*.872-.145,h*.872+.145,13),lin(.315,.872,6))
        p,n=roof(a,t,.041,True)
        patch(m,p,'shell',n)
    # Crew number, optically centred on a compound surface rather than a floating tangent card.
    a,t=grid(lin(-.543,-.249,14),lin(.157,.792,9))
    p,n=roof(a,t,.040,True)
    decal(m,'visor',p,n)
    # Service mark on the other side of the brow.
    a,t=grid(lin(.278,.547,12),lin(.251,.78,8))
    p,n=roof(a,t,.043,True)
    decal(m,'align',p,n)
def topfield(a,v,extra=0.,ret=False):
    # Quilted insulation jacket. Amplitude tapers at the dart lines and at the apex.
    lower=phi(coverline(a))
    q=lower+(pi*.5-lower)*v
    z=phiz(q)
    r=K(q);y=RY*S(a)*r;x=RX*K(a)*r
    d=np.abs(abs(y)-5.51-.66*ramp(-x,-7.,8.))
    f=ramp(v,0.,.065)*ramp(1.-v,.0,.14)
    pleat=.78+.89*np.exp(-((d-.39)/.8)**2)+.28*np.exp(-((v-.08)/.139)**2)
    noise=folds(y+.46*x,.73*x-.39*y,.96)
    gather=folds(13.1*a,12.*q,.808)*.55
    wt=ramp(r,.024,.47)
    r0=.478+.067*S(x*.81+y*.27)+.056*S(x*.56-y*.496)+.047*S(y*.774)+.044*K(y*.567+x*.491)
    ridge=.061*S(3.67*y+.986*x+.794*K(.86*x+.38*y))+.062*S(3.967*x+.13*y+1.143*K(.79*y+.63*x))
    deep=r0+f*(.112*wt+1.226*noise*pleat+gather*wt-.174*np.exp(-d*d/.122)+ridge)
    deep+=.238*np.exp(-v*13.)+.048*K(a)*np.exp(-v*7.)
    return face(a,z,deep+extra,ret)
def topcross(q,y,d=0.,ret=False):
    r=np.sqrt(1.-(y/RY)**2)
    a=np.arctan2(y/RY,K(q)*r)
    z=CZ+RZ*S(q)*r
    f=phi(coverline(a))
    v=(phi(z)-f)/(pi*.5-f)
    return topfield(a,v,d,ret)
def canvas(m):
    # An inner liner reaches beyond the jacket's full perimeter and seals the upper port.
    a,t=grid(lin(0,tau,57,endpoint=False),lin(.0,.995,10))
    v,n=topfield(a,t,-.552,True)
    patch(m,v,'tire',n,(True,False))
    a,t=grid(lin(-pi,pi,172,endpoint=False),lin(0.,1.,45))
    p,n=topfield(a,t,0.,True)
    patch(m,p,'PS_Canvas',n,(True,False))
    # Aperture piping, buried welt, line of thread.
    a=lin(-pi,pi,168,endpoint=False)
    for v,d,r,k in [(0.,-.174,.204,'PS_Dark'),(.009,.015,.152,'PS_Canvas')]:
        p,n=topfield(a,v,d,True)
        pipe(m,p,r,k,7,True,n)
    p,n=topfield(a,.038,.052,True)
    thread(m,p,'warm',.386,.025,n)
    for s in (-1,1):
        q=lin(.852,2.978,85)
        y=s*(5.51+.66*ramp(-RX*K(q)*.89,-7.,8.))
        p,n=topcross(q,y,.103,True)
        pipe(m,p,.099,'PS_Canvas',6,False,n)
        for side in (-.155,.155):
            p,n=topcross(q,y+side,.089,True)
            thread(m,p,'warm',.356,.022,n)
    # Floating load-distribution tape over the crown with sewn folded returns.
    q0,q1=.831,2.963
    def topstrap(q,y,e):
        p,n=topcross(q,y,.0,True)
        r=K(y*1.552)
        high=.149+.022*K(q*23.+y*.41)+.015*r+.078*(1.-ramp(np.abs(y),1.4,1.7))
        return p+per(n,high+e),n
    q,y=grid(lin(q0,q1,69),lin(-1.757,1.757,11))
    p,n=topstrap(q,y,0.)
    patch(m,p,'PS_Tape',n)
    for s in (-1,1):
        q=lin(q0,q1,66);p,n=topstrap(q,s*1.761,-.065)
        pipe(m,p,.112,'PS_Tape',6,False,n)
        p,n=topstrap(q,s*1.52,.013)
        thread(m,p,'cream',.387,.025,n)
    for tv in [q0,q1]:
        p,n=topstrap(tv,lin(-1.75,1.75,12),-.051)
        pipe(m,p,.134,'PS_Tape',6,False,n)
        sign=1. if tv==q0 else -1.
        q,y=grid(lin(tv,tv+sign*.024,4),lin(-1.744,1.744,13))
        p,n=topstrap(q,y,.019)
        patch(m,p,'PS_Tape',n)
        p,n=topstrap(tv+sign*.017,lin(-1.63,1.63,18),.067)
        thread(m,p,'cream',.256,.031,n)
    # An olive woven ID near the nape.
    q,y=grid(lin(2.672,2.788,9),lin(-1.54,1.54,11))
    p,n=topstrap(q,y,.042)
    decal(m,'shadow',p.transpose(1,0,2)[::-1,::-1],n.transpose(1,0,2)[::-1,::-1])

def yoke(a,v,extra=0.,ret=False):
    # Side insulation behind the glass pivots, matching the pressure skirt below.
    az=np.abs(np.arctan2(S(a),K(a)))
    bot=low(a)-.096
    z=bot+(coverline(a)-bot+.125)*v
    s=(a-pi)*12.
    k=2.72*s+.73*K(.59*s+.34*z)+.89*S(2.1*v+1.04*s)-.73*z
    d=.421+.199*S(pi*v)+.826*folds(s,.85*z+.314*s,.827)
    d+=.089*S(k)-.067*K(1.7*k+.41*z)*ramp(v,.18,.94)
    d-=.133*np.exp(-((az-2.21)/.056)**2)
    return face(a,z,d+extra,ret)
def sides(m):
    a,t=grid(lin(ARC+.015,tau-ARC-.015,125),lin(0.,1.,28))
    p,n=yoke(a,t,0.,True)
    patch(m,p,'PS_Canvas',n)
    a,t=grid(lin(ARC-.01,tau-ARC+.01,43),lin(0.,1.,9))
    p,n=yoke(a,t,-.425,True)
    patch(m,p,'PS_Dark',n)
    for s in (-1,1):
        t=lin(.02,1.,30)
        a=(ARC+.022)if s>0 else(tau-ARC-.022)
        p,n=yoke(a,t,-.101,True)
        pipe(m,p,.264,'PS_Dark',10,False,n)
        p,n=yoke(a,t,.055,True)
        pipe(m,p,.114,'PS_Canvas',6,False,n)
        a=2.21 if s>0 else tau-2.21
        p,n=yoke(a,t,.043,True)
        pipe(m,p,.112,'PS_Canvas',6,False,n)
        p,n=yoke(a-.018,t,.078,True)
        thread(m,p,'warm',.372,.023,n)
    a=lin(ARC+.015,tau-ARC-.015,112)
    p,n=yoke(a,.0,.0,True)
    pipe(m,p,.153,'PS_Canvas',7,False,n)

def pinwheel(m,c,h,v,w):
    # Four separated points of a compass, die-cut under clear enamel.
    n=np.cross(h,v)
    for i in range(4):
        s=i*pi/2
        a=h*K(s)+v*S(s);b=v*K(s)-h*S(s)
        outline=[(.04,.056),(.444,.097),(.229,.185),(.077,.40)]
        m.prism(c,[(x*w,y*w)for x,y in outline],.012,'cream'if i else'orange',0.,'z',Matrix(np.stack([a,b,n],1)))

def retainer(m):
    # Narrow press-and-slide brow clasp. Rails are separated from the latch by a real air slot.
    p,n=roof(0.,.390,.065,True)
    T=upright(p,n)
    h,v,n=V(T).T
    def at(u,y,w):return p+u*h+y*v+w*n
    shell=[(-2.08,-.63),(-1.53,-1.31),(1.54,-1.31),(2.08,-.63),(2.08,.94),(1.44,1.55),(-1.44,1.55),(-2.08,.94)]
    m.prism(at(0,0,-.158),shell,.494,'tire',.105,'z',T)
    m.prism(at(0,0,.133),V(shell)*.927,.328,'steel',.074,'z',T)
    m.box(at(0,.126,.3),(2.55,2.08,.16),'black',.072,T)
    for s in (-1,1):
        shoe=[(1.16,-1.10),(1.47,-1.10),(1.84,-.62),(1.84,.88),(1.431,1.25),(1.16,1.25)]
        m.prism(at(0,0,.418),[(x*s,y)for x,y in shoe],.424,'edge',.065,'z',T)
        for y in (-.557,.749):
            fastener(m,at(s*1.484,y,.635),n,.156,'char','tire')
        m.box(at(s*.957,.08,.445),(.218,1.78,.17),'steel',.047,T)
        m.box(at(s*.957,-.04,.576),(.154,.995,.132),'edge',.03,T)
    shoe=[(-.764,-.751),(.764,-.751),(.764,.605),(.437,1.065),(-.437,1.065),(-.764,.605)]
    m.prism(at(0,0,.511),shoe,.277,'char',.046,'z',T)
    pinwheel(m,at(0,.391,.661),h,v,1.224)
    m.cyl(at(0,-.659,.723),h,.126,2.342,'steel',16,.039)
    m.cyl(at(0,-.659,.723),h,.213,1.611,'orange',16,.047)
    for i in (-1,0,1):m.box(at(0,-.661+i*.073,.931-abs(i)*.009),(1.35,.027,.023),'copper',0,T)
    m.box(at(0,-.961,.454),(1.789,.172,.338),'edge',.049,T)

def turned(m,c,f,profile,k,e=28):
    # A surface of revolution with an open or closed centre.
    t=lin(0.,tau,e,endpoint=False)
    h=unit(np.cross(f,Y if abs(f[2])>.93 else Z));v=np.cross(f,h)
    r=per(h,K(t))+per(v,S(t))
    sweep(m,np.broadcast_to(c,r.shape),r,f,profile,k,True)

def pivots(m):
    for s in (-1,1):
        n=s*Y
        def loc(x,y,z):return v3(x,s*y,z)
        def panel(d,outline,width,k,b=.07):
            m.prism((0,s*d,0),outline,width,k,b,'y')
        # Two load paths, up into the lamp bridge and back into the collar's textile yoke.
        panel(12.99,[(-2.43,4.56),(-1.47,3.32),(1.58,2.699),(3.65,2.91),(4.76,4.18),(4.33,8.92),(2.31,10.46),(-.52,9.67),(-2.43,6.77)],1.456,'PS_Dark',.24)
        panel(13.576,[(-2.76,4.037),(.31,3.117),(3.04,3.27),(4.13,4.46),(4.085,8.48),(2.57,9.427),(-.19,8.748),(-2.76,6.22)],.712,'char',.142)
        panel(14.017,[(-2.455,4.31),(-1.08,3.857),(1.183,4.692),(.524,7.103),(-.899,7.086),(-2.455,5.994)],.274,'steel',.081)
        panel(14.164,[(-2.10,4.536),(-1.416,4.278),(.799,5.452),(.037,6.533),(-.764,6.533),(-2.10,5.766)],.112,'tire',.037)
        panel(13.579,[(.304,6.69),(2.828,5.8),(5.418,10.48),(4.24,11.214),(2.512,11.214)],.96,'coal',.138)
        panel(14.083,[(.879,7.092),(2.781,6.667),(4.821,10.05),(3.168,10.62)],.278,'edge',.086)
        panel(14.226,[(1.609,7.341),(2.535,7.345),(3.821,9.933),(3.21,10.01)],.11,'char',.039)
        c=loc(2.496,13.883,5.341)
        turned(m,c,n,[(.98,-.253),(2.063,-.253),(2.085,.167),(2.016,.401),(1.896,.496),(.98,.496)],'coal',36)
        turned(m,c,n,[(1.17,.41),(1.881,.41),(1.881,.526),(1.818,.58),(1.215,.58)],'edge',36)
        turned(m,c,n,[(.59,.386),(1.501,.386),(1.532,.661),(1.454,.733),(.92,.733),(.733,.676),(.59,.612)],'char',32)
        for i in range(6):
            a=tau*i/6+.209
            fastener(m,c+.583*n+v3(1.687*K(a),0.,1.687*S(a)),n,.115,'char',count=8)
        # Spring lever arcs off-centre, leaving the ratchet and index visible.
        m.cyl(c+n*.649,n,.707,.241,'steel',20,.061)
        panel(14.771,[(.56,4.697),(2.369,4.671),(3.027,5.022),(3.17,5.669),(2.71,6.058),(.61,5.97),(-1.72,5.553),(-1.72,4.978)],.274,'shell',.077)
        panel(14.925,[(-1.42,5.09),(.765,5.019),(1.578,5.167),(1.572,5.49),(.61,5.631),(-1.42,5.433)],.079,'char',.023)
        m.cyl(loc(2.496,14.924,5.341),n,.447,.138,'steel',16,.034)
        fastener(m,loc(2.496,15.00,5.341),n,.304,'edge')
        for i in range(4):m.box(loc(-1.302+i*.175,14.995,5.251),(.081,.071,.331),'orange',.016,s=1)
        for x,z in [(-2.104,4.568),(-1.73,5.927),(1.198,7.88),(3.971,9.24)]:
            fastener(m,loc(x,14.191,z),n,.135)
        m.cyl(loc(4.159,14.497,5.544),Z,.103,.56,'brass',10)


def lens(m,c,f,h,v,r,sag,k='PS_Lens',steps=24):
    a,t=grid(lin(0.,tau,steps,endpoint=False),lin(0.,1.,6))
    p=c+per((per(h,K(a))+per(v,S(a))),r*t)+per(f,sag*(1.-t*t))
    patch(m,p,k,f,(True,False))
def lampspace(s):
    p=v3(11.361,11.436*s,12.346)
    f=unit(v3(1.,-s*.246,-.079))
    h=unit(np.cross(Z,f));v=np.cross(f,h)
    return p,f,h,v
def lamp(m,s):
    # The upper and lower shrouds have different tapers. Widths vary with station.
    p,f,h,v=lampspace(s)
    T=Matrix(np.stack((h,v,f),1))
    def at(x=0.,y=0.,z=0.):return p+per(f,x)+per(h,y)+per(v,z)
    def rib(x,w,b,r,z=.0,e=4):
        a=rounded(w,b,r,e)
        return at(x,a[:,0],z+a[:,1])
    def body(k,sections,loop=False,e=4):
        q=V([rib(*p,e=e)for p in sections])
        patch(m,q,k,q-q.mean(axis=1,keepdims=True),(loop,True))
    def cap(x,w,b,r,d,k,z=.0):
        m.prism(at(x,0,z),rounded(w,b,r,3),d,k,min(.045,d*.38),'z',T)
    body('char',[(-8.78,3.342,2.68,.783,-.309),(-8.69,3.83,3.12,.896,-.305),(-7.706,4.218,3.816,.915,-.29),
                 (-5.039,4.443,3.897,1.033,-.207),(-.317,4.567,3.857,1.116),(1.271,4.442,3.68,1.107),
                 (1.379,4.28,3.52,1.03),(1.38,3.95,3.124,.824)])
    cap(-8.685,3.376,2.716,.853,.284,'steel',-.32)
    cap(-8.859,3.032,2.236,.692,.140,'tire',-.31)
    cap(1.30,4.31,3.55,1.036,.18,'black')
    # Pressed ceramic shroud with folded upper lip, accessory rail and a rear isolator.
    body('shell',[(-8.48,3.731,3.07,.804,-.322),(-8.367,4.26,3.592,.977,-.285),(-7.62,4.459,3.939,1.02,-.26),
         (-6.92,4.485,4.028,1.13,-.213),(-6.75,4.393,3.8,1.07,-.218)])
    body('chalk',[(-6.474,4.385,3.83,1.018,-.21),(-6.397,4.753,4.106,1.151,-.189),
         (-5.283,4.85,4.212,1.165,-.108),(-3.372,4.971,4.402,1.186,-.028),
         (-1.69,4.927,4.325,1.207),(-.741,4.886,4.246,1.207),(.506,4.859,4.25,1.215),(.61,4.715,4.114,1.149),(.61,4.341,3.628,1.099)])
    body('steel',[(.842,4.357,3.65,1.05),(.884,4.566,3.88,1.156),(1.527,4.54,3.812,1.15),
         (1.612,4.372,3.694,1.054),(1.612,4.177,3.475,1.004),(1.454,4.083,3.34,.968),(1.234,4.093,3.355,1.037)])
    line=rib(1.421,4.014,3.315,.944,e=6)
    pipe(m,line,.097,'tire',7,True)
    # Dual optical chambers: large flood reflector, smaller inspection emitter & shaded sensor.
    for y,z,r,power in [(-.707*s,.091,1.098,'light'),(.994*s,.267,.697,'warmled')]:
        c=at(1.378,y,z)
        def rot(q,k,e):
            turned(m,c,f,[(a*r,b)for a,b in q],k,e)
        rot([(.353,-.113),(.953,-.113),(1.,.024),(.98,.199),(.91,.217),(.82,.177),(.353,.177)],'char',28)
        rot([(.276,.018),(.543,.005),(.86,.098),(.872,.203),(.791,.213),(.541,.108),(.274,.064)],'edge',26)
        rot([(.728,.178),(.821,.186),(.824,.209),(.743,.213)],'steel',28)
        m.cyl(c+f*.066,f,.328*r,.134,power,18,.049)
        for x1 in (-1,1):
            for x2 in (-1,1):
                m.box(c+f*.135+(.092*x1*h+.092*x2*v)*r,(.121*r,.121*r,.012),power,0.,T)
        lens(m,c+f*.205,f,h,v,.791*r,.105)
    c=at(1.437,1.013*s,-.81)
    m.cyl(c,f,.359,.169,'edge',14,.03)
    m.cyl(c+f*.116,f,.265,.149,'black',14,.042)
    lens(m,c+f*.181,f,h,v,.242,.096)
    for y in (-1.561,1.561):
        for z in (-1.115,1.115):fastener(m,at(1.411,y,z),f,.111,'steel')
    m.box(at(1.431,.057*s,-1.25),(.377,.11,.08),'warning',.026,T)
    # Compound mask over both chambers, sealed into the inner lip.
    ring=rounded(4.035,3.369,.96,6)
    tt=lin(.0,1.,6)[:,None]
    glass=at(1.749+.078*(1.-tt*tt),tt*ring[:,0],tt*ring[:,1])
    patch(m,glass,'PS_Lens',f,(False,True))
    body('black',[(1.753,3.997,3.35,.901),(1.747,4.079,3.377,.938),(1.503,4.172,3.464,.956)])
    # Composite cradle spans the brow and ratchet. Perforated heat exchanger faces outward.
    Q=Matrix(np.stack([f,h,v],1))
    m.prism(at(-3.649,.706*s,-2.134),[(-3.412,.166),(-2.934,-.544),(-1.18,-.544),(2.76,-.208),(3.03,.231),(2.78,.541),(-2.53,.546)],2.57,'char',.125,'y',Q)
    m.box(at(-4.85,s*1.496,-2.716),(3.27,.467,.514),'steel',.119,Q)
    m.box(at(-4.29,s*1.541,-2.967),(1.937,.47,.193),'tire',.076,Q)
    for x in (-5.805,-4.031):fastener(m,at(x,s*1.718,-2.705),s*h,.13)
    panel=[(-4.021,.854),(-3.642,-.934),(-.061,-.869),(.257,-.612),(.257,.58),(.058,.823)]
    m.prism(at(0,s*2.413,0),panel,.179,'shell',.078,'y',Q)
    panel=[(-3.724,.67),(-3.432,-.667),(-.539,-.599),(-.484,.618)]
    m.prism(at(0,s*2.497,0),panel,.063,'coal',.022,'y',Q)
    for i in range(8):
        x=-3.481+.376*i
        panel=[(x,.675),(x+.263,-.722),(x+.389,-.722),(x+.13,.675)]
        m.prism(at(0,s*2.55,0),panel,.158,'edge',.026,'y',Q)
    for z in (-.53,.538):fastener(m,at(-.146,s*2.505,z),s*h,.121,'steel')
    for z in (-.53,.538):fastener(m,at(-6.091,s*2.38,z),s*h,.114,'steel')
    m.box(at(-1.131,0.,2.156),(2.733,1.53,.156),'shell',.073,Q)
    m.plaque(at(-1.131,0.,2.241),-f*2.489,h*1.265,'service','PS_Patch')
    # An independent tension band fits the fairing instead of sinking into the shell.
    body('PS_Tape',[(-5.714,4.758,4.181,1.17,-.126),(-5.618,5.064,4.427,1.203,-.127),
           (-5.114,5.078,4.451,1.236,-.077),(-4.585,5.102,4.504,1.234,-.056),(-4.451,4.824,4.273,1.127,-.056)])
    for x in (-5.607,-4.609):
        q=rib(x,5.095,4.477,1.223,-.091,e=6)
        thread(m,np.vstack((q,q[:1])),'cream',.341,.026,unit(np.vstack((q-at(x),q[:1]-at(x)))))
    m.box(at(-5.12,s*2.533,-.073),(1.415,.252,1.967),'steel',.106,Q)
    m.box(at(-5.12,s*2.671,-.073),(1.139,.085,1.522),'PS_Dark',.035,Q)
    m.cyl(at(-5.129,s*2.759,-.025),f,.169,1.287,'edge',14,.019)
    m.cyl(at(-5.129,s*2.76,-.025),f,.182,.785,'brass',14,.019)
def lights(m):
    for s in (-1,1):lamp(m,s)


def occ(u,z,d=0.,ret=False):return face(pi-V(u)/14.,z,d,ret)
def occ_plate(m,uc,zc,w,b,bevel,d0,d1,k,trim=.063,e=12):
    # A concentric formed plate. Chamfers follow the actual curvature of the occipital shell.
    def at(u,t,d):
        q=np.abs(t)*b/2
        radius=w/2-bevel*ramp(q,b/2-bevel,b/2)
        return occ(uc+u*radius,zc+t*b*.5,d,True)
    a,t=grid(lin(-1.,1.,e+1),V([-1.,-1.+2*bevel/b,-.33,0.,.33,1.-2*bevel/b,1.]))
    p,n=at(a,t,d1)
    patch(m,p,k,n)
    border=np.vstack([p[:-1,0],p[-1,:-1],p[:0:-1,-1],p[0,:0:-1]])
    ray=np.vstack([n[:-1,0],n[-1,:-1],n[:0:-1,-1],n[0,:0:-1]])
    out=unit(np.cross(ray,unit(delta(border,0,True))))
    if np.mean(np.sum(out*(border-occ(uc,zc,d1)),axis=-1))<0.:out=-out
    octant=[(-.012,.0),(.0,.0),(.73*trim,-.25*trim),(trim,-trim),(trim,d0-d1),(-.027,d0-d1)]
    sweep(m,border,out,ray,octant,k,True)
def occ_mark(m,u,z,w,b,d,k):
    x,y=grid(lin(u+w/2,u-w/2,12),lin(z-b/2,z+b/2,5))
    p,n=occ(x,y,d,True)
    decal(m,k,p,n)
def aft(m):
    # Serviceable rear power splitter. Rounded bonding pad and dark gasket sit under the painted shell.
    occ_plate(m,0.,4.758,11.88,5.469,.662,.303,1.135,'PS_Dark',.146,24)
    occ_plate(m,0.,4.731,11.285,5.146,.586,.859,1.451,'char',.112,24)
    occ_plate(m,0.,4.731,10.632,4.829,.563,1.335,1.769,'edge',.115,24)
    occ_plate(m,0.,4.739,10.437,4.587,.54,1.756,2.066,'shell',.08,22)
    occ_plate(m,0.,4.712,7.711,3.381,.258,2.029,2.153,'chalk',.075,17)
    occ_plate(m,0.,3.697,7.046,.599,.113,2.137,2.225,'steel',.054,16)
    occ_plate(m,0.,3.714,6.223,.269,.054,2.207,2.254,'tire',.012,16)
    # The vent aperture, blades and printed warning remain readable in chase view.
    occ_plate(m,-1.953,5.116,2.94,1.65,.187,2.14,2.222,'char',.046,7)
    for i in range(5):
        occ_plate(m,-1.939,4.498+i*.31,2.691,.116,.03,2.203,2.372,'edge',.031,7)
    occ_mark(m,1.733,5.117,3.365,1.852,2.178,'hang')
    for s in (-1,1):
        occ_plate(m,s*4.54,4.739,.507,1.493,.163,2.048,2.123,'char',.036,3)
        occ_plate(m,s*4.54,5.021,.246,.65,.079,2.109,2.173,'warning',.033,3)
        for z in (3.121,6.356):
            p,n=occ(4.532*s,z,2.073,True);fastener(m,p,n,.187,'steel')
        p,n=occ(3.70*s,3.671,2.178,True);fastener(m,p,n,.103,'edge')
        for sign in (-1,1):
            p,n=occ((4.798+sign*.313)*s,4.686,2.102,True)
            m.box(p,(.055,.297,.065),'char',0.,upright(p,n))
    # Vent hinges, captive pins and a safety witness.
    for i in range(3):
        p,n=occ(-2.617+.426*i,3.712,2.271,True)
        m.box(p,(.261,.191,.059),'orange'if i==0 else'edge',.021,upright(p,n),s=1)
    for s in (-1,1):
        p,n=occ(2.549*s,6.688,2.053,True)
        h=unit(np.cross(n,Z))
        m.cyl(p+.146*n,h,.169,1.343,'char',12,.023)
        for sign in (-1,1):
            m.box(p+.071*n+.503*sign*h,(.227,.522,.327),'edge',.048,upright(p,n))


def port(m,p,t,r):
    m.cyl(p+t*.164,t,.705*r,.54,'steel',8,.044)
    m.cyl(p+t*.42,t,.551*r,.281,'edge',16,.028)
    m.cyl(p+t*.571,t,.493*r,.118,'brass',14,.021)
    m.cyl(p+t*.859,t,.491*r,.533,'tire',14,.041,r2=.398*r)
    for i in (0,1,2):
        m.cyl(p+t*(.71+.187*i),t,(.496-.04*i)*r,.076,'char',12)
def wire(m,s,upper):
    org,f,h,v=lampspace(s)
    def trace(t):
        if upper:
            start=org-8.863*f-.307*v
            z=start[2]+(6.089-start[2])*ramp(t,.08,1.155)
            a=s*(1.421+t*1.318)
            d=1.27+.44*ramp(t,.728,1.)+.823*ramp(t,.33,.018)
            pos,n=face(a,z,d,True)
            pos=mix(start-per(f,t*18.88),pos,ramp(t,.058,.273))
        else:
            start=v3(-2.363,13.513*s,4.606)
            z=4.606-1.562*ramp(t,.10,.657)+.382*ramp(t,.719,1.)
            a=s*(1.77+t*.969)
            d=1.174+.433*ramp(t,.677,1.)
            pos,n=face(a,z,d,True)
            pos=mix(start+per(unit(v3(-1.,-.17*s,-.139)),t*14.89),pos,ramp(t,.028,.242))
        tang=unit(delta(pos,0,False))
        ang=unit(s*np.cross(tang,n))
        return pos,ang,unit(np.cross(ang,tang)*s)
    scale=1. if upper else .773
    path,u,n=trace(lin(.0,1.,53))
    pipe(m,path,.342*scale,'tire'if upper else'grip',10,False,n)
    # Fine helically laid identification tracer in the protective braid.
    pct=lin(.044,.933,121)
    p,up,out=trace(pct)
    phase=tau*(12.351 if upper else 11.12)*pct
    spiral=p+per(out,K(phase)*.332*scale)+per(up,S(phase)*.332*scale)
    pipe(m,spiral,.034*scale,'slate'if upper else'steel',4,False)
    if upper:
        pct=lin(0,1,len(path))
        aux=path+per(u,.461*ramp(pct,.03,.161)*ramp(pct,1.,.822))
        pipe(m,aux,.144,'copper',7,False,n)
    for ss in (-1,1):
        q=path if ss<0 else path[::-1]
        t=unit(q[2]-q[0])
        port(m,q[0]-.119*t,t,scale)
    for i in ([16,29,41]if upper else [19,39]):
        t=unit(path[i+1]-path[i-1])
        a=u[i];b=n[i]
        M=Matrix(np.stack([t,a,-s*b],1))
        o=path[i]+a*(.132 if upper else 0)
        width=1.023 if upper else .793
        band=(1.28 if upper else .87)
        # Tabs go through the load-bearing insulation; metal is kept clear of the braid.
        m.box(o-b*.624,(width,band+.75,.866),'PS_Tape',.147,M,s=1)
        m.box(o-b*.182,(width*.91,band+.689,.263),'edge',.076,M,s=1)
        for y in (-1,1):fastener(m,o-b*.063+y*(band*.5+.151)*a,b,.117,'char',count=8)
        section=rounded(band,.91*scale,.372*scale,e=3)
        edge=V([o+a*x+b*y for x,y in section])
        skin=edge[None,:,:]+per(t,V([-.35,-.283,.283,.35])[:,None])
        skin+=per(unit(edge-o)[None,:,:],V([-.067,0.,0.,-.067])[:,None])
        patch(m,skin,'steel',skin-o,(False,True))
        m.box(o+b*.472*scale,(.451,.315,.042),'char',.017,M,s=1)
def cabling(m):
    for s in (-1,1):
        for upper in (True,False):
            wire(m,s,upper)


def tailoring(m):
    # Relief darts continue below the pivots. Each load strap follows the compression folds.
    for side in (-1,1):
        def ang(w):return w if side==1 else tau-w
        def dart(u,t,d=0.):
            a=ang(1.166+.497*ramp(t,-.132,1.128)+.018*S(5.*t)+.081*u)
            p,n=skirt(a,t,.209+.062*K(u*2.01)+d,True)
            return p,n
        u,t=grid(lin(-1,1,11),lin(.043,.947,31))
        p,n=dart(u,t);patch(m,p,'PS_Tape',n)
        for edge in (-1,1):
            t=lin(.05,.946,30)
            p,n=dart(edge,t,-.064);pipe(m,p,.108,'PS_Tape',6,False,n)
            p,n=dart(edge*.774,t,.016)
            thread(m,p,'cream',.284,.033,n,.019)
        for k in (.064,.921):
            u=lin(-1.,1.,13);p,n=dart(u,k,-.046)
            pipe(m,p,.115,'PS_Tape',6,False,n)
        # Twin-bridge tri-glide on a compressed textile pad. Contact geometry stays above the hard ring.
        p,n=dart(.0,.403)
        t=unit(dart(.0,.504)[0]-dart(.0,.293)[0])
        a=unit(np.cross(t,n));n=unit(np.cross(a,t))
        T=Matrix(np.stack([a,t,n],1))
        def at(x,y,z):return p+per(a,x)+per(t,y)+per(n,z)
        m.box(at(0,0,-.102),(2.596,1.891,.418),'PS_Dark',.181,T)
        m.box(at(0,0,.082),(2.46,1.746,.292),'steel',.113,T)
        m.box(at(0,0,.241),(2.073,1.368,.122),'coal',.057,T)
        m.box(at(0.,-.041,.309),(1.856,.804,.117),'PS_Tape',.053,T)
        m.cyl(at(.0,.147,.369),a,.131,2.24,'edge',12,.029)
        for sign in (-1,1):
            fastener(m,at(sign*1.09,-.37,.236),n,.084,'char',count=8)
        m.box(at(0,-.251,.382),(1.131,.157,.087),'orange',.041,T,s=1)
        # Folded tab near the ear, a small wear plate and rivet on the opposite side of the buckle.
        p,n=dart(.0,.809)
        fastener(m,p+.008*n,n,.214,'edge')
        p,n=dart(.0,.162)
        m.box(p+n*.018,(.86,.186,.075),'PS_Dark',.032,upright(p,n),s=1)
        # An offset bias seam intersects the upper zipper; twin needle stitching faces outward.
        t=lin(.095,.933,36)
        a=ang(2.668-.466*ramp(t,.039,1.121))
        p,n=skirt(a,t,.075,True)
        pipe(m,p,.096,'PS_Canvas',6,False,n)
        p,n=skirt(a-.019,t,.134,True)
        thread(m,p,'warm',.325,.029,n)
        # Flap identification label over velcro, warped by the actual folded textile.
        u,t=grid(lin(1.784,2.106,18),lin(.568,.807,8))
        if side<0:u=u[::-1]
        p,n=skirt(ang(u),t,.226,True)
        patch(m,p,'PS_Tape',n)
        u,t=grid(lin(1.796,2.094,18),lin(.584,.789,8))
        if side<0:u=u[::-1]
        p,n=skirt(ang(u),t,.264,True)
        decal(m,'service'if side<0 else'oxygen',p,n)
        a=lin(1.792,2.099,23)
        for z in [.574,.803]:
            p,n=skirt(ang(a),z,.242,True)
            thread(m,p,'cream',.315,.023,n)
    # Zipper running up the nape, with visible staggered teeth, a pull and a protective flap.
    def rear(u,t,dd=0.):return skirt(pi+u*.072,t,.229+dd,True)
    u,t=grid(lin(-1.,1.,10),lin(.069,.924,26))
    p,n=rear(u,t)
    patch(m,p,'PS_Dark',n)
    for s in (-1,1):
        p,n=rear(s*.857,lin(.05,.926,35),-.036)
        pipe(m,p,.161,'PS_Canvas',7,False,n)
        p,n=rear(s*.778,lin(.058,.917,33),.104)
        thread(m,p,'warm',.356,.028,n,.026)
    for i,t in enumerate(lin(.089,.788,30)):
        p,n=rear((1 if i%2 else -1)*.094,t,.076)
        m.box(p,(.48,.148,.119),'char'if i%2 else'steel',.048,upright(p,n),s=1)
    p,n=rear(.0,.813,.138)
    m.box(p,(1.09,1.264,.44),'steel',.168,upright(p,n))
    m.cyl(p+n*.239,Y,.116,.761,'edge',12,.032)
    u=rounded(.553,1.699,.221,3)
    outer=p+per(Y,u[:,0])+per(Z,u[:,1]-.79)+per(n,.351-u[:,1]*.166)
    pipe(m,outer,.109,'orange',6,True)
    # Shallow fabric drag handle under the rear cassette.
    for s in (-1,1):
        def strip(x,t):
            a=pi+s*(.161+ramp(t,.06,.871)*.179+.058*x)
            p,n=skirt(a,t,.162+.062*K(x),True)
            return p,n
        u,t=grid(lin(-1.,1.,7),lin(.078,.934,23))
        p,n=strip(u,t);patch(m,p,'PS_Canvas',n)
        for x in (-1,1):
            p,n=strip(x,lin(.091,.93,23))
            pipe(m,p,.067,'PS_Canvas',5,False,n)
            p,n=strip(.755*x,lin(.086,.927,24))
            thread(m,p,'warm',.35,.027,n,.021)


def run():
    m=Model('Crown')
    for make in (gasket,clamp_ring,bottom,brim,canvas,sides,retainer,pivots,lights,aft,cabling,tailoring):
        n=len(m.tris);make(m)
        print('Crown',make.__name__,len(m.tris)-n,flush=True)
    return m.commit()


"""Seat-dependent local garment response. Body topology, UVs, weights and skeleton stay unchanged."""
from b4_fit import *
from b4_anchor import *
def r(t,a,b):
    t=np.clip((t-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def gate(t,a,b,c,d):return r(t,a,b)*r(t,d,c)
def low(x,lo,k=1.8,s=.045):
    return x+(1.-s)*.5*((lo-x)+np.sqrt((lo-x)**2+k*k))
def high(x,hi,k=1.8,s=.045):return -low(-x,-hi,k,s)
def mix(a,b,t):return a+(b-a)*t
def presslap(v):
    # Centimetres, seat forward +Y. Fold around the horizontal web, never over the top face of the latch.
    X,y,z=(v*SWAP*100.).T;x=abs(X)
    a=gate(y,-6.,-2.,39.5,46.)*gate(z,-7.,-2.6,25.,35.)
    zs=low(z,7.36+2.35*r(x,16.,20.),2.15,.049)
    z=mix(z,zs,a)
    # Pelvis below the indicator. Compress centre fly towards the body, leaving the leg tops in front.
    y=mix(y,high(y,24.45,2.15,.08),gate(y,14.,20.,28.6,32.1)*gate(z,16.,22.,30.,36.)*r(x,14.,7.))
    # Latch travels from each side over the lap. Leave space for the box, web and spindle through the full sweep.
    cap=20.65+.69*r(X,-3.,4.)+1.36*r(x,14.2,9.)+2.85*r(y,30.,24.)+3.12*r(y,39.,44.4)
    z=mix(z,high(z,cap,3.45,.048),gate(y,21.,27.3,44.4,55.6)*gate(z,13.,17.,36.,41.5)*r(x,29.,23.))
    # Front edge of the cushion behind the shin.
    y=mix(y,low(y,45.22,2.36,.082),gate(y,33.5,38.6,48.,54.)*gate(z,-25.,-19.,6.,12.))
    x=mix(x,high(x,23.21,1.98,.07),gate(y,3.3,8.,33.,38.)*gate(z,6.7,10.,27.,31.))
    y=mix(y,low(y,7.19,2.44,.09),gate(y,-4.,2.,9.,13.)*gate(z,18.,22.,29.,34.)*r(x,16.,19.))
    # Rear and side foam, shaped for a continuous crease under the belt.
    rear=-2.25 +5.83*r(x,15.,20.)-1.8*r(z,28.,47.)
    y=mix(y,low(y,rear,2.55,.095),gate(y,-15.,-9.,6.,10.)*gate(z,5.5,11.,36.,43.))
    return np.stack([np.copysign(x,X),y,z],1)*SWAP*.01
def pressback(v,armour=False):
    X,y,z=(v*SWAP*100.).T;x=abs(X)
    rear=-3.46-1.80*r(z,42.,64.)+3.45*r(z,68.,84.)+(5.56-r(z,56.,68.)*.9)*r(x,13.7,17.3)
    rear+=1.96*gate(x,10.,14.,15.8,18.)*gate(z,61.,66.,75.,82.)
    rear+=.43*gate(z,53.,58.,62.,68.)*r(x,13.,18.)
    if armour:rear+=.92+1.15*gate(x,11.1,14.,15.,18.)*gate(z,63.,67.,73.,80.)
    y=mix(y,low(y,rear,2.55,.083),gate(y,-18.,-11.,4.,10.)*gate(z,25.,35.,83.,90.))
    return np.stack([X,y,z],1)*SWAP*.01
def pressarm(v):
    # Pressure pads round each shoulder from the outside. Their cam limits are tighter at the front of the arch.
    X,y,z=(v*SWAP*100.).T;x=abs(X)
    cap=16.42+7.45*r(y,27.,-3.)+16.8*r(z,64.5,54.8)-8.3*r(y,16.,22.)*r(z,65.,54.)
    end=gate(y,-9.,-3.,26.,32.)*gate(z,52.,57.,76.,81.)*r(x,6.,12.5)
    x=mix(x,high(x,cap,4.2,.082),end)
    y=mix(y,low(y,3.20,2.25,.12),gate(y,-8.,.2,6.,10.)*gate(z,30.,37.,53.,60.)*gate(x,14.,23.,32.,36.))
    # Cuffs flatten on the side rest. Preserve the original fingertips and the pressure gauge on the outer wrist.
    a=gate(y,-1.,7.,36.,40.5)*gate(z,23.,28.,35.,39.)*r(x,25.,28.)
    z=mix(z,low(z,32.92,1.92,.1),a)
    return np.stack([np.copysign(x,X),y,z],1)*SWAP*.01
def inverse(s,p,d):
    # Invert only the weighted rotational part of each vertex's actual LBS transform.
    _,U=components(p)
    out=np.zeros_like(d)
    active=np.flatnonzero(np.linalg.norm(d,axis=1)>.000012)
    for ids in np.array_split(active,max(1,len(active)//40000)):
        a=np.einsum('ij,ijkl->ikl',s.w[ids],U[s.g[ids]]).astype(float)
        damp=np.linalg.det(a)<.1
        a[damp]+=np.eye(3)*1.e-4
        out[ids]=np.linalg.solve(a,d[ids,:,None])[...,0]
    assert np.isfinite(out).all()
    return out.astype('f')
def cage(s):
    base=refpose();v=s.pose(base)
    press0=presslap(v)
    h0=pressback(press0)
    # Vertices selected by position, with a smooth seam around the lower hem.
    noleg=r(abs(s.v[:,0]),.295,.365)*r(s.v[:,2],.87,.98)
    h0=mix(h0,v,noleg[:,None])
    lap=inverse(s,base,h0-v)
    full=refpose(tilt=1.)
    vt=s.pose(full)
    ht=mix(pressback(presslap(vt)),vt,noleg[:,None])
    incline=inverse(s,full,ht-vt)
    h1=pressarm(h0)
    blend=np.maximum(r(s.v[:,2],1.18,1.24),r(abs(s.v[:,0]),.29,.39)*r(s.v[:,2],.99,1.03))
    h1=mix(h0,h1,blend[:,None])
    arms=inverse(s,base,h1-h0)
    return dict(CabinLap=lap,CabinTilt=incline,CabinBrace=arms)
def deform(s,p,data,w):
    t,u=components(p);v=s.matrices(t,u)
    delta=sum(data[k]*a for a,k in zip(w,('CabinLap','CabinTilt','CabinBrace')))
    for i,g,ww,c in s.layers:
        if len(i):v[i]+=np.einsum('ijk,ik->ij',u[g],delta[i])*ww
    return v
def fitreport(s,p,v,r,names=HARD+['Pedestal']):
    for n,(f,T)in hard(r,names).items():
        d=f.query(v,T)*1e3
        a=[]
        for k,ii in sorted(s.index.items()):
            if k.endswith('_r')and n in ('Gimbal','LiftBar','Pedestal'):continue
            jj=ii[d[ii].argmin()]
            if d[jj]<.8:a.append((str(k),round(float(d[jj]),1),int((d[ii]<0).sum()),[round(float(z),1)for z in v[jj]*100*SWAP]))
        if d.min()<.9:print(n,round(float(d.min()),1),*a)
def preview(pitch=.009,draws=False):
    s=sampled(pitch,tuple(GROUPS[:2]));data=cage(s)
    for k,d in data.items():print(k,'shape',np.round(np.percentile(np.linalg.norm(d,axis=1)*100,[50,80,95,99,100]),2))
    rows=baseline_rows()
    for i,h,parked in [(190,0.,False),(293,1.,False),(327,1.,True),(351,1.,True),(410,1.,True)]:
        print('f',i)
        r=rows[i];t=r['Tilt']
        p=refpose(parked,h,t);v=deform(s,p,data,(1.-t,t,float(parked)))
        fitreport(s,p,v,r)
        if draws and i in (327,410):
            pts=[('Arctic','#42bdea',v)]+list(points(['Gimbal','LiftBar','Pedestal','SuitLatchL','SuitLatchR','SuitTapeL','SuitInertiaReel'],r,.008))
            sections(pts,'yz',[0,9,16,23,29,36],[-23,-51,88,109],IMG/('Lap'+str(i)+'_YZ.png'),4,1.35)
            sections(pts,'xy',[19,24,27,35,43,56,61,65,70],[-47,-23,47,57],IMG/('Lap'+str(i)+'_XY.png'),4,1.25)
if __name__=='__main__':preview(.005 if 'views'in sys.argv else .009,'views'in sys.argv)


from b4_numeric import *
from b4_hand import *
from b4_fit import getfield, baseline_rows,metrics
class Hand:
    def __init__(self,n='l',pitch=.004):
        self.n=n;self.h=m.SIDE[n];self.g=sampled(pitch,zones=('hand_'+n,),digits=True)
        names=['hand_'+n,*[k+'_'+n for k in m.chain(m.barq)]]
        ix=[BONES.index(q)for q in names]
        self.parents=np.array([max(0,names.index(PAR[q])) if PAR[q]in names else 0 for q in names])
        self.rest=REST[ix]
        self.base=(m.mirror(n)@m.basis(ref.RIG)).T
        self.delta=self.rest-self.rest[self.parents]
        self.local=np.zeros(len(BONES),int)
        for j,i in enumerate(ix):self.local[i]=j
        active=self.g.w>.000001
        ij=np.flatnonzero(active.ravel());self.i,self.j=np.unravel_index(ij,active.shape)
        self.start=np.flatnonzero(np.r_[1,np.diff(self.i)])
        bone=self.local[self.g.g[self.i,self.j]]
        self.bone=bone
        self.W=self.g.w[self.i,self.j,None]
        self.coords=self.g.v[self.i]-self.rest[bone]
        self.byJoint=[np.flatnonzero(self.g.project==k)for k in names]
        self.byDigit=[np.concatenate(self.byJoint[k:k+3])for k in (1,4,7,10,13)]
        self.joints=names
    def at(self,x):
        w,G,q=handvector(self.n,x)
        A=np.stack([np.eye(3),*m.chain(q).values()])
        U=G@A@self.base
        T=np.einsum('ijk,ik->ij',U[self.parents],self.delta)
        T[1:]=T[1:].reshape(-1,3,3).cumsum(axis=1).reshape(-1,3)
        pts=(np.einsum('ijk,ik->ij',U[self.bone],self.coords)+T[self.bone])*self.W
        return np.add.reduceat(pts,self.start,axis=0)+w
def explore(x,n,pitch=.003,chair=False):
    hand=Hand(n,pitch)
    v=hand.at(x);h=hand.h
    key='Gimbal' if chair else 'SuitLatch'+n.upper();d=getfield(key).query(v)*1000.
    print(n,'min',d.min(),'hits',sum(d<0),'world',np.round(v[d.argmin()]*SWAP*100.,2))
    for i,k in enumerate(hand.joints):
        ii=hand.byJoint[i];p=v[ii]*SWAP*100.
        if len(ii):print(k,np.round(np.r_[p.mean(0),p[:,2].min()],1),round(d[ii].min(),1))
if __name__=='__main__':explore(initial('l'),'l');explore(post('l'),'l',chair=True)


def foot_path(n,h):
    c=latch(n,h)
    # Original LapTape stretches its local X from the coil core to the latch.
    s=m.SIDE[n];a=np.array([.276*s,-.27,.249]);d=c-a
    y=math.atan2(-d[1],d[0]);p=math.atan2(d[2],np.hypot(d[0],d[1]))
    T=ueTR([*(a*SWAP*100.),np.degrees(p),np.degrees(y),0.,np.linalg.norm(d)*4.,1.,1.])
    return T
def clamp(n='l',dx=.006,x0=None,refine=False):
    left=n=='l';hand=Hand(n,dx);h=m.SIDE[n];own='SuitLatch'+n.upper()
    seed=initial(n)
    seed[:6]=[13.4,-7.7,12.1 if left else 13.7,14.,-38.,13.]
    seed[22:]=[7.,10.,-15.,-14.,12.]
    seed[7:21:4]+=[0.,2.,3.,2.]
    seed[8:22:4]+=[-4.,6.,8.,8.]
    # Use fingertip mechanics, not wrist socket as contact. All coordinates mirrored about the seat.
    target=np.array([[3.1,3.8,4.3],[5.4,5.3,2.9],[7.5,5.6,3.8],[9.2,6.8,6.8],[4.2,-4.,3.]]) if left else np.array([[4.4,4.1,5.7],[5.8,5.6,3.3],[7.7,5.6,4.2],[9.6,6.7,7.4],[4.7,-4.3,4.4]])
    scale=np.array([2.7,2.1,2.6,13.,14.,17.,*([4.,12.,14.,12.]*4),15.,19.,12.,15.,17.])
    lower=np.array([9.,-12.,8.5,-6.,-58.,-17.,*([-4.,0.,3.,2.]*3),-11.,0.,3.,2.,-14.,-22.,-42.,-52.,-12.])
    upper=np.array([19.,-1.,20.,42.,-16.,46.,*([9.,55.,59.,46.]*4),42.,46.,26.,24.,37.])
    upper[6]=12.
    links=[np.concatenate(hand.byJoint[i:i+2])for i in (2,5,8,11,14)]
    tips=[hand.byJoint[i]for i in (3,6,9,12,15)]
    pose7=[0.,1.]
    mats=[(latch(n,q),foot_path(n,q))for q in pose7]
    fs=[getfield(nm)for nm in (own,'Gimbal','SuitTapeL','SuitInertiaReel')]
    use=set(np.concatenate(links))
    nodes=np.array(sorted(use))
    def objective(x):
        v=hand.at(x)
        d=fs[0].query(v)*1000.
        center=np.asarray([v[j].mean(0)for j in tips])*np.array([h,-1.,1.])*100.
        # Squeeze the ridged tongue between the thumb and outer index/middle. Release button stays uncovered.
        distances=np.array([d[j].min()for j in links])
        W=2.1 if refine else 1.45
        pieces=[(seed-x)/scale,((center-target)/np.array([2.,2.1,2.4])).ravel(),(distances-[1.05,1.08,1.9,10.,1.05])/[1.15,1.35,3.6,15.,1.1],np.minimum(d-.88,0.)*W]
        # Opposite lock, seat top, reel, and extended strap. Full fit is independent of the player's pull direction.
        for j,(c,T)in enumerate(mats):
            w=v+c
            use=w if not j else w[nodes]
            pieces.append(np.minimum(fs[2].query(use,T)*1000.-.85,0.)*.66)
            if not j:
                for hfield in (fs[1],fs[3]):pieces.append(np.minimum(hfield.query(w)*1000.-1.2,0.)*.83)
        # Finger pads stay clear of the compressed trouser top, even when the tape has not yet reeled in.
        pieces.append(np.minimum(v[nodes,2]*1000.-4.,0.)*.25)
        # Lateral webbing draw must leave the centre button readable.
        pieces.append(np.minimum(v[nodes,0]*h*1000.-(8. if left else 20.),0.)*.15)
        # Adjacent pairs touch lightly but should not interdigitate.
        for j in range(3):
            a,b=links[j],links[j+1]
            narrow=spatial.cKDTree(v[a]).query(v[b])[0]
            pieces.append(np.minimum(narrow*1000.-.75,0.)*.82)
        return np.concatenate(pieces)
    if x0 is None:x0=seed.copy()
    def jac(x):
        f=objective(x);samples=[]
        for j in range(len(x)):
            dx=np.zeros(len(x));dx[j]=.007*scale[j]
            samples.append((objective(x+dx)-f)/dx[j])
        return np.stack(samples,1)
    solve=optimize.least_squares(objective,x0,jac=jac,x_scale=scale,bounds=(lower,upper),ftol=2e-5,xtol=2e-5,max_nfev=58 if not refine else 24)
    x=solve.x
    print('solve',n,'step',dx,'cost',round(solve.cost,3),'iter',solve.nfev,'status',solve.status,'params',np.round(x,2),flush=True)
    return x


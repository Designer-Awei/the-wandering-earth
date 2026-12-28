"""Small linear skin evaluator for the actual UE component/world capture, compatible with Blender Python."""
from b4_skin import *
BASIS=ref.BASIS
HARD=['Gimbal','SeatTag','SuitInertiaReel','SuitTapeL','SuitTapeR','SuitLatchL','SuitLatchR','SuitConfirmed','LiftBar','Pedestal']
def qmat(q):
    q=q/np.maximum(np.linalg.norm(q,axis=-1,keepdims=True),1.e-14)
    x,y,z,w=np.moveaxis(q,-1,0)
    return np.stack([1.-2.*(y*y+z*z),2.*(x*y-z*w),2.*(x*z+y*w),
                     2.*(x*y+z*w),1.-2.*(x*x+z*z),2.*(y*z-x*w),
                     2.*(x*z-y*w),2.*(y*z+x*w),1.-2.*(x*x+y*y)],axis=-1).reshape(q.shape[:-1]+(3,3))
class Replay:
    def __init__(self,key):
        self.key=key;self.rows=read(GEO/(key+'.json'));self.data=read(REP/(key+'.json'))['data'];self.info=self.data['SH07']
        assert self.info['bones']==BONES and 'reference'in self.info
        self.rest=qmat(np.asarray(self.info['reference'])[:,3:])
        self.stage=np.asarray([x['RideStage']for x in self.rows]);self.Hz=self.data['sample_hz']
        self.recorded=np.asarray(['body'in r['SH07']for r in self.rows])
        self.moving=np.asarray([i for i,row in enumerate(self.rows) if row['RideStage']in(1,2,6)or row['RideStage']==3 and row['LockAge']<=2.76])
        self.static=np.asarray([i for i,row in enumerate(self.rows) if row['RideStage']in (4,5)])
        self.spots=np.unique(np.r_[self.moving,self.static[::max(1,self.Hz//4)],self.static[-1:] if len(self.static) else []]).astype(int)
    def at(self,i):
        assert self.recorded[i],i
        x=self.rows[i];y=x['SH07'];b=np.array(y['body']);p=coord(y['root'],x['Gimbal'])
        R=p[:3,:3]@D;U=R@qmat(b[:,3:])@self.rest.swapaxes(-1,-2)@BASIS
        T=(b[:,:3]@R.T)*.01+p[:3,3]
        return T.astype('f'),U.astype('f'),np.asarray(y['bodyShape'],dtype='f')
class Project:
    def __init__(self,parts=tuple(GROUPS),zones=(),pitch=0.,faces=False):
        assert all(k in GROUPS for k in parts)and len(parts)==len(set(parts))
        assert not (faces and pitch)
        vv=[];gg=[];ww=[];zz=[];ii=[];bb=[];tri=[];delta=[];base=0
        C=np.load(SRC/'Cushions.npz');Y=np.load(SRC/'Foam.npz')
        coat={k:C[k]for k in ('CabinLap','CabinTilt','CabinBrace')}
        x=0
        for j,name in enumerate(GROUPS):
            v,g,w,t,b,z=datafile(name)
            offset=x
            if j<2:x+=len(v)
            if name not in parts:continue
            if name=='SM_PS_Yoke':
                assert np.max(np.abs(v-Y['v']))<1.e-5;v=v+Y['d']
            if zones:
                keep=np.isin(z,zones);t=t[np.any(keep[t],axis=1)]
                if faces:keep[t.ravel()]=True
                ids=np.flatnonzero(keep)
            else:ids=np.arange(len(v))
            if not len(ids):continue
            if pitch:
                grid=np.rint(v[ids]/pitch).astype('i8')+2500
                code=((grid[:,0]*6000+grid[:,1])*6000+grid[:,2])*128+b[ids]
                ids=ids[np.unique(code,return_index=True)[1]]
            vv.append(v[ids]);gg.append(g[ids]);ww.append(w[ids]);bb.append(b[ids]);zz.append(z[ids]);ii.append(np.full(len(ids),j,'i'))
            if faces:
                lookup=np.full(len(v),-1,'i');lookup[ids]=np.arange(len(ids))+base
                tri.append(lookup[t]);assert tri[-1].min()>=0
            if j<2:
                assert np.max(np.abs(C['v'][ids+offset]-v[ids]))<1.e-5
                delta.append(np.stack([k[ids+offset]for k in coat.values()],1))
            else:delta.append(np.zeros((len(ids),3,3),'f'))
            base+=len(ids)
        self.v,self.g,self.w,self.b,self.z,self.part,self.delta=[np.concatenate(a)for a in (vv,gg,ww,bb,zz,ii,delta)]
        self.t=np.concatenate(tri)if tri else None
        self.layers=[]
        for j in range(self.w.shape[1]):
            i=np.flatnonzero(self.w[:,j]>.000001);g=self.g[i,j].astype('i')
            if len(i):self.layers.append((i,g,self.w[i,j,None],(self.v[i]-REST[g]).astype('f')))
        self.index={k:np.flatnonzero(self.z==k)for k in np.unique(self.z)}
        self.lens=self.part<2
        self.project=np.asarray(BONES)[self.b]
    def animate(self,mats):
        T,U,h=mats
        v=np.zeros_like(self.v,dtype='f')
        delta=np.einsum('ijk,j->ik',self.delta,h)
        for i,g,w,c in self.layers:
            v[i]+=(np.einsum('ijk,ik->ij',U[g],c+delta[i])+T[g])*w
        return v
def active(n,row):return not (n.startswith('Suit')and row[n][-1])
def cmworld(v):return (v*SWAP*100.).round(3).tolist()

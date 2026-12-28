"""Read the recorded UE component matrices back into author space. No engine writes."""
from b4_numeric import *
from b4_skin import *
from scipy.spatial.transform import Rotation
from live_read import qmat
from b4_tracefit import BRANCH
BASIS=ref.BASIS;DIGITS=ref.DIGITS
def qconvert(x):return Rotation.from_matrix(x.reshape(-1,3,3)).as_quat().reshape(x.shape[:-2]+(4,))
def rloc(x,parent):return x[...,parent,:,:].swapaxes(-1,-2)@x
def angle(a,b):return 2.*np.rad2deg(np.arcsin(np.clip(np.linalg.norm(a-b,axis=(-1,-2))/(2.*np.sqrt(2.)),0.,1.)))
def norm(v):return np.linalg.norm(v,axis=-1)
def unity(v):return v/np.maximum(norm(v)[...,None],1.e-12)
def mm(v):return 1000.*norm(v)
def percent(d):return np.round(np.percentile(d,[0,50,95,99,100]),6).tolist()
def toloc(T,U):
    tl=np.empty_like(T);ql=np.empty_like(U)
    for j,k in enumerate(BONES):
        if not PAR[k]:
            tl[:,j]=T[:,j];ql[:,j]=U[:,j]
            continue
        i=BONES.index(PAR[k])
        inv=U[:,i].swapaxes(-1,-2)
        tl[:,j]=np.einsum('nij,nj->ni',inv,T[:,j]-T[:,i]);ql[:,j]=inv@U[:,j]
    return tl,ql
def sample(k,frame):
    z=np.load(SRC/(k+'.npz'))
    T,U=z['T'],z['U'];p,Q=toloc(T,U)
    u=qconvert(Q)
    a=np.clip(frame,0.,float(len(T)-1))
    l=np.floor(a).astype('i');r=np.minimum(l+1,len(T)-1)
    alpha=(a-l)[:,None,None]
    v1=u[l];v2=u[r]
    v2=np.where(((v1*v2).sum(-1)<0)[:,:,None],-v2,v2)
    v=qmat(v1+(v2-v1)*alpha)
    w=p[l]+(p[r]-p[l])*alpha
    for j,n in enumerate(BONES):
        if not PAR[n]:continue
        i=BONES.index(PAR[n])
        w[:,j]=w[:,i]+np.einsum('nij,nj->ni',v[:,i],w[:,j])
        v[:,j]=v[:,i]@v[:,j]
    return w,v
class Trace:
    def __init__(self,key):
        self.key=key;self.rows=read(GEO/(key+'.json'));self.raw=read(REP/(key+'.json'))['data'];self.meta=self.raw['SH07'];self.names=self.meta['bones']
        assert self.names==BONES
        self.ix=np.array([i for i,x in enumerate(self.rows)if 'body'in x['SH07']])
        self.reverse={i:j for j,i in enumerate(self.ix)}
        self.joints=np.asarray([self.rows[i]['SH07']['body']for i in self.ix])
        if 'reference'in self.meta:self.reference=np.asarray(self.meta['reference'])
        else:self.reference=np.asarray(read(Q.parent/'Sandbox/ExpeditionForge_R4/Checks/presence-ground-trace.json')['reference'])
        self.bind=qmat(self.reference[:,3:])
        self.T=self.joints[:,:,:3]@BASIS*.01
        self.U=BASIS.T@qmat(self.joints[:,:,3:])@self.bind.swapaxes(-1,-2)@BASIS
        self.stage=np.array([r['RideStage']for r in self.rows])
        self.times=np.array([r['t']for r in self.rows])
        self.fps=self.raw['sample_hz'];self.weights=np.asarray([r['SH07']['bodyShape']for r in self.rows])
        self.mats=np.asarray([self.space(i)for i in self.ix])
        self.World=np.einsum('nij,nkj->nki',self.mats[:,:3,:3],self.T)+self.mats[:,None,:3,3]
    def at(self,ids,k):return np.asarray([self.rows[i][k]for i in ids])
    def read(self,k):return np.asarray([r['SH07'][k]for r in self.rows])
    def space(self,i):
        r=self.rows[i]
        m=coord(r['SH07']['root'],r['Gimbal']);m[:3,:3]=m[:3,:3]@D@BASIS
        return m
    def bones(self,i):
        j=self.reverse[i];return self.T[j],self.U[j],self.mats[j]
    def tick(self,i):
        p=self.rows[i];k=BRANCH[p['RideStage']]
        if k and 'drive'in p['SH07']:return p['SH07']['drive'][p['RideStage']]*30.
        if k=='Board':return p['Settling']*60.
        if k=='Harness':return p['Harness']*60.
        if k=='Lock':return p['LockAge']*30.
        if k=='Flight':return p['FlightTime']*30.
        if k=='Release':return p['StandAge']*30.
        if k=='Berth':return ((p['age']+1./self.fps)%4.)*30.
        return 0.
    def clinical(self):
        take=self.ix;stage=self.stage[take]
        weights=self.weights;w=self.read('blend')
        expected=np.stack([np.maximum(.00033,w[:,0]*(1.-w[:,1])),w[:,0]*w[:,1],w[:,2]],1)
        follower=self.read('follow');body=self.read('world')
        meta=dict(visible=self.meta['issues'],ticks=len(self.rows),captured=len(take),lenses=self.meta['lenses'],neighbour=len(self.meta['neighbour']),pilots=self.meta['passengers'])
        quality=dict(pose_leader_mm=float((norm(follower-body)*10.).max()),basepose_mm=float(mm(self.reference[:,:3]@BASIS*.01-REST).max()),
            projection_delta=float(abs(weights-self.read('projShape')).max()),morph_lag=float(abs(weights-expected).max()))
        active=np.array([i for i,k in enumerate(BONES) if k not in ('neck_01','head')]);digits=np.array([BONES.index(k)for k in DIGITS])
        poses={}
        for k in [1,2,3,4,5,6]:
            j=np.flatnonzero(stage==k)
            if not len(j):continue
            if k==1:j=j[self.at(take[j],'Settling')>.1351]
            m=BRANCH[k];frames=np.array([self.tick(i)for i in take[j]])
            t,u=sample(m,frames);x=mm(t-self.T[j]);a=angle(u,self.U[j])
            if 'drive'in self.rows[0]['SH07']:
                drive=self.read('drive')[take[j]]
                for b,h in [('neck_01',.39),('head',.61)]:
                    l=BONES.index(b);R=np.array([BASIS.T@ueR(n*h,r*h,0.)@BASIS for r,n in drive[:,-2:]])
                    if b=='neck_01':
                        head=BONES.index('head')
                        t[:,head]=t[:,l]+np.einsum('nij,nj->ni',R,t[:,head]-t[:,l])
                        u[:,head]=R@u[:,head]
                    u[:,l]=R@u[:,l]
                x=mm(t-self.T[j]);a=angle(u,self.U[j]);active=np.arange(len(BONES))
            poses[m]={'joints_mm':percent(x[:,active]),'joints_deg':percent(a[:,active]),'digits_mm':percent(x[:,digits]),'digits_deg':percent(a[:,digits])}
            for label,data in [('peak_translation',x),('peak_rotation',a)]:
                r,c=np.unravel_index(data[:,active].argmax(),(len(j),len(active)))
                poses[m][label]=[int(take[j[r]]),round(float(frames[r]),4),BONES[active[c]]]
        local=toloc(self.T,self.U)[1];draw={}
        for k in [1,2,3,4,5,6]:
            i=np.flatnonzero(stage==k)
            if not len(i):continue
            q=angle(local[i][:,digits],local[i[:1]][:,digits]);v=angle(local[i[1:]][:,digits],local[i[:-1]][:,digits])
            draw[BRANCH[k]]=dict(peak_deg=percent(q.max(0)),step_deg=percent(v),motion=int((q.max(0)>.7).sum()))
        return dict(source=self.key,inputs=self.raw['keys'],stages=self.raw['stages'],flags=meta,quality=quality,poses=poses,digits=draw)
if __name__=='__main__':
    for k in sys.argv[1:]:
        t=Trace(k);d=t.clinical();save(REP/(k+'-observe.json'),d)
        print(k,d['flags']['visible'][:2],d['quality'])
        for p,v in d['poses'].items():print(p,v['joints_mm'][-1],v['peak_translation'],v['joints_deg'][-1],v['peak_rotation'],d['digits'][p]['motion'])

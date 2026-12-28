"""Perspective cut-line and near-plane check for the glove and boot projection mesh."""
from b4_numeric import *
from b4_live import *
def cropped(mask,t):
    test=mask[t];idx=(test.any(1)&~test.all(1))
    at=t[idx];return np.unique(at[~test[idx]])
def run(key,w=.352,h=1.088,step=3,near_cm=1.65):
    reel=Replay(key)
    s=Project(parts=tuple(GROUPS[:2]),faces=True)
    x,z=abs(s.v[:,0]),s.v[:,2]
    mask=(x<w)&(z>h)
    if w==0.:
        d=np.load(SRC/'Apron.npz');mask=d['mask'];s.delta=np.stack([d[k]for k in ('CabinLap','CabinTilt','CabinBrace')],1)
    idx=cropped(mask,s.t)
    print('rim',len(idx),flush=True)
    rig=s.layers;v0=s.v[idx];b=s.g[idx].astype(int);weight=s.w[idx];labels=s.project[idx]
    if w==0. and 'offset'in d:v0=v0+d['offset'][idx]
    if w==0. and 'fore'in d:
        lock=d['fore'][idx]
        b=np.c_[b,np.where(lock>0.,BONES.index('lowerarm_l'),BONES.index('lowerarm_r'))]
        weight=np.c_[weight*(1.-abs(lock))[:,None],abs(lock)]
    bind=REST[b];morph=s.delta[idx];reports=[]
    for i in range(0,len(reel.rows),int(step)):
        row=reel.rows[i]
        if row['LensIndex']or not reel.recorded[i]:continue
        T,U,a=reel.at(i)
        d=np.einsum('ijk,j->ik',morph,a)
        v=np.einsum('ni,nij->nj',weight,T[b]+np.einsum('nijk,nik->nij',U[b],v0[:,None,:]+d[:,None,:]-bind))
        cam=row['cam']
        M=coord([*cam[:6],1.,1.,1.],row['Gimbal'])
        u=apply(np.linalg.inv(M),v)*SWAP
        y=u[:,0];tan=math.tan(math.radians(.5*cam[6]));px=u[:,1:]/np.maximum(y[:,None],.0001)/tan*np.array([1.,16./9.])
        visible=(y>.01*near_cm)&(abs(px)<1.).all(1)
        if visible.any():
            p=px[visible];reports.append([int(i),int(row['RideStage']),int(visible.sum()),np.unique(labels[visible]).tolist(),(100*y[visible].min()).round(2),np.r_[p.min(0),p.max(0)].round(2).tolist()])
    print(key,w,h,'seen',len(reports))
    for stage in range(8):
        a=[r for r in reports if r[1]==stage]
        if a:print('stage',stage,len(a),a[0][0],a[-1][0],max(a,key=lambda t:t[2]))
    save(REP/(key+'-rim-'+str(w)+'-'+str(h)+'.json'),dict(mask_x=w,mask_z=h,count=len(idx),step=step,near_cm=near_cm,aspect="16:9",results=reports))
if __name__=='__main__':run(sys.argv[1],*(float(x)for x in sys.argv[2:]))

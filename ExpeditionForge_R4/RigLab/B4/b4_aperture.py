"""Analyse a real interior cut edge by visibility against the retained suit. Projection uses project near plane."""
from b4_numeric import *
from b4_live import *
def edges(t):
    return np.sort(np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]],1).astype('i8')
class Aperture:
    def __init__(self,key,apron='Apron'):
        self.reel=Replay(key)
        s=self.s=Project(parts=tuple(GROUPS[:2]),faces=True)
        d=np.load(SRC/(apron+'.npz'))
        mask=d['mask'];self.visible=~mask;self.fore=d['fore']
        self.offset=d['offset'];self.rest=s.v+self.offset
        self.shape=np.stack([d[k]for k in ('CabinLap','CabinTilt','CabinBrace')],1)
        self.b=np.c_[s.g.astype(int),np.where(self.fore>0.,BONES.index('lowerarm_l'),BONES.index('lowerarm_r'))]
        self.w=np.c_[s.w*(1.-abs(self.fore))[:,None],abs(self.fore)]
        keep=~mask[s.t].any(1)
        self.t=s.t[keep];self.crop=s.t[~keep]
        def codes(t):
            e=edges(t);return e[:,0]*len(s.v)+e[:,1]
        code=np.intersect1d(codes(self.t),codes(self.crop))
        self.rim=np.stack([code//len(s.v),code%len(s.v)],1)
    def pose(self,i,idx=None,ext=None):
        row=self.reel.rows[i]
        T,U,a=self.reel.at(i)
        if idx is None:idx=slice(None)
        b=self.b[idx];w=self.w[idx]
        d=np.einsum('ijk,j->ik',self.shape[idx],a);v0=self.rest[idx]
        if ext is not None:d+=ext[idx]
        v=np.einsum('ni,nij->nj',w,T[b]+np.einsum('nijk,nik->nij',U[b],v0[:,None,:]+d[:,None,:]-REST[b]))
        cam=row['cam']
        M=coord([*cam[:6],1.,1.,1.],row['Gimbal'])
        u=apply(np.linalg.inv(M),v)*SWAP
        return u
    def project(self,i,u):
        cam=self.reel.rows[i]['cam']
        return u[...,1:]/np.maximum(u[...,0:1],.00001)/math.tan(math.radians(cam[6]*.5))*np.array([1.,16./9.])
    def detect(self,i,u):
        parts=u[self.rim]
        samples=np.linspace(.04,.96,5)
        q=parts[:,0:1,:]+samples[None,:,None]*(parts[:,1:,:]-parts[:,:1,:])
        xy=self.project(i,q)
        inside=(q[:,:,0]>.0165)&(abs(xy)<1.).all(2)
        if not inside.any():return dict(frame=i,edges=0,seen=0)
        ix,jx=np.nonzero(inside);ray=q[ix,jx];xy=xy[ix,jx]
        tri=u[self.t]
        box=tri[...,:1]
        tri=tri[(box.min((1,2))<ray[:,0].max()+.001)&(box.max((1,2))>.0165)]
        pts=self.project(i,tri)
        mask=((pts.max(1)>=xy.min(0))&(pts.min(1)<=xy.max(0))).all(1)
        tri=tri[mask];a=tri[:,0];ab=tri[:,1]-a;ac=tri[:,2]-a
        normal=np.cross(ab,ac)
        dot=(normal*a).sum(1)
        sv=np.cross(a,ab);tv=np.cross(ac,a)
        found=[]
        for j,r in enumerate(ray):
            det=normal@r
            sign=np.sign(det)
            b=sign*(tv@r);c=sign*(sv@r)
            test=(b>=0.)&(c>=0.)&(b+c<=abs(det))&(abs(det)>1.e-15)
            pos=dot[test]/det[test]
            if not ((pos<.998)&(pos*r[0]>.0165)).any():
                found.append(j)
        seen=np.array(found,dtype='i')
        return dict(frame=i,edges=int(len(np.unique(ix))),seen=int(len(np.unique(ix[seen]))),
                 extent=np.r_[xy[seen].min(0),xy[seen].max(0)].round(4).tolist()if len(seen)else [],
                 depth_cm=100.*float(ray[seen,0].min())if len(seen)else None,
                 points=len(ray),visible=len(seen),labels=np.unique(self.s.z[self.rim[ix[seen]]]).tolist())
if __name__=='__main__':
    a=Aperture(sys.argv[1]);print('actual rim',len(a.rim),'triangles',len(a.t),flush=True)
    report=[]
    for t in map(int,sys.argv[2:]):
        d=a.detect(t,a.pose(t));report.append(d);print(d,flush=True)
    save(REP/(sys.argv[1]+'-aperture.json'),report)

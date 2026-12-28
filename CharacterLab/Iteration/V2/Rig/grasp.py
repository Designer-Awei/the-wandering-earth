"""Optimise an articulated fit on the actual bind vertices of the retained gloves.
Local frame in mm: x extends along the hand, y towards the thumb, z into the palm.
"""
from pathlib import Path
import numpy as np, math, json
P=Path(__file__).resolve().parents[1]
digits=['index','middle','ring','pinky','thumb']
def norm(v):return v/max(np.linalg.norm(v),1e-10)
def basis(b):
    f=norm(b['middle_01_l']-b['hand_l'])
    pin=norm(np.cross(f,b['index_01_l']-b['pinky_01_l']))
    return np.stack([f,np.cross(pin,f),pin],axis=1)
def RX(a):
    c,s=math.cos(a),math.sin(a)
    return np.array([[1.,0,0],[0,c,-s],[0,s,c]])
def RY(a):
    c,s=math.cos(a),math.sin(a)
    return np.array([[c,0,-s],[0,1.,0],[s,0,c]])
def RZ(a):
    c,s=math.cos(a),math.sin(a)
    return np.array([[c,-s,0],[s,c,0],[0.,0,1.]])
def chain(q):
    """Local rotation relative to the flattened hand, including foreknuckle abduction."""
    out={}
    for i,n in enumerate(digits):
        t,a,b,c=np.radians(q[4*i:4*i+4])
        R=RY(a)@RZ(t)
        if i==4:R=R@RX(np.radians(q[20]))
        out[n+'_01']=R
        R=R@RY(b)
        out[n+'_02']=R
        R=R@RY(c)
        out[n+'_03']=R
    return out
def signed(x,cen,R,r):
    u=x[...,0]-cen[0];v=x[...,1]-cen[1];q=x[...,2]-cen[2]
    z=q if R<=0 else (np.sqrt((R-q)**2+v*v)-R)
    return np.sqrt(u*u+z*z)-r
grip0=np.array([3,40,59,40, 0,40,62,43, -1,42,65,42, -2,42,63,45, 3,55,-16,-28,5, 102,-5,50],float)
limits=[(-12,13),(15,73),(28,93),(12,70)]*4+[(-22,38),(10,89),(-57,22),(-56,20),(-30,36),(83,118),(-25,18),(40,66)]
scales=np.array([4,11,14,12]*4+[10,18,21,18,13,8,10,5],float)
class Glove:
    def __init__(self):
        d=np.load(P/'QA/A_rest.npz')
        b=dict(zip(d['names'],d['bones']));n=list(d['names']);w=d['weights']
        mat=basis(b)
        palm=b['hand_l']
        self.pos={k[:-2]:(p-palm)@mat*1000 for k,p in b.items() if k.endswith('_l')}
        names=['hand']+[f'{f}_0{i}' for f in digits for i in (1,2,3)]
        self.names=names
        local=(d['verts']-palm)@mat*1000
        joint=[n.index(k+'_l') for k in names]
        sel=(w[:,joint].sum(1)>.25)&(local[:,0]>2)
        self.x=local[sel]
        self.w=w[sel][:,joint].astype(float)
        self.w[:,0]+=1-self.w.sum(1)
        self.ws=[np.flatnonzero(wg>1.e-7) for wg in self.w.T]
        self.jid=self.w.argmax(1)
        self.bybone=[np.flatnonzero(self.jid==i) for i in range(16)]
        idx=np.cumsum(sel)-1
        tri=d['tri']
        self.tri=idx[tri[sel[tri].all(axis=1)]]
        self.edges=np.unique(np.sort(np.concatenate([self.tri[:,[0,1]],self.tri[:,[1,2]],self.tri[:,[2,0]]],0),axis=1),axis=0)
    def pose(self,q):
        result=self.x*self.w[:,0:1]
        rot=chain(q);heads={}
        for i,digit in enumerate(digits):
            pivot=None
            for k in range(3):
                col=i*3+k+1;name=self.names[col]
                rest=self.pos[name]
                if k==0:pivot=rest
                else:pivot=pivot+rot[self.names[col-1]]@(rest-self.pos[self.names[col-1]])
                heads[name]=pivot
                idx=self.ws[col]
                result[idx]+=((self.x[idx]-rest)@rot[name].T+pivot)*self.w[idx,col,None]
        return result,heads
    def check(self,q,R,r):
        x,h=self.pose(q)
        dst=signed(x,q[21:24],R,r)
        low=np.array([np.min(dst[idx]) for idx in self.bybone])
        mid=signed(x[self.edges].mean(1),q[21:24],R,r)
        center=signed(x[self.tri].mean(1),q[21:24],R,r)
        print('MARGIN',np.round([dst.min(),mid.min(),center.min()],3),'per link',low.round(2),'palm',np.round(q[21:],2),flush=True)
        for i,dk in enumerate(digits):
            ix=self.bybone[3*i+3]
            print(dk,*[h[dk+'_0'+str(k)].round(1) for k in (1,2,3)],'tip',x[ix].mean(0).round(1))
def solve(R=206,r=20,save='rim',seed=None):
    from scipy.optimize import least_squares
    g=Glove()
    q0=grip0.copy()
    q0[-1]+=r-20
    if seed is not None:q0=seed.copy()
    g.check(q0,R,r)
    # Residual at each link, shape priors, and a high barrier on penetrating points.
    desired=np.array([1.3]+[1.75,1.35,1.65]*4+[2.7,1.8,1.35])
    importance=np.array([2.5]+[.65,.75,1.2]*4+[.35,.85,1.15])
    ed=g.edges
    def calc(q):
        x,h=g.pose(q)
        dst=signed(x,q[21:24],R,r)
        mins=np.array([np.min(dst[idx]) for idx in g.bybone])
        contact=importance*(mins-desired)
        flexes=q[:16].reshape(4,4)
        smooth=np.diff(flexes,axis=0).ravel()/np.array([4,10,14,12]*3)
        joint=(q-grip0)/scales
        edges=(x[ed[:,0]]+x[ed[:,1]])*.5
        near=signed(edges,q[21:24],R,r)
        barrier=np.minimum(np.sort(np.r_[dst,near])[:36]-1.3,0)*7.
        return np.r_[contact,joint,smooth,barrier]
    for stage in range(2):
        res=least_squares(calc,q0,bounds=np.array(limits).T,x_scale=scales,max_nfev=60 if not stage else 35,diff_step=0.00035,ftol=1.e-5)
        q0=res.x
        print('SOLVED',stage,res.cost,res.nfev,q0.round(3),flush=True)
        g.check(q0,R,r)
        (P/'QA'/(save+'.json')).write_text(json.dumps({'radius_mm':R,'section_mm':r,'params':q0.tolist(),'energy':res.cost},indent=2))
if __name__=='__main__':
    import sys
    a=sys.argv[1:]
    if 'test' in a:Glove().check(grip0,206,20)
    else:solve(float(a[0]),float(a[1]),a[2])


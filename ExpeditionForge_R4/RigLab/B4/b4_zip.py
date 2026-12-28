from b4_numeric import *
from b4_live import *
def inspect(i=570):
    live=Replay('pose60');r=live.rows[i];T,U,a=live.at(i);d=np.load(SRC/'Apron.npz')
    s=Project(tuple(GROUPS[:2]),faces=True)
    s.delta=np.stack([d[k]for k in ('CabinLap','CabinTilt','CabinBrace')],1)
    s.layers=[(idx,g,w,c+d['offset'][idx])for idx,g,w,c in s.layers];v=s.animate((T,U,a))
    cam=r['cam'];M=coord([*cam[:6],1.,1.,1.],r['Gimbal']);pt=apply(np.linalg.inv(M),v)*SWAP
    keep=~d['mask']&(abs(s.v[:,0])<.108)&(s.v[:,2]>.94)
    tris=s.t[keep[s.t].all(1)]
    for y in range(356,550,8):
        x=499.;r0=(x-507.)/507.;r1=(275.-y)/507.
        a,b=(pt[:,1:]-pt[:,:1]*[r0,r1]).T
        q=a[tris];u=b[tris];ss=(q*np.roll(u,-1,1)-u*np.roll(q,-1,1))
        hits=(ss>0.).all(1)|(ss<0.).all(1)
        face=tris[hits];h=np.roll(ss[hits],1,1);h/=h.sum(1)[:,None]
        d0=np.einsum('ni,nij->nj',h,pt[face])[:,0]
        d1=np.einsum('ni,nij->nj',h,s.v[face])[:,2]
        d2=s.part[face[:,0]]
        print(y,' '.join('%s%.1f/%.1f'%('A'if not d2[j]else'C',d0[j]*100.,d1[j]*100.)for j in np.argsort(d0)[:4]))
if __name__=='__main__':inspect()

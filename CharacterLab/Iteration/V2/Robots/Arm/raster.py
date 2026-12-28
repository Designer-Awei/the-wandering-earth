"""Exact UV barycentric raster, independent of Blender and third-party ray engines."""
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
CACHE=ROOT/'Cache'
def fn(data,key,ix):return np.sum(data[key][ix],axis=0)
def maps(uv,side,fill=False):
    # Pixel centres in V-down image storage. UV charts themselves are +V-up.
    mapped=uv.astype('f8')*[side,-side]+[-.5,side-.5]
    lo=np.ceil(mapped.min(1)).astype(np.int32)
    hi=np.floor(mapped.max(1)).astype(np.int32)
    wh=(hi-lo+1).clip(0,side)
    whprod=wh.prod(1)
    count=np.cumsum(whprod)
    ids=np.full(side*side,-1,np.int32);weights=np.zeros((side*side,2),np.float32)
    touched=np.zeros(side*side,np.uint8)
    i=0
    while i<len(mapped):
        start=count[i-1] if i else 0
        stop=int(np.searchsorted(count,start+500000,side='right'))
        j=max(i+1,stop)
        a=np.arange(i,j,dtype=np.int32)
        ix=np.repeat(a,whprod[i:j])
        counter=np.arange(start,count[j-1])-count[ix]+whprod[ix]
        x=counter%wh[ix,0]+lo[ix,0];y=counter//wh[ix,0]+lo[ix,1]
        tri=mapped[ix]
        u,v=tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]
        px=x-tri[:,0,0];py=y-tri[:,0,1]
        det=u[:,0]*v[:,1]-u[:,1]*v[:,0];det[np.abs(det)<1.e-14]=np.nan
        w=(px*v[:,1]-py*v[:,0])/det
        h=(u[:,0]*py-u[:,1]*px)/det
        valid=(w>=-1.e-7)&(h>=-1.e-7)&(w+h<=1.0000001)&(x>=0)&(y>=0)&(x<side)&(y<side)
        q=y[valid]*side+x[valid];ii=ix[valid]
        # Strict interiors only. Shared boundaries can legitimately land on a sample.
        if side>=1024:
            interior=(w[valid]>1.e-5)&(h[valid]>1.e-5)&(w[valid]+h[valid]<.99999)
            np.add.at(touched,q[interior],1)
        ids[q]=ii;weights[q,0]=w[valid];weights[q,1]=h[valid]
        i=j
    if fill:
        # Guarantees paint in sub-texel CAD chart tips that had no centre sample.
        used=np.zeros(len(uv)+1,bool);used[ids]=True
        missing=np.nonzero(~used[:-1])[0]
        xy=np.round(mapped[missing].mean(1)).astype(np.int32)
        q=xy[:,0]+xy[:,1]*side
        vacant=ids[q]==-1
        ids[q[vacant]]=missing[vacant]
        weights[q[vacant]]=(1./3,1./3)
    return ids.reshape(side,side),weights.reshape(side,side,2),int((touched>1).sum())
def barycentric(data,a,w):
    a0=data[a]
    return a0[:,0]+(a0[:,1]-a0[:,0])*w[:,0,None]+(a0[:,2]-a0[:,0])*w[:,1,None]


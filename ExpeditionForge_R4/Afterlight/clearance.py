"""Offline mesh-space clearance test for the orbital tracking shot.
Centroid balls in radius bins limit exact point-to-triangle evaluations, including long cables.
"""
from azimuth import CLOSE
from dock import *
from scipy.spatial import cKDTree
import trimesh
def geometry():
    pal=Palette()
    craft=Model('ORB_02',pal)
    hull=moved(craft.get(select=lambda o:o['low'][1]>183),transform(r=rz(-.83))@transform((0.,-360.,0.)))
    vert,idx=assemble(hull,garnish(pal))
    tri=vert[idx,:3].astype('d')
    ctr=np.mean(tri,axis=1)
    radius=np.max(np.linalg.norm(tri-ctr[:,None,:],axis=-1),axis=1)
    ends=[.5,1.,2.,4.,9.,19.,36.,80.,200.,600.]
    result=[]
    for i,v0 in enumerate(ends):
        ok=(radius<=v0)&(radius>ends[i-1]if i else radius>=0)
        if not ok.any():continue
        result.append([v0,cKDTree(ctr[ok]),tri[ok]])
    assert len(radius)==sum(len(t)for w,c,t in result)
    return result
def measure(t,path,g,bound=4.8):
    W=np.empty((len(t),3))
    for j,clk in enumerate(t):
        rot=rz(.52)@rx(.215)@ry(-.12+(clk-38.)*.034)
        W[j]=rot.T@path[j,:3]
    best=np.zeros(len(t))+bound
    for radius,tree,tri in g:
        ids=tree.query_ball_point(W,bound+radius)
        loc=np.repeat(np.arange(len(t)),[len(v0)for v0 in ids])
        if len(loc):
            ind=np.concatenate(ids).astype(int)
            for a in range(0,len(ind),64000):
                sel=slice(a,a+64000)
                p=W[loc[sel]]
                close=trimesh.triangles.closest_point(tri[ind[sel]],p)
                np.minimum.at(best,loc[sel],np.linalg.norm(close-p,axis=1))
    return best
if __name__=='__main__':
    g=geometry()
    t=np.arange(34.25,38.3,.0025)
    a=measure(t,CLOSE(t),g)
    print('closest',np.min(a),'at',t[np.argmin(a)])
    print('segments',[(round(t[i],3),round(a[i],2))for i in range(1,len(t)-1)if a[i]<4.79 and a[i-1]>a[i]<a[i+1]][:16])

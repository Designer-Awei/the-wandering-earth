"""Perturb the active Sight path near each admission boundary, in world space.
The margin probes at 4 cm use six cardinal directions and eight cube directions.
"""
from access_check import *
import itertools
def controls(rng,n):
    regions=[];labels=('forward_Y','diagonal','high_Z','minimum_Z','reverse_X','reverse_Z')
    xx=lambda lo,hi:rng.uniform(lo,hi,size=n)
    Y=xx(810.,1370.)
    for k,a in enumerate([
        np.stack((xx(900.,1710.),xx(674.,681.99),xx(198.,1200.)),1),
        np.stack(((xx(2494.,2509.9)-Y)*.5,Y,xx(198.,940.)),1),
        np.stack((xx(900.,1400.),xx(722.,1310.),xx(1296.01,1312.)),1),
        np.stack(((xx(2300.,2509.)-Y)*.5,Y,xx(198.01,211.)),1),
        np.stack((xx(852.,861.99),xx(840.,1310.),xx(730.01,945.)),1),
        np.stack((xx(788.,861.99),xx(855.,1320.),xx(730.01,738.)),1)]):
        mask=gates(a)['with_reverse']&(np.linalg.norm(a-LADDER,axis=1)<988.)
        regions.append((labels[k],a[mask]))
    return regions
def test(points,trees,p,w,leave,rate):
    t=np.arange(0.,.85,1./rate)
    dep=smooth(t,.06,.732)
    R=rotate(p*dep,w*dep);T=rotate(0.*dep,w*dep)
    shifts=np.array([v for v in itertools.product((-1.,0.,1.),repeat=3)if sum(x!=0 for x in v)in (1,3)])
    shifts*=4./np.linalg.norm(shifts,axis=1)[:,None]
    result=[]
    for k in range(0,len(points),256):
        q=points[k:k+256]
        ps=worldloc(p,w,q,t,leave)
        for offset in shifts:
            d=(offset,T.transpose(0,2,1)@offset,R.transpose(0,2,1)@offset)
            ix=np.stack([hits(tr,a+b)for tr,a,b in zip(trees,ps,d)],0).any((0,2))
            if ix.any():result+=[{'offset':offset.tolist(),'camera':pos.tolist()}for pos in q[ix]]
    return len(points)*len(shifts),result
if __name__=='__main__':
    chart={'camera_field_radius_cm':988.,'offset_radius_cm':4.,'directions':14,'waves':[]}
    rng=np.random.default_rng(757712)
    for j,(p,w)in enumerate(((2.5,-19.44),(4.1,10.6),(-.97,-2.))):
        trees=scenes(j);regions=[]
        for name,q in controls(rng,236):
            for leave,hz in [(None,60),(.35,30)]:
                count,err=test(q,trees,p,w,leave,hz)
                regions.append({'region':name,'start_count':len(q),'traces':count,'hz':hz,'exit':leave,'hits':len(err),'details':err[:4]})
        print('Wave',j+1,sum(r['traces']for r in regions),sum(r['hits']for r in regions),[u for u in regions if u['hits']>0][:2],flush=True)
        chart['waves'].append(regions);del trees
    save(LOG/'SightMargin.json',chart)

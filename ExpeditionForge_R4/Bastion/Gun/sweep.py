"""Offline conservative gimbal test for the authored camera path and the mock access zone.
No editor state, D3D, game writes or user settings.
"""
from palette import *
pin(1);deps()
from stand_bake import EmbreeScene,TriangleMesh
import numpy as np
from bastion_plan import MOUNT,PIVOT,RECOVERY,LADDER,REACH
def make(spec):
    v=[];t=[];offset=0
    for key,p in spec:
        raw=np.load(TMP/('BG'+key+'.npz'))
        v.append(raw['v']*[100.,-100.,100.]+np.asarray(p));t.append(raw['t']+offset);offset+=len(v[-1])
    sc=EmbreeScene()
    geo=TriangleMesh(sc,np.concatenate(v).astype('f'),np.concatenate(t).astype('i'))
    return sc,geo
def scenes(spent=0,recoil=0.):
    active=[('Cockpit',ref.ZERO),('Handles',ref.ZERO),('Pitch',ref.ZERO),('Slide',(-recoil*ref.RECOIL,0.,0.))]
    active+=[('Cell',np.array(p)+(i<spent)*np.array(ref.CELL_TRAVEL))for i,p in enumerate(ref.CELLS)]
    return [make(z) for z in [[('Foot',ref.ZERO)],[('Yaw',ref.ZERO)],active]]
def smooth(x,a,b):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def rotate(p,y):
    a,b=np.radians([p,y]);si,sj=np.sin([a,b]);ci,cj=np.cos([a,b]);zero=np.zeros_like(si)
    R=np.stack(([ci*cj,-sj,-si*cj],[ci*sj,cj,-si*sj],[si,zero,ci]))
    return R.transpose(2,0,1)
def worldloc(p,y,starts,t,leave=None,high=(843.,617.,1420.)):
    dep=smooth(t,.06,.732)
    R=rotate(p*dep,y*dep);turn=rotate(0.*dep,y*dep)
    eye=PIVOT+R@ref.EYE
    local=PIVOT+R@(-148.,0.,475.)
    f=smooth(t,0.,.823)[None,:,None]
    point=(1.-f)**3*starts[:,None,:]+3.*f*(1.-f)**2*np.asarray(high)+3.*f*f*(1.-f)*local+f**3*eye
    if leave is not None:
        s=smooth(t-leave,0.,.528)[None,:,None]
        recovery=np.array(RECOVERY)+[0.,0.,70.4]
        point=(1.-s)**3*point+3.*s*(1.-s)**2*local+3.*s*s*(1.-s)*np.asarray(high)+s**3*recovery
    foot=point-MOUNT;yaw=np.einsum('nti,tij->ntj',foot-ref.YAW,turn);pitch=np.einsum('nti,tij->ntj',point-PIVOT,R)
    return foot,yaw,pitch
def hits(tree,q):
    k=q[:,1:]-q[:,:-1]
    dist=np.linalg.norm(k,axis=2)
    origin=np.ascontiguousarray(q[:,:-1].reshape(-1,3),dtype='f')
    d=k/np.maximum(1e-12,dist)[:,:,None]
    direction=np.ascontiguousarray(d.reshape(-1,3),dtype='f')
    direction[dist.reshape(-1)<1e-10]=np.array([.0,.0,-1.],'f')
    h=tree[0].run(origin,direction,query='DISTANCE').reshape(dist.shape)
    return (h>=.0)&(h<dist)
def grid(step=48.):
    r=np.arange(-int(REACH/step),int(REACH/step)+1)*step
    v=np.array(np.meshgrid(r,r,r)).reshape(3,-1).T
    p=LADDER+v;x,y,z=p.T
    return p[(np.linalg.norm(v,axis=1)<=REACH)&(x>405.)&(x<1265.)&(y>142.)&(z>324.)]
def check(state,body,offset=(0.,0.,70.4),p=2.5,y=-19.44,leave=None,high=(843.,617.,1420.),fps=60):
    out=[];samples=np.arange(0.,.841 if leave is None else max(leave+.54,.841),1./fps)
    for j in range(0,len(body),384):
        starts=body[j:j+384]+offset
        paths=worldloc(p,y,starts,samples,leave,high)
        result=np.stack([hits(tree,q)for tree,q in zip(state,paths)],axis=0)
        touched=result.any(axis=(0,2))
        out.append(np.stack((touched,*result.any(2)),1))
    hit=np.concatenate(out,0);bad=body[hit[:,0]]
    summary=dict(orientation=[p,y],at=leave,high=list(high),fps=fps,offset=list(offset),checked=len(body),hits=len(bad),parts=hit[:,1:].sum(0).astype(int).tolist())
    if len(bad):
        summary.update(min=bad.min(0).tolist(),max=bad.max(0).tolist(),nearest=float(np.linalg.norm(bad-LADDER,axis=1).min()),examples=bad[:8].tolist())
    return summary
if __name__=='__main__':
    body=grid()
    rows=[]
    for n,angle in enumerate(((2.5,-19.44),(4.1,10.6),(-.97,-2.))):
        state=scenes(n)
        for t in (None,.251,.51,1.):
            q=check(state,body,p=angle[0],y=angle[1],leave=t)
            print('wave',n+1,t,q['checked'],q['hits'],q.get('min'),q.get('max'),q.get('nearest'),q['parts'],flush=True)
            rows.append(q)
        del state
    save(LOG/'Sweep.json',dict(assumptions='camera +70.4 Z, no recoil, no station exclusion, 48 cm grid',rows=rows))

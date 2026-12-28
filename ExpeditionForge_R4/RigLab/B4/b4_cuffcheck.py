"""Supplemental contact check at the hard SH wrist rings and surrounding fabric against both tongues.
The first-person projection does not alter the selected wrist vertices; checks use exact UE snapshots."""
import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b4_touch import *
def build_cuffs():
    s=Project(parts=tuple(GROUPS[:2]),faces=True)
    apron=np.load(SRC/'Apron.npz')
    keep=np.zeros(len(s.v),bool)
    for side in ('l','r'):
        origin=REST[BONES.index('hand_'+side)]
        keep|=(s.z=='fore_'+side)&(np.linalg.norm(s.v-origin,axis=1)<.120)
    surf=s.t[np.any(keep[s.t],axis=1)]
    ids=np.unique(surf);lookup=np.full(len(s.v),-1,'i');lookup[ids]=np.arange(len(ids))
    assert not apron['mask'][ids].any()
    assert np.max(abs(apron['offset'][ids]))<1.e-5 and np.max(abs(apron['fore'][ids]))<1.e-5
    for j,k in enumerate(('CabinLap','CabinTilt','CabinBrace')):
        assert np.max(abs(apron[k][ids]-s.delta[ids,j]))<1.e-5
    s.t=lookup[surf]
    for a in ('v','g','w','b','z','part','delta','lens','project'):
        setattr(s,a,getattr(s,a)[ids])
    s.layers=[]
    for j in range(s.w.shape[1]):
        i=np.flatnonzero(s.w[:,j]>.000001);g=s.g[i,j].astype('i')
        if len(i):s.layers.append((i,g,s.w[i,j,None],(s.v[i]-REST[g]).astype('f')))
    return s
def check(key):
    a=Replay(key);s=build_cuffs();h=Hardware()
    targets=('SuitLatchL','SuitLatchR','SuitConfirmed')
    rows=[i for i,x in enumerate(a.rows)if a.recorded[i] and (x['RideStage'] in (1,2,6)or x['RideStage']==3 and x['LockAge']<1.)]
    hits=[];tested=0
    for i in rows:
        r=a.rows[i];v=s.animate(a.at(i))
        for k in targets:
            if not active(k,r):continue
            q=h.get(k,r,v)
            if q is None:continue
            mn,mx=h.tr[k][:2]
            # Exact AABB pair overlap on triangles; no distance approximation enters the verdict.
            f=v[s.t]
            sel=np.flatnonzero(((f.min(1)<=mx)&(f.max(1)>=mn)).all(1))
            if not len(sel):continue
            tested+=1
            test=build(v,s.t[sel])
            pair=q.overlap(test)
            if pair:hits.append([int(i),r['RideStage'],k,len(pair)])
    out=dict(sample=key,radius_rest_mm=120,faces=len(s.t),ticks=len(rows),candidates=tested,hits=hits)
    save(REP/(key+'-cuffs.json'),out);print(out,flush=True)
if __name__=='__main__':
    for n in sys.argv[sys.argv.index('--')+1:]:check(n)

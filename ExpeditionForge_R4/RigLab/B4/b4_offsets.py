"""Supplemental offline measurements at actual pose times. No simulation of hit events."""
from b4_aperture import *
def project(key):
    a=Aperture(key);r=a.reel
    ix=np.unique(a.rim);w=a.s.z[ix]
    sources=[(16./9.,0),(1014./550.,0),(16./10.,0),(16./9.,-1),(16./9.,1)]
    results={str(k):[]for k in sources}
    keytimes=[];heading=[];visibility_hint=[]
    for i,row in enumerate(r.rows):
        if not r.recorded[i]or row['LensIndex']!=0:continue
        u=a.pose(i,ix);p=row['cam']
        cameras={0:u}
        for ratio,lag in sources:
            j=i+lag
            if j<0 or j>=len(r.rows)or r.rows[j]['LensIndex']!=0:continue
            other=r.rows[j]['cam']
            if lag not in cameras:
                m=coord([*p[:6],1.,1.,1.],[*other[:6],1.,1.,1.])
                cameras[lag]=apply(m,u*SWAP)*SWAP
            v=cameras[lag]
            q=v[:,1:]/np.maximum(v[:,0:1],.00001)/math.tan(math.radians(other[6]*.5))*np.array([1.,ratio])
            hit=(v[:,0]>.0165)&(abs(q)<1.).all(1)
            if hit.any():
                results[str((ratio,lag))].append([i,row['RideStage'],round(row['StandAge'],5),int(hit.sum()),np.unique(w[hit]).tolist(),
                    np.r_[q[hit].min(0),q[hit].max(0)].round(4).tolist()])
    traj=np.asarray([x['SH07']['world']for x in r.rows])
    dv=np.linalg.norm(np.diff(traj,axis=0),axis=-1)*10.
    switches=[]
    for i in np.flatnonzero(r.stage[:-1]!=r.stage[1:]):
        j=int(dv[i].argmax())
        switches.append([int(i),int(r.stage[i]),int(r.stage[i+1]),r.info['watch'][j],round(float(dv[i,j]),6)])
    out={'source':key,'rim_vertices':len(ix),'rim_edges':len(a.rim),'profiles':results,'phase_boundary_peak_mm':switches}
    save(REP/(key+'-offsets.json'),out)
    print(key,[(k,len(v))for k,v in results.items()],switches,flush=True)
if __name__=='__main__':
    for t in sys.argv[1:]:project(t)

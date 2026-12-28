"""Keep the right near-camera inner sleeve below frame during the instant of seat exit.
The full-body rig, cuff, elbow and hand remain unchanged. No changes to the projection camera."""
from b4_aperture import *
def ramp(v):
    x=np.clip(v,0.,1.);return x*x*(3.-2.*x)
def local(a):
    e,w=[REST[BONES.index(k+'_r')]for k in ('lowerarm','hand')]
    axis=(e-w)/np.linalg.norm(e-w);arc=(a.rest-e)@axis
    wt=ramp((arc-.094)/.167)*(a.fore<-.9999)*(a.s.z=='upper_r')
    return wt,axis
def model(a,i):
    r=a.reel.rows[i];M=coord([*r['cam'][:6],1.,1.,1.],r['Gimbal'])
    return D@M[:3,:3].T@a.reel.at(i)[1][BONES.index('lowerarm_r')]
def constraints(a,wt):
    selected=np.flatnonzero((a.fore<-.9999)&(a.s.z=='upper_r')&a.visible)
    x=wt[selected];rng=[];grad=[]
    force=np.array([.65,0.,1.]);side=np.array([1.,-1.,0.])
    for i,r in enumerate(a.reel.rows):
        if r['RideStage']!=6 or not 2.54<r['StandAge']<2.84:continue
        u=a.pose(i,selected)
        # Keep the inner edge down or behind frame; vertex groups closest to the right edge quickly leave it.
        active=(u@side>-.02)&(u[:,0]>.002)&(x>.066)
        b=(u[active]@force+.0055)/x[active]
        if not len(b):continue
        rng.append(float(b.max()));grad.append(-(force@model(a,i)))
    A=np.asarray(grad);b=np.asarray(rng)
    res=optimize.minimize(lambda z:z@z,np.zeros(3),constraints={'type':'ineq','fun':lambda z:A@z-b},method='SLSQP',options={'ftol':1.e-11})
    assert res.success
    return res.x
def evaluate(a,wt,v):
    delta=wt[:,None]*v;idx=np.unique(a.rim);probe=[]
    for i,r in enumerate(a.reel.rows):
        if r['LensIndex'] or 'body'not in r['SH07']:continue
        u=a.pose(i,idx,delta);p=a.project(i,u)
        mask=(u[:,0]>.0165)&(abs(p)<1.).all(1)
        if mask.any():probe.append([int(i),int(mask.sum()),round(float(r['StandAge']),4)])
    print('rim',len(probe),probe[:3],flush=True)
    samples=[]
    ids=np.flatnonzero((a.fore<-.9999)&(a.s.z=='upper_r')&a.visible)
    for i,r in enumerate(a.reel.rows):
        if r['RideStage']!=6 or not 2.54<r['StandAge']<2.84:continue
        u=a.pose(i,ids,delta);p=a.project(i,u)
        mask=(u[:,0]>.0165)&(abs(p)<1.).all(1)
        samples.append([int(i),int(mask.sum()),round(float(r['StandAge']),4),round(float(np.linalg.norm(u,axis=1).min()*100.),4)])
    print('active',samples,flush=True)
    return probe,samples
def solve(key):
    a=Aperture(key);wt,B=local(a)
    v=constraints(a,wt)
    print('axis',B,'delta cm',v*100.,'norm(cm)',np.linalg.norm(v)*100.,'parallel',v@B*100.,'affected',np.count_nonzero(wt),flush=True)
    hits,samples=evaluate(a,wt,v)
    save(REP/(key+'-sleeve-proposal.json'),{'offset_m':v.tolist(),'count':int(np.count_nonzero(wt)),'rim_seen':hits,'swept':samples})
if __name__=='__main__':solve(sys.argv[1])

"""Conservative analytic cross-check of the three optional high-angle EVA passes."""
from palette import *
pin(1);deps()
import numpy as np
from eva_plan import BLUE
from bastion_plan import PIVOT
def ramp(t,a,b):
    u=np.clip((t-a)/(b-a),0.,1.)
    return u*u*(3.-2.*u)
def lerp(a,b,w):
    return np.array(a)+(np.array(b)-np.array(a))*w[:,None]
clock=np.linspace(0.,8.,4801)
def run(i,d):
    lane=BLUE[i-1]
    t=clock
    if i in (3,5):
        shift=t-lane.deploy
        base=lerp(lerp(lane.home,lane.breach,ramp(shift,0.,3.13)),lane.patrol,ramp(shift,4.71,10.01))
        T=t-(0. if i==3 else 1.213)
        target,velocity=([(2259.,-103.,1745.),(193.,-131.,-72.)] if i==3 else [(2741.,1376.,1681.),(119.,207.,163.)])
        mark=target+(T[:,None]-2.674)*velocity
        p=ramp(T,.184,2.697)*(1.-ramp(T,3.072,5.694))
    else:
        # Choose the nearest X and Z reached by any possible inherited wave-1 course;
        # deliberately disregard the Y component in the following distance bound.
        first=np.minimum.reduce([lane.home,lane.breach,lane.patrol])
        base=lerp(first,lane.flank,ramp(t,0.,5.76))
        mark=[2635.,762.,1567.]+(t[:,None]-3.108)*[134.,-258.,63.]
        p=ramp(t,.379,3.138)*(1.-ramp(t,3.476,6.597))
    course=lerp(base,mark+d,p)
    rel=course-PIVOT
    # Dodge is bounded by .54 on allied suits. Axis magnitudes below are
    # independent worst cases, adding 66 cm in any direction for a recent hit.
    w=np.maximum(abs(rel)-np.array([156.,266.,207.])*.54,0.)
    if i==6:w[:,1]=0.
    dist=np.linalg.norm(w,axis=1)-1236.-178.-66.
    k=dist.argmin()
    return dict(blue_id=i,add_cm=list(d),sphere_margin_cm=round(float(dist[k]),3),at_seconds=round(float(t[k]),4),min_x=round(float(course[:,0].min()),2))
if __name__=='__main__':
    tests=[]
    for i in (3,5,6):
        for d in ([0.,0.,0.],[150.,0.,0.],[300.,0.,0.],[0.,0.,200.],([0.,-165.,0.]if i==3 else [130.,0.,100.])):
            q=run(i,d);tests.append(q);print(q)
    save(LOG/'OrbitBoreSurvey.json',{'basis':'Optional analytical lower bound, not a measured hit. Positions relative to high pass proposal at 11:39 UTC.',
      'time_step':1./600.,'tests':tests})

"""Camera transfer, including the endpoint of both lateral gimbal limits."""
from pathlib import Path
import sys,bpy,math
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flight import *
from bastion_plan import LADDER
def sweep(trees,start,ctrl,loc,angles,numSteps=64):
    high=np.array(ctrl);pivot=np.array(MOUNT)+ref.PIVOT
    data=[]
    for a,b in angles:
        r=rot(a,b);eye=pivot+r@ref.EYE;local=pivot+r@loc
        near=20.;res=[]
        for t in np.linspace(0.,1.,numSteps+1):
            xyz=(1.-t)**3*start+3.*t*(1.-t)**2*high+3.*t*t*(1.-t)*local+t**3*eye
            z=slide(xyz,a,b,False)
            if t>0:
                d,s=around(trees,z,prev,t);near=min(d,near);res+=s
            prev=z
        data.append(dict(a=float(a),b=float(b),clearance_cm=near,hits=len(res),hit_list=[list(q)for q in res[:6]]))
    return data
if __name__=='__main__':
    trees,S=basis()
    angles=[(2.5,-19.44),(4.1,10.6),(-.97,-2.)]+[(a,b)for a in (-24.,-12.,0.,12.,24.)for b in (-55.,-27.5,0.,27.5,55.)]
    log=[]
    for ctrl,loc in [([843.,617.,1420.],[-148.,0.,475.]),([790.,516.,1500.],[-148.,0.,498.])]:
        for name,start in [('Recovery',np.array(RECOVERY)+[0.,0.,70.4]),('Ladder',np.array(LADDER)+[0.,0.,70.4]),('Outside',np.array([550.,330.,756.]))]:
            x=sweep(trees,start,ctrl,loc,angles)
            print('curve',ctrl,loc,name,'hits',sum(v['hits']for v in x),'closest',round(min(v['clearance_cm']for v in x),3),
                [(a['a'],a['b'],a['hits']) for a in x if a['hits']][:12],flush=True)
            log.append(dict(high=ctrl,local=loc,start=name,data=x))
    save(LOG/'CameraCurve.json',log)

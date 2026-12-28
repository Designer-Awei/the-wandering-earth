from motion_a import *
from contact import rail
import time
def quick(name,seq,step=3):
    start=time.time()
    for k in seq[0].err:
        vec=np.array([x.err[k] for x in seq])
        if abs(vec).max()>.0001:print(k,'shortfall:',int(vec.max()*1000),'mm',int(vec.argmax()+1),np.where(vec>.0001)[0][:10])
    for side in 'lr':
        angles=np.array([p.info['wrist_bend_'+side] for p in seq])
        print('bend',side,[round(angles[t]) for t in range(0,len(seq),10)],'max',round(angles.max()),angles.argmax()+1)
    ang=[]
    for i,(p0,p1) in enumerate(zip(seq,seq[1:])):
        for k in p0.seq:
            mat=p0.orient[k].T@p1.orient[k]
            ang.append((round(float(np.degrees(np.arccos(np.clip(.5*(mat.trace()-1),-1,1)))),2),k,i+2))
    print(name,'max change',sorted(ang,reverse=True)[:3])
    if not step:return
    d=dict(np.load(P/'QA/A_rest.npz'))
    regions=np.array(d['names'])[d['weights'].argmax(1)]
    samples={};bad={}
    for i,p in enumerate(seq[::step]):
        points=deform(p,d)*1000
        for n,spec in p.info['rails'].items():
            c=np.array(spec[0]);ax=spec[1]
            delta=np.abs(points-1000*c)
            delta[:,ax]=np.maximum(0.,delta[:,ax]-500*spec[2])
            dr=np.linalg.norm(delta,axis=1)-1000*spec[3]
            f=i*step+1
            tup=(round(float(dr.min()),3),f,str(regions[dr.argmin()]))
            samples.setdefault(n,[]).append(tup)
            if dr.min()<.55:bad.setdefault(n,[]).append(tup)
    for n in samples:
        print(n,'min',min(samples[n]),'bad',len(bad.get(n,[])),bad.get(n,[])[:14],flush=True)
    print('time',round(time.time()-start,1),flush=True)
if __name__=='__main__':
    bp=posespec()
    names=sys.argv[1:]
    for n in names:
        step=int(n.split('+')[1]) if '+' in n else 3
        n=n.split('+')[0]
        quick(n,[globals()[n](Pose(*bp),i)for i in range(1,152)],step)


"""Sweep garment and glove samples through the recorded original 07A actor poses."""
from b4_numeric import *
from b4_cushion import *
from b4_motion import *
from b4_latch import supplement
BRANCH=['','Board','Harness','Lock','Flight','Berth','Release','']
DRIVERS=['','Settling','Harness','LockAge','FlightTime','age','StandAge','']
def param(r):
    stage=int(r['RideStage'])
    k=BRANCH[stage]
    if not k:return None,None
    t=float(r[DRIVERS[stage]])
    if stage==5:t=(t*.25)%1.
    return k,min(TIMING[k][1],t)
def tx(r,v,frame=None):
    k,t=param(r)
    if frame is None:
        if k=='Board':frame=transition(t)
        elif k=='Release'and t>=2.454:frame=transition(t,True)
    return v if frame is None else frame[0]+v@frame[1].T
def fast(s,v,zone):
    return v
def sweep(indices=None,pitch=.016,onlyhand=False):
    zones=('hand_l','hand_r')if onlyhand else ()
    s=sampled(pitch,tuple(GROUPS[:2]),zones,digits=True)
    data=cage(s)
    rows=baseline_rows()
    if indices is None:indices=[*range(129,419),*range(2183,2311)]
    isl=np.isin(s.z,['hand_l','hand_r'])
    meta=[];stamp=None
    shoulders=np.isin(s.z,['upper_l','upper_r','trunk'])
    sleeves=np.isin(s.z,['fore_l','fore_r'])
    parts={'hand':isl} if onlyhand else {'hand':isl,'elbow':sleeves,'core':shoulders,'leg':~(isl|shoulders|sleeves)}
    for i in indices:
        r=rows[i];k,t=param(r)
        p=TIMING[k][0](t)
        tilt,lap,press=eventinfo(k,t)
        v=tx(r,deform(s,p,data,((1.-tilt)*lap,tilt*lap,press)))
        for n in [*HARD,'Pedestal']:
            if n.startswith('Suit')and r[n][-1]:continue
            M=supplement(k,t,n)
            if M is None:M=location(n,r)
            fd=getfield(n)
            mn=fd.origin;mx=mn+fd.limit*fd.step
            x=apply(np.linalg.inv(M),v)
            ids=np.flatnonzero(((x>mn-.002)&(x<mx+.002)).all(1))
            if not len(ids):continue
            y=fd.query(x[ids])*1000.
            for b,mask in parts.items():
                j=np.flatnonzero(mask[ids])
                if not len(j):continue
                jj=j[y[j].argmin()];vtx=ids[jj]
                if y[jj]<1.9:
                    meta.append([i,k,round(t,4),n,b,str(s.project[vtx]),round(float(y[jj]),3),int((y[j]<0).sum()),(v[vtx]*100*SWAP).round(2).tolist()])
    return meta
def show(meta):
    groups={}
    for idx,k,t,n,b,bone,d,count,v in meta:
        if d>-.5:continue
        key=(k,n,b);groups.setdefault(key,[]).append((d,idx,t,bone,v,count))
    for key,vals in groups.items():
        d,i,t,bone,v,cnt=min(vals)
        print(*key,len(vals),vals[0][1],vals[-1][1],str(round(d,1))+'mm',i,t,bone,np.round(v,1),cnt)
if __name__=='__main__':
    hands='hands'in sys.argv
    meta=sweep(onlyhand=hands,pitch=.0035 if hands else .019)
    save(REP/('GraspSweep.json' if hands else 'JointSweep.json'),meta)
    show(meta)


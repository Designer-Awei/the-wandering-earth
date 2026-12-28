from b4_numeric import *
from b4_fit import getfield
from b4_live import *
def run(key,pitch=.016):
    reel=Replay(key);s=Project(pitch=pitch)
    print(key,'frames/n',len(reel.spots),len(s.v),flush=True)
    names=['hand','arm','leg','head','vest','boot','coat']
    zone=np.array([0 if k.startswith('hand')else 1 if k.startswith(('fore','upper'))else 2 if k.startswith(('thigh','calf'))else 3 if k=='Crown'else 4 if k=='Yoke'else 5 if k.startswith('boot')else 6 for k in s.z])
    fields={n:getfield(n)for n in HARD}
    report=[];cam=[]
    for i in reel.spots:
        row=reel.rows[i];T,U,h=reel.at(i)
        v=s.animate((T,U,h));stage=row['RideStage']
        for n in HARD:
            if not active(n,row):continue
            fld=fields[n];lo=fld.origin-.006;hi=fld.origin+fld.limit*fld.step+.006
            a=apply(np.linalg.inv(location(n,row)),v)
            idx=np.flatnonzero(((a>lo)&(a<hi)).all(1))
            if not len(idx):continue
            d=fld.query(a[idx])*1000.
            mask=(d<2.8)
            if not mask.any():continue
            bad=idx[mask];dv=d[mask];z=zone[bad]
            for j in np.unique(z):
                keep=z==j;at=np.flatnonzero(keep)[dv[keep].argmin()];k=bad[at]
                report.append([int(i),stage,n,names[j],str(s.project[k]),round(float(dv[at]),3),int((dv[keep]<0.).sum()),cmworld(v[k])])
        if row['LensIndex']==0:
            eye=chair(row['cam'],row['Gimbal']);dist=np.linalg.norm(v-eye,axis=1)
            dist[~s.lens]=np.inf;j=dist.argmin()
            cam.append([int(i),stage,str(s.project[j]),round(float(dist[j])*100.,3),cmworld(v[j]),cmworld(eye)])
    save(REP/(key+'-afterscan.json'),dict(pitch_mm=pitch*1000.,sample_count=len(s.v),frames=len(reel.spots),pressure_mm=report,camera_cm=cam))
    print('nearest camera',min(cam,key=lambda v:v[3]))
    groups={}
    for i,k,n,b,j,d,count,loc in report:
        if d>-.5:continue
        groups.setdefault((k,n,b),[]).append((d,i,j,count,loc))
    for u,a in groups.items():print(*u,len(a),a[0][1],a[-1][1],min(a))
if __name__=='__main__':run(sys.argv[1],float(sys.argv[2])if len(sys.argv)>2 else .016)

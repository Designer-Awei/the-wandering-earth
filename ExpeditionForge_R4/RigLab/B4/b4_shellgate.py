"""Narrow-phase hard-shell checks in Blender, on UE-measured matrix snapshots."""
from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b4_touch import *
def plan(live,g):
    ids=[]
    for i in live.spots:
        r=live.rows[i];s=r['RideStage'];a=r['LockAge'];b=r['StandAge']
        if g=='front':
            if s==1 and r['Settling']>.42 or s==3 and .12<=a<=1.22 or s==6 and (.12<=b<=1.25 or 2.25<=b<=3.14)or s==4 and 26.5<=r['FlightTime']<=30.9:
                ids.append(i)
        elif g=='boots':
            if s in (1,6)and (s==1 or b>2.35)or s==3 and i%4==0:ids.append(i)
        elif g=='yoke':
            if i%4==0 or s==4:ids.append(i)
        elif g=='sample':ids.append(i)
        else:raise ValueError(g)
    return np.array(ids)
def inspect(key,group='front',n=1):
    live=Replay(key)
    if group in ('front','sample'):
        s=Project(parts=('SM_PS_Crown',),faces=True);targets=['LiftBar','Gimbal','SeatTag']
    if group=='boots':
        s=Project(parts=tuple(GROUPS[:2]),zones=('boot_l','boot_r'),faces=True);targets=['Pedestal','Gimbal']
    if group in ('yoke','foam'):
        s=Project(parts=('SM_PS_Yoke',),faces=True);targets=['LiftBar','Gimbal','SeatTag']
    if group=='foam':
        d=np.zeros_like(s.v)
        s.layers=[(i,g,w,c+d[i])for i,g,w,c in s.layers]
    faces=s.t.tolist();ids=plan(live,'yoke'if group=='foam'else group)[::int(n)]
    ids=ids[live.recorded[ids]]
    print(group,len(faces),'faces',len(ids),'samples',flush=True)
    t=time.time();collisions=[];hardware=Hardware()
    for j,i in enumerate(ids):
        r=live.rows[i];v=s.animate(live.at(i));suit=build(v,faces)
        for k in targets:
            other=hardware.get(k,r,v)
            if other is None:continue
            hits=other.overlap(suit)
            if hits:
                f=np.array([q[1]for q in hits])
                collisions.append([int(i),r['RideStage'],k,len(hits),cmworld(v[s.t[f]].mean((0,1)))])
        if j%40==0:print(j,int(i),len(collisions),round(time.time()-t,2),flush=True)
    save(REP/(key+'-'+group+'-tri.json'),dict(sample=key,group=group,frames=ids.tolist(),faces=len(faces),targets=targets,overlap=collisions))
    print('complete',group,len(collisions),collisions[:5])
if __name__=='__main__':inspect(*sys.argv[sys.argv.index('--')+1:])

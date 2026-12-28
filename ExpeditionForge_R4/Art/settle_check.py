"""Skip global mesh preprocessing during the pole search, then verify the winning curve on the rig."""
from settle_pose import *
import cutpose
def errors(rows):
    jump=[]
    for i,(prev,p) in enumerate(zip(rows,rows[1:]),1):
        for k,n in p.parents.items():
            if not n: continue
            a=p.orient[n].T@p.orient[k]
            b=prev.orient[n].T@prev.orient[k]
            jump.append((math.degrees(math.acos(np.clip((np.trace(a.T@b)-1)*.5,-1,1))),k,i))
    return sorted(jump,reverse=True)
if __name__=='__main__':
    for mode in range(1,4):
        seq=frames(mode)
        err=errors(seq)
        print(mode,'floor mm',min(p.info['ground']for p in seq),'max angles',[(round(j,1),str(k),i) for j,k,i in err[:3]],flush=True)

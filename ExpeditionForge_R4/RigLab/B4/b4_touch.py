"""Exact LOD0 triangle check driven by UE post-tick bones and original moving hardware."""
import sys,time
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b4_live import *
from mathutils.bvhtree import BVHTree
def build(v,f):return BVHTree.FromPolygons(v.tolist(),f if isinstance(f,list)else f.tolist(),all_triangles=True,epsilon=0.)
class Hardware:
    def __init__(self):
        self.tr={};self.old={};self.buf={}
    def get(self,n,r,v):
        tr=location(n,r)
        if n not in self.buf:
            x,t,mi,slots=part(n);self.buf[n]=x,t.tolist()
        x,t=self.buf[n]
        if n not in self.old or abs(tr-self.old[n]).max()>5.e-7:
            z=apply(tr,x)
            self.old[n]=tr;self.tr[n]=z.min(0),z.max(0),None,z
        lo,hi,tree,world=self.tr[n]
        if (v.max(0)<lo-.006).any()or(v.min(0)>hi+.006).any():return None
        if tree is None:
            tree=build(world,t)
            self.tr[n]=lo,hi,tree,world
        return tree
def check(key,*args):
    t=time.time();live=Replay(key);hardware=Hardware();neutral='neutral' in args
    hands=('hand_l','hand_r')
    s=Project(parts=('A_Spacesuit',),zones=hands,faces=True)
    replay=live.spots
    if 'test'in args:replay=live.spots[::35]
    if 'full'in args:replay=np.r_[live.moving,live.static]
    if 'continuous'in args:replay=np.flatnonzero((live.stage>=1)&(live.stage<=6))
    replay=np.unique(replay);replay=replay[live.recorded[replay]]
    print('glove triangles',len(s.t),'V',len(s.v),'samples',len(replay),flush=True)
    digits={n+'_'+h:np.flatnonzero(np.char.startswith(s.project,n+'_')&np.char.endswith(s.project,'_'+h))for n in ('thumb','index','middle','ring','pinky')for h in ('l','r')}
    faces=s.t.tolist()
    meta=[];pads=[];pairs=[]
    for k,i in enumerate(replay):
        r=live.rows[i];v=s.animate(live.at(i));stage=r['RideStage']
        if neutral and r["InSeat"] and abs(r["SH07"]["blend"][3])<=.000001:
            r=r.copy()
            for n in ("SuitLatchL","SuitLatchR"):
                r[n]=[*r[n][:3],*r["Gimbal"][3:6],*r[n][6:]]
        tree=build(v,faces)
        for n in HARD:
            if not active(n,r):continue
            h=hardware.get(n,r,v)
            if h is None:continue
            hits=h.overlap(tree)
            if hits:
                jj=np.array([q[1]for q in hits])
                b=s.project[s.t[jj,0]];u,c=np.unique(b,return_counts=True)
                meta.append([int(i),stage,n,len(hits),{str(a):int(b0)for a,b0 in zip(u,c)},cmworld(v[s.t[jj]].mean((0,1)))])
            if n in ('SuitLatchL','SuitLatchR')and (stage==2 or stage==6 and 1.206<=r['StandAge']<=1.933):
                values={}
                for d,ii in digits.items():
                    if d[-1]!=n[-1].lower():continue
                    ds=[h.find_nearest(pt,.050)[3]for pt in v[ii].tolist()]
                    ds=[q for q in ds if q is not None]
                    values[d[:-2]]=round(1000*min(ds),4)if ds else 50.
                pads.append([int(i),stage,n,round(float(r['Harness']),5),values])
        if k%120==0:print(k,int(i),'overlaps',len(meta),'elapsed',round(time.time()-t,2),flush=True)
    out=dict(sample=key,frequency=live.Hz,frames=len(replay),source='UE measured component transforms with SH skinned gloves',hands=hands,faces=len(faces),colliders=HARD,contact=meta,pads_mm=pads)
    out['mode']='seat_stages_1_to_6'if 'continuous'in args else 'contact_intervals'
    if neutral:out.update(replay_override='counterfactual at stow=0 if seated, replace tongue yaw with identity in Gimbal space')
    save(REP/(key+('-neutral'if neutral else '')+'-touch'+('-test'if 'test'in args else '')+'.json'),out)
    print('completed',len(replay),len(meta),meta[:3],flush=True)
if __name__=='__main__':check(*sys.argv[sys.argv.index('--')+1:])

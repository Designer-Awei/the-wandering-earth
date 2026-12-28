"""Triangle-pair test between posed SH gloves, rim including all switches, and cabin instrument panel."""
from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from handholds import *
from mathutils.bvhtree import BVHTree
def check():
    raw=dict(np.load(P/'QA/A_rest.npz'))
    names=list(raw['names']);tr=raw['tri']
    arm=[i for i,n in enumerate(names)if n.startswith(('thumb_','pink','index_','ring_','hand_','middle_','lowerarm_','upperarm_'))]
    tag=raw['weights'].argmax(1)
    mask=raw['weights'][:,arm].sum(axis=1)>.39
    labels=np.array(names)[tag[mask]]
    use=np.cumsum(mask)-1
    tri=use[tr[mask[tr].all(1)]]
    index=labels[tri[:,0]]
    def body(v,t):
        return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
    def model(k):
        d=np.load(WORK/'Data'/('Reference'+k+'.npz'))
        return body(d['v']*np.array([-1.,1.,1.]),d['t'])
    wheel=model('TruckRim')
    static={n:model(n) for n in ('DashTWE','CabWindow','Bulk')}
    spin=sys.argv[-1]=='all'
    rows=[]
    for ang in np.linspace(-32.,32.,129 if spin else 9):
        pose=truck(float(ang));pts=deform(pose,raw,mask)
        world=pts@BASIS.T+DRIVE_ORIGIN*.01
        inv=RX(DRV_BIAS)@RY(rad(ang))
        local=(pts-DRV_CENTER)@inv@BASIS.T
        arm=body(world,tri)
        overlaps={name:arm.overlap(obj)for name,obj in static.items()}
        overlaps['Rim']=body(local,tri).overlap(wheel)
        if ang==0 and overlaps['Rim']:
            d=np.load(WORK/'Data/ReferenceTruckRim.npz');v=d['v']*np.array([-1.,1.,1.]);ii=np.array(overlaps['Rim'])[:,1]
            points=v[d['t'][ii]]
            print('hit box',points.min((0,1)),points.max((0,1)),np.mean(points,axis=(0,1)))
        obs={n:{str(k):int(j)for k,j in zip(*np.unique(index[[c[0]for c in o]],return_counts=True))}for n,o in overlaps.items()if o}
        rows.append(dict(value=ang,links=obs,err_mm=max(abs(v)for v in pose.err.values())*1000.))
        if not spin:print(ang,obs)
    out=WORK/'Checks/DriverFit.json';out.write_text(json.dumps(rows,indent=1))
    print('tests',len(rows),'contacts',sum(bool(q['links'])for q in rows),'vertices',len(labels),'triangles',len(index),flush=True)
if __name__=='__main__':check()

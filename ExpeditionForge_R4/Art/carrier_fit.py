"""CPU-only contact and triangle quality checks of the kit against animation."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
B=Path(__file__).resolve().parents[1];Q=B/'QA/Carrier'
sys.path.insert(0,str(B/'Art'))
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from hardkit import *
def quality(name):
    p=np.load(Q/('SM_PS_'+name+'.npz'))
    v=p['v'].astype(float)*100.;t=p['t'];n=p['n'];L=p['L'];K=p['m'];faces=v[t]
    a,b,c=faces.transpose(1,0,2)
    area=np.cross(b-a,c-a)
    surface=np.linalg.norm(area,axis=1)*.5
    agreement=(norm(area)[:,None]*n).sum(-1)
    units=np.linalg.norm(n,axis=-1)
    uv=p['mapping']
    # Triangles falling below typical tolerance for imported sub-millimetre bevels.
    report=dict(points=len(v),triangles=len(t),mm2_min=float(surface.min()*100.),tiny_mm2=int(np.sum(surface*100<.001)),
        normal_dot_min=float(agreement.min()),normal_dot_negative=int((agreement<0).sum()),unit_err=float(np.max(abs(units-1.))),
        uvrange=[float(uv.min()),float(uv.max())],decals=int(len(uv)//2),
        slots={MAT[k]:int((L==k).sum())for k in sorted(set(L))})
    print(name,report,flush=True)
    return report
docs={k:quality(k) for k in ['Yoke','Jet']}
if 'contacts'in sys.argv:
    a=np.load(Q/'A_Spacesuit.npz');d=np.load(Q/'poses.npz');times=d['times'];frames=d['frames']
    ids=a['mask'];t=a['tris'][:,::-1]
    mask=np.all(ids[t]>=1,axis=1)
    p=np.load(Q/'SM_PS_Yoke.npz');v=p['v']*(100.,-100.,100.)
    hard=np.unique(p['t'][np.isin(p['L'],[0,12,13])].ravel())
    front=v[hard];front=front[(front[:,0]>10.)&(front[:,2]>-14.)&(abs(front[:,1])>2.)]
    # Probe one physical point per 3mm cube so knurl vertex density does not bias the result.
    _,active=np.unique(np.floor(front*3.).astype(int),axis=0,return_index=True)
    front=np.ascontiguousarray(front[active])
    print('probes',len(front),flush=True)
    checks={}
    for key,points in zip(times,frames):
        if not key.startswith(('Ready_','Focus_','Switch_','Sprint_','Fold_','AirArms_','TrackDown_','Exchange_','ShortFocus_'))and'all'not in sys.argv:continue
        near=(points[:,0]>6.)&(points[:,0]<29.)&(points[:,2]<25.)&(points[:,2]>-17.)&(abs(points[:,1])<20.)
        tri=t[mask & np.any(near[t],axis=1)]
        if not len(tri):continue
        tree=BVHTree.FromPolygons(points.tolist(),tri.tolist(),all_triangles=True)
        dist=[]
        for x in front:
            q=Vector(x)
            B0,N,I,D=tree.find_nearest(q,5.)
            if B0 is not None and D<5.:dist.append([D if N@(q-B0)>=0 else -D,*x])
        stat={}
        for s in (-1.,1.):
            choices=sorted(row for row in dist if row[2]*s>0)
            if len(choices):
                w=np.array(choices)
                stat['L' if s<0 else 'R']=dict(closest=np.round(w[0],3).tolist(),p10=np.round(w[min(9,len(w)-1)],3).tolist(),
                    penetrated=int(np.sum(w[:,0]<-.1)),inner1cm=int(np.sum(w[:,0]<1.)))
        checks[key]=stat
    docs['arm_clearance']=checks
    for side in ('L','R'):
        for rec in sorted([(x[side]['p10'][0],k,x[side])for k,x in checks.items()if side in x])[:5]:print(side,rec)
(Q/'checks.json').write_text(json.dumps(docs,indent=1),encoding='utf8')

"""Short-radius rigid-part occlusion using Blender's own BVH on CPU.
Rays do not cross articulated joints; no environment baked into the asset.
"""
from pathlib import Path
import sys, json, math, time
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from raster import *
SLOTS=['ArmShell','ArmWorks','ArmParts']
coats=json.loads((CACHE/'coats.json').read_text('utf8'))
charts=json.loads((CACHE/'charts.json').read_text('utf8'))
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def scene():
    parts={}
    for sector in SLOTS:
        with np.load(CACHE/(sector+'_source.npz')) as f:
            verts=f['p'];b=f['bone']
            for k in np.unique(b):parts.setdefault(int(k),[]).append(verts[b==k])
    out={}
    for k,T in parts.items():
        pts=np.concatenate(T).reshape(-1,3)
        idx=np.arange(len(pts),dtype=np.int32).reshape(-1,3)
        out[k]=BVHTree.FromPolygons(pts.tolist(),idx.tolist(),all_triangles=True,epsilon=.00032)
    return out
def rays(n):
    vals=[]
    for i in range(n):
        r=math.sqrt((i+.5)/n)
        t=i*math.pi*(3-math.sqrt(5))
        vals.append((r*math.cos(t),r*math.sin(t),math.sqrt(1-r*r)))
    return vals
def probe(tree,P,N,m=10):
    # Acceleration is from BVH; this loop runs in one CPU thread.
    result=np.empty(len(P),np.float32)
    refs=[V((1.,0.,0.)),V((0.,0.,1.))]
    directions=rays(m);distance=63.5
    for i,(p,n) in enumerate(zip(P.tolist(),N.tolist())):
        n=V(n).normalized()
        if n.length<.1:result[i]=1.;continue
        p=V(p)+n*.17
        u=refs[int(abs(n.z)<.84)].cross(n).normalized()
        v=n.cross(u)
        d=0.
        for x,y,z in directions:
            hit=tree.ray_cast(p,u*x+v*y+n*z,distance)[-1]
            if hit is not None:
                d+=(1.-hit/distance)**1.65
        result[i]=max(.14,1.-d/m)
    return result
def slot(trees,name):
    started=time.time()
    with np.load(CACHE/(name+'_source.npz')) as f:
        pp=f['p'];nn=f['n'];bb=f['bone'];uv=f['uv']
    side=charts[name]['resolution']
    ids,w,collisions=maps(uv,side,fill=True)
    print(name,'raster',int((ids>=0).sum()),'overlaps',collisions,'seconds',round(time.time()-started,1),flush=True)
    np.savez(CACHE/(name+'_map.npz'),id=ids,w=w.astype('f2'),overlap=np.array(collisions))
    del ids,w
    if 'skip' in ARGS:return
    sub=side//(2 if side<=1024 else 4)
    ids,w,_=maps(uv,sub)
    ids=ids.ravel();w=w.reshape(-1,2)
    output=np.full(len(ids),-1.,np.float32)
    for bone in np.unique(bb):
        slots=np.where((ids>=0)&(bb[ids]==bone))[0]
        indices=ids[slots];frac=w[slots]
        p=barycentric(pp,indices,frac)
        n=barycentric(nn,indices,frac)
        output[slots]=probe(trees[int(bone)],p,n,15 if name!='ArmParts' else 11)
        print(name,coats['bones'][bone],len(slots),round(time.time()-started,1),flush=True)
    np.save(CACHE/(name+'_ao.npy'),output.reshape(sub,sub))
if __name__=='__main__':
    trees=scene()
    for key in SLOTS:
        if not set(ARGS).intersection(SLOTS) or key in ARGS:slot(trees,key)


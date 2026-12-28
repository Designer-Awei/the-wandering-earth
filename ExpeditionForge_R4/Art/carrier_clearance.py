"""Pose-space collision report against the actual skinned cloth, in socket cm."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
B=Path(__file__).resolve().parents[1];Q=B/'QA/Carrier'
sys.path.insert(0,str(B/'Art'))
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from hardkit import *
d=np.load(Q/'mats.npz')
r=dict(np.load(B/'Art/Outfit/Drift.npz'))
names=r['names'];assert all(d['names']==names)
arm=np.isin(np.array([k.split('_')[0]for k in names]),['upperarm','lowerarm','hand'])
mask=arm[r['groups'][:,0]]
t0=r['t']
t=t0[np.all(mask[t0],axis=1)&(r['mat']==0)][:,::-1]
ix,tri=np.unique(t,return_inverse=True);tri=tri.reshape(-1,3)
groups=r['groups'][ix]
weights=r['wt'][ix]
quant=np.rint(weights*2048).astype(int);quant[:,0]+=2048-quant.sum(1)
j=np.argmax(quant,axis=1);diff=np.minimum(quant,0).sum(1);quant=np.maximum(quant,0)
quant[np.arange(len(quant)),j]+=diff
weights=(quant/2048.).astype('f')
v=np.c_[r['v'][ix],np.ones(len(ix),'f')]
g=[];h=[]
for bone in np.unique(groups):
    row,col=np.where((groups==bone)&(weights>0))
    if len(row):
        g.append((row,bone))
        h.append(v[row]*weights[row,col,None])
def deform(mat):
    p=np.zeros((len(ix),3),'f')
    for (idx,bone),w in zip(g,h):p[idx]+=w@mat[bone,:3,:].T
    return p
p=np.load(Q/'SM_PS_Yoke.npz')
ids=np.unique(p['t'][np.isin(p['L'],[0,12,13])].ravel())
hard=p['v'][ids]*(100.,-100.,100.)
front=hard[(hard[:,0]>10.)&(hard[:,2]>-14.)&(abs(hard[:,1])>2.)]
_,active=np.unique(np.floor(front*2.76).astype(int),axis=0,return_index=True)
front=np.ascontiguousarray(front[active])
regions={
  'left cap':(front[:,1]<0.)&(front[:,2]>9.),
  'left harness':(front[:,1]<0.)&(front[:,2]>1.)&(front[:,2]<=9.),
  'left face':(front[:,1]<0.)&(front[:,2]<=1.),
  'right':front[:,1]>=0.}
print('actual fit',len(front),len(ix),len(tri),flush=True)
times=d['times'];mats=d['mat']
data={}
quick=['WalkLeft_18','WalkFrontR_18','Ready_1','Focus_30','ShortFocus_30','ShortBurst_5','TrackUp_1','TrackUp_15','TrackDown_15','Sprint_18','AirArms_14','Fold_15']
selected=set(np.load(Q/'poses.npz')['times'])if 'samples'in sys.argv else set(quick)
if 'full'in sys.argv:selected=set(times)
if 'stride'in sys.argv:selected=set(list(times)[::3])|set(quick)
for name,mat in zip(times,mats):
    if name not in selected:continue
    p=deform(mat)
    x,y,z=p.T
    near=(x>7.)&(x<25.)&(abs(y)<15.)&(z>-17.)&(z<22.)
    use=tri[np.any(near[tri],axis=1)]
    if not len(use):continue
    core,loc=np.unique(use,return_inverse=True)
    bvh=BVHTree.FromPolygons(p[core].tolist(),loc.reshape(-1,3).tolist(),all_triangles=True)
    out=np.full(len(front),4.)
    for i,pr in enumerate(front):
        q=Vector(pr)
        v0,n0,j,rad=bvh.find_nearest(q,4.)
        if j is not None:out[i]=rad if n0@(q-v0)>-.54*rad else -rad
    stat={}
    for k,region in regions.items():
        ii=np.flatnonzero(region);order=ii[out[ii].argsort()]
        if not len(order):continue
        stat[k]=dict(low=round(float(out[order[0]]),3),low_5=round(float(out[order[4]]),3),low_16=round(float(out[order[15]]),3),
            points=int(np.sum(out[ii]<-.08)),touch=int(np.sum(abs(out[ii])<.15)),along=int(np.sum((out[ii]<-.15)&(out[ii]>-1.5))),
            at=front[order[0]].round(3).tolist(),next=front[order[10]].round(3).tolist())
    data[name]=stat
    if len(data)%100==0:print(len(data),'poses',flush=True)
for zone in regions:
    print(zone,flush=True)
    for name,q in sorted((z for z in data.items()if zone in z[1]),key=lambda z:z[1][zone]['low_5'])[:4]:print(name,q[zone],flush=True)
file='clearance'+('full'if 'full'in sys.argv else 'sample'if'samples'in sys.argv else'stride'if 'stride'in sys.argv else'test')+'.json'
(Q/file).write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')

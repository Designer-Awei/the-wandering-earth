"""Analytic, orientation-preserving unwrap and deterministic, padded chart packer.
Only common markings on ArmData intentionally share UVs. Other slots are unique.
"""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import *
from collections import defaultdict
import json
CACHE=ROOT/'Cache'
CACHE.mkdir(exist_ok=True)
SIZES={'ArmShell':4096,'ArmWorks':4096,'ArmParts':1024,'ArmData':2048}
BORDER={'ArmShell':5,'ArmWorks':5,'ArmParts':3,'ArmData':8}
TAGS={
    'station':(462,600),'pressure':(595,230),'headplate':(886,120),
    'azimuth':(540,540),'chevrons':(845,40),'witness':(292,292),
    'load':(396,132),'kinematic':(453,238),'serial':(648,356),
    'vent':(414,252),'carrier':(508,177),'travel':(143,526),
    'iris':(256,256),'illum':(326,326),'glass':(228,228),'pixel':(94,94),
    'live':(101,36),'idle':(101,36),'off':(101,36),'scan':(123,61),'jaw':(249,58),
    'power':(292,261)}
def disjoint_chart(uv):
    """Partition connected geometry if a through-hole would fold in projection.
    A strict separating-axis test rejects exact-edge contacts (legal UV seams).
    """
    tri=uv.reshape(-1,3,2)
    count=len(tri)
    if count<3:return [np.arange(len(uv))]
    lo=tri.min(1);hi=tri.max(1)
    conflicts=[]
    for start in range(0,count,192):
        stop=min(count,start+192)
        check=(lo[start:stop,None,0]<hi[None,:,0]-1.e-8)&(lo[start:stop,None,1]<hi[None,:,1]-1.e-8)
        check&=(hi[start:stop,None,0]>lo[None,:,0]+1.e-8)&(hi[start:stop,None,1]>lo[None,:,1]+1.e-8)
        a,b=np.where(check)
        a+=start;m=a<b;a=a[m];b=b[m]
        if not len(a):continue
        def strict_side(p,q):
            d=np.roll(p,-1,axis=1)-p
            rel=q[:,None,:,:]-p[:,:,None,:]
            cross=d[:,:,0,None]*rel[:,:,:,1]-d[:,:,1,None]*rel[:,:,:,0]
            return (cross.max(2)>1.e-7).all(1)
        overlap=strict_side(tri[a],tri[b])&strict_side(tri[b],tri[a])
        if overlap.any():conflicts.extend(zip(a[overlap].tolist(),b[overlap].tolist()))
    if not conflicts:return [np.arange(len(uv))]
    # Keep the larger patches intact and split off each occluded feature.
    area=np.abs(np.linalg.det(tri[:,1:]-tri[:,:1]))
    graph=defaultdict(set);colors=np.zeros(count,dtype=int)
    for i,j in conflicts:graph[i].add(j);graph[j].add(i)
    for i in np.argsort(-area):
        denied={colors[k] for k in graph[i]}
        col=1
        while col in denied:col+=1
        colors[i]=col
    return [np.arange(len(uv)).reshape(-1,3)[colors==k].ravel() for k in range(1,int(colors.max())+1)]
def cad_groups(rec):
    # Segment the imported triangles by dominant tangent plane, sign and
    # topological connectivity. Projection respects the local orientation.
    vs=np.asarray(rec['verts'],np.float64)
    fs=rec['faces']
    detail=np.asarray([f[:3] for f in fs])
    tri=vs[detail]
    n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    ax=np.abs(n).argmax(1);sg=(n[np.arange(len(fs)),ax]>0.)
    bins=ax*2+sg
    roots=list(range(len(fs)))
    def get(i):
        while roots[i]!=i:
            roots[i]=roots[roots[i]]
            i=roots[i]
        return i
    edges={}
    for i,f in enumerate(fs):
        for j,a in enumerate(f):
            b=f[(j+1)%len(f)]
            prior=edges.get((b,a))
            if prior is not None and bins[i]==bins[prior]:
                roots[get(i)]=get(prior)
            edges[a,b]=i
    assign=defaultdict(list)
    idx=0
    for i,f in enumerate(fs):
        assign[get(i)].extend(range(idx,idx+len(f)));idx+=len(f)
    xyz=vs[np.asarray([i for f in fs for i in f])]
    for i,ix in assign.items():
        x,y=(ax[i]+1)%3,(ax[i]+2)%3
        uv=xyz[ix][:,[x,y]].copy()
        if not sg[i]:uv[:,0]*=-1
        extents=np.ptp(uv,axis=0);long=max(extents)
        # Very slender off-axis planar slivers benefit from rotating into their PCA axes.
        if long>42 and len(uv)>5:
            ctr=uv.mean(0);mat=(uv-ctr).T@(uv-ctr)
            w,t=np.linalg.eigh(mat)
            if np.linalg.det(t)<0.:t[:,1]*=-1
            v=(uv-ctr)@t
            if np.prod(np.ptp(v,axis=0))<np.prod(extents)*.78:uv=v
        for part in disjoint_chart(uv):
            yield np.asarray(ix)[part],uv[part],1.
def simple_groups(rec):
    vs=np.asarray(rec['verts'],np.float64)
    fs=rec['faces'];kind=rec['kind']
    family=kind[0]
    if family=='tube':
        _,n,total,r,distance=kind
        uv=np.asarray(rec['uv'],np.float64).reshape(-1,2)*[TAU*r,distance]
        yield range(len(uv)),uv,1.44 if r>14 else 1.78
        return
    n=kind[1]
    if family=='spin':nrows=kind[2];closed=kind[3]
    elif family=='bolt':nrows=7;closed=False
    else:nrows=kind[2];closed=False
    sides=nrows-1+int(closed)
    loops=n*sides*4
    grid=vs[:nrows*n].reshape(nrows,n,3)
    # Arc length on the outer surface. A split edge runs along the least exposed side.
    perims=np.linalg.norm(np.roll(grid,-1,axis=1)-grid,axis=2)
    lengths=perims[np.argmax(perims.sum(axis=1))]
    U=np.r_[0,np.cumsum(lengths)]
    if closed:grid=np.concatenate([grid,grid[0:1]])
    V=np.r_[0,np.cumsum(np.linalg.norm(np.diff(grid,axis=0),axis=2).mean(1))]
    uv=np.empty((sides,n,4,2),np.float64)
    uv[:,:,0,0]=U[:-1];uv[:,:,1,0]=U[1:];uv[:,:,2,0]=U[1:];uv[:,:,3,0]=U[:-1]
    uv[:,:,0,1]=V[:-1,None];uv[:,:,1,1]=V[:-1,None];uv[:,:,2,1]=V[1:,None];uv[:,:,3,1]=V[1:,None]
    # Split long, shallow bands to avoid spanning a whole atlas edge.
    split=int(ceil(U[-1]/1410.))
    for ids in np.array_split(np.arange(n),split):
        ix=np.arange(loops).reshape(sides,n,4)[:,ids].ravel()
        yield ix,uv[:,ids].reshape(-1,2),1.
    if closed:return
    rest=fs[n*sides:]
    k=loops
    for sign,polys in zip((-1,1),(rest[:len(rest)//2],rest[len(rest)//2:])):
        pts=vs[[a for poly in polys for a in poly],:2].copy()
        pts[:,0]*=sign
        yield range(k,k+len(pts)),pts,.58 if sign<0 else 1.
        k+=len(pts)
def weight(rec):
    if rec['sector']=='ArmParts':return 1.
    if rec['kind']=='cad':
        return {'root':.76,'Turntable':.91,'Shoulder':1.2,'Elbow':1.04,'Roll':1.26,'Bend':1.2,'Flange':1.42,'Slide':1.5}.get(rec['bone'],1.)
    if rec['bone']=='root':return .47 if rec['group']=='01_Footprint' else .66
    if rec['bone'] in JAWS:return 1.89
    if rec['bone']=='Flange':return 1.78
    if rec['bone']=='Roll':return 1.14
    return 1.
def packing(sizes,n,border,rot):
    dims=np.asarray(sizes,float)
    flip=(dims[:,1]>dims[:,0]) & bool(rot)
    dims[flip]=dims[flip,::-1]
    base=n/np.sqrt(np.maximum(dims.prod(1).sum(),1.))
    def trial(s):
        req=np.maximum(np.ceil(dims*s).astype(np.int32),2)+2*border
        order=np.lexsort((-req[:,0],-req[:,1]))
        shelves=[];used=0
        pos=[None]*len(req)
        for i in order:
            w,h=map(int,req[i])
            if w>n or h>n:return None
            choice=-1;avail=n+1
            for j,(x,y,H) in enumerate(shelves):
                if H>=h and x+w<=n and n-x<avail:
                    avail=n-x;choice=j
            if choice<0:
                if used+h>n:return None
                shelves.append((w,used,h))
                pos[i]=(border,used+border,w-2*border,h-2*border)
                used+=h
            else:
                x,y,H=shelves[choice]
                shelves[choice]=(x+w,y,H)
                pos[i]=(x+border,y+border,w-2*border,h-2*border)
        return np.asarray(pos,np.int32)
    a=0.;b=base*1.12;coords=None
    for k in range(15):
        mid=(a+b)*.5;result=trial(mid)
        if result is None:b=mid
        else:a=mid;coords=result
    assert coords is not None
    # Guard against last-pixel bleed on tightly packed charts.
    return coords,flip,a
def layout():
    slots=defaultdict(list)
    UV=[];AUX=[]
    for idx,rec in enumerate(records):
        length=sum(map(len,rec['faces']))
        UV.append(np.full((length,2),np.nan,dtype=np.float32))
        AUX.append(np.zeros((length,2),np.float32))
        if rec['sector']=='ArmData':continue
        chart=cad_groups(rec) if rec['kind']=='cad' else simple_groups(rec)
        for ids,uv,w in chart:
            ids=np.asarray(ids)
            AUX[idx][ids]=uv
            uv=(uv-uv.min(0))*weight(rec)*w
            ext=uv.max(0)
            assert np.isfinite(ext).all()
            slots[rec['sector']].append((idx,ids,uv,ext))
    notes={}
    for sector,charts in slots.items():
        n=SIZES[sector]
        pos,flip,scale=packing([v[-1] for v in charts],n,BORDER[sector],True)
        notes[sector]=dict(resolution=n,charts=len(charts),base_pixels_per_metre=int(scale*1000),gutter_px=BORDER[sector])
        print('atlas',sector,notes[sector],flush=True)
        for (idx,ids,uv,ext),box,turn in zip(charts,pos,flip):
            if turn:uv=np.column_stack((uv[:,1],ext[0]-uv[:,0]));ext=ext[::-1]
            # Cover at least 2 x 2 pixels on small manufactured faces.
            UV[idx][ids]=(uv*(box[2:]/np.maximum(ext,1.e-9))+box[:2])/n
    n=SIZES['ArmData']
    pos,_,scale=packing(list(TAGS.values()),n,BORDER['ArmData'],False)
    tags={k:list(map(int,p)) for k,p in zip(TAGS,pos)}
    for idx,rec in enumerate(records):
        if rec['sector']!='ArmData':continue
        k=rec['kind'][1];x,y,w,h=tags[k]
        uv=np.asarray([uv for uvs in rec['uv'] for uv in uvs],np.float32)
        UV[idx]=(uv*[w,h]+[x,y])/n
    for idx,uv in enumerate(UV):
        assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1,(idx,records[idx]['group'])
    notes['ArmData']=dict(resolution=n,gutter_px=BORDER['ArmData'],regions_uv_from_lower_left=tags)
    (CACHE/'charts.json').write_text(json.dumps(notes,indent=2))
    return UV,AUX
if __name__=='__main__':
    import foundry
    foundry.riglib.setup();foundry.prep()
    layout()


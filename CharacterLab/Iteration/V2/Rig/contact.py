"""Frame-level contact checks on true skinned samples. mm throughout.
A radial interval bound per triangle is made arbitrarily tight by adaptive 4-way splits.
The cylindrical axis distance range is exact for the projected triangle. The vertical
range is conservative.  The resulting bound is valid for the entire face, not just vertices.
"""
from pathlib import Path
import numpy as np,sys,math,json,hashlib
import motion_a as motion
P=Path(__file__).resolve().parents[1]
def norm2(x):return np.sum(x*x,axis=-1)
def interval(a,b,x):
    return np.maximum(0.,np.maximum(a-x,x-b))
def plane_minmax(T):
    # Find radial range over a triangle projected onto XY, including triangles containing the axis.
    t=T[:,:,:2];u=np.roll(t,-1,axis=1)
    e=u-t
    k=np.clip(-np.sum(t*e,2)/np.maximum(1.e-21,norm2(e)),0,1)
    d=norm2(t+e*k[:,:,None])
    cross=t[:,:,0]*u[:,:,1]-t[:,:,1]*u[:,:,0]
    inside=(np.all(cross>=0,1)|np.all(cross<=0,1))&(np.abs(cross.sum(1))>1.e-10)
    mn=np.where(inside,0.,np.sqrt(d.min(1)))
    return mn,np.sqrt(norm2(t).max(1))
def near_tri(v,f,R,r,z0=0,z1=0,eps=.028):
    # v and f must be in cylinder-local coords with +Z axis. Rounded caps if z0 != z1.
    u,vv,h=v.T
    dst=np.hypot(np.hypot(u,vv)-R,np.maximum(np.maximum(z0-h,h-z1),0.))-r
    hi=dst.min()
    # AABB along each coordinate inside a narrow band, conservative.
    keep=hi+r+.1
    z=h[f]
    mask=(z.min(1)<z1+keep)&(z.max(1)>z0-keep)
    t=v[f[mask]]
    if len(t)==0:raise ValueError('invalid input triangle set')
    ub=hi;lb=hi
    for it in range(11):
        mn,mx=plane_minmax(t)
        hr=t[:,:,2]
        dz=np.maximum(0.,np.maximum(hr.min(1)-z1,z0-hr.max(1)))
        lo=np.hypot(interval(mn,mx,R),dz)-r
        lb=min(ub,float(lo.min()))
        cand=lo<ub-eps
        if not cand.any() or it==10:break
        a,b,c=t[cand].transpose(1,0,2)
        ab=(a+b)*.5;bc=(b+c)*.5;ca=(c+a)*.5
        s=np.concatenate((ab,bc,ca),axis=0)
        HH=s[:,2]
        ub=min(ub,float((np.hypot(np.hypot(s[:,0],s[:,1])-R,np.maximum(0.,np.maximum(HH-z1,z0-HH)))-r).min()))
        t=np.concatenate([np.stack((a,ab,ca),axis=1),np.stack((ab,b,bc),axis=1),np.stack((ca,bc,c),axis=1),np.stack((ab,bc,ca),axis=1)])
    return float(min(lb,ub-eps)),float(ub),dst
def ice_vertices(v):
    x=(v-motion.WHEEL_C*1000.)@motion.wheel(0.)
    return np.ascontiguousarray(x[:,[0,2,1]])
def ring(verts,tri):
    local=ice_vertices(verts)
    return near_tri(local,tri,motion.WHEEL_R*1000.,motion.WHEEL_T*1000.)
def rail(verts,tri,point,ax,length,r):
    u=(int(ax)+1)%3;v=(int(ax)+2)%3;limit=500.*length
    return near_tri((verts-np.asarray(point)*1000.)[:,[u,v,int(ax)]],tri,0.,1000.*r,-limit,limit)
def dataset(key):
    path=P/'UE/Surface'/key
    rec=json.loads((path/'meta.json').read_text(encoding='utf-8-sig'))
    pos=np.memmap(path/'vertices.f32',mode='r',dtype='<f4').reshape(-1,rec['vertices'],3)
    tri=np.fromfile(path/'triangles.i32',dtype='<i4').reshape(-1,3)
    assert np.min(tri)==0 and np.max(tri)<len(pos[0])
    if 'vertex_sha256' in rec:assert hashlib.file_digest(open(path/'vertices.f32','rb'),'sha256').hexdigest()==rec['vertex_sha256']
    ix={}
    if (path/'weights.f32').is_file() and 'bones' in rec:
        j=np.fromfile(path/'joints.i32',dtype='<i4').reshape(len(pos[0]),-1)
        w=np.fromfile(path/'weights.f32',dtype='<f4').reshape(j.shape)
        primary=j[np.arange(len(j)),np.argmax(w,axis=1)]
        for side in ('l','r'):
            for dig in ('thumb','index','middle','ring','pinky','hand','wrist'):
                ids=[n for n,b in enumerate(rec['bones']) if dig in b.lower() and (b.endswith('_'+side) or b.startswith(side.upper()+'_'))]
                if ids:ix[dig+'_'+side]=np.flatnonzero(np.isin(primary,ids))
    return rec,pos,tri,ix
def sample(key,step=1):
    rec,pos,tri,regions=dataset(key)
    z=key.split('_')[0];out=[]
    if z in ('LFT','COR','FPS'):bake=json.loads((P/'QA'/((key.removesuffix('_FP') if z=='FPS' else z)+'_bake.json')).read_text(encoding='utf8'))
    if key.startswith('COR_Abort_') or key.startswith('COR_Pressure') or key.startswith('COR_ABP_'):
        fld=P/'Exports/Controls/COR'
        if '_ABP_' in key:
            amount=float(key.split('_')[-1])*.001
            q=json.loads((fld/'Segments.json').read_text())['segments']
            lo=int(amount*4)
            left,right=[next(s['controls'] for s in q if s.get('release_at_pressure',-2)==idx/4) for idx in (lo,lo+1)]
            rows=[dict(lever_cm=motion.lerp(np.asarray(a['lever_cm']),np.asarray(b['lever_cm']),4*amount-lo)) for a,b in zip(left,right)]
        elif '_Abort_' in key:
            clip='AN_COR_05_Operate_Abort_'+key.split('_')[-1]
            rows=next(s['controls'] for s in json.loads((fld/'Segments.json').read_text())['segments'] if s['clip']==clip)
        else:rows=json.loads((fld/'AN_COR_05_Pressure.json').read_text())['curves']
        bake=[]
        for keydata in rows:
            x,y,z0=keydata['lever_cm']
            c=np.asarray([-y,-x,z0])*.01
            bake.append(dict(pose=dict(rails=dict(Lever_01=motion.raildef(c,0,.257),Rail_01=motion.raildef(motion.COR_BRACE,2,.355)))))
        assert len(bake)==len(pos)
    for i,arr in enumerate(pos[::step]):
        v=arr[:,[1,0,2]].astype(np.float64)*np.array([-10.,-10.,10.])
        if z=='ICE':
            targets=[('rim',ring(v,tri))]
        elif z=='FPS':
            q=bake[i*step]['pose']
            targets=[(h,near_tri((v-np.asarray(q['anchor_'+h])*1000.)@np.asarray(q['axis_'+h]),tri,0.,20.,-123.5,123.5)) for h in ['l','r']]
        elif z=='ORB':
            targets=[(side,rail(v,tri,(s*.555,-.430,1.435),2,.47,.021))for side,s in motion.SIDE.items()]
        else:
            targets=[(n,rail(v,tri,*spec)) for n,spec in bake[i*step]['pose']['rails'].items()]
        for anchor,(lb,ub,dst) in targets:
            out.append(dict(frame=i*step+1,anchor=anchor,bound_mm=round(lb-.0000005,6),measured_mm=round(ub,6),vertex_mm=round(float(dst.min()),6),
                region_min_mm={name:round(float(dst[idx].min()),5) for name,idx in regions.items() if len(idx)>0}))
    dn=sorted(set(d['anchor'] for d in out))
    data=dict(mesh=rec.get('mesh'),source=rec.get('kind'),vertex_hash=rec.get('vertex_sha256'),clip=rec.get('clip'),fps=rec.get('fps'),samples=len(pos[::step]),triangles=len(tri),
        spacing={n:{'lo_mm':min(d['bound_mm'] for d in out if d['anchor']==n),'hi_mm':min(d['measured_mm'] for d in out if d['anchor']==n)} for n in dn},data=out)
    print(key,'measure',data['samples'],data['spacing'],'at',[(d['anchor'],d['frame'])for d in sorted(out,key=lambda q:q['bound_mm'])[:4]],flush=True)
    if z=='ICE':print('worst region gaps while gripping', {k:round(max(d['region_min_mm'][k] for d in out),2)for k in out[0]['region_min_mm']})
    (P/'QA'/('Clearance_'+key+('' if step==1 else '_sample')+'.json')).write_text(json.dumps(data,indent=1),encoding='utf8')
    return data
if __name__=='__main__':
    for key in sys.argv[1:]:sample(*key.split('+')[:1],step=int(key.split('+')[-1]) if '+' in key else 1)


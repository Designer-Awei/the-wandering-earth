"""Extract analytic triangle data from the actual unwrapped mesh. CPU-only."""
from pathlib import Path
import sys, json
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from foundry import *
from unwrap import layout,CACHE,SIZES
PAINT=list(SWATCH)
def array_values(collection,attr,n,dtype):
    a=np.empty(len(collection)*n,dtype)
    collection.foreach_get(attr,a)
    return a.reshape(-1,n)
def norm(a):
    return np.linalg.norm(a,axis=-1)
def edge_metrics(xyz,indices):
    # The signed dihedral is positive on exposed edges. Internal triangulation
    # edges vanish. Units of the stored height are real millimetres.
    tri=xyz[indices]
    cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    normlen=norm(cross)
    face_n=cross/np.maximum(1.e-8,normlen[:,None])
    count=len(xyz)
    e1=np.roll(indices,-1,axis=1)
    e2=np.roll(indices,-2,axis=1)
    tag=(e1.astype(np.int64)*count+e2).ravel()
    key=(e2.astype(np.int64)*count+e1).ravel()
    order=tag.argsort()
    test=order[np.searchsorted(tag[order],key).clip(0,len(key)-1)]
    ok=(tag[test]==key)
    other=face_n[test//3].reshape(-1,3,3)
    along=xyz[e2]-xyz[e1]
    lengths=norm(along).clip(1.e-6)
    unit=along/lengths[:,:,None]
    twist=(unit*np.cross(face_n[:,None,:],other)).sum(2)
    cosine=(face_n[:,None,:]*other).sum(2)
    angle=np.arctan2(twist,cosine)
    angle=np.where(ok.reshape(-1,3),angle,0.)
    # Reject noise on the tessellated round housings.
    edge=np.sign(angle)*np.clip((np.abs(angle)-radians(14))/radians(44),0.,1.)
    heights=normlen[:,None]/lengths
    return edge,heights,face_n,normlen*.5
def tangent_scale(uv,coords,size):
    # mm / sample along U and V, respectively.
    u=(uv[:,1]-uv[:,0])*size;v=(uv[:,2]-uv[:,0])*size
    det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    a,b=coords[:,1]-coords[:,0],coords[:,2]-coords[:,0]
    vec_u=(v[:,1,None]*a-u[:,1,None]*b)/np.maximum(1.e-9,np.abs(det[:,None]))
    vec_v=(u[:,0,None]*b-v[:,0,None]*a)/np.maximum(1.e-9,np.abs(det[:,None]))
    return np.stack((norm(vec_u),norm(vec_v)),1),det
def project():
    riglib.setup();prep()
    groups=combine();UV,AUX=layout()
    materials={k:mock('steel' if k=='ArmWorks' else 'graphite' if k=='ArmParts' else 'warmcast' if k=='ArmShell' else 'soot').copy() for k in SIZES}
    for k,m in materials.items():m.name=k
    objects=instantiate(groups,materials,UV)
    collect={k:defaultdict(list) for k in SIZES}
    bones=list(PARENTS)
    for group,ob in zip(groups,objects):
        me=ob.data
        me.calc_loop_triangles()
        faces=array_values(me.loop_triangles,'vertices',3,np.int32)
        ix=array_values(me.loop_triangles,'loops',3,np.int32)
        poly=array_values(me.loop_triangles,'polygon_index',1,np.int32).ravel()
        parts=group['parts']
        part_for_face=np.concatenate([np.full(len(records[idx]['faces']),idx,np.int32) for idx,_,_ in parts])[poly]
        tex=np.asarray([PAINT.index(k) if k in PAINT else 0 for k in group['tex']],np.uint8)[poly]
        loc=group['xyz']
        normal=array_values(me.corner_normals,'vector',3,np.float32)@np.array(WORLD.to_3x3())
        xy=array_values(me.uv_layers.active.uv,'vector',2,np.float32)
        macro=np.concatenate([AUX[i] for i,_,_ in parts])
        edge,height,face_n,surface=edge_metrics(loc,faces)
        joint=bones.index(group['bone'])
        for name in SIZES:
            target=collect[name]
            recids=[idx for idx,_,_ in parts if records[idx]['sector']==name]
            if not recids:continue
            keep=np.isin(part_for_face,recids)
            verts=loc[faces[keep]]
            maps=xy[ix[keep]]
            scale,det=tangent_scale(maps,verts,SIZES[name])
            values=dict(p=verts,n=normal[ix[keep]],uv=maps,aux=macro[ix[keep]],edge=edge[keep],h=height[keep],
                        fn=face_n[keep],area=surface[keep],pitch=scale,det=det,coat=tex[keep],
                        part=part_for_face[keep],bone=np.full(len(verts),joint,np.uint8))
            for k,x in values.items():target[k].append(x.astype(np.float32) if x.dtype.kind=='f' else x)
    qa={}
    for name,data in collect.items():
        vals={k:np.concatenate(v,0) for k,v in data.items()}
        uv=vals['uv'];area=vals['area'];d=vals['det']
        bad=(np.abs(d)<1.e-8)
        qa[name]=dict(triangles=len(uv),texel_area=float(np.abs(d).sum()*.5),world_area_m2=float(np.sum(area)/1.e6),
                      zero_uv=int(bad.sum()),zero_area=int((area<.000001).sum()),mirrored=int((d<0.).sum()),
                      uv_bounds=[float(uv.min()),float(uv.max())],zero_uv_parts=list(map(int,np.unique(vals['part'][bad]))))
        print('checked',name,qa[name],flush=True)
        np.savez(CACHE/(name+'_source.npz'),**vals)
    riglib.writejson(ROOT/'QA'/'charts.json',qa)
    riglib.writejson(ROOT/'QA'/'reliefs.json',relief_report)
    riglib.writejson(CACHE/'coats.json',dict(swatches=SWATCH,bones=bones,parts=[dict(bone=r['bone'],group=r['group'],sector=r['sector'],kind=r['kind'],matrix=[list(v) for v in BINDPOSE[r['bone']]@r['frame']]) for r in records]))
    np.savez(CACHE/'surface_coordinates.npz',labels=np.array([v['group'] for v in records]),n=np.array([len(uv) for uv in UV]),uv=np.concatenate(UV))
if __name__=='__main__':project()


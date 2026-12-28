"""Background Blender exporter for the team's original environment sources.
Preserves source materials and mesh names. Does not save any input .blend.
"""
from pathlib import Path
import bpy,numpy as np,sys,json
P=Path(__file__).resolve().parent
S=P.parent/'ENV/TWE_Scenes/Blender'
CACHE=P/'Meshes'
CACHE.mkdir(exist_ok=True)
def read_array(seq,name,width,dtype):
    a=np.empty((len(seq),width),dtype=dtype)
    seq.foreach_get(name,a.reshape(-1))
    return a
def extract(o,dg,mi):
    e=o.evaluated_get(dg)
    m=e.to_mesh(preserve_all_data_layers=False,depsgraph=dg)
    m.calc_loop_triangles()
    if not m.loop_triangles:
        e.to_mesh_clear()
        return None
    tr=np.array(e.matrix_world,dtype=np.float32)
    points=read_array(m.vertices,'co',3,np.float32)
    tris=read_array(m.loop_triangles,'loops',3,np.int32)
    idx=read_array(m.loops,'vertex_index',1,np.int32).ravel()
    p=points[idx]@tr[:3,:3].T+tr[:3,3]
    n=read_array(m.corner_normals,'vector',3,np.float32)
    n=n@np.linalg.inv(tr[:3,:3])
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-8)
    uv=np.zeros((len(idx),2),np.float32) if not m.uv_layers.active else read_array(m.uv_layers.active.data,'uv',2,np.float32)
    slots=[mi[mat.name]if mat else 0 for mat in m.materials]or[0]
    mats=read_array(m.polygons,'material_index',1,np.int32).ravel()
    mt=np.repeat(np.asarray(slots,np.float32)[np.minimum(mats,len(slots)-1)],read_array(m.polygons,'loop_total',1,np.int32).ravel())
    if np.linalg.det(tr[:3,:3])<0:tris=tris[:,::-1]
    arr=np.column_stack((p,n,uv,mt)).astype('<f4')
    meta=dict(name=o.name,verts=len(idx),triangles=len(tris),materials=slots,origin=tr[:3,3].tolist(),low=p.min(0).tolist(),high=p.max(0).tolist(),hidden=bool(o.hide_render))
    e.to_mesh_clear()
    return meta,arr,tris.astype('<u4')
def export(f,save=True):
    stem=f.stem
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
    mats=[dict(name='Default',rgba=[.5,.5,.5,1],roughness=.7,metallic=.2)]
    mi={}
    for m in bpy.data.materials:
        mi[m.name]=len(mats)
        mats.append(dict(name=m.name,rgba=list(m.diffuse_color),roughness=m.roughness,metallic=m.metallic))
    dg=bpy.context.evaluated_depsgraph_get()
    vals=[];vertices=[];idx=[];count=0;faces=0
    for o in sorted(bpy.context.scene.objects,key=lambda k:k.name):
        if o.type not in ('MESH','CURVE','FONT','SURFACE'):continue
        t=extract(o,dg,mi)
        if t is None:continue
        item,v,tri=t
        vals.append(dict(start=faces,offset=count,**item))
        if save:
            vertices.append(v);idx.append(tri+count)
        faces+=len(tri);count+=len(v)
    doc=dict(path=f.relative_to(S).as_posix(),objects=vals,mats=mats,verts=count,triangles=faces,units=bpy.context.scene.unit_settings.scale_length)
    (CACHE/(stem+'.json')).write_text(json.dumps(doc,ensure_ascii=False,indent=1),encoding='utf8')
    if save and len(vals):
        np.savez(CACHE/(stem+'.npz'),v=np.concatenate(vertices),i=np.concatenate(idx))
    print(stem,len(vals),count,faces,'materials',len(mats),flush=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for src in sorted(S.rglob('*.blend')):
        if any(src.stem.startswith(k)for k in args):export(src)

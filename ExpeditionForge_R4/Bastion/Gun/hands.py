"""Static first-person contact pose derived from SH. Physical glove geometry, no skin edits."""
from pathlib import Path
import sys,bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from grip import *
import bake_a as bake,dress
assert bpy.app.background
def run():
    p,c=posed(forward=9.75)
    assert max(abs(v)for v in p.err.values())<1.e-5
    sc,r=dress.openfile()
    assert len(r.data.bones)==70
    body,fp=dress.fit(sc,r)
    bake.neutral(r);bake.posed(r,p)
    bpy.context.view_layer.update()
    d=max(float(np.linalg.norm(p.pos[b.name]-np.array(b.head)))for b in r.pose.bones)
    assert d<.00002,d
    deps=bpy.context.evaluated_depsgraph_get()
    offset=0;names=[]
    T=m.BASIS.copy()
    # UE -> Blender reflection in the same convention as hardkit.export
    coeff=T*np.array([1.,-1.,1.])[:,None]
    assert np.linalg.det(coeff)>.999
    verts=[];faces=[];normals=[];uv0=[];uv1=[];slots=[]
    for src in fp:
        ev=src.evaluated_get(deps);me=ev.data;me.calc_loop_triangles()
        xyz=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',xyz.ravel())
        indices=np.array([t.vertices[:] for t in me.loop_triangles],dtype='i')
        ids=np.array([t.loops[:] for t in me.loop_triangles],dtype='i')
        n=np.empty((len(me.loops),3),'f');me.corner_normals.foreach_get('vector',n.ravel())
        assert np.allclose(np.asarray(ev.matrix_world),np.eye(4),atol=.00002)
        x=xyz@coeff.T+c[None,:]*[.01,-.01,.01]
        # Cull pieces behind the eye to avoid a shadow from a cut edge.
        mask=np.all(x[indices,0]>(ref.EYE[0]+2.5)*.01,axis=1)
        idx,inv=np.unique(indices[mask],return_inverse=True)
        faces.append(offset+inv.reshape(-1,3));offset+=len(idx)
        verts.append(x[idx]);normals.append(n[ids[mask]]@coeff.T)
        for j,arr in enumerate((uv0,uv1)):
            if j<len(me.uv_layers):
                uv=np.empty((len(me.loops),2),'f')
                me.uv_layers[j].data.foreach_get('uv',uv.ravel())
                arr.append(uv[ids[mask]])
            else:arr.append(np.ones(ids[mask].shape+(2,),dtype='f'))
        all_names=[q.name.split('.')[0]for q in me.materials]
        mat=np.array([t.material_index for t in me.loop_triangles],dtype='i')[mask]
        ids=np.unique(mat)
        for i in ids:
            if all_names[i] not in names:names.append(all_names[i])
        slots.append(np.array([names.index(all_names[i]) for i in mat],dtype='i'))
    v=np.concatenate(verts).astype('f');t=np.concatenate(faces).astype('i');n=np.concatenate(normals).astype('f')
    u=np.concatenate(uv0);w=np.concatenate(uv1);g=np.concatenate(slots)
    print('gloves',names,len(v),len(t),'bound',v.min(0),v.max(0),'bone err',d*1000,flush=True)
    # Tabulate the contact annulus against each cylindrical grip.
    report={'source':'SH Arctic, 70 bones','active_digits':30,'grip_cm':ref.GRIPS,'radius_cm':ref.GRIP_RADIUS,
        'pose_residual_mm':d*1000.,'arm_pose':{},'geometry':{},'materials':names}
    for side,center in zip(m.SIDE,ref.GRIPS):
        p0=v*[100.,-100.,100.]-center
        r=np.linalg.norm(p0[:,:2],axis=1);z=p0[:,2];a=(abs(z)<9.6)
        print('palm',side,'min radial cm',r[a].min(),'contacts',np.sum((r<2.16)&a),'clipping',np.sum((r<ref.GRIP_RADIUS)&a))
        report['arm_pose'][side]={k:np.round(c+m.BASIS@p.pos[k+'_'+side]*100.,5).tolist()for k in ('lowerarm','hand','thumb_03','index_03','pinky_03')}
        report['geometry'][side]={'min_radius_cm':round(float(r[a].min()),5),'under_grip_radius':int(np.sum((r<ref.GRIP_RADIUS)&a)),
            'wrist_bend_deg':p.info['wrist_bend_'+side]}
        for z0 in range(-10,10,2):
            b=(z>=z0)&(z<z0+2.)
            print(z0,round(float(r[b].min()),4) if b.any()else'-',end=' ')
        print()
    save(LOG/'Gloves.json',report)
    from wrist_uv import update
    data=dict(v=v,t=t,n=n,uv=u,uc=w,L=g,slots=np.asarray(names),count=len(fp))
    profile=update(data)
    save(LOG/'CapMapping.json',profile)
    np.savez(TMP/'BGGloves.npz',**data)
if __name__=='__main__':run()

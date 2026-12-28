"""Normalize the existing orange suit, keep its UV sets, bones and bind-space weights.
No generator for the human or the clothing is used. All operations start from the licensed GLB.
"""
import os, sys, re, json, math, hashlib
from pathlib import Path
import bpy, bmesh
import numpy as np
from mathutils import Matrix,Vector,Quaternion
P=Path(__file__).resolve().parents[1]
LAB=P.parent.parent
sys.path.insert(0,str(LAB/'Tools'))
from riglib import setup, fbx, select, switch, mkdir, writejson
I=Matrix.Identity(4)
V=Vector
src=LAB/'Found/OpenModels/da7b5c14bc634f8283e2d21343afa7cc.glb'
def xyz(a):return [round(float(x),7) for x in a]
def meshdata(o):
    a=np.empty(len(o.data.vertices)*3,dtype=np.float32)
    o.data.vertices.foreach_get('co',a)
    return a.reshape(-1,3).astype(np.float64)
def refine(o,amount):
    # One level of normal-guided triangle subdivision for the glove silhouettes.
    # Limit the offset on sharp manufacturing edges. UV corners remain independent.
    m=o.data
    t=np.asarray([p.vertices[:] for p in m.polygons],int)
    assert t.shape[1]==3 and len(m.materials)==1
    pos=meshdata(o)
    def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-9)
    nos=np.array([n.vector[:] for n in m.corner_normals],float).reshape(-1,3,3)
    uv={u.name:np.array([v.uv[:] for v in u.data],float).reshape(-1,3,2) for u in m.uv_layers}
    edges, rev=np.unique(np.sort(np.concatenate((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]),axis=0),axis=1),axis=0,return_inverse=True)
    e=rev.ravel().reshape(3,-1).T+len(pos)
    a,b,c=t.T;u,v,w=e.T
    order=lambda a,b,c,u,v,w:np.concatenate([np.stack([a,u,w],1),np.stack([u,b,v],1),np.stack([w,v,c],1),np.stack([u,v,w],1)])
    newt=order(a,b,c,u,v,w)
    # Edge split points are identical on either side of any texture seam.
    quant=(pos*1.e5).round().astype(int)
    _,duplicate=np.unique(quant,axis=0,return_inverse=True)
    duplicate=duplicate.ravel()
    avg=np.zeros_like(pos)
    np.add.at(avg,duplicate[t.ravel()],nos.reshape(-1,3))
    avg=unit(avg)[duplicate]
    p0,p1=pos[edges[:,0]],pos[edges[:,1]]
    n0,n1=avg[edges[:,0]],avg[edges[:,1]]
    delta=p1-p0
    mid=(p0+p1)/2.
    off=(n1*np.sum(n1*delta,1,keepdims=True)-n0*np.sum(n0*delta,1,keepdims=True))*.25
    length=np.linalg.norm(off,axis=1,keepdims=True)
    intensity=amount*np.clip((np.sum(n0*n1,1,keepdims=True)-.40)/.34,0,1)
    limit=np.where((mid[:,2:3]<1.22)&(np.abs(mid[:,0:1])>.48),.0017,.00095)
    mid+=off*intensity*np.minimum(1.,limit/np.maximum(length,1.e-10))
    weights=[{q.group:q.weight for q in x.groups if q.weight>1.e-5} for x in m.vertices]
    nm=bpy.data.meshes.new(m.name+'_Surface')
    nm.from_pydata(np.vstack((pos,mid)).tolist(),[],newt.tolist())
    for mat in m.materials:nm.materials.append(mat)
    nm.update()
    nm.polygons.foreach_set('use_smooth',np.ones(len(newt),dtype=bool))
    def interp(vals,normal=False):
        a,b,c=vals[:,0],vals[:,1],vals[:,2]
        u,v,w=(a+b)*.5,(b+c)*.5,(a+c)*.5
        r=order(a,b,c,u,v,w)
        return unit(r) if normal else r
    for name,d in uv.items():
        layer=nm.uv_layers.new(name=name)
        layer.data.foreach_set('uv',interp(d).astype('f').ravel())
    nm.uv_layers.active_index=0
    nm.uv_layers[0].active_render=True
    nm.normals_split_custom_set(interp(nos,True).reshape(-1,3).tolist())
    groups=[g.name for g in o.vertex_groups]
    o.data=nm
    for name in groups:
        if not o.vertex_groups.get(name):o.vertex_groups.new(name=name)
    for x,y in edges:
        c=weights[x].copy()
        for g,val in weights[y].items():c[g]=c.get(g,0.)+val
        weights.append(c)
    gr=list(o.vertex_groups)
    for j,weight in enumerate(weights):
        vals=sorted(weight.items(),key=lambda v:-v[1])[:4]
        total=sum(v for g,v in vals)
        if not vals:continue
        for g,value in vals:gr[g].add([j],value/total,'REPLACE')
    if not m.users:bpy.data.meshes.remove(m)
    o.data.update()
def build(detailed=True):
    assert hashlib.sha256(src.read_bytes()).hexdigest()=='9e9164ec9810601cd52145d895e7dc3482c514a580a86c1683a591f08e2cc814'
    sc=setup()
    sc.frame_end=151
    bpy.ops.import_scene.gltf(filepath=str(src),import_pack_images=True)
    bpy.context.view_layer.update()
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    meshes=[o for o in sc.objects if o.type=='MESH' and len(o.material_slots)]
    world={o:o.matrix_world.copy() for o in meshes}
    posed=rig.matrix_world@rig.pose.bones['head_07'].matrix
    corr=Matrix.Rotation(math.pi/2.,4,'X')
    bindhead=corr@rig.matrix_world@rig.data.bones['head_07'].matrix_local
    suit=next(o for o in meshes if o.data.materials[0].name=='Spacesuit')
    z0=min((corr@world[suit]@v.co).z for v in suit.data.vertices)
    place=Matrix.Translation((0,0,-z0))
    armworld=place@corr@rig.matrix_world.copy()
    for o in meshes:
        m=o.data.materials[0].name
        xform=place@(bindhead@posed.inverted() if m in ('Helmet','Glass') else corr)@world[o]
        o.parent=None
        o.data.transform(xform)
        o.data.update()
        o.matrix_world=I
        o.name='A_'+m
        o.data.name='Geo_A_'+m
        if m in ('Helmet','Glass'):
            o.vertex_groups.new(name='head_07').add(list(range(len(o.data.vertices))),1.,'REPLACE')
            o.modifiers.new('HelmetAnchor','ARMATURE').object=rig
        for md in o.modifiers:
            if md.type=='ARMATURE':md.use_deform_preserve_volume=False
    rig.parent=None
    rig.animation_data_clear()
    rig.matrix_world=I
    for p in rig.pose.bones:p.matrix_basis=I
    for o in list(sc.objects):
        if o not in meshes and o!=rig:bpy.data.objects.remove(o,do_unlink=True)
    rig.data.transform(armworld)
    rig.name='Armature'
    rig.data.name='SKEL_SH_01_Cabin'
    for o in meshes:
        o.parent=rig
        o.matrix_parent_inverse=I
        o.matrix_basis=I
    bpy.context.view_layer.update()
    names={b.name:re.sub(r'_0\d+$','',b.name) for b in rig.data.bones}
    names.update({'_rootJoint':'root','root_01':'rig_base','Backpack_00':'backpack','Sling01_052':'sling'})
    assert len(set(names.values()))==len(names)
    for b in list(rig.data.bones):b.name=names[b.name]
    for o in meshes:
        for g in o.vertex_groups:
            if g.name in names:g.name=names[g.name]
    select([rig])
    bpy.ops.object.mode_set(mode='EDIT')
    e=rig.data.edit_bones
    for b in e:b.use_connect=False
    e['lowerarm_twist_01_r'].parent=e['lowerarm_r']
    e['hand_r'].parent=e['lowerarm_r']
    def assign(n,a,b):
        x=e[n];x.head=a;x.tail=b;x.roll=0.
    assign('root',(0,0,0),(0,.12,0))
    assign('rig_base',(0,0,0),(0,.16,0))
    for n,next_bone in [('upperarm_ik_r','upperarm_r'),('lowerarm_ik_r','lowerarm_r'),('foot_ik_l','foot_l'),('foot_ik_r','foot_r')]:
        p=e[next_bone]
        assign(n,p.head.copy(),p.head+p.y_axis*.082)
    for side in ('l','r'):
        p=e['calf_'+side].head+V((0,-.5,0))
        assign('knee_pt_'+side,p,p+V((0,-.07,0)))
    for n,a,b in [('backpack',(0,.197,1.463),(0,.205,1.529)),('sling',(-.15,.08,1.51),(-.15,.06,1.44))]:assign(n,a,b)
    for b in e:
        if b.name not in ['root','rig_base'] and (b.length<.005 or b.length>.16):b.length=.034
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in rig.pose.bones:
        pb.matrix_basis=I
        pb.rotation_mode='QUATERNION'
        pb.custom_shape=None
    rig.show_in_front=False
    rig.data.display_type='STICK'
    if detailed:
        refine(suit,.73)
        for o in meshes:
            if o.name in ('A_Helmet','A_Glass'):refine(o,.56)
    bpy.context.view_layer.update()
    for o in meshes:
        assert len(o.vertex_groups)>0
        assert all(v.groups for v in o.data.vertices),o.name
        assert all((q.name in rig.data.bones) for q in o.vertex_groups)
    rig['source']='tnnv / Spacesuit (Confederation of Planets) / CC BY 4.0 / Model preview; verify external sources'
    rig['retained_bones']=len(rig.data.bones)
    rig['scale']='1 Blender unit = 1 metre, -Y forward'
    writejson(P/'QA/A_original_names.json',names)
    return rig,meshes
def info(r,meshes):
    src=next(o for o in meshes if o.name=='A_Spacesuit')
    nms=list(r.data.bones.keys())
    bind=np.array([b.head_local[:] for b in r.data.bones])
    ww=np.zeros((len(src.data.vertices),len(nms)),dtype=np.float32)
    cols=[nms.index(g.name) for g in src.vertex_groups]
    for i,v in enumerate(src.data.vertices):
        for g in v.groups:ww[i,cols[g.group]]=g.weight
    print('REST',len(nms),[m.name for m in meshes],flush=True)
    for m in meshes:
        a=meshdata(m)
        print(m.name,len(a),len(m.data.polygons),a.min(0).round(5),a.max(0).round(5),len(m.vertex_groups),m.vertex_groups[0].name)
    print('VTX',np.min(ww.sum(axis=1)),np.max(ww.sum(axis=1)),'R_W',r.data.bones['lowerarm_twist_01_r'].parent.name)
    t=np.array([p.vertices[:] for p in src.data.polygons],dtype=np.int32)
    np.savez(P/'QA/A_rest.npz',verts=meshdata(src),weights=ww,names=nms,bones=bind,tri=t,parents=[b.parent.name if b.parent else '' for b in r.data.bones])
    writejson(P/'QA/A_bind.json',{n:xyz(b) for n,b in zip(nms,bind)})
    print(nms)
if __name__=='__main__':
    r,meshes=build('draft' not in sys.argv)
    info(r,meshes)
    if 'export' in sys.argv:
        fbx(r,[o for o in meshes if o.name!='A_Body'],P/'Exports/Characters/SH/SK_SH_01_Cabin.fbx')
    if 'save' in sys.argv:
        bpy.ops.wm.save_as_mainfile(filepath=str(P/'Tests/ready_A.blend'))


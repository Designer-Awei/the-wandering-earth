"""Read-only fit survey of existing pilot in the yoke socket basis."""
from pathlib import Path
import bpy,sys,os,numpy as np
sys.dont_write_bytecode=True
B=Path(__file__).resolve().parents[1]
Q=B/'QA/Carrier'
bpy.ops.wm.open_mainfile(filepath=str(B/'Source/PolarShift_Pilot.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
rig=next(a for a in sc.objects if a.type=='ARMATURE')
yoke=sc.objects['SM_PS_Yoke']
head=sc.objects['SM_PS_Crown']
acts={a.name[6:]:a for a in bpy.data.actions if a.name.startswith('AN_PS_')}
print('objects',[(a.name,len(a.data.vertices))for a in sc.objects if a.type=='MESH'])
print('poses',[(k,a.frame_range[:])for k,a in acts.items()])
r=rig.animation_data_create()
for tr in r.nla_tracks:tr.mute=True
def pose(name,t):
    a=acts[name]
    r.action=a
    if a.slots:r.action_slot=a.slots[0]
    sc.frame_set(t);bpy.context.view_layer.update()
def local(ob):
    m=np.array(yoke.matrix_world.inverted()@ob.matrix_world)
    m[1]*=-1
    return m
def sample(ob):
    a=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    vv=np.empty(3*len(a.data.vertices),'f')
    a.data.vertices.foreach_get("co",vv)
    m=local(a)
    return (vv.reshape(-1,3)@m[:3,:3].T + m[:3,3]).astype('f')
if 'mats'in sys.argv:
    names=list(np.load(B/'Art/Outfit/Drift.npz')['names'])
    bones=[rig.pose.bones[k]for k in names]
    rest=np.linalg.inv(np.array([b.bone.matrix_local[:]for b in bones]))
    times=[];mat=[];headpose=[]
    for k,a in acts.items():
        r.action=a
        if a.slots:r.action_slot=a.slots[0]
        for t in range(1,int(a.frame_range[1])+1):
            sc.frame_set(t)
            times.append(k+'_'+str(t))
            mat.append(local(rig)@np.array([b.matrix[:]for b in bones])@rest)
            headpose.append(local(head))
    np.savez(Q/'mats.npz',names=names,times=times,mat=np.array(mat,'f'),head=np.array(headpose,'f'))
    print('captured',len(mat),len(names),flush=True)
    sys.exit(0)
pose('Ready',1)
print('anchors',yoke.matrix_world,local(head))
obs=[sc.objects['A_Spacesuit']]
inds=[]
for ob in obs:
    group=[v.name for v in ob.vertex_groups]
    print('ob',ob.name,group[:17],len(ob.data.vertices),len(sample(ob)))
    zone=np.array([0 if ('spine' in k or 'neck' in k or 'head' in k or 'pelvis' in k or 'clavicle' in k) else 1 if 'upperarm' in k else 2 if 'lowerarm' in k else 3 for k in group])
    if ob.vertex_groups:
        mask=np.array([zone[max(v.groups,key=lambda g:g.weight).group] if v.groups else 0 for v in ob.data.vertices],np.uint8)
    else:mask=np.zeros(len(sample(ob)),np.uint8)
    inds.append(mask)
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    ev.data.calc_loop_triangles();tr=np.empty(len(ev.data.loop_triangles)*3,'i')
    ev.data.loop_triangles.foreach_get('vertices',tr)
    np.savez(Q/(ob.name+'.npz'),verts=sample(ob),tris=tr.reshape(-1,3),mask=mask)
if 'full' not in sys.argv:sys.exit(0)
ids=np.concatenate(inds)
selectors=[ids==0,ids==1,ids>1]
saved=[];anchors=[];times=[]
grid=np.zeros((96,92,118,3),np.uint16)
for k,a in acts.items():
    hi=int(a.frame_range[1])
    for t in range(1,hi+1):
        pose(k,t)
        anchors.append(local(head))
        a0=np.concatenate([sample(o) for o in obs])
        near=(abs(a0[:,1])<23)&(a0[:,2]>-36)&(a0[:,2]<23)&(a0[:,0]>-22)&(a0[:,0]<26)
        ix=((a0[near]+(22.,23.,36.))*2).astype(int)
        grid[tuple(ix.T)+(np.minimum(ids[near],2).astype(int),)]+=1
        if t in (1,max(1,hi//2),hi):
            times.append(k+'_'+str(t));saved.append(a0)
    print('done',k,hi,flush=True)
np.savez(Q/'poses.npz',anchors=anchors,times=times,frames=saved,grid=grid)

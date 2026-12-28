"""Read the delivered FBX into a clean process and compare all world joint anchors."""
import sys,json,bpy,hashlib,time
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
P=D.parent;F=P/'Exports/Animations/ORB/AN_ORB_05_Egress.fbx'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.fps=30;sc.render.fps_base=1
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
bpy.ops.import_scene.fbx(filepath=str(F),use_anim=True,ignore_leaf_bones=False,anim_offset=0.)
r=next(o for o in sc.objects if o.type=='ARMATURE')
print([(o.type,o.name) for o in sc.objects])
print('world',r.matrix_world,'bones',len(r.pose.bones),'act',r.animation_data.action.name,'range',r.animation_data.action.frame_range[:],sc.render.fps)
x=np.load(D/'v2_motion.npz')
names=x['names'].tolist()
print('differences',set(names)-set(r.pose.bones.keys()),set(r.pose.bones.keys())-set(names))
assert set(names)==set(r.pose.bones.keys())
pos=[];scale_err=0.
for f in range(1,152):
 sc.frame_set(f)
 pos.append([(r.matrix_world@r.pose.bones[n].head)[:] for n in names])
 scale_err=max(scale_err,max(abs(v-1.)for b in r.pose.bones for v in b.scale))
ideal=x['xyz'][:,:,[1,0,2]]*np.array([-1,1,1])
print('head1',pos[0][names.index('head')],ideal[0,names.index('head')])
err=np.linalg.norm(np.array(pos)-ideal,axis=2)*1000
d={'fbx':F.name,'sha256':hashlib.sha256(F.read_bytes()).hexdigest(),'bones':len(names),'root':[b.name for b in r.pose.bones if b.parent is None],'mesh_objects':sum(o.type=='MESH'for o in sc.objects),'frames':list(r.animation_data.action.frame_range),'peak_scale_error':scale_err,'peak_joint_world_mm':float(err.max()),'peak_at':np.unravel_index(err.argmax(),err.shape)[0].item()+1,'peak_bone':names[np.unravel_index(err.argmax(),err.shape)[1]],'peak_wrist_mm':float(err[:,[names.index('L_Wrist'),names.index('R_Wrist')]].max())}
print('FBX',d)
(D/'roundtrip.json').write_text(json.dumps(d,indent=2))
assert d['peak_joint_world_mm']<.1 and d['root']==['Root']and not d['mesh_objects']and d['frames']==[1.,151.]


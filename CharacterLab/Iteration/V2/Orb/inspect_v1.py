import sys,bpy,json
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
P=D.parents[1]
def read(path,label):
 bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False,load_ui=False)
 sc=bpy.context.scene
 rig=sc.objects['Armature']
 names=[b.name for b in rig.pose.bones]
 print('objects',[(o.name,len(o.data.vertices)if o.type=='MESH'else None)for o in sc.objects])
 print('root etc',[(b.name,b.parent.name if b.parent else 'root', [round(x,3)for x in b.head_local])for b in rig.data.bones if not b.name.startswith('R_') and not b.name.endswith('__')],flush=True)
 x=[];Q=[];loc=[];R=[]
 for f in range(1,152):
  sc.frame_set(f)
  x.append([b.head[:]for b in rig.pose.bones])
  Q.append([b.rotation_quaternion[:]for b in rig.pose.bones])
  loc.append([b.location[:] for b in rig.pose.bones])
  R.append([(b.matrix.to_quaternion()@b.bone.matrix_local.to_quaternion().inverted())[:]for b in rig.pose.bones])
 np.savez(D/(label+'_motion.npz'),names=names,xyz=x,quat=Q,loc=loc,worldq=R)
if __name__=='__main__':
 read(P/'Tests/ORB_pose.blend','v1')


from pathlib import Path
import sys,bpy,json
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root/'SK_RBT_ARM_01.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
rig=bpy.data.objects['Armature']
def mtx(m):return [[round(float(a),9) for a in row] for row in m]
report={'unit':'metre','coordinates':'Blender right-handed +Z up, -Y reach; 4x4 row-major matrix_world @ pose_bone.matrix. Matrix translation is column 3, zero based.', 'names':list(rig.pose.bones.keys()),'rest':{k.name:mtx(rig.matrix_world@k.matrix_local) for k in rig.data.bones},'frames':[]}
for i in range(1,152):
    s.frame_set(i);bpy.context.view_layer.update()
    report['frames'].append({'frame':i,'world':{p.name:mtx(rig.matrix_world@p.matrix) for p in rig.pose.bones}})
(root/'QA'/'bone_pose.json').write_text(json.dumps(report,separators=(',',':')),encoding='utf8')
print(len(report['names']),len(report['frames']),flush=True)

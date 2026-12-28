import bpy,json,sys
from pathlib import Path
P=Path(__file__).resolve().parents[1];L=P.parent/'CharacterLab/Iteration/V2'
def inspect(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    sc=bpy.context.scene
    doc={'path':str(path),'scale':sc.unit_settings.scale_length,'actors':[],'actions':[a.name for a in bpy.data.actions][:5]}
    for ob in sc.objects:
        entry=dict(name=ob.name,type=ob.type,pos=list(ob.location),scale=list(ob.scale),rot=list(ob.rotation_euler),dim=list(ob.dimensions),materials=[m.name for m in ob.material_slots])
        if ob.type=='ARMATURE':
            entry['hand']=[list(row) for row in ob.pose.bones['hand_r'].matrix]
            entry['act']=ob.animation_data.action.name if ob.animation_data and ob.animation_data.action else ''
            entry['bones']=len(ob.pose.bones)
        doc['actors'].append(entry)
    doc['textures']=[(im.name,bool(im.packed_file))for im in bpy.data.images if im.source=='FILE']
    return doc
q=[inspect(i)for i in (P/'Art/Polar_Motion.blend',L/'Blender/Characters/SH/SH_01_Cabin.blend',P/'Art/Hardware/Hardware.blend')]
(P/'Data/ArtInspect.json').write_text(json.dumps(q,indent=1),encoding='utf8')

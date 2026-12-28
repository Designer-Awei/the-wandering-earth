"""Convert B4 static meshes exported by UE, without reauthoring the cabin or any labels."""
from pathlib import Path
import sys,os
C=Path(__file__).resolve().parent;sys.path.insert(0,str(C))
from shelf import *
LAB=C.parent/'Ground/B4/BatteryFilmBuild/ExpeditionForge_R4'
SRC=LAB/'Afterlight/FBX'
atlas=json.loads((LAB/'Checks/Atlas_rail.json').read_text('utf8'))
out=Path(C/'Meshes/Rail')
out.mkdir(exist_ok=True)
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rows={}
    for file in sorted(SRC.glob('*.fbx')):
        name=file.stem.split('02_')[-1]
        # Blender 5 natively supports FBX. The UE export flips the Y axis back to right-handed coordinates.
        if 'fbx' in dir(bpy.ops.wm):
            bpy.ops.wm.fbx_import(filepath=str(file))
        else:
            bpy.ops.import_scene.fbx(filepath=str(file),use_anim=False,use_custom_normals=True)
        found=[obj for obj in bpy.context.scene.objects if obj.type=='MESH']
        if len(found)!=1:raise ValueError([file,len(found)])
        obj=found[0]
        slots=atlas['meshes'][file.stem]
        mlist=[mat.name if mat else 'none' for mat in obj.data.materials]
        rmap={m:i for i,m in enumerate(mlist)}
        d,vs,ii=extract(obj,bpy.context.evaluated_depsgraph_get(),rmap)
        d['slots']=mlist;d['source']=slots
        rows[name]=d
        print(name,d['triangles'],np.round(d['low'],3),np.round(d['high'],3),','.join(mlist[:3]),flush=True)
        np.savez(out/(name+'.npz'),v=vs,i=ii)
        for ob in list(bpy.context.scene.objects):bpy.data.objects.remove(ob,do_unlink=True)
        for ma in list(bpy.data.materials):bpy.data.materials.remove(ma,do_unlink=True)
        for mesh in list(bpy.data.meshes):bpy.data.meshes.remove(mesh,do_unlink=True)
    (out/'scene.json').write_text(json.dumps(rows,indent=1,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':main()

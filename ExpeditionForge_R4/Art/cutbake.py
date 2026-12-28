from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animate import *
import cutpose
def bake_special():
    assert bpy.app.background
    r,meshes=bake.load()
    output=WORK/'Art/Animation';sc=bpy.context.scene;deck={};acts=[]
    job=sys.argv[sys.argv.index('--')+1:]
    for label,poses in cutpose.clips().items():
        assert max(abs(v)for p in poses for v in p.err.values())<1.e-6
        name='AN_PS_'+label;action,rows=bake.animate(r,'ICE',(name,poses));acts.append(action)
        diff=0.
        for j in range(0,len(rows),3):
            sc.frame_set(j+1);bpy.context.view_layer.update()
            diff=max(diff,max(np.linalg.norm(rows[j].pos[b.name]-vr(b.head[:]))for b in r.pose.bones))
        assert diff<.00025,(label,diff)
        f=output/(name+'.fbx')
        if not job or label in job or not f.exists():bake.fbx(r,[],f,action)
        deck[label]=dict(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),frames=len(rows),seconds=(len(rows)-1)/30.,
                loop=label=='D17Watch',bone_check_mm=diff*1000.,data=[sample_data(x)for x in rows])
        print('D17 clip',label,len(rows),round(diff*1000.,6),flush=True)
    (WORK/'Data/Interception.json').write_text(json.dumps(deck,indent=1),encoding='utf8')
    bake.switch(r,acts[0]);sc.frame_start=1;sc.frame_end=len(deck['D17Watch']['data']);sc.frame_set(1)
    r.show_in_front=True;r.data.display_type='OCTAHEDRAL'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK/'Art/Cut_Motion.blend'),compress=True)
if __name__=='__main__':bake_special()

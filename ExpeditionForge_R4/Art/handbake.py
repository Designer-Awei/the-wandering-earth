"""Export contact poses as single-node sequences. Cursor in seconds is used by the local game."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animate import *
import handholds as hh
def export():
    r,meshes=bake.load()
    output=WORK/'Art/Animation';sc=bpy.context.scene;deck={};acts=[]
    for label,poses in hh.phases():
        worst=max(abs(v)for a in poses for v in a.err.values())
        assert worst<.00006,(label,worst)
        name='AN_PS_'+label;action,rows=bake.animate(r,'ICE',(name,poses));acts.append(action)
        diff=.0
        def record(p):
            return dict(eye=np.round(BASIS@vr(p.info['eye'])*100,6).tolist(),
                bones={n:np.round(BASIS@p.pos[n]*100,6).tolist()for n in ('hand_l','hand_r','thumb_03_r','thumb_03_l','index_03_l','index_03_r','spine_01','head')})
        for j in range(0,len(rows),2):
            sc.frame_set(j+1);bpy.context.view_layer.update()
            diff=max(diff,max(np.linalg.norm(rows[j].pos[b.name]-vr(b.head[:]))for b in r.pose.bones))
        assert diff<.00025,(diff,label)
        f=output/(name+'.fbx')
        bake.fbx(r,[],f,action)
        deck[label]=dict(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),frames=len(rows),seconds=(len(rows)-1)/30.,
             loop=False,bone_check_mm=diff*1000.,data=[record(p)for p in rows])
        print(name,len(rows),diff,flush=True)
    (WORK/'Data/Ride.json').write_text(json.dumps(deck),encoding='utf8')
    anchors=dict(wheel=hh.DRIVE_REF.tolist(),driver=hh.DRIVE_ORIGIN.tolist(),seat=hh.LIFT_ORIGIN.tolist(),
       grips={n:(BASIS@u*100+hh.LIFT_ORIGIN).tolist() for n,u in hh.ARMPOSTS.items()},
       handle=(BASIS@hh.COR_REST*100).tolist(),press=(BASIS@hh.COR_PRESS*100.).tolist(),brace=(BASIS@hh.COR_BRACE*100.).tolist())
    (WORK/'Data/Touchpoints.json').write_text(json.dumps(anchors),encoding='utf8')
    bake.switch(r,acts[0]);sc.frame_start=1;sc.frame_end=129;sc.frame_set(65)
    r.show_in_front=True;r.data.display_type='OCTAHEDRAL'
    for image in bpy.data.images:
        if image.source=='FILE' and image.users and not image.packed_file and Path(bpy.path.abspath(image.filepath)).is_file():image.pack()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK/'Source/SH_Contact.blend'),compress=True)
if __name__=='__main__':export()

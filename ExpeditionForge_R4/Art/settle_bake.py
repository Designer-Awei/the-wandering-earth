"""Write only the three new 07 body performances, never the shared animation set."""
from pathlib import Path
import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animate import *
from settle_pose import frames
from settle_check import errors
if __name__=='__main__':
    assert bpy.app.background and HOME.name=='B5_Foundry'
    r,_=bake.load()
    dest=WORK/'Art/Animation';dest.mkdir(parents=True,exist_ok=True)
    manifest={}
    for i,label in enumerate(('FDRecline','FDRight','FDBrace'),1):
        poses=frames(i)
        floor=min(a.info['ground']for a in poses)
        worst=max(abs(v)for a in poses for v in a.err.values())
        jump=errors(poses)[0][0]
        assert jump<22,jump
        assert floor>-.25 and worst<.0001,(floor,worst)
        name='AN_PS_'+label
        action,rows=bake.animate(r,'ICE',(name,poses))
        md=0.
        for j in range(0,len(rows),2):
            bpy.context.scene.frame_set(j+1);bpy.context.view_layer.update()
            md=max(md,max(np.linalg.norm(rows[j].pos[b.name]-vr(b.head[:]))for b in r.pose.bones))
        assert md<.00025,(label,md)
        f=dest/(name+'.fbx');bake.fbx(r,[],f,action)
        manifest[label]=dict(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),frames=len(rows),
              seconds=(len(rows)-1)/30.,loop=False,bone_check_mm=md*1000.,min_ground_mm=floor,peak_rotation_deg=jump,data=[sample_data(x)for x in rows])
        print(label,len(rows),round(md*1000,4),floor,flush=True)
    (WORK/'Data/Settles.json').write_text(json.dumps(manifest,indent=1),encoding='utf8')

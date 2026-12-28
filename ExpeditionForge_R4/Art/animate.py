"""Batch export one action per FBX. Source animation work stays in a separate Blender file."""
from pathlib import Path
import sys,time,hashlib
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion import *
import bake_a as bake
import bpy
def rigid(c,M):
    return dict(p=np.round(BASIS@vr(c)*100,7).tolist(),M=np.round(BASIS@vr(M)@BASIS.T,10).tolist())
def sample_data(p):
    d=p.info
    return dict(tool=rigid(d['tool'],d['tool_axis']),pod=rigid(d['pod'],d['pod_axis']),bones={k:np.round(BASIS@p.pos[k]*100.,6).tolist()for k in ['foot_l','foot_r','hand_l','hand_r','head','pelvis','spine_03']})
def main():
    assert bpy.app.background
    dest=WORK/'Art/Animation';dest.mkdir(exist_ok=True,parents=True)
    result={};r,meshes=bake.load()
    actions=[]
    sc=bpy.context.scene
    source=dict(np.load(P/'QA/A_rest.npz'))
    low=source['verts'][:,2]<.185
    export_only=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
    if export_only==['ion']: export_only=[k for k in DUR if k.startswith(('Solo','Short'))]
    for label,n in DUR.items():
        rows=seq(label)
        err=max(abs(v)for p in rows for v in p.err.values())
        assert err<1e-7,(label,err)
        name='AN_PS_'+label
        action,rows=bake.animate(r,'ICE',(name,rows))
        actions.append(action)
        largest=0.
        for j in [0,n//3,n//2,n]:
            sc.frame_set(j+1);bpy.context.view_layer.update()
            largest=max(largest,max(np.linalg.norm(rows[j].pos[b.name]-vr(b.head[:]))for b in r.pose.bones))
        assert largest<.00025,(name,largest)
        f=dest/(name+'.fbx')
        if not export_only or label in export_only or not f.exists():
            bake.fbx(r,[],f,action)
        soles=[float(deform(p,source,low)[:,2].min())*1000 for p in rows]
        assert min(soles)>-.7,(name,min(soles))
        loop=label in PIVOT or label in WEIGHTLESS or any(label.startswith(k)for k in STRIDE)or label in ('Ready','Focus','ShortFocus','Travel','Sprint','Fold','SoloReady','SoloTravel','SoloSprint')
        delta=max(np.linalg.norm(rows[0].pos[k]-rows[-1].pos[k])for k in rows[0].pos)*1000.
        if loop:assert delta<.0001,(name,delta)
        state=dict(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),frames=n+1,seconds=n/30.,stride_cm=rows[0].info.get('stride_cm'),loop=loop,endpoint_delta_mm=delta,ik_residual_mm=1000.*err,bone_check_mm=largest*1000.,
                boot_range_mm=[min(soles),max(soles)],peak_wrist_deg=max(p.info['wrist_bend_'+s]for s in SIDE for p in rows),
                data=[sample_data(p)for p in rows])
        result[label]=state
        print('DONE',name,n+1,round(delta,6),round(largest*1000.,5),flush=True)
    record=WORK/'Data/Actions.json'
    record.write_text(json.dumps(result,indent=1),encoding='utf8')
    bake.switch(r,actions[0]);sc.frame_start=1;sc.frame_end=DUR['Ready']+1;sc.frame_set(1)
    r.show_in_front=True;r.data.display_type='OCTAHEDRAL'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK/'Art/Polar_Motion.blend'),compress=True)
    print('POLAR MOTION OK',len(result),flush=True)
if __name__=='__main__':main()

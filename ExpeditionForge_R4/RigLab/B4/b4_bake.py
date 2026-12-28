"""Produce animation-only SH FBX. Runtime uses explicit sample time from the original RideStage drivers."""
from pathlib import Path
import bpy,sys,os,time
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b4_motion import *
import bake_a as bake
from b4_costume import scrub,FILES
def export(keys):
    scrub()
    rig,meshes=bake.load()
    assert len(rig.data.bones)==70 and set(b.name for b in rig.pose.bones)==set(BONES)
    sc=bpy.context.scene
    for ob in meshes:ob.hide_set(True);ob.hide_render=True
    out=SRC/'Timing.json';meta=read(out)if out.exists()else{}
    for k in keys:
        fn,d,count=TIMING[k];name='AN_SH07A_'+k
        seq=series(k)
        assert len(seq)==count+1
        act,_=bake.animate(rig,'ICE',(name,seq))
        hi=0.
        for i in sorted(set([0,count//5,count//2,4*count//5,count])):
            sc.frame_set(i+1);bpy.context.view_layer.update()
            hi=max(hi,max(np.linalg.norm(seq[i].pos[pb.name]-np.array(pb.head))for pb in rig.pose.bones))
        print('MATRIX',k,'max mm',hi*1000,flush=True)
        assert hi<1.e-5
        path=FILES/(name+'.fbx')
        bake.fbx(rig,[],path,act)
        T=np.array([[a.pos[b]for b in BONES]for a in seq]);U=np.array([[a.orient[b]for b in BONES]for a in seq])
        assert abs(T[:,0]).max()<1.e-7 and abs(U[:,0]-np.eye(3)).max()<1.e-6
        np.savez(SRC/(k+'.npz'),U=U,T=T)
        meta[k]=dict(asset=name,fps=30,steps=count,seconds=count/30.,parameter_range=d,authored_error_mm=hi*1000.,sha256=sha(path))
        save(out,meta)
        print('FBX',k,path.stat().st_size,meta[k]['sha256'],flush=True)
if __name__=='__main__':
    export(sys.argv[sys.argv.index('--')+1:]or list(TIMING))


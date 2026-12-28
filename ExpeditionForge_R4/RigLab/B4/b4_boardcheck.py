"""Read both Board FBX files through Blender and measure all 61×70 local poses."""
import bpy,sys,os,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b4_space import *
def load(p):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ans=bpy.ops.import_scene.fbx(filepath=str(p),use_image_search=False,use_anim=True,anim_offset=1.)
    assert 'FINISHED'in ans
    arm=[x for x in bpy.data.objects if x.type=='ARMATURE'];assert len(arm)==1;arm=arm[0]
    bones=[b.name for b in arm.data.bones]
    meta=dict(bones=bones,parent=[b.parent.name if b.parent else '' for b in arm.data.bones],
        bind=[np.asarray(b.matrix_local).tolist()for b in arm.data.bones],frames=list(arm.animation_data.action.frame_range))
    a,b=map(round,meta['frames']);assert b-a==60
    pose=[]
    for i in range(a,b+1):
        bpy.context.scene.frame_set(i);bpy.context.view_layer.update()
        pose.append([np.asarray(arm.pose.bones[k].matrix_basis)for k in bones])
    return meta,np.asarray(pose)
def check():
    new=Q/'Corrections/Boot';old=Q/'Corrections/Before/Actions';name='FBX/AN_SH07A_Board.fbx'
    a,x=load(old/name);b,y=load(new/name)
    mismatch=[k for k in a if a[k]!=b[k]]
    print('different metadata',mismatch,'bones',len(a['bones']),'frames',a['frames'],flush=True)
    assert not mismatch and len(a['bones'])==70
    delta=np.max(abs(y-x),axis=(2,3))
    bones=np.asarray(a['bones'])[delta.max(0)>1.e-6].tolist()
    frames=np.flatnonzero(delta.max(1)>1.e-6).tolist()
    print('observed',bones,frames,flush=True)
    assert set(bones).issubset({'thigh_l','thigh_twist_01_l','calf_l','calf_twist_01_l','foot_l','ball_l','knee_pt_l','foot_ik_l'})
    assert max(frames)<=33 and min(frames)>=11
    other=np.flatnonzero(~np.isin(a['bones'],bones))
    out=dict(before=sha(old/name),revised=sha(new/name),invariant=a,other_peak=float(delta[:,other].max()),nonzero=bones,frames=frames)
    save(new/'Readback.json',out)
    print('other_peak',out['other_peak'])
if __name__=='__main__':check()

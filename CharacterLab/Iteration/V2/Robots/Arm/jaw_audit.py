"""Read FBX skin + action independently. Compare both gripper sliders in flange space."""
from pathlib import Path
import sys, json, math
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from readback import *
def axischeck():
    src=json.loads((ROOT/'QA'/'bone_pose.json').read_text(encoding='utf8'))['frames']
    source=json.loads((ROOT/'QA'/'motion.json').read_text(encoding='utf8'))['samples']
    riglib.setup()
    s=bpy.context.scene
    s.frame_end=151
    for i,fn in enumerate((SK,AN)):
        before=set(s.objects)
        bpy.ops.import_scene.fbx(filepath=str(ROOT/(fn+'.fbx')),use_anim=bool(i),anim_offset=0.,ignore_leaf_bones=False,use_image_search=False)
        ar=next(o for o in s.objects if o not in before and o.type=='ARMATURE')
        if not i:rig=ar
    riglib.switch(rig,ar.animation_data.action)
    def metrics(m,n):
        t=float(np.linalg.norm((m-n)[:3,3])*1000.)
        a=m[:3,:3];b=n[:3,:3]
        def orient(a):
            u,v,w=np.linalg.svd(a)
            return u@w
        r=orient(a)@orient(b).T
        return [t,float(np.rad2deg(math.acos(np.clip((np.trace(r)-1)*.5,-1.,1.))))]
    def mtx(pb):
        m=np.array(rig.matrix_world@pb.matrix,np.float64)
        m[:3,:3]*=100.
        return m
    result=dict(translation='mm',angle='degree',space='local to Flange, orientation matrices in metres',fbx_frame_offset=0,frames=[])
    for i in range(1,152):
        s.frame_set(i);bpy.context.view_layer.update()
        fb=rig.pose.bones
        reference=src[i-1]['world']
        assert src[i-1]['frame']==i
        f0=np.linalg.inv(np.array(reference['Flange']))
        f1=np.linalg.inv(mtx(fb['Flange']))
        means={}
        pads=[]
        for k in ('Jaw_R','Jaw_L'):
            src_local=f0@np.array(reference[k])
            test_local=f1@mtx(fb[k])
            pads.append((test_local@np.array([.218,0.,-.046,1.]))[:3])
            means[k]=dict(fbx_local=test_local.round(9).tolist(),source_local=src_local.round(9).tolist(),error_mm_deg=metrics(src_local,test_local))
        actual=float(np.linalg.norm(pads[0]-pads[1])*1000.)
        means.update(frame=i,pad_opening_mm=actual,pad_error_mm=abs(actual-source[i-1]['aperture_mm']))
        result['frames'].append(means)
    peak=np.array([m[k]['error_mm_deg'] for m in result['frames'] for k in ('Jaw_R','Jaw_L')]).max(axis=0)
    result['max_mm_deg']=peak.tolist()
    result['pad_error_mm']=max(m['pad_error_mm'] for m in result['frames'])
    print('F53',result['frames'][52],flush=True)
    print('maximum local error',peak,'gap mm',result['pad_error_mm'],flush=True)
    riglib.writejson(ROOT/'QA'/'jaws.json',result)
    assert max(peak)<.02 and result['pad_error_mm']<.02
if __name__=='__main__':axischeck()


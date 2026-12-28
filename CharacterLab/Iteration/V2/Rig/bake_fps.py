"""Author five FPS performance clips on the same cabin skeleton. UI and runtime are separate."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bake_a import *
from fps import game_pose,EVENTS,LENGTH,FPS_ORDER
from segments import ue
from motion_a import Pose,posespec
from mathutils import Matrix,Vector
def packet(p,t):
    return dict(frame=t,error=p.err,pose=p.info,bones={k:xyz(v)for k,v in p.pos.items() if k in ['root','pelvis','head','spine_03','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r','thigh_l','thigh_r','foot_l','foot_r']})
def ue_transform(pt,M):
    B=np.array([[0.,-1.,0.],[-1.,0.,0.],[0.,0.,1.]])
    rot=Matrix(B@np.array(M)@B.T).to_quaternion().normalized()
    return dict(translation_cm=ue(pt),rotation_xyzw=[round(float(d),8)for d in (rot.x,rot.y,rot.z,rot.w)])
def inputs(p,t):
    d=p.info
    return dict(key=t-1,seconds=round((t-1)/30.,8),tool=ue_transform(d['anchor_r'],d['axis_r']),pod=ue_transform(d['anchor_l'],d['axis_l']),visual_variant=d['tool'],pod_variant=d['cell'],
      root_cm=ue(d['root']),camera_eye_cm=ue(d['eye']),camera_target_cm=ue(d['target']),camera_up=(np.array(ue(d['up']))*.01).round(6).tolist(),lens_mm=d['lens_mm'])
def run(clip,commit):
    r,meshes=load()
    fp=first_person(r,meshes)
    for o in fp:o.hide_render=True;o.hide_set(True)
    bp=posespec();z='FPS_'+clip
    action,series=animate(r,'ICE',('AN_'+z,[game_pose(clip,Pose(*bp),t) for t in range(1,LENGTH[clip]+1)]))
    assert max(abs(v) for p in series for v in p.err.values())<1.e-7
    for p in (series[0],series[-1]):
        idle=game_pose('Idle',Pose(*bp),1)
        assert max(np.linalg.norm(idle.pos[k]-v) for k,v in p.pos.items())<1.e-7
        assert max(np.linalg.norm(idle.orient[k]-v) for k,v in p.orient.items())<1.e-7
    blobs=[packet(p,t)for t,p in enumerate(series,1)]
    writejson(P/'QA'/(z+'_bake.json'),blobs)
    if commit:
        f=P/'Exports/Animations/FPS'/(action.name+'.fbx')
        fbx(r,[],f,action)
        writejson(P/'Exports/Controls/FPS'/(action.name+'.json'),dict(clip=action.name,action_index=FPS_ORDER.index(clip),fps=30,keys=len(series),duration=(len(series)-1)/30.,events_1_based=EVENTS[clip],hash=hashlib.sha256(f.read_bytes()).hexdigest(),keys_data=[inputs(p,t) for t,p in enumerate(series,1)]))
    bpy.context.scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(P/'Tests'/(z+'_pose.blend')))
if __name__=='__main__':
    argv=sys.argv[sys.argv.index('--')+1:]
    for z in [k for k in argv if k in FPS_ORDER] or FPS_ORDER:run(z,'export' in argv)


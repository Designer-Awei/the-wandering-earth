"""UE-ready single-clip exports with shared transition frames and COR abort branches.
No change to the full five second reference takes. All values in the curves JSON are centimetres.
"""
import sys, math, json, hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'Rig')]
import bpy
import bake_a as ba
import motion_a as m
def ue(v):
    x,y,z=v
    return [round(float(-100*y),6),round(float(-100*x),6),round(float(100*z),6)]
def handle(p):
    return dict(lever_cm=ue(p['handle']),load=round(p['pressure'],7),release=round(p['free_right'],7),eye_cm=ue(p['eye']))
PLAN={
 'ICE':[(1,'Neutral_To_CW'),(42,'CW_To_Neutral'),(76,'Neutral_To_CCW'),(109,'CCW_To_Neutral')],
 'LFT':[(1,'Load'),(33,'Push'),(54,'Drift'),(89,'Catch'),(103,'Dock')],
 'ORB':[(1,'Push'),(24,'Drift'),(71,'Brake'),(102,'Frame'),(127,'Relax')],
 'COR':[(1,'Unlock'),(34,'Press'),(76,'Hold'),(88,'Release')]
}
def run(z):
    bpy.ops.wm.open_mainfile(filepath=str(root/'Tests'/(z+'_pose.blend')),load_ui=False)
    arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    take=arm.animation_data.action
    dist=root/'Exports/Animations'/z/'Segments'
    dist.mkdir(parents=True,exist_ok=True)
    track=root/'Exports/Controls'/z
    track.mkdir(parents=True,exist_ok=True)
    records=[]
    data=json.loads((root/'QA'/(z+'_bake.json')).read_text())
    def cut(name,act,i,j,pressure=None,seq=None):
        p=dist/(name+'.fbx')
        ba.fbx(arm,[],p,act,i,j)
        obj=dict(clip=name,keys=j-i+1,seconds=round((j-i)/30.,8),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        if pressure is None:
            obj['from_inclusive']=i;obj['to_inclusive']=j
            def at(k):
                return ue(data[k-1]['pose'].get('root',data[k-1]['pose'].get('translation',[0.,0.,0.])))
            obj['first_root_cm']=at(i);obj['last_root_cm']=at(j)
        else:
            obj['release_at_pressure']=pressure
            obj['controls']=[dict(key=t,**handle(p.info))for t,p in enumerate(seq)]
        records.append(obj)
    for (i,label),(j,_) in zip(PLAN[z],PLAN[z][1:]+[(151,'END')]):
        cut(take.name+'_'+label,take,i,j)
    if z=='COR':
        bp=m.posespec()
        for pressure in (0,25,50,75,100):
            name=take.name+'_Abort_%03d'%pressure
            output,series=ba.animate(arm,z,(name,[m.cor(m.Pose(*bp),t+1,cancel=(pressure/100,t)) for t in range(51)]))
            cut(name,output,1,51,pressure/100,series)
    ba.writejson(track/'Segments.json',dict(continuous_source=take.name,rate=30,range_note='1-based inclusive. Omit one coincident key when joining. Root positions are expressed in the same world frame.',segments=records))
if __name__=='__main__':
    for z in sys.argv[sys.argv.index('--')+1:]:run(z)


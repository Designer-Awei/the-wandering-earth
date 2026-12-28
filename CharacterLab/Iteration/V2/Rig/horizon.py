"""Wider second POV. Changes only lens and gaze. Leaves the head, eye origin and controls intact."""
import sys,json,math
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'Rig'))
from fps import FPS_ORDER, RX, RZ, vr, rad, flow
LENS=16.4
def gaze(p,t,act):
    d=vr(p['target'])-vr(p['eye'])
    yaw=math.atan2(d[0],-d[1])
    delta=-11.25
    if act=='Reload':
        delta+=flow(t,[(1,0.),(5,.28),(12,2.32),(19,4.45),(28,5.31),(34,5.16),(45,4.01),(54,1.94),(63,-.19),(73,0.)])
    if act=='Swap':
        delta+=flow(t,[(1,0.),(10,.69),(19,.2),(27,-.35),(36,.11),(43,0.)])
    if act=='Jump':
        delta+=flow(t,[(1,0.),(9,1.36),(16,2.84),(22,.67),(28,-1.),(37,2.91),(45,-.47),(55,0.)])
    if act=='Crouch':
        delta+=flow(t,[(1,0.),(12,.263),(23,2.09),(32,.489),(45,.312),(53,1.63),(62,-.11),(73,0.)])
    return vr(p['eye'])+RZ(yaw)@RX(rad(delta))@RZ(-yaw)@d
def translate(p):return [-p[1]*100.,-p[0]*100.,p[2]*100.]
def export(act):
    k='FPS_'+act
    data=json.loads((P/('QA/'+k+'_bake.json')).read_text(encoding='utf8'))
    camera=json.loads((P/'Exports/Controls/FPS'/('AN_'+k+'.json')).read_text(encoding='utf8'))
    for t,r in enumerate(data,1):
        p=r['pose']
        p['target']=list(gaze(p,t,act));p['lens_mm']=LENS
        entry=camera['keys_data'][t-1]
        entry['camera_target_cm']=translate(p['target']);entry['lens_mm']=LENS
    camera.update(override='Horizon',sensor_width_mm=36.,horizontal_fov_deg=math.degrees(2.*math.atan(18./LENS)))
    for file,content in [
        (P/'QA/Horizon'/(k+'_bake.json'),data),
        (P/'Exports/Controls/FPS/Horizon'/('AN_'+k+'.json'),camera)]:
        file.parent.mkdir(parents=True,exist_ok=True)
        file.write_text(json.dumps(content,indent=1),encoding='utf8')
if __name__=='__main__':
    for a in FPS_ORDER:export(a)


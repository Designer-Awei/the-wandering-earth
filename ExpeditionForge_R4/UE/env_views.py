"""Read only the retained camera data, preserving the shot roll, FOV and handedness."""
import json,math
from pathlib import Path
B=Path(__file__).resolve().parents[1]
ORDER={
'ICE':[('Frontier','冰原远征'),('Driver','驾驶舱'),('Tail','车尾'),('High','冰道'),('Follow','车队'),('ServiceLane','检修车道'),('Range','冰封城市'),('Basin','盆地')],
'LFT':[('Window','舷窗'),('Ready','电梯舱'),('Palm','失重'),('Departure','天梯启程'),('Wedge','轨道索塔'),('Outside','舱外'),('Ascent','上行'),('Bridge','舱桥')],
'ORB':[('Spawn','气闸'),('RailRight','扶栏'),('Coreward','回望'),('Shoulder','舱门'),('HUD','舱外'),('EVA','地球'),('Solar','太阳翼'),('Giant','远方行星')],
'COR':[('Cylinder','竖井'),('Brake','操作台'),('Watch','仪表'),('Crown','向上'),('Column','轴心'),('PolarRim','极地边缘'),('Burn','发动机'),('LowOrbit','低空轨道')]}
# Only supplementary positions, never the map's CameraActors.
# Units are cm in UE world space, angles are roll, pitch, yaw.
SUPPLEMENT={
    ('LFT','Outside'):([-2483.,-2238.,2145.],[-8.1,-37.5,40.8],61.),
    ('LFT','Ascent'):([2056.,-1729.,-1327.],[11.2,39.8,139.6],68.),
    ('LFT','Bridge'):([-252.,267.,318.],[.37,-16.2,-26.7],82.),
    ('ORB','EVA'):([2652.,-1185.,2862.],[-10.6,-22.7,169.],86.),
    ('ORB','Solar'):([589.,-2382.,1530.],[10.8,-24.,52.],78.),
    ('ORB','Giant'):([224.,325.,612.],[-9.,8.,22.],66.)}
def load(k):
    def data(p):return json.loads(p.read_text(encoding='utf-8-sig'))
    raw=data(B/'ENV/TWE_Scenes/Tools/ENV/Data'/('L_'+k+'.views.json'))
    cam={z['label'][5:]:z for z in data(B/'Data'/('Location_'+k+'.json')) if z['cls']=='CameraActor'}
    assert set(cam).issubset(dict(ORDER[k]))
    shots=[]
    for name,label in ORDER[k]:
        mark=raw[name]
        xyz=[i*j for i,j in zip(mark['p'],[100.,-100.,100.])]
        dx,dy,dz=[(t-p)*v for p,t,v in zip(mark['p'],mark['t'],[1.,-1.,1.])]
        euler=[mark.get('roll',0.),math.degrees(math.atan2(dz,math.hypot(dx,dy))),math.degrees(math.atan2(dy,dx))]
        if name in cam:
            assert max(abs(i-j)for i,j in zip(xyz,cam[name]['pos']))<.25
            xyz=cam[name]['pos'];euler=cam[name]['rot']
        if (k,name)in SUPPLEMENT:
            assert name not in cam
            xyz,euler,mark['fov']=SUPPLEMENT[(k,name)]
        shots.append(dict(name=name,caption=label,loc=xyz,rot=euler,fov=float(mark['fov']),camera=name in cam))
    return shots
if __name__=='__main__':
    d={k:load(k)for k in ORDER}
    (B/'Data/SceneCameras.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
    print(len(d),sum(o['camera']for rows in d.values()for o in rows),sum(map(len,d.values())))
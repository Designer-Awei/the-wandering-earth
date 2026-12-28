"""Pose and contact samples collected from a live CharacterMovement simulation."""
from core import *
from ps_clips import animpath,qxyzw
from ps_anim import KEYS
def tf(t):return xyz(t.translation)+qxyzw(t.rotation)
def bones(comp,names):return [tf(comp.get_socket_transform(k,u.RelativeTransformSpace.RTS_WORLD))for k in names]
class Case:
    def __init__(self,r):self.r=r;self.rows=[]
    def prepare(self):
        data=load(animpath('Ready'));m=load(MESH)
        opts=props(u.AnimPoseEvaluationOptions(),optional_skeletal_mesh=m,extract_root_motion=False,incorporate_root_motion_into_pose=True)
        track=u.AnimPoseExtensions.get_anim_pose_at_time(data,0.,opts)
        self.names=[str(n)for n in u.AnimationLibrary.get_animation_track_names(data)]
        self.ready=[tf(track.get_bone_pose(n,u.AnimPoseSpaces.WORLD))for n in self.names]
    def enter(self):
        self.a=self.r.pawn
        self.r.drive()
        self.live=[(get(self.a,i),get(self.a,j),get(self.a,k))for i,j,k in [('Sleeves','Emitter','Cartridge'),('Mesh','Pack','Core')]]
        self.mn=0.
    def frame(self,n,t):
        r=self.r;a=self.a
        row=dict(n=n,p=xyz(a.get_actor_location()),shape=bool(get(a,'IsIon')),view=bool(get(a,'ThirdPerson')),alpha=[get(a,k)for k in KEYS])
        for tag,(mesh,tool,cell) in zip(['fp','body'],self.live):
            row[tag]=dict(b=bones(mesh,self.names),glow=tf(tool.get_world_transform()),cell=tf(cell.get_world_transform()))
        row['kit']={k:tf(get(a,k).get_world_transform())for k in ['Comms','Harness','FlightPack']}
        self.rows.append(row)
        seq=n%545;loops=n//545
        keys=[]
        if 35<=seq<119 or 184<=seq<249 or 453<seq<495:keys.append('Run')
        if 8<=seq<25 or 49<=seq<78 or 212<=seq<261 or 417<=seq<442:keys.append('Pulse')
        if 19<=seq<64 or 102<=seq<142 or 279<=seq<342 or 420<=seq<467:keys.append('Aim')
        if 110<=seq<172 or 304<=seq<412:keys.append('Low')
        events={72:'Reload',159:'Select',205:'Jump',270:'Reload',320:'View',340:'Select',445:'Jump',482:'View',511:'Reset'}
        if seq in events and (not get(a,'InField') or seq!=511):keys.append(events[seq])
        if loops and seq==3:keys.append('Ion')
        a0=1. if 30<=seq<221 else -1. if 248<=seq<399 else 0.
        b0=1. if 87<=seq<160 or 221<=seq<292 else -1. if 398<=seq<501 else 0.
        dx=2.15*math.sin(seq*.067)
        dy=7.13*math.cos(seq*.032)
        r.drive(' '.join(keys),a0,b0,dx,dy)
        if n>=1089:
            f=B/'Data/Live';f.mkdir(exist_ok=True)
            path=f/(TAG+'.json')
            path.write_text(json.dumps(dict(names=self.names,reference=self.ready,pose_keys=KEYS,rows=self.rows),separators=(',',':')),encoding='utf8')
            r.doc.update(trace=str(path),transforms=len(self.rows)*2*(len(self.names)+2),peaks={k:round(max(e['alpha'][i]for e in self.rows),3)for i,k in enumerate(KEYS)})
            return True

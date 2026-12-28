'''Passive post-tick reader. One Measure(w,p,tag,hz) per Traveller life. Call sample() each PIE tick. save() only writes two snapshots inside Q.'''
import json,re
from pathlib import Path
import unreal as u
Q=Path(__file__).resolve().parent
G=u.GameplayStatics
MOTION='/Game/Polar/B4/Characters/SH07A/Motion'
SHAPES=['CabinLap','CabinTilt','CabinBrace']
BODY07='SH07Body';SLEEVE07='SH07Interior';CAP07='SH07Helmet';VEST07='SH07Harness'
HOLD07='SuitFlightSuit SuitArmL SuitArmR SuitGloveL SuitGloveR PressureCoat Helmet07A'.split()
KEYS='Gimbal LiftBar SuitFlightSuit SuitArmL SuitArmR SuitGloveL SuitGloveR SuitInertiaReel SuitTapeL SuitTapeR SuitLatchL SuitLatchR SuitConfirmed PressureCoat Helmet07A'.split()
VARS='RideStage StepTime Reachable Settling Harness LockAge FlightTime Load StandAge ArrivalDoor Tilt LensIndex InSeat LookGain TurnHead NodHead WindowTurn ReadyToRide'.split()
def vec(v):return [round(float(n),6)for n in (v.x,v.y,v.z)]
def rot(r):return [round(float(n),6) for n in (r.pitch,r.yaw,r.roll)]
def tf(a):
    return vec(a.get_actor_location())+rot(a.get_actor_rotation())+vec(a.get_actor_scale3d())
def get(a,k):return a.get_editor_property(k)
def triple(a):return vec(a.translation)+rot(a.rotation.rotator())+vec(a.scale3d)
def loc(c):return triple(c.get_world_transform())
def qtf(t):
    q=t.rotation;v=t.translation
    return [round(float(x),6)for x in (v.x,v.y,v.z,q.x,q.y,q.z,q.w)]
def objkey(a):return a.get_path_name()if a else None
class Sensors:
    def __init__(self,driver):
        self.d=driver;self.p=driver.p;self.pc=driver.pc
        self.parts={k:get(driver.p,k) for k in (BODY07,SLEEVE07,CAP07,VEST07)}
        self.body=self.parts[BODY07];self.lens=self.parts[SLEEVE07]
        self.anim=self.body.get_anim_instance()
        self.views=[get(self.p,k)for k in ('ViewTrailing','ViewUnderslung','ViewDownrange')]
        self.names=[str(self.body.get_bone_name(i))for i in range(self.body.get_num_bones())]
        self.watch='pelvis head hand_l hand_r index_03_l thumb_03_l index_03_r thumb_03_r foot_l foot_r'.split()
        self.state={'bones':self.names,'components':{},'anim':objkey(self.anim),'shots':{},'lenses':[],'issues':[],'ticks':0}
        driver.out['SH07']=self.state
        for key,c in self.parts.items():
            sk=key in (BODY07,SLEEVE07)
            self.state['components'][key]=[c.get_name(),objkey(get(c,'skeletal_mesh_asset')if sk else c.static_mesh),get(c,'cast_shadow'),get(c,'cast_hidden_shadow')]
        self.state['neighbour']=[a.get_name() for a in G.get_all_actors_with_tag(driver.w,'Seat_07B')]
        self.state['passengers']=len(G.get_all_actors_of_class(driver.w,self.p.get_class()))
        assert all(k in self.names for k in self.watch)and self.anim
        opts=u.AnimPoseEvaluationOptions();opts.set_editor_property('optional_skeletal_mesh',get(self.body,'skeletal_mesh_asset'));opts.set_editor_property('extract_root_motion',False)
        clip=u.load_asset(MOTION+'/AN_SH07A_Harness')
        pose=u.AnimPoseExtensions.get_anim_pose_at_time(clip,0.,opts)
        self.state['reference']=[qtf(pose.get_ref_bone_pose(k,u.AnimPoseSpaces.WORLD))for k in self.names]
        self.lastlens=-1
    def problem(self,*note):
        if len(self.state['issues'])<18:self.state['issues'].append([self.state['ticks'],*note])
    def sample(self,r):
        stage=r['RideStage'];i=len(self.d.rows)
        seen=r['LensIndex']!=0
        self.state['ticks']+=1
        if self.lastlens!=r['LensIndex']:
            self.lastlens=r['LensIndex']
            self.state['lenses'].append([i,stage,self.lastlens])
        hidden=[bool(get(c,'hidden_in_game'))for c in self.parts.values()]
        if hidden!=[not seen,seen,not seen,not seen]:self.problem('visibility',hidden,seen)
        old=[k for k in HOLD07 if not r[k][9]]
        if old:self.problem('proxy',old)
        b=self.body;f=self.lens
        r['SH07']={'hidden':hidden,'root':loc(b),'cap':loc(self.parts[CAP07]),'armor':loc(self.parts[VEST07]),
            'drive':[round(float(get(self.anim,k)),6)for k in ('BoardAlpha','BoardT','BeltT','LockT','AirT','BerthT','RiseT','GlideT','Turn','Nod')],
            'speed':vec(self.p.get_velocity()),'views':[tf(a)for a in self.views],
            'blend':[round(float(get(self.p,'SH07'+k)),6)for k in ('Lap','Tilt','Brace','Stow','Walk','Pace')],
            'bodyShape':[round(float(b.get_morph_target(k)),6)for k in SHAPES],
            'projShape':[round(float(f.get_morph_target(k)),6)for k in SHAPES],
            'follow':[vec(f.get_socket_location(k))for k in self.watch],
            'world':[vec(b.get_socket_location(k))for k in self.watch]}
        r['SH07']['body']=[qtf(b.get_socket_transform(k,u.RelativeTransformSpace.RTS_COMPONENT))for k in self.names]

class Measure:
    def __init__(self,w,p,tag,hz):
        assert re.fullmatch(r'[A-Za-z0-9_-]{1,72}',str(tag))
        self.tag='Team_'+str(tag)
        self.p=p;self.w=w;self.pc=G.get_player_controller(w,0);self.cam=G.get_player_camera_manager(w,0)
        self.epoch=G.get_time_seconds(w);self.prev=-1;self.last=-1
        self.out={'sample_hz':hz,'stages':[],'keys':[],'hero':p.get_class().get_path_name(),'world':w.get_path_name()}
        self.rows=[];self.vars=VARS;self.objects={k:get(p,k) for k in KEYS}
        self.hook=Sensors(self)
        self.hook.state['watch']=self.hook.watch
    def sample(self):
        t=G.get_time_seconds(self.w)-self.epoch
        if t<=self.last:return False
        self.last=t
        r={k:get(self.p,k)for k in self.vars}
        s=r['RideStage']
        if self.prev!=s:
            self.stage_start=t;self.prev=s
            self.out['stages'].append([s,len(self.rows),round(t,5),vec(self.p.get_actor_location())])
        age=t-self.stage_start
        r.update(age=round(age,6),t=round(t,6),pawn=tf(self.p),cam=vec(self.cam.get_camera_location())+rot(self.cam.get_camera_rotation())+[round(self.cam.get_fov_angle(),5)])
        for k,a in self.objects.items():
            r[k]=tf(a)+[bool(get(a,'hidden'))]
        if self.hook:self.hook.sample(r)
        self.rows.append(r)
        return True
    def save(self):
        if not self.rows:return None
        self.out.update(frames=len(self.rows),last_stage=self.rows[-1]['RideStage'],last_lens=self.rows[-1]['LensIndex'])
        for d,data in [('Geometry',self.rows),('Reports',{'status':'ok','data':self.out})]:
            target=Q/d/(self.tag+'.json')
            target.parent.mkdir(parents=True,exist_ok=True)
            tmp=target.with_suffix('.tmp')
            tmp.write_text(json.dumps(data,allow_nan=False,separators=(',',':')),encoding='utf8')
            tmp.replace(target)
        return self.tag,len(self.rows),self.hook.state['issues']

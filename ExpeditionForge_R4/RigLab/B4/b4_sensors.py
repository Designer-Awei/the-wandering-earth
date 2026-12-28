"""Read-only post-tick measurements of actual skeletal matrices, wearables and first-person projection."""
from b4_transit import *
from b4_passenger import BODY07,SLEEVE07,CAP07,VEST07,HOLD07
from b4_assets import SHAPES,MOTION
GPU=os.environ['POLAR_GPU']=='1'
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
        self.book={}
        self.shotset=[
            (0,'age',1.74,'Pier'),(0,'age',5.3,'Walk'),
            *[(1,'Settling',k*.01,'Board'+str(k)) for k in (58,71,79,86,91,98)],
            (2,'age',.21,'BeltFree'),(2,'age',.81,'Partial'),(2,'age',1.77,'Unheld'),
            (2,'age',2.94,'Together'),(2,'age',3.51,'Plug'),
            *[(3,'LockAge',k*.01,'Clamp'+str(k))for k in (5,25,46,63,78,92,122,195,270)],
            (3,'age',3.99,'Window'),
            *[(4,'FlightTime',k,'G'+str(round(100*k)))for k in (.64,2.91,5.4,8.2,12.77,13.88,18.21,20.81,23.28,24.4,25.08,32.23,33.75,37.36,41.66)],
            (5,'age',1.66,'Door'),
            *[(6,'StandAge',k*.01,'Rise'+str(k))for k in (19,64,105,119,132,143,164,187,211,235,258,277,315,365,418)],
            (7,'age',.72,'Swim'),(7,'age',1.44,'Brake')]
        self.lastlens=-1
        if 'wide'in ARG:
            self.shotset += [(3,'age',v*.01,'Seat'+str(v))for v in (119,165,222,289,346,386,424,481,536,571,622,668,719,786)]
            self.shotset += [(4,'FlightTime',v*.01,'View'+str(v))for v in (220,310,452,1020,1218,1816,1992,2805,2927,3392,3577)]
            self.shotset += [(5,'age',v*.01,'Hold'+str(v))for v in (104,202,299,396,459,496,553,616,679,706,788,821)]
        if 'window'in ARG:
            self.shotset += [(4,'FlightTime',x*.01,'Near'+str(x))for x in (2420,2588,2644,2682,2710,2756,2816,2858,2888,2918,2936,2952,2996,3024,3058,3094)]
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
        if not GPU or i%8==0:
            r['SH07']['body']=[qtf(b.get_socket_transform(k,u.RelativeTransformSpace.RTS_COMPONENT))for k in self.names]
        if GPU:
            for s,key,value,name in self.shotset:
                if s!=stage or r[key]<value or name in self.book:continue
                fn='B4_'+TAG+('_pre'if self.d.need_reset and not self.d.cycle else '')+'_'+name+'.png'
                K.execute_console_command(self.d.w,'Shot -nosuffix filename='+fn,self.pc)
                self.book[name]=True;self.state['shots'][fn]=[i,stage,key,r[key],r['LensIndex']]
                break
    def release(self):
        self.state['watch']=self.watch
        assert self.state['passengers']==1 and len(self.state['neighbour'])==1


"""Read-only sensor of Traveller and hardware transforms. Only input is the native key commands."""
import os,traceback,time,sys,json
from pathlib import Path
import unreal as u
Q=Path(__file__).resolve().parent
TAG=os.environ['POLAR_TAG'];ARG=os.environ['POLAR_ARG'];HZ=int(os.environ['POLAR_HZ'])
G=u.GameplayStatics
L=u.get_editor_subsystem(u.LevelEditorSubsystem);EDITOR=u.get_editor_subsystem(u.UnrealEditorSubsystem)
K=u.SystemLibrary
MAP=('/Game/Polar/B4' if os.environ['B4_STAGE']=='sh' else '/Game/TWE')+'/Maps/Levels/L_LFT'
KEYS='Gimbal LiftBar SuitFlightSuit SuitArmL SuitArmR SuitGloveL SuitGloveR SuitInertiaReel SuitTapeL SuitTapeR SuitLatchL SuitLatchR SuitConfirmed PressureCoat Helmet07A'.split()
VARS='RideStage StepTime Reachable Settling Harness LockAge FlightTime Load StandAge ArrivalDoor Tilt LensIndex InSeat LookGain TurnHead NodHead WindowTurn ReadyToRide'.split()
def vec(v):return [round(float(n),6)for n in (v.x,v.y,v.z)]
def rot(r):return [round(float(n),6) for n in (r.pitch,r.yaw,r.roll)]
def tf(a):
    return vec(a.get_actor_location())+rot(a.get_actor_rotation())+vec(a.get_actor_scale3d())
def get(a,k):return a.get_editor_property(k)
class Survey:
    def __init__(self,record):
        self.record=record;self.handle=None;self.last=-1;self.state=0;self.rows=[];self.held=set()
        self.error='';self.out={'sample_hz':HZ,'stages':[],'keys':[]};self.start=time.monotonic()
        self.trace=Q/'Geometry'/(TAG+'.json')
        self.hook=None;self.cycle=0;self.need_reset='retry'in ARG
    def status(self,name):self.record(name,self.out,self.error)
    def begin(self):
        assert not L.is_in_play_in_editor()
        if not EDITOR.get_editor_world().get_path_name().startswith(MAP+'.'):
            assert L.load_level(MAP)
        self.status('pending');u.EditorPythonScripting.set_keep_python_script_alive(True)
        self.handle=u.register_slate_post_tick_callback(self.tick);L.editor_request_begin_play()
    def enter(self,w):
        self.w=w;self.pc=G.get_player_controller(w,0);self.p=G.get_player_character(w,0);self.cam=G.get_player_camera_manager(w,0)
        self.out.update(hero=self.p.get_class().get_path_name(),world=w.get_path_name())
        assert 'UEDPIE_'in self.out['world']and 'BP_LFT_Traveller'in self.out['hero'],self.out
        self.vars=[];self.objects={}
        for k in VARS+KEYS:
            try:value=get(self.p,k)
            except Exception as exc:
                self.out.setdefault('absent',{})[k]=str(exc)[-175:];continue
            if k in VARS:self.vars.append(k)
            else:self.objects[k]=value
        self.out.update(keys_found=list(self.objects),vals=self.vars)
        self.status('entered')
        assert len(self.objects)==len(KEYS) and 'RideStage'in self.vars
        if os.environ['B4_STAGE']=='sh':
            import b4_sensors
            self.hook=b4_sensors.Sensors(self)
        self.epoch=G.get_time_seconds(w);self.state=1;self.prev=-1
    def keys(self,desired):
        want=set(desired.split())
        for key in sorted(self.held-want):
            K.execute_console_command(self.w,'Input.-key '+key,self.pc)
        for key in sorted(want-self.held):
            K.execute_console_command(self.w,'Input.+key '+key+' 1',self.pc)
        if want!=self.held:self.out['keys'].append([len(self.rows),desired])
        self.held=want
    def controls(self,r,age,t):
        s=r['RideStage']
        if s==0:
            if r.get('Reachable') and age>.47:return 'E'
            return 'W' if age>(1.83 if os.environ['POLAR_GPU']=='1' else .25) else ''
        if s==2:
            if age<=.29:return ''
            if age<.97:return 'SpaceBar'
            if age<2.02:return ''
            return 'LeftMouseButton' if 'lmb'in ARG else 'SpaceBar'
        if s==3:
            if 'wide'in ARG:
                if age>5.88:return 'Left'
                if 1.12<age<3.55:return 'Right Up'
                if 3.61<age<5.81:return 'Down'
                return ''
            if 2.55<age<2.76:return 'V'
            if 1.6<age<2.35:return 'Right'
        if s==4:
            x=r['FlightTime']
            route=[(2,'C'),(5,'C'),(8,'C'),(12,'V'),(15,'One'),(20,'Two'),(23,'V'),(25,'Three'),(32,'V'),(37,'C'),(41,'V')]
            if self.need_reset and not self.cycle and x>28.55:return 'R'
            if 'window'in ARG:
                route=[(.7,'One'),(5,'C'),(9,'C'),(12.2,'V'),(14.5,'One'),(17.4,'Two'),(22.8,'One'),(25.18,'Two'),(31.5,'Three'),(33.25,'V'),(37.44,'Two')]
            if 'wide'in ARG:
                route=[(4.7,'Three'),(8.16,'C'),(13.5,'One'),(16.08,'V'),(21.,'Three'),(24.35,'Two'),(30.84,'V'),(38.39,'C'),(40.85,'V')]
                if 1.27<x<4.54:return 'Right Down'
                if 8.7<x<12.3:return 'Left Up'
                if 16.52<x<20.35:return 'Down'
                if 31.6<x<35.9:return 'Right'
            for frm,key in route:
                if frm<=x<frm+.19:return key
        if s==5:
            if 'wide'in ARG and age<8.4:
                if 0.27<age<2.3:return 'Right'
                if 2.3<age<4.6:return 'Down'
                if 4.77<age<4.93:return 'One'
                if 5.27<age<5.45:return 'Two'
                if 5.92<age<6.13:return 'Three'
                if 6.63<age<6.8:return 'V'
                if age>6.9:return 'Up'
                return ''
            if r['ArrivalDoor']>=.9999:return 'E'
        if s==7:
            if age<.5:return 'W'
            if age<.84:return 'SpaceBar D'
            if age<1.17:return 'LeftControl A'
            if age<1.52:return 'F'
        return ''
    def sample(self,t):
        r={k:get(self.p,k)for k in self.vars}
        s=r['RideStage']
        if self.prev!=s:
            self.stage_start=t;self.prev=s
            self.out['stages'].append([s,len(self.rows),round(t,5),vec(self.p.get_actor_location())])
            self.status('running')
        age=t-self.stage_start
        r.update(age=round(age,6),t=round(t,6),pawn=tf(self.p),cam=vec(self.cam.get_camera_location())+rot(self.cam.get_camera_rotation())+[round(self.cam.get_fov_angle(),5)])
        for k,a in self.objects.items():
            r[k]=tf(a)+[bool(get(a,'hidden'))]
        if self.hook:self.hook.sample(r)
        self.rows.append(r)
        self.keys(self.controls(r,age,t))
        assert t<113 and age<([12,4,7,15,71,14,9,4][s]),(s,t,age,r['pawn'],r['cam'],r.get('FlightTime'))
        if s==7 and age>=2.0 or 'seat'in ARG and s==3 and age>2.6:self.close()
    def tick(self,dt):
        try:
            assert time.monotonic()-self.start<(878 if os.environ['POLAR_GPU']=='1'else 369)
            if self.state==0:
                if L.is_in_play_in_editor()and EDITOR.get_game_world():self.enter(EDITOR.get_game_world())
            elif self.state==1:
                if self.need_reset and not self.cycle and 'R' in self.held:
                    w=EDITOR.get_game_world()
                    if not w:return
                    p=G.get_player_character(w,0)
                    if not p:return
                    if p!=self.p:
                        saved=self.out
                        saved.update(frames=len(self.rows),last_stage=self.rows[-1]['RideStage'],last_lens=self.rows[-1]['LensIndex'])
                        self.cycle=1;self.rows=[];self.last=-1
                        self.out=dict(sample_hz=HZ,stages=[],keys=[],before_reset=saved,cycle=self.cycle)
                        self.enter(w);self.keys('')
                t=G.get_time_seconds(self.w)-self.epoch
                if t-self.last>1.e-6:
                    self.last=t;self.sample(t)
            elif not L.is_in_play_in_editor():self.release()
        except Exception:
            if not self.error:self.error=traceback.format_exc()
            if self.state==2:self.release()
            else:self.close()
    def close(self):
        self.state=2
        if self.held:self.keys('')
        self.status('closing')
        if L.is_in_play_in_editor():L.editor_request_end_play()
    def release(self):
        if self.handle:u.unregister_slate_post_tick_callback(self.handle);self.handle=None
        try:
            if self.need_reset:assert self.cycle==1,'R did not reload the map'
            if self.rows:
                self.trace.write_text(json.dumps(self.rows,allow_nan=False,separators=(',',':'))+'\n','utf8')
                self.out.update(frames=len(self.rows),trace=self.trace.name,end=self.rows[-1]['t'])
            if self.hook:self.hook.release()
        except Exception:self.error+=traceback.format_exc()
        self.status('failed'if self.error else'ok')
        u.EditorPythonScripting.set_keep_python_script_alive(False)
def start(record):
    global driver
    driver=Survey(record)
    try:driver.begin()
    except Exception:
        driver.error=traceback.format_exc();driver.release();raise


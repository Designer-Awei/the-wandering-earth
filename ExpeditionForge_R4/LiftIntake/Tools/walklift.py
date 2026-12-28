from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(os.environ['LIFT_ROOT'])/'Tools'))
sys.dont_write_bytecode=True
from elevlib import *
"""Exercise a full crossing using the native PlayerController and in-world keys only.
Does not set test vars, move the pawn, fire gameplay events, issue travel commands or seek a sequence.
Screens are sparse QA evidence. No video, loopback audio or Windows keyboard events.
"""
from collections import Counter
import re,math
KEYS=frozenset('W A S D E V C One Two Three SpaceBar LeftControl F LeftMouseButton MouseX MouseY Left Right Up Down R F1 Escape P End BackSpace LeftBracket RightBracket H F2 F8 F9 F10 Equals Hyphen Add Subtract Home L'.split())
STATIONS=(13.88,23.26,33.72)
TAGS=('Seat_07A Bar_07A Seat_07B Entry_-1 Entry_1 Airlock LoosePetal WindowRose Trailing Underslung Downrange ENV_Ascent Helmet07A '
        'FlightSuit ArmL ArmR GloveL GloveR PressureCoat InertiaReel LatchL LatchR TapeL TapeR Confirmed').split()
def ref(a):return a.get_name()if a else None
def vector(a):return [round(q,3)for q in xyz(a)]
def loc(a):return vector(a.get_actor_location())
def compact(a):
    try:return round(float(a),5)
    except Exception:return str(a)
def keyevent(c,w,key,down):
    assert key in KEYS,key
    cmd='Input.+key '+key+' '+str(down)if down else 'Input.-key '+key
    u.SystemLibrary.execute_console_command(w,cmd,c)
def write_frame(w,c,s):
    path=L/'Views'/NAME/(s+'.png')
    u.SystemLibrary.execute_console_command(w,'Shot -nosuffix filename="'+path.as_posix()+'"',c)
class Lift:
    def __init__(self):
        self.t0=time.monotonic();self.cpstart=0.
        self.up=-1;self.state=0;self.n=-1;self.call=None
        self.k={};self.inputs=[];self.events=[];self.rows=[];self.changes=[];self.fired=set()
        self.plan=set(re.split('[,_ ]+',ARGS));self.screens={};self.error='';self.stat=-1;self.assertions={}
        self.scratch={}
        self.data=dict(status='open',name=NAME,site=SITE,project=str(PROJ),engine=u.SystemLibrary.get_engine_version(),
            fps=HZ,gpu=GPU,options=ARGS,inputs=self.inputs,phases=self.events,transitions=self.changes,images=self.screens,
            assertions=self.assertions,columns='n time real phase x y z h flight door view yaw pitch load tilt alert worldTime paused camera camRpy seat bar roll movement actorCollision prompt'.split())
        self.take=False
    def flag(self,key,b):
        self.assertions[key]=bool(b)
    def report(self,stage):
        self.data.update(status=stage,wall=round(time.monotonic()-self.t0,3),frame=self.n,error=self.error)
        if self.n>=0:self.data['latest']=self.rows[-1]if self.rows else []
        dump(OUT,self.data)
        self.cpstart=time.monotonic()
    def boot(self):
        self.report('loading')
        tgt=LFT if SITE=='source'or 'legacy'in self.plan else DEST
        assert not LEVEL.is_in_play_in_editor()
        if not path(EDITOR.get_editor_world()).startswith(tgt+'.'):assert LEVEL.load_level(tgt)
        assert path(EDITOR.get_editor_world()).startswith(tgt+'.')
        self.data['level']=tgt
        if GPU:(L/'Views'/NAME).mkdir(parents=True,exist_ok=True)
        self.report('loaded')
        u.EditorPythonScripting.set_keep_python_script_alive(True)
        self.call=u.register_slate_post_tick_callback(self.tick)
        LEVEL.editor_request_begin_play()
    def enter(self,w):
        self.w=w;self.p=G.get_player_pawn(w,0);self.c=G.get_player_controller(w,0);self.cam=G.get_player_camera_manager(w,0)
        self.initial=time.monotonic();self.world_start=G.get_time_seconds(w)
        self.data.update(mode=cl0(G.get_game_mode(w)),pawn=cl0(self.p),hud=cl0(self.c.get_hud()),controller=cl0(self.c),
            spawn=loc(self.p),startAngle=rpy(self.c.get_control_rotation()),window=list(self.c.get_viewport_size()))
        assert self.p and 'LFT_Traveller'in cl0(self.p),cl0(self.p)
        self.obj={s:list(G.get_all_actors_with_tag(w,s)) for s in TAGS}
        self.data['actors']={k:[ref(a)for a in v] for k,v in self.obj.items()}
        self.data['actorsMissing']={k:len(v) for k,v in self.obj.items() if len(v)!=1}
        self.g= get(self.p,'Gimbal');self.b=get(self.p,'LiftBar')
        self.seq=get(self.p,'TripPlayer')
        self.data['playrate']=self.seq.get_play_rate()
        self.data['sequenceBindings']=[]
        try:
            sq=self.obj['ENV_Ascent'][0].get_sequence()
            for binding in sq.get_bindings():
                try:
                    objid=sq.get_binding_id(binding)
                    objs=self.seq.get_bound_objects(objid)
                    self.data['sequenceBindings'].append([binding.get_id().export_text(),str(binding.get_name()),[ref(v)for v in objs]])
                except Exception as why:
                    self.data['bindingError']=str(why)
                    self.data['bindingAPI']=[q for q in dir(sq)if 'bind'in q]
                    break
        except Exception as why:self.data['bindingError']=str(why)
        bp=self.data['sequenceBindings']
        self.flag('LiveBindings',len(bp)==len({v[0]for v in bp})==len(sq.get_bindings())>0 and all(q[2]and all(q[2])for q in bp))
        self.data['startPlaying']=self.seq.is_playing()
        self.data['possessed']=cl0(G.get_player_pawn(w,0))
        self.data['sequenceActors']=len(G.get_all_actors_of_class(w,u.LevelSequenceActor))
        self.flag('Ready',get(self.p,'ReadyToRide'))
        self.flag('Binding',self.data['sequenceActors']==1 and len(self.obj['ENV_Ascent'])==1 and get(self.p,'Gimbal')==self.obj['Seat_07A'][0])
        self.flag('Player',self.p.get_controller()==self.c)
        self.flag('Sequence_idle',not self.seq.is_playing() and abs(self.data['playrate']-.76)<.0001)
        self.flag('Spawn',abs(loc(self.p)[0]+1152.)<4.)
        if GPU:u.SystemLibrary.execute_console_command(w,'DisableAllScreenMessages',self.c)
        if MIX:
            self.bus=u.AudioMixerLibrary
            mode=str(self.bus.get_audio_device_render_mode(w))
            assert 'DETERMINISTIC'in mode.upper(),mode
            self.wave=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'BouncedWavFiles/B4'/('ST_'+NAME+'.wav')
            self.wave.parent.mkdir(exist_ok=True,parents=True)
            self.data.update(recordMode=mode,soundPath=str(self.wave))
            self.bus.start_recording_output(w,153.)
            self.take=True
        self.state=1
        self.report('ready')
    def frame(self):
        w=self.w;p=self.p;v=lambda k:get(p,k)
        self.n+=1;n=self.n;sec=n/HZ
        pos=loc(p);x,y,z=pos
        phase=v('RideStage');h=v('Harness');f=v('FlightTime');door=v('ArrivalDoor');lens=v('LensIndex')
        self.campos=vector(self.cam.get_camera_location());self.camrot=rpy(self.cam.get_camera_rotation())
        self.time=G.get_time_seconds(w)-self.world_start
        if phase!=self.up:
            self.up=phase;self.begin=n
            self.events.append([n,round(sec,4),phase,round(f,5),round(door,5),pos,lens,round(self.time,4)])
            stamp('Stage %d f %.3f h %.2f door %.3f frame %d'%(phase,f,h,door,n))
        state=[phase,lens,v('InCabin'),v('PassedCloud'),v('Approaching'),v('Equalized'),v('ReleasedChair'),v('LeftChair'),v('Checked'),v('AskedWindow'),v('Prompt')]
        if not self.changes or self.changes[-1][3:]!=state:self.changes.append([n,round(sec,5),round(f,5),*state])
        age=(n-self.begin)/HZ
        prev=self.rows[-1] if self.rows else None
        frame=[n,round(sec,5),round(time.monotonic()-self.initial,6),phase,*pos,compact(h),compact(f),compact(door),lens,compact(v('TurnHead')),compact(v('NodHead')),compact(v('Load')),compact(v('Tilt')),compact(v('Attention')),round(self.time,5),bool(G.is_game_paused(w)),self.campos,self.camrot,
            rpy(self.g.get_actor_rotation()),rpy(self.b.get_actor_rotation()),compact(v('LookGain')),str(p.character_movement.movement_mode),p.get_actor_enable_collision(),v('Prompt')]
        self.rows.append(frame)
        if SITE=='game':
            if n%6==0:
                po=loc(self.obj['LoosePetal'][0]);rose=loc(self.obj['WindowRose'][0])
                vals=[n,phase,compact(f),lens,po,rose,round(math.dist(po,rose),3)]
                self.data.setdefault('petal',[]).append(vals)
                body=get(p,'SH07Body')
                self.data.setdefault('costume',[]).append([n,phase,lens,cl0(body.get_anim_instance()),
                    path(body.get_skeletal_mesh_asset()),get(body,'hidden_in_game'),get(get(p,'SH07Interior'),'hidden_in_game'),
                    get(self.obj['FlightSuit'][0],'hidden'),v('SH07Fitted')])
                if phase==7:
                    self.data['arrival']=dict(gate=v('B4Inside'),ticket=v('B4Ticket'),run=v('B4Run'),distance=v('B4Distance'),transfers=v('B4Transfers'),airlock=loc(self.obj['Airlock'][0]))

        keys={}
        def hold(s,a=1):keys[s]=a
        def sp(key):return key in self.plan
        def hit(code,flag,key):
            if code in self.fired or not flag:return False
            self.fired.add(code);hold(key);return True
        def shot(s,cond):
            if not GPU or not cond or s in self.screens or self.screens and n-max(self.screens.values())<2:return
            self.screens[s]=n
            write_frame(w,self.c,s)
        if sp('axes')and float(self.time)<.84:
            no=round(self.time*HZ)
            if no==0:keys={}
            if 3<=no<=4:
                hold('MouseX',4.);hold('MouseY',2.)
            if 10<=no<=11:
                hold('MouseX',-4.);hold('MouseY',-2.)
            self.data.setdefault('axisTrace',[]).append([n,v('EyeYaw'),v('EyePitch'),v('PanX'),v('PanY'),v('LookGain'),*self.c.get_input_mouse_delta()])
        if n==56:self.flag('FarE',phase==0 and not v('Reachable'))
        if phase==0:
            shot('01_Gantry',age>.47)
            hit('far',age>.319,'E')
            if x<-23. and age>.97 and (not sp('axes') or self.time>.95):hold('W')
            if x>-238.:shot('02_Aisle',True)
            if v('Reachable') and x>=(-62. if SITE=='game' else -48.) and n%7==1:hold('E')
        elif phase==1:
            shot('03_Turn',age>.61);shot('04_Seat',age>1.637)
            if age>1.046:hold('SpaceBar')
        elif phase==2:
            if age<.411:hold('SpaceBar')
            elif .50<age<.57:self.flag('NoBleed',h<.016)
            if .953<age<1.668:hold('SpaceBar')
            if age>2.951:hold('LeftMouseButton'if sp('mouse')else'SpaceBar')
            shot('05_Lap',age>.69);shot('06_Half',h>.31);shot('07_Recoil',age>2.557);shot('08_Coupling',h>.834)
        elif phase==3:
            shot('09_Latched',age>.33);shot('10_Companion',age>2.45)
            if 2.85<age<3.18:self.flag('WaitWindow',not self.seq.is_playing()and f<.001)
            if sp('manual'):
                if age>3.18 and not v('FacingOut'):hold('Left')
            else:hit('pan',age>3.19,'V')
        elif phase==4:
            shot('11_Release',f>.275)
            if SITE=='game':
                for i,t in enumerate([27.66,28.96,30.,31.25,32.08,35.6,38.65,40.5]):shot('12_Blossom_%02d'%i,f>t)
            if not sp('cabin'):
                for i,(t,key)in enumerate([(1.34,'One'),(3.75,'Two'),(5.8,'Three'),(7.9,'V'),(10.88,'C'),(13.02,'C'),(15.42,'C'),(17.71,'C'),(20.122,'Two'),(23.81,'V'),(26.12,'Two')if sp('visor')else (25.35,'Three'),(30.96,'V')if sp('visor')else (27.08,'V'),(32.349,'One'),(35.27,'Two'),(38.1,'V')]):
                    hit('lens'+str(i),f>=t,key)
            for i,vv in enumerate((1.,2.6,4.36,6.5,9.3,11.55,13.86,14.38,16.4,19.55,21.66,23.25,24.37,25.62,26.45,28.55,30.31,33.73,35.94,37.6,39.56,41.82)):
                shot('12_%02d_Fly'%i,f>=vv)
            if sp('visor'):
                for t in [27.44,28.37,28.99,29.36,29.89,30.18,30.53,31.58]:
                    shot('12_V%s'%str(t).replace('.','_'),f>t)
            hit('early',f>36.92,'E')
        elif phase==5:
            hit('closed',age>.42,'E');hit('partial',door>.512,'E')
            if age>3.31 and door<.9999:self.flag('ClosedEntry',True)
            hit('out',age>4.312 and door>=.9999,'E')
            if not sp('cabin'):hit('cycle_dock',age>1.748,'C')
            shot('13_Approach',age>.55);shot('14_Open',door>.9998)
        elif phase==6:
            shot('15_Lift',age>.57);shot('16_Release',age>1.55);shot('17_Stand',age>2.39)
        elif phase==7:
            shot('18_Drift',age>.211)
            if .292<age<.51:hold('SpaceBar')
            if .63<age<1.11:hold('LeftControl')
            if 1.18<age<1.47:hold('F')
            if age>1.73:hold('W')
            shot('19_Sill',x<-356.);shot('20_Frame',x<-540.);shot('21_Tube',x<-771.)
        if sp('c3') and phase in (4,5):
            if 'C'in keys:self.c3=n
            if n-getattr(self,'c3',-7)<4:hold('C')
        final=bool(phase==7 and (x<-890. or age>11.))
        if hasattr(self,'exercise'):final=self.exercise(phase,age,n,keys,shot,final)
        if final:keys={}
        for k in self.k.keys()-keys.keys():
            keyevent(self.c,w,k,False);self.inputs.append([n,k,0])
        for k,t in keys.items():
            if self.k.get(k)!=t:keyevent(self.c,w,k,t);self.inputs.append([n,k,t])
        self.k=keys
        if time.monotonic()-self.cpstart>6.:self.report('playing')
        if age>(76. if phase==4 else 26. if phase==7 and sp('linger') else 18.)or sec>143.:raise RuntimeError('No progress '+str(frame))
        if final:self.end()

    def validate(self):
        if SITE=='game':
            petals=self.data['petal']
            self.flag('Rose',petals[0][-1]<.01 and max(v[-1]for v in petals if v[1]==4)>5.)
            self.flag('PetalContinues',math.dist(petals[-1][4],next(v[4] for v in petals if v[1]==5))>4.)
            self.flag('GateNoTicket',self.data['arrival']['gate'] and not self.data['arrival']['ticket'] and self.data['arrival']['transfers']==0)
            self.flag('Costume',any('ABP_SH07A' in str(x[3]) and x[-1]for x in self.data['costume']))
        rows=self.rows
        sequence=[v[2]for v in self.events]
        self.flag('Order',sequence==list(range(8)))
        groups={k:[row for row in rows if row[3]==k]for k in range(8)}
        if not all(groups.values()):return
        self.flag('Settle',1.86<=len(groups[1])/HZ<=2.02)
        self.flag('Rewind',max(r[7]for r in groups[2]if r[0]-groups[2][0][0]<2*HZ)>.27 and min(r[7]for r in groups[2] if r[0]-groups[2][0][0]>2*HZ)<.05)
        self.flag('SeatClamp',min(r[7]for r in groups[3]+groups[4]+groups[5])>.995)
        self.flag('ReadyV',len(groups[3])>HZ*3.18)
        self.flag('Lens',set(r[10]for r in groups[4])==({0} if 'cabin'in self.plan else {0,1,2,3}))
        if 'visor'in self.plan:
            subset=[row for row in groups[4] if 26.63<row[8]<30.76]
            self.flag('Visor',len(subset)>HZ*4.5 and all(row[10]==2 for row in subset))
            self.flag('VisorReturn',all(row[10]==0 for row in groups[4] if 31.15<row[8]<32.22))
        self.flag('Land',41.95<=groups[5][0][8]<42.175)
        self.flag('Release',min(r[9]for r in groups[6])>=.9999)
        self.flag('FirstPerson',max(r[10]for r in groups[7])==0)
        self.flag('Flying',all('FLYING'in r[23].upper()and r[24]for r in groups[7]))
        self.flag('Sill',min(r[4]for r in groups[7])<-712.)
        marks={}
        for k in STATIONS:
            v=next(r for r in groups[4]if r[8]>=k)
            marks[str(k)]=dict(frame=v[0],time=v[1],real_seconds=round(v[16]-groups[4][0][16],5),expected=round(k/.76,5),lens=v[10])
            self.flag('Station'+str(k),abs(marks[str(k)]['real_seconds']-k/.76)<.24)
        self.data['boost']=marks
        seq=[r[8]for r in groups[4]]
        self.flag('NoRestart',all(b>=a-1.e-4 for a,b in zip(seq,seq[1:])))
        self.flag('RealPlayer',self.p==G.get_player_pawn(self.w,0))
        self.data.update(length=len(rows)/HZ,stepLengths=[len(groups[i])/HZ for i in range(8)])
        self.data.update(passed=all(self.assertions.values()),failed=[k for k,b in self.assertions.items() if not b])
    def end(self):
        self.state=2;self.wait=time.monotonic()
        if self.take:
            self.bus.stop_recording_output(self.w,u.AudioRecordingExportType.WAV_FILE,'ST_'+NAME,'B4')
        if not self.error:self.validate()
        dump(L/(NAME+'_frames.json'),self.rows)
        self.report('closing')
    def settle(self):
        if self.take:
            assert time.monotonic()-self.wait<35.,'Audio timeout'
            if not self.wave.exists():return
            try:
                with self.wave.open('rb')as h:fmt=h.read(44)
            except PermissionError:return
            if len(fmt)!=44 or self.wave.stat().st_size!=int.from_bytes(fmt[4:8],'little')+8:return
            self.data['samples']=int.from_bytes(fmt[40:44],'little')//4
            self.data['secondsRecorded']=self.data['samples']/48000
        self.state=3
        if LEVEL.is_in_play_in_editor():LEVEL.editor_request_end_play()
    def tick(self,dt):
        try:
            assert time.monotonic()-self.t0<920.
            if self.state==0:
                if LEVEL.is_in_play_in_editor()and EDITOR.get_game_world():self.enter(EDITOR.get_game_world())
            elif self.state==1:self.frame()
            elif self.state==2:self.settle()
            elif not LEVEL.is_in_play_in_editor():self.release()
        except Exception:
            if not self.error:self.error=traceback.format_exc();stamp(self.error[-440:])
            if self.state<2:self.end()
            elif self.state==2:
                self.state=3
                if LEVEL.is_in_play_in_editor():LEVEL.editor_request_end_play()
            else:self.release()
    def release(self):
        if self.call:u.unregister_slate_post_tick_callback(self.call);self.call=None
        self.report('failed' if self.error else 'ok')
        stamp('assertions '+str(self.data.get('failed')))
        u.EditorPythonScripting.set_keep_python_script_alive(False)
if os.environ['POLAR_ACTION']=='walklift':
    session=Lift()
    try:session.boot()
    except Exception:
        session.error=traceback.format_exc();session.release();raise

"""Launch a real PIE world from disk, drive only its spawned pilot, never edit the saved map."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.dont_write_bytecode=True
from core import *
import importlib
G=u.GameplayStatics
def setlive(a,k,v):
    a.set_editor_property(k,v,notify_mode=u.PropertyAccessChangeNotifyMode.NEVER)
class Session:
    def __init__(self):
        self.hand=None;self.state=0;self.t0=time.monotonic();self.world=None;self.last=-1
        self.frame=-1;self.doc={'engine':u.SystemLibrary.get_engine_version(),'fixed_hz':HZ,'gpu':GPU,'test':ACTION,'arg':ARG,'project':str(E)}
        self.sessionAV=None
        self.last_diagnostic=self.t0;self.log=[];self.exc='';self.beginclock=None;self.test=None
    def report(self,status):
        dump(OUT,dict(status=status,data=self.doc,exc=self.exc,elapsed_s=time.monotonic()-self.t0))
    def begin(self):
        self.report('open')
        assert not LEVEL.is_in_play_in_editor()
        if not EDITOR.get_editor_world().get_path_name().startswith(MAP+'.'):
            assert LEVEL.load_level(MAP)
        self.gate=cl(TARGET)
        if ARG!='keys' and ACTION not in ('front','detour','starlane','rvlook','bastion','bguard','bsperformance','bsocean','motorview','telescope','sidearm','wingpass','broadside','groundpass','storm','galleryview','hatchrun','armor','soundcheck','bchoice','apogee','drill'):
            from pilot import P
            b=load(HERO)
            for k,v in P.items():
                if v[2]=='02   Controls'or k in 'HoldBrake HoldRise HoldUse GoRoll PressUse PressResetRoll PressNext'.split():BL.set_blueprint_variable_instance_editable(b,k,True)
            build(b)
        self.test=importlib.import_module('qa_'+ACTION).Case(self)
        if hasattr(self.test,'prepare'):self.test.prepare()
        self.report('pending')
        u.EditorPythonScripting.set_keep_python_script_alive(True)
        self.hand=u.register_slate_post_tick_callback(self.tick)
        LEVEL.editor_request_begin_play()
    def enter(self,w):
        self.world=w;self.pawn=G.get_player_character(w,0);self.pc=G.get_player_controller(w,0);self.cam=G.get_player_camera_manager(w,0)
        assert self.pawn,w
        self.doc.update(world=w.get_path_name(),hero=self.pawn.get_class().get_path_name(),camera=self.cam.get_class().get_path_name(),play=self.pc.get_class().get_path_name(),gates=len(G.get_all_actors_of_class(w,self.gate)))
        assert 'UEDPIE_'in self.doc['world'] and self.doc['hero'].startswith(HERO+'.') and self.doc['gates']==(8 if MAP.endswith('Station07')else 0)
        self.state=1;self.beginclock=G.get_time_seconds(w)
        self.test.enter()
        if os.environ.get('R4_SOUND_MIX')=='1' or os.environ.get('R4_VIDEO')=='1':
            import qa_audiopass
            self.sessionAV=qa_audiopass.Take(self)
        self.report('entered')
    def do(self,**kw):
        for k,v in kw.items():
            if get(self.pawn,k)!=v:setlive(self.pawn,k,v)
    def drive(self,keys='',forward=0.,right=0.,dx=0.,dy=0.):
        controls=keys.split()
        values=dict(GoForward=float(forward),GoRight=float(right),MouseDX=float(dx),MouseDY=float(dy),UseFrameInput=True)
        for name in 'Run Low Aim Pulse Orbit Brake Rise Use'.split():values['Hold'+name]=name in controls
        values['GoRoll']=0.
        values['PressUse']='Tap'in controls
        values['PressNext']='Next'in controls
        values['PressResetRoll']='Level'in controls
        for name in 'Jump View Reload Select Lux Ion Reset Hint Trial Inspect Clean Low ResetLook Faster Slower Side Pulse Rig'.split():
            values['Press'+name]=('p'+name in controls)if name in ('Low','Pulse')else name in controls
        self.do(**values)
    def tick(self,dt):
        try:
            assert time.monotonic()-self.t0<(1140 if GPU else 370)
            if self.state==0:
                if LEVEL.is_in_play_in_editor() and EDITOR.get_game_world():self.enter(EDITOR.get_game_world())
            elif self.state==1:
                t=G.get_time_seconds(self.world)-self.beginclock
                if time.monotonic()-self.last_diagnostic>6.:
                    self.last_diagnostic=time.monotonic()
                    self.doc.update(game_clock=t,pause=G.is_game_paused(self.world),now=xyz(self.pawn.get_actor_location()))
                    self.report('running')
                if t>self.last+1.e-6:
                    self.last=t;self.frame+=1;self.doc.update(frames=self.frame+1,seconds=t)
                    final=self.test.frame(self.frame,t)
                    if self.sessionAV:self.sessionAV.next(self.frame,t)
                    if final:self.close()
            elif not LEVEL.is_in_play_in_editor():
                if not self.sessionAV or self.sessionAV.settled():self.release()
        except Exception:
            if not self.exc:self.exc=traceback.format_exc();log(self.exc[-800:])
            if self.state==2:self.release()
            else:self.close()
    def close(self):
        self.state=2
        if self.sessionAV:self.sessionAV.end()
        if self.test and hasattr(self.test,'close'):self.test.close()
        self.report('closing')
        if LEVEL.is_in_play_in_editor():LEVEL.editor_request_end_play()
    def release(self):
        if self.hand:u.unregister_slate_post_tick_callback(self.hand);self.hand=None
        try:
            if self.test and hasattr(self.test,'destroy'):self.test.destroy()
        except Exception:self.exc+=traceback.format_exc()
        self.report('failed' if self.exc else 'ok')
        u.EditorPythonScripting.set_keep_python_script_alive(False)
run_session=Session()
try:run_session.begin()
except Exception:
    run_session.exc=traceback.format_exc();run_session.release();raise

"""Open the actual level in PIE. Read native state and optionally collect stills.
Run in an independent UE editor process. No saved edits or player automation.
"""
from pathlib import Path
import unreal as u
import os
import sys
import traceback
import json
import time
import math
import statistics
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ue_assets import CACHE,BASE,load,MAT
import lift_path
sub=u.get_editor_subsystem(u.UnrealEditorSubsystem)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
game=u.GameplayStatics
out=Path(os.getenv('TWE_OUT',BASE/'Captures'/'ENV'/'Play'))
out.mkdir(exist_ok=True,parents=True)
width=int(os.getenv('TWE_WIDTH','1920'))
report={}
def xyz(v):return [round(v.x,3),round(v.y,3),round(v.z,3)]
def heading(v):return [round(v.pitch,3),round(v.yaw,3),round(v.roll,3)]
def speak(*args):u.log('TWE_PLAY '+' '.join(map(str,args)))
def query(a):
    q=a.get_current_time()
    return (q.time.frame_number.value+q.time.sub_frame)*q.rate.denominator/q.rate.numerator
def console(world,cmd):
    u.SystemLibrary.execute_console_command(world,cmd)
def sample(t,world,cam,craft,mpc):
    c=craft.sequence_player
    return dict(time=round(t,5),camera=xyz(cam.get_camera_location()),rot=heading(cam.get_camera_rotation()),
                running=c.is_playing(),timeline=round(query(c),5),
                fields={k:round(u.MaterialLibrary.get_scalar_parameter_value(world,mpc,k),6)
                        for k in ('Flight','Height','Climb','Travel','Glide','ThroughCloud','Released','Fault','Collar')})
def run_one(scene):
    if not level.load_level('/Game/TWE/Maps/Levels/L_'+scene):
        raise RuntimeError('Missing map '+scene)
    v=sub.get_level_viewport_camera_info()
    speak('editor',scene,xyz(v[0]),heading(v[1]))
    level.editor_set_game_view(True)
    u.AutomationLibrary.finish_loading_before_screenshot()
    for _ in range(15):yield
    if scene=='LFT':mpc=load(MAT+'/MPC_LFT_Altitude')
    level.editor_request_begin_play()
    for _ in range(320):
        yield
        world=sub.get_game_world()
        if world and game.get_player_controller(world,0):break
    else:raise RuntimeError('PIE failed to create local player')
    pc=game.get_player_controller(world,0)
    pawn=game.get_player_pawn(world,0)
    cam=game.get_player_camera_manager(world,0)
    if not pawn or not cam:raise RuntimeError('Local player is missing')
    for cmd in ('r.ScreenPercentage 100','r.VSync 0','r.HighResScreenshotDelay 13','DisableAllScreenMessages'):
        console(world,cmd)
    craft=None
    if scene=='LFT':
        for _ in range(3):yield
        actors={a.get_actor_label():a for a in game.get_all_actors_of_class(world,u.Actor)}
        for a in actors.copy().values():
            for tag in a.tags:actors.setdefault(str(tag),a)
            if isinstance(a,u.LevelSequenceActor):actors.setdefault('LFT_Environment',a)
        craft=actors.get('LFT_Environment')
        speak('objects',len(actors),list(actors)[:7],craft,mpc)
        if craft:speak('player',craft.sequence_player,craft.get_sequence(),craft.playback_settings)
        if not craft or not craft.sequence_player or not mpc:raise RuntimeError('Missing LFT assets '+str((craft,mpc)))
        if not craft.get_editor_property('playback_settings').disable_camera_cuts:
            raise RuntimeError('Environment must not own player view')
        settings=craft.get_editor_property('playback_settings')
        if settings.disable_movement_input or settings.disable_look_at_input or settings.hide_player:
            raise RuntimeError('Ascent must leave player controls enabled')
        controller=craft.sequence_player
        if controller.get_sequence().find_tracks_by_type(u.MovieSceneCameraCutTrack):
            raise RuntimeError('Unexpected camera track')
        speak('sequence',controller.get_sequence().get_name(),'duration',query(controller))
    if craft and (pc.is_move_input_ignored() or pc.is_look_input_ignored()):
        raise RuntimeError('Controller input suppressed')
    speak('launch',scene,pawn.get_class().get_name(),pc.get_viewport_size())
    play=report[scene]=dict(level='L_'+scene,viewport=list(pc.get_viewport_size()),
            pawn=pawn.get_class().get_name(),camera=xyz(cam.get_camera_location()),rot=heading(cam.get_camera_rotation()),
            samples=[],stills=[])
    times=os.getenv('TWE_SAMPLES','1.4,5.7,8.6,11.5,15.22,19.34,23.7,27.26,34.76,40.96' if craft else '1.8')
    controls=[float(t) for t in times.split(',') if t]
    duration=float(os.getenv('TWE_DURATION',str(lift_path.DURATION+1.9 if craft else 4.1)))
    fps=[]
    begin=time.monotonic()
    next_read=.3
    last=-1.
    frames=0
    lastshot=-30.
    trace=[]
    while True:
        yield
        t=game.get_time_seconds(world)
        if time.monotonic()-begin>max(80.,duration*4.):raise TimeoutError('Game time stalled')
        frames+=1
        if not pc or not cam or game.get_player_controller(world,0)!=pc:raise RuntimeError('Controller replaced')
        if t>duration:break
        if t>1.5 and t>last and t-lastshot>1.23:fps.append((t-last)*1000.)
        last=t
        if craft:
            if controller.get_active_camera_component():raise RuntimeError('Unexpected view takeover')
            trace.append((t,query(controller),actors['District'].get_actor_location().z))
        if t>=next_read:
            if craft:
                item=sample(t,world,cam,craft,mpc)
                item['positions']={k:xyz(actors[k].get_actor_location()) for k in
                                   ('District','Surveyor','Lock_1_0','Shoe_1','Washer','N6','Plug','Floor',
                                    'HighClamps','Mag_1_-5','Mag_1_0','Mag_1_5','FeedHead_L','FeedHead_R',
                                    'CounterCar','Hauler','Link_SpinKeel')}
                item['intensity']={a:round(actors[a].get_component_by_class(u.LightComponent).get_editor_property('intensity'),3)
                                   for a in ('Key_LFT','Hazard_-1','Threshold')}
                if len(play['samples'])%12==0:
                    speak('t',round(t,2),'seq',item['timeline'],'H',item['fields']['Height'],
                          'dz',round(item['positions']['District'][2]/100.,2),'N6',item['positions']['N6'])
            else:
                item=dict(time=round(t,5),camera=xyz(cam.get_camera_location()),rot=heading(cam.get_camera_rotation()))
            play['samples'].append(item)
            next_read=t+.228
        if controls and t>=controls[0] and t>lastshot+.52:
            tag=controls.pop(0)
            label=(scene+'_T'+str(round(tag*100.)).zfill(4) if scene=='LFT' else scene+'_Spawn')+'.png'
            path=out/label
            console(world,'HighResShot '+str(width)+'x'+str(round(width*9/16))+' filename="'+path.as_posix()+'"')
            lastshot=t
            play['stills'].append((round(t,4),label))
    play['frames']=frames
    if fps:
        fps.sort()
        play['elapsed_ms']=dict(mean=round(statistics.mean(fps),3),median=round(statistics.median(fps),3),
                                p95=round(fps[math.ceil(.95*len(fps))-1],3),n=len(fps))
    if trace:
        play['trace']=dict(rewinds=sum(b[1]+.0001<a[1] for a,b in zip(trace,trace[1:])),
                           upward_jumps=sum(b[2]>a[2]+.8 for a,b in zip(trace,trace[1:])),
                           start=trace[0],end=trace[-1])
        from ascent_check import check
        speak('max_error',check(play,duration>=lift_path.DURATION+.7))
    if controls:raise ValueError('Missing stills '+str(controls))
    speak('finish',scene,frames,play.get('elapsed_ms'),play.get('trace'))
    level.editor_request_end_play()
    for j in range(180):
        yield
        if not level.is_in_play_in_editor():break
    for _ in range(21):yield
    for _,name in play['stills']:
        if not (out/name).is_file():raise FileNotFoundError(name)
    level.editor_set_game_view(False)
def tests():
    for scene in os.getenv('TWE_PLAY','LFT').split(','):
        yield from run_one(scene)
    speak('COMPLETE')
def tick(dt):
    try:
        next(gen)
        return
    except StopIteration:pass
    except Exception:
        u.log_error('TWE_PLAY_FAILED '+traceback.format_exc())
        if level.is_in_play_in_editor():level.editor_request_end_play()
    (CACHE/'pie.json').write_text(json.dumps(report,indent=1)+'\n',encoding='utf8')
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
gen=tests()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)

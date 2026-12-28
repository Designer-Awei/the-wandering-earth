"""Render reference views from the actual UE levels without changing them. Full editor only."""
from pathlib import Path
import unreal as u
import os,sys,traceback,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ue_assets import *
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
sub=u.get_editor_subsystem(u.UnrealEditorSubsystem)
out=Path(os.getenv('TWE_OUT',BASE/'Captures'/'ENV'))
out.mkdir(parents=True,exist_ok=True)
width=int(os.getenv('TWE_WIDTH','1600'))
queue=os.getenv('TWE_STILLS','ICE').split(',')
def jobs():
    for scene in queue:
        name,*chosen=scene.split(':')
        path='/Game/TWE/Maps/Levels/L_'+name
        u.log('TWE_SHOOT '+path)
        if not level.load_level(path):raise RuntimeError('Could not open '+path)
        world=sub.get_editor_world()
        c={a.get_actor_label()[5:]:a for a in actors.get_all_level_actors() if a.get_actor_label().startswith('View_')}
        for command in ['r.ScreenPercentage 100','r.Tonemapper.Sharpen 0.06','r.MotionBlurQuality 0','r.HighResScreenshotDelay 14','r.MaxAnisotropy 16','r.PostProcessAAQuality 6','r.Shadow.Virtual.SMRT.RayCountDirectional 10','r.Shadow.Virtual.SMRT.SamplesPerRayDirectional 6','r.VolumetricFog.GridSizeZ 128','r.VolumetricFog.GridPixelSize 6','r.Lumen.Reflections.ScreenTraces 1','r.Streaming.FullyLoadUsedTextures 1','DisableAllScreenMessages']:
            u.SystemLibrary.execute_console_command(world,command)
        level.editor_set_game_view(True)
        u.AutomationLibrary.finish_loading_before_screenshot()
        # Offscreen editor views may not tick secondary captures. Request one
        # explicitly at the settled pose, without saving any component edits.
        mirrors=[a.get_component_by_class(u.SceneCaptureComponent2D) for a in actors.get_all_level_actors() if a.get_actor_label()=='ICE_RearMonitor']
        for component in mirrors:component.set_editor_property('capture_every_frame',False)
        from ue_levels import view_actor
        candidates=DATA/('L_'+name+'.views.json')
        views=json.loads(candidates.read_text(encoding='utf8')) if candidates.is_file() else {}
        tags=chosen or list(views.keys()) or list(c.keys())
        lookup={a.get_actor_label():a for a in actors.get_all_level_actors()}
        for k in dict.fromkeys(tag.partition('+')[0] for tag in tags):
            if k in c:continue
            spec=dict(views[k])
            if spec.get('parent'):spec['parent']=lookup[spec['parent']]
            c[k]=view_actor(k,**spec)
        previous=None
        pose=None
        for task_key in tags:
            k,_,state=task_key.partition('+')
            if state:
                if pose is None:
                    from endpoints import Endpoints
                    pose=Endpoints(name)
                pose.show(state)
            elif pose is not None:
                raise ValueError('Capture base views before endpoint variants')
            a=c[k]
            dst=out/(name+'_'+task_key.replace('+','_')+'.png')
            sub.set_level_viewport_camera_info(a.get_actor_location(),a.get_actor_rotation())
            for _ in range(26):yield
            u.AutomationLibrary.finish_loading_before_screenshot()
            for component in mirrors:
                component.capture_scene()
                u.log('TWE_SIDECAM '+str(component.get_world_location()))
            for _ in range(9):yield
            cam=a.camera_component
            aspect=cam.get_editor_property('aspect_ratio') if cam.get_editor_property('constrain_aspect_ratio') else 16/9
            p=a.get_actor_location()
            if previous is None or sum((a-b)**2 for a,b in zip((p.x,p.y,p.z),(previous.x,previous.y,previous.z)))>15500.**2:
                primer=u.AutomationLibrary.take_high_res_screenshot(1280,round(1280/aspect),(CACHE/('prepass_'+k+'.png')).as_posix(),camera=a,delay=.1)
                start=time.monotonic()
                for _ in range(8):yield
                while not primer.is_task_done():
                    if time.monotonic()-start>90:raise TimeoutError('Prepass '+k)
                    yield
                for _ in range(14):yield
            previous=p
            task=u.AutomationLibrary.take_high_res_screenshot(width,round(width/aspect),dst.as_posix(),camera=a,delay=.18)
            u.log('TWE_RENDER '+str(dst))
            t=time.monotonic()
            for _ in range(6):yield
            while not task.is_task_done():
                if time.monotonic()-t>90:raise RuntimeError('Timeout on '+str(dst))
                yield
            for _ in range(6):yield
            u.log('TWE_SAVED '+dst.name+' '+str(dst.exists()))
        level.editor_set_game_view(False)
    u.log('TWE_STILLS_OK')
def tick(dt):
    try:
        next(seq);return
    except StopIteration:pass
    except Exception:u.log_error('TWE_STILLS_FAILED '+traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
seq=jobs()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)

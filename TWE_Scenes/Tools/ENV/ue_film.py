"""Render deterministic, 120-frame asset reels in an isolated offscreen editor.
It only modifies the loaded world in memory. Keep out of an interactive session.
"""
from pathlib import Path
import sys,os,traceback,time
import unreal as u
sys.path.insert(0,str(Path(__file__).resolve().parent))
from film_rig import *
LEVELS=u.get_editor_subsystem(u.LevelEditorSubsystem)
EDITOR=u.get_editor_subsystem(u.UnrealEditorSubsystem)
CLIPS=os.getenv('TWE_FILM','ORB-02').split(',')
FRAMES=int(os.getenv('TWE_FRAMES','120'))
W=int(os.getenv('TWE_WIDTH','3200')); H=round(W*9./16.)
HIGH=int(os.getenv('TWE_AA',12))
OUT=Path(os.getenv('TWE_OUT',BASE/'Captures'/'Frames'))
PICK=os.getenv('TWE_FRAMELIST','')
SELECTED=list(map(int,PICK.split(','))) if PICK else list(range(FRAMES))
RESUME=os.getenv('TWE_RESUME','0')=='1'
START=time.monotonic()
def sync(camera,dest,w,h):
    task=u.AutomationLibrary.take_high_res_screenshot(w,h,dest.as_posix(),camera=camera,delay=.0)
    mark=time.monotonic()
    for i in range(4):yield
    while not task.is_task_done():
        if time.monotonic()-mark>120.:raise TimeoutError(str(dest))
        yield
    while not dest.exists() or dest.stat().st_size<1024:
        if time.monotonic()-mark>45.:raise IOError(str(dest))
        yield
    for _ in range(3):yield
def prepare(scene):
    if scene=='SH':
        from layout_shared import stage
        stage()
    elif not LEVELS.load_level(LEVEL+'L_'+scene):
        raise RuntimeError('No map for '+scene)
    world=EDITOR.get_editor_world()
    for command in ['DisableAllScreenMessages','r.ScreenPercentage 100','r.Tonemapper.Sharpen 0.04','r.MotionBlurQuality 0','r.HighResScreenshotDelay '+str(HIGH),'r.MaxAnisotropy 16','r.PostProcessAAQuality 6','r.Shadow.Virtual.SMRT.RayCountDirectional 10','r.Shadow.Virtual.SMRT.SamplesPerRayDirectional 6','r.VolumetricFog.GridSizeZ 128','r.VolumetricFog.GridPixelSize 6','r.Streaming.FullyLoadUsedTextures 1','r.Lumen.Reflections.ScreenTraces 1']:
        u.SystemLibrary.execute_console_command(world,command)
    LEVELS.editor_set_game_view(True)
    u.AutomationLibrary.finish_loading_before_screenshot()
def jobs():
    for clip in CLIPS:
        scene=clip.split('-')[0]
        folder=OUT/clip
        folder.mkdir(parents=True,exist_ok=True)
        queue=[(i,folder/('%04d.png'%i)) for i in SELECTED]
        if RESUME:queue=[(i,fn) for i,fn in queue if not fn.exists() or fn.stat().st_size<=1024]
        if not queue:continue
        u.log('TWE_TAKE %s %s x %s, %s frames'%(clip,W,H,len(queue)))
        prepare(scene)
        rig=Rig(scene)
        rig.materials(clip)
        t=queue[0][0]/max(1.,FRAMES-1.)
        rig.pose(clip,t)
        EDITOR.set_level_viewport_camera_info(rig.camera.get_actor_location(),rig.camera.get_actor_rotation())
        for _ in range(31):yield
        u.AutomationLibrary.finish_loading_before_screenshot()
        for size in (1280,W):
            yield from sync(rig.camera,CACHE/('primer_%s_%s.png'%(clip,size)),size,round(size*9/16))
            for _ in range(13):yield
        begin=time.monotonic()
        for j,(i,fn) in enumerate(queue):
            rig.pose(clip,i/max(1.,FRAMES-1.))
            for _ in range(2):yield
            yield from sync(rig.camera,fn,W,H)
            if j==0 or (j+1)%12==0 or j+1==len(queue):
                u.log('TWE_FRAME %s %d/%d frame=%d time=%.1fs'%(clip,j+1,len(queue),i,time.monotonic()-begin))
        LEVELS.editor_set_game_view(False)
        # Discard all preview-only positions and dynamic materials between takes.
        del rig
        S.new_blank_map(False)
        for _ in range(3):yield
    u.log('TWE_FILM_OK %.1fs'%(time.monotonic()-START))
def step(dt):
    try:
        next(gen)
        return
    except StopIteration:pass
    except Exception:u.log_error('TWE_FILM_FAILED '+traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
gen=jobs()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(step)

"""New destination worlds, referencing the full original environment packages and the playable mode."""
from core import *
from ps_survey import loadscene
from locations import *
from ps_stage import block
def stage(k):
    src=loadscene(k)
    actors=list(ACTORS.get_all_level_actors())
    spawn=next(a for a in actors if isinstance(a,u.PlayerStart))
    n0=len(actors)
    chosen=dest(k)
    # Mutate only the in-memory copy and save under the playable namespace.
    x,y,z,yaw,tilt=POINTS[k][0]
    scene(spawn,(x,y,z),(0.,0.,yaw))
    spawn.set_actor_label('PS07_ReviewStart_'+k)
    props(src.get_world_settings(),default_game_mode=cl(MODE),kill_z=-1000000.)
    if k=='LFT':
        block('TileSurface',(-76.,0.,-3.),(597.,1043.,6.))
    if k=='ICE':
        # The environment vehicle has an under-frame collider but its wheels are visual modules.
        for sign in [-1,1]:block('OuterTracks'+str(sign),(-35.,sign*296.,118.),(2076.,164.,236.))
        block('AxleCross',(-40.,0.,54.),(2106.,545.,111.))
    if k=='ORB':
        for n in range(3):
            for sign in [-1,1]:
                p=[1651.,-787.,288.]
                ext=[19510.]*3;p[n]+=sign*[6970.,6090.,4610.][n];ext[n]=86.
                block('SoftLimit'+str(n)+str(sign),p,ext)
    assert u.EditorLoadingAndSavingUtils.save_map(src,chosen)
    assert LEVEL.load_level(chosen)
    w=EDITOR.get_editor_world()
    assert w.get_path_name().startswith(chosen+'.')
    assert w.get_world_settings().default_game_mode==cl(MODE)
    current=ACTORS.get_all_level_actors()
    assert len(current)>=n0 and len([a for a in current if isinstance(a,u.PlayerStart)])==1
    return dict(world=w.get_path_name(),actors=len(current),source=n0,mode=str(w.get_world_settings().default_game_mode))
def run():
    results={k:stage(k)for k in (NAMES if ARG=='all'else [ARG])}
    table=read(B/'Data/Environment.json')
    for path,sha in table.items():
        assert hashlib.sha256((E/'Content'/path).read_bytes()).hexdigest()==sha,path
    return results
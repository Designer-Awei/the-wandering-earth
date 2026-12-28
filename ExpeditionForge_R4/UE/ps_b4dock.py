from b4_berth import *
def run():
    level=storyworld(4)
    assert level=='/Game/Polar/Maps/L_Orbit'
    assert LEVEL.load_level(level)
    w=EDITOR.get_editor_world()
    assert w.get_path_name().startswith(level+'.')
    lamp=sum(isinstance(a,u.DirectionalLight)for a in ACTORS.get_all_level_actors())
    info=fit()
    now=ACTORS.get_all_level_actors()
    assert sum(isinstance(a,u.DirectionalLight)for a in now)==lamp
    assert len([a for a in now if isinstance(a,u.PlayerStart)])==1
    assert not any('ENV_Ascent'in [str(k)for k in a.tags]for a in now)
    info.update(handles=sum('PS_B4_MOORING'in [str(k)for k in a.tags]for a in now))
    assert LEVEL.save_current_level()
    return info


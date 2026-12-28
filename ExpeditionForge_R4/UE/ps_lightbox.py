"""Install the Blender monitor in Orbit and audit the local lighting change."""
from ps_western import *
def run():
    assert ARG in ('soft','hard','again','short','base')
    level=BASE+'/Maps/L_Orbit'
    assert LEVEL.load_level(level)
    actors={a.get_actor_label():a for a in ACTORS.get_all_level_actors()}
    w=EDITOR.get_editor_world()
    assert w.get_path_name().startswith(level+'.')
    brief=addasset('Lightbox',False,ARG=='again')
    a=actors.get('PS07_PhotoWall')
    if not a:
        a=art('Lightbox',(-2611.,260.,209.),180.,1.,'PhotoWall')
        # Monitor bracket terminates at the hard bulkhead, well to starboard.
        block('PhotoGuard',(-2666.,260.,207.),(138.,199.,124.))
        light('ArchiveFill',(-2355.,151.,352.),(-2612.,284.,177.),(.685,.803,1.),49.,89.,88.,471.)
    ctr,bounds=a.get_actor_bounds(False)
    sh=actors['ShaftWash'].get_component_by_class(u.LightComponent)
    sh.set_cast_shadows(ARG in ('hard','base'))
    if isinstance(sh,u.LocalLightComponent):
        sh.set_attenuation_radius(1772. if ARG=='short'else 3491.)
    old=actors['PS07_Deck1'].get_component_by_class(u.LightComponent)
    assert get(old,'cast_shadows')
    assert u.EditorLoadingAndSavingUtils.save_map(w,level)
    assert LEVEL.load_level(level)
    keys={a.get_actor_label():a for a in ACTORS.get_all_level_actors()}
    return dict(summary=brief,center=xyz(ctr),bounds=xyz(bounds),lights=[k for k,a in keys.items()if (c:=a.get_component_by_class(u.LightComponent))and get(c,'visible')and get(c,'cast_shadows')],found='PS07_PhotoWall'in keys)

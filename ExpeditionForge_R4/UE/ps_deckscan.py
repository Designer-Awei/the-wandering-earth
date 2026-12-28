"""Measure the delivered maps, lights and material slots without touching the source levels."""
from core import *
def prop(obj,k):
    try:return str(get(obj,k))
    except Exception:return ''
def run():
    out={}
    for name in ['Breach','Orbit','LFT']:
        key='/Game/Polar/Maps/L_'+name if name!='LFT'else '/Game/TWE/B5/Maps/Levels/L_LFT'
        assert LEVEL.load_level(key)
        data=[];mats={}
        game=get(EDITOR.get_editor_world().get_world_settings(),'default_game_mode')
        hud=prop(u.get_default_object(game),'hud_class') if game else None
        for a in ACTORS.get_all_level_actors():
            cls=a.get_class().get_name()
            if name!='Breach' and not ('Light' in cls or 'Volume'in cls or cls.startswith('BP_PS') or 'Hud'in cls or 'HUD'in cls):continue
            row=dict(label=a.get_actor_label(),kind=cls,pos=[round(s,2)for s in xyz(a.get_actor_location())],name=a.get_name())
            sm=a.get_component_by_class(u.StaticMeshComponent)
            if sm and sm.static_mesh:
                row['mesh']=sm.static_mesh.get_path_name().split('.')[0]
                if row['mesh'] not in mats:mats[row['mesh']]=[m.get_path_name().split('.')[0] if m else '' for m in sm.get_materials()]
                c,w=a.get_actor_bounds(False);row['radius']=[round(i,1) for i in xyz(w)]
            light=a.get_component_by_class(u.LightComponent)
            if light:
                row['props']={k:prop(light,k)for k in 'light_color intensity source_radius source_width source_height attenuation_radius cast_shadows mobility'.split()}
            if cls=='PostProcessVolume':
                z=get(a,'settings');row['post']={k:prop(z,k) for k in 'color_saturation color_gain color_contrast bloom_intensity auto_exposure_method auto_exposure_bias ambient_occlusion_intensity vignette_intensity film_slope local_exposure_highlight_contrast_scale'.split()}
            data.append(row)
        out[name]=dict(actors=data,mats=mats,mode=str(game),hud=hud)
    return out

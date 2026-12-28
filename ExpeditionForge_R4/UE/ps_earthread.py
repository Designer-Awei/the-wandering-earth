"""Extract site layer transforms while leaving both shipment worlds untouched."""
from journeyset import *
def run():
    out={}
    for k in ['COR','ICE','LFT','ORB']:
        w=loadscene(k);rows={}
        for a in ACTORS.get_all_level_actors():
            n=a.get_actor_label()
            if isinstance(a,u.StaticMeshActor):
                if n not in ('Summit_Terra','Summit_Cirrus','Summit_Atmos','COR_UpperSky','COR_Jet','COR_Glow','Thermal_00','Summit_Engine','Way_00','Gust_02','Fall_3','ICE_Dome','Gust_01','Sky') and 'Sky' not in n:continue
                c=comp(a)
                rows[n]=dict(mesh=c.static_mesh.get_path_name().split('.')[0],pos=pose(a)[0],rot=pose(a)[1],
                    scale=xyz(a.get_actor_scale3d()),mats=[m.get_path_name().split('.')[0] if m else None for m in c.get_materials()],
                    extra=propertyset(c,'cast_shadow translucency_sort_priority ld_max_draw_distance lighting_channels'))
            elif isinstance(a,u.PostProcessVolume):
                rows[n]=dict(p=propertyset(get(a,'settings'),'auto_exposure_bias auto_exposure_method motion_blur_amount motion_blur_max film_grain_intensity vignette_intensity'))
            elif isinstance(a,u.ExponentialHeightFog):
                rows[n]=dict(fog=propertyset(a.component,'fog_cutoff_distance fog_height_falloff fog_density start_distance'))
        out[k]=rows
    return out

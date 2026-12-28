"""Map-specific light, shadow and geometry inventory. Read only."""
from core import *
from collections import Counter
def run():
    out={};bases=read(B/'Data/Geo/Models.json')
    ms={}
    for name in ('Breach','Orbit','Ascent','Core','Road','Return','Descent'):
        assert LEVEL.load_level(BASE+'/Maps/L_'+name)
        all0=[];lights=[]
        for a in ACTORS.get_all_level_actors():
            label=a.get_actor_label()
            for c in a.get_components_by_class(u.StaticMeshComponent):
                asset=c.static_mesh
                if not asset:continue
                n=asset.get_name();pos=xyz(c.get_world_location())
                if n not in ms:
                    nan=get(asset,'nanite_settings')
                    tri=asset.get_num_triangles(0) if hasattr(asset,'get_num_triangles')else bases.get(n,{}).get('triangles',0)
                    ms[n]=dict(name=asset.get_path_name(),tris=tri,nan=bool(get(nan,'enabled')),
                                slots=[(c.get_material(i).get_name(),str(get(c.get_material(i).get_base_material(),'blend_mode'))) if c.get_material(i)else None for i in range(c.get_num_materials())])
                all0.append(dict(label=label,comp=c.get_name(),asset=n,pos=pos,
                    cast=bool(get(c,'cast_shadow')) and bool(get(c,'cast_dynamic_shadow')),
                    visible=bool(get(c,'visible'))and not bool(get(c,'hidden_in_game')),dynamic='MOVABLE'in str(get(c,'mobility'))))
            for c in a.get_components_by_class(u.LightComponent):
                lights.append(dict(type=c.get_class().get_name(),label=label,key=c.get_name(),pos=xyz(c.get_world_location()),shadow=bool(get(c,'cast_shadows')),visible=bool(get(c,'visible'))and not bool(get(c,'hidden_in_game')),
                    intensity=round(float(get(c,'intensity')),2),radius=int(get(c,'attenuation_radius')) if isinstance(c,u.LocalLightComponent) else 0))
        out[name]=dict(objects=all0,lights=lights)
    out['assets']=ms
    m0=load(BASE+'/Hardware/SM_PS_CutBib')
    out['nano']=dir(get(m0,'nanite_settings'))
    return out


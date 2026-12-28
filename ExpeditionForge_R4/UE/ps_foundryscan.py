from ps_models import *
import re
def run():
    mats={};models={}
    def key(obj):return obj.get_path_name().split('.')[0] if obj else ''
    def inspect(mat):
        if not mat:return ''
        id0=key(mat)
        if id0 not in mats:
            src=mat if isinstance(mat,u.Material)else mat.get_base_material()
            data=dict(base=key(src))
            if isinstance(mat,u.MaterialInstanceConstant):
                for name in ('scalar','vector'):
                    data[name]={str(v):str(getattr(TES,'get_material_instance_'+name+'_parameter_value')(mat,v))
                        for v in getattr(TES,'get_'+name+'_parameter_names')(src)}
            else:
                data['out']={}
                for prop in 'BASE_COLOR NORMAL ROUGHNESS METALLIC EMISSIVE_COLOR AMBIENT_OCCLUSION'.split():
                    flag=getattr(MP,'MP_'+prop)
                    v=TES.get_material_property_input_node(src,flag)
                    if v:data['out'][prop]=[v.get_name(),str(TES.get_material_property_input_node_output_name(src,flag))]
                data['textures']=[key(t) for t in TES.get_used_textures(src)]
            mats[id0]=data
        return id0
    keys=['Lander','Lux','Ion','Cell','Truss','Locker','Deck','Dock','Bulkhead','Conduit','Rail','Rib','Drone']
    for n in keys:
        f=geo(n)
        if not AS.does_asset_exist(f):continue
        sm=load(f,u.StaticMesh)
        models[n]=dict(slots=[inspect(m.material_interface)for m in sm.static_materials])
    rig=load(BASE+'/Character/SK_PS_Interdictor')
    models['Rig']=[inspect(m.material_interface)for m in rig.materials]
    for s in ('M_Hull','M_Beacon'):inspect(load('/Game/TWE/Environment/Materials/'+s))
    for s in ['T_PS_Alloy_ORM','T_PS_Alloy_BC','T_PS_Alloy_E','T_PS_Marks']:
        t=load(MAT+'/'+s)
        models[s]=dict(width=t.blueprint_get_size_x(),height=t.blueprint_get_size_y(),profile=str(get(t,'compression_settings')))
    for name in ('Lux','Ion','Cell'):
        if name in models:
            for f in models[name]['slots']:
                if f and mats[f]['base'] not in mats:inspect(load(mats[f]['base']))
    return dict(mats=mats,models=models)

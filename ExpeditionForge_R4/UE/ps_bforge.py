from core import *
import ps_models as models
def run():
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    folder=B/'Bastion/Foundry'
    items=read(folder/'Geometry/Models.json');old=models.F;summary={}
    try:
        models.F=folder
        for name,meta in items.items():
            assert name.startswith('SM_PS_RVBS')
            summary[name]=models.static(name,meta,ARG=='refresh')
            if not name.endswith('Saddle') and 'PS_Enamel'in meta['slots']:
                # Panel break-up and scale are tuned for the adjacent RV spacecraft.
                mesh=load(models.MODELS+'/'+name,u.StaticMesh)
                skin=load(models.MAT+'/M_PS_HullPaint')
                for i,item in enumerate(get(mesh,'static_materials')):
                    if str(get(item,'material_slot_name'))!='PS_Enamel':continue
                    mesh.set_material(i,skin);save(mesh)
                    assert mesh.get_material(i)==skin
                    summary[name]['decks']=skin.get_path_name()
    finally:models.F=old
    return summary

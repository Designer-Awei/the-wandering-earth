"""One D17 opponent on the SH skeleton. Preserve unmodified wardrobe and shared map packages."""
from ps_thread import *
from cutdye import HUES,game_slot,SOURCES as BLOCKS
def run():
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    report={}
    TILES.update(HUES)
    if ARG not in ('kit','mesh'):
        for name in ['PS_Patch','PS_Under',*HUES]:
            obj=create(name,'_D17');report[name]=obj.get_path_name()
    if ARG in ('','mesh','all','check'):
        report['body']=import_body(False,ARG in ('mesh','all'),True)
    if ARG not in ('dye','mesh'):
        model=read(B/'Data/Geo/Models.json')
        for src,n in BLOCKS.items():
            name='SM_PS_'+n
            meta=model[name]
            if ARG!='check':report[n]=static(name,meta,ARG in ('kit','all'))
            mesh=load(geo(n),u.StaticMesh)
            info=[]
            for j,sl in enumerate(get(mesh,'static_materials')):
                slot=str(get(sl,'material_slot_name'))
                material=load(MAT+'/M_'+game_slot(slot))
                if ARG!='check':mesh.set_material(j,material)
                info.append(material.get_name())
                assert mesh.get_material(j)==material
            if ARG!='check':save(mesh)
            report[n+'Kit']=info
            log(n+' '+str(info))
    return report

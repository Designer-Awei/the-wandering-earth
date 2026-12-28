"""Import plated carrier, tracked iris and gimballed guidance head from authored FBX components."""
from ps_thread import *
def run():
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    plate='PS_Patch_Transit'
    platefile=MAT+'/M_'+plate
    if ARG=='paint'or not AS.does_asset_exist(platefile):
        create('PS_Patch','_Transit')
    if ARG=='paint' or not AS.does_asset_exist(MAT+'/M_PS_Enamel_Transit'):
        from ps_enamel import enamel
        enamel(True)
    rows={};model=read(B/'Data/Geo/Models.json')
    for n,meta in model.items():
        code=n[6:]
        if code in ('Gate','Nav','K9')or not code.startswith(('K9','Gate','Nav')):continue
        if ARG in ('K9','Gate','Nav')and not code.startswith(ARG):continue
        if ARG!='check':
            report=static(n,meta,ARG in ('replace',code,'renew'+('Gate' if code.startswith('Gate')else'K9'if code.startswith('K9')else 'Nav')))
        mesh=load(geo(code),u.StaticMesh)
        if ARG=='check':report={'asset':mesh.get_path_name()}
        ids=[]
        for j,sl in enumerate(get(mesh,'static_materials')):
            k=str(get(sl,'material_slot_name'))
            mat=load(MAT+'/M_'+(plate if k=='PS_Patch'else 'PS_Enamel_Transit' if k=='PS_Enamel' else k))
            if ARG!='check':mesh.set_material(j,mat)
            assert mesh.get_material(j)==mat
            ids.append(mat.get_name())
        if ARG!='check':save(mesh)
        report['triangles']=meta['triangles'];report['finish']=ids;rows[code]=report
        log(f'{code} {ids}')
    return rows
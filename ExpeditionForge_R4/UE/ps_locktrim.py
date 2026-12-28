"""Place the clip-on freight latches at the nine authored transforms."""
from ps_foundrybay import *
import ps_models
def run():
    assert W.name=='B5_Foundry' and E==W/'PolarShift_R4'
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    ps_models.F=INPUT
    p=FOLDER+'/M_FD_Docket'
    if not AS.does_asset_exist(p):
        coat=import_sheet('Docket',mask=False)
        sh=Shader.__new__(Shader);sh.obj=new(p,u.Material,u.MaterialFactoryNew());sh.n='Docket'
        sh.use(sample(sh,coat,-577,-310,'COLOR'),'BASE_COLOR','RGB')
        sh.use(sh.node('Constant',-302,-68,r=.616),'ROUGHNESS')
        sh.use(sh.node('Constant',-291,120,r=.128),'METALLIC')
        complete(sh)
    catalog=read(B/'Data/Locks/Models.json')
    loadout={'PS_Alloy':fd('Load'),'PS_Ink':fd('Docket')}
    for key,v in catalog.items():
        assert key.startswith('SM_PS_FreightLock')
        ps_models.static(key,v,ARG=='replace')
        mesh=load(MODELS+'/'+key)
        for i,m in enumerate(get(mesh,'static_materials')):
            mesh.set_material(i,loadout[str(get(m,'material_slot_name'))])
        save(mesh)
    assert LEVEL.load_level(L)
    base={a.get_actor_label():a for a in ACTORS.get_all_level_actors()}
    seen={}
    for title,var in zip(['LiftPallet_0','LiftPallet_1','BulkReturn_0','BulkReturn_1','Repair_0',
                          'TowLine_0','Breakout_0','RightStore_0','TurnPocket_0'],[2,0,0,1,1,3,0,1,2]):
        original=base['PS07_'+title]
        assert original.static_mesh_component.static_mesh.get_name()=='SM_PS_Locker'
        label='FD07_Lock_'+title
        a=base.get(label)
        if a is None:
            a=ACTORS.spawn_actor_from_class(u.StaticMeshActor,original.get_actor_location(),original.get_actor_rotation())
            a.set_actor_label(label)
            a.set_folder_path('20 | Habitat/Crate hardware')
        a.modify();c=a.static_mesh_component;c.modify()
        a.set_actor_transform(original.get_actor_transform(),False,True)
        assert c.set_static_mesh(load(geo('FreightLock'+str(var)))) or c.static_mesh.get_name()=='SM_PS_FreightLock'+str(var)
        props(c,cast_shadow=True,generate_overlap_events=False,can_ever_affect_navigation=False)
        c.set_collision_profile_name('NoCollision')
        a.set_actor_enable_collision(False)
        seen[label]=var
    assert len(seen)==9 and LEVEL.save_current_level()
    return dict(overlays=seen,meshes=list(catalog))

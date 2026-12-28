"""The two trips use the same LFT set, flight program and binding overrides on our local world."""
from ps_trip import *
from journeyset import pin
def vestibule(s):
    from ps_clips import task
    from ps_models import MODELS
    f=B/'Art/Hardware/SM_PS_Terminus.fbx'
    if AS.does_asset_exist(geo('Terminus'))and ARG!='import':
        mesh=load(geo('Terminus'))
    else:
        u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
        kind=u.FBXImportType.FBXIT_STATIC_MESH
        opt=props(u.FbxImportUI(),automated_import_should_detect_type=False,original_import_type=kind,mesh_type_to_import=kind,import_as_skeletal=False,import_mesh=True,import_animations=False,import_textures=False,import_materials=False)
        props(get(opt,'static_mesh_import_data'),convert_scene=True,convert_scene_unit=True,auto_generate_collision=False,generate_lightmap_u_vs=False,combine_meshes=True,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        mesh=task(f,MODELS,u.StaticMesh,opt,True)
    a=s['Sled'];c=comp(a)
    def slots(o):
        return [str(get(m,'material_slot_name')).removeprefix('MAT_')for m in get(o,'static_materials')]
    keys=slots(c.static_mesh)
    materials=list(get(mesh,'static_materials'))
    dirty=False
    for i,name in enumerate(slots(mesh)):
        assert name in keys,(name,keys)
        chosen=c.get_material(keys.index(name))
        if get(materials[i],'material_interface')!=chosen:
            props(materials[i],material_interface=chosen);dirty=True
    if dirty:props(mesh,static_materials=materials)
    bounds=mesh.get_bounding_box()

    assert -580.<bounds.min.x<-550. and bounds.max.x>374.,[xyz(bounds.min),xyz(bounds.max)]
    if dirty:save(mesh)
    props(c,override_materials=[])
    c.set_static_mesh(mesh);nocollide(c)
    for i,k in enumerate(slots(mesh)):assert c.get_material(i)==get(materials[i],'material_interface')
    return len(keys)
def corridor(s,ascent):
    # A fixed alignment flange receives the two cabin leaves. Both edges are lit.
    for sign in (-1,1):
        retire(s['Entry_'+str(sign)])
        tpl('LFT','TechBay',(-750.,sign*212.,-8.),90.*sign,(.457,.851,.765))
        art('Conduit',(-716.,sign*136.,329.),0.,(1.26,.615,.521),'Rib')
        art('Conduit',(-716.,sign*135.,14.),0.,(1.26,.615,.521),'Sill')
        block('Flank',(-699.,160.*sign,164.),(530.,50.,381.))
        pin('Guide',(-571.,118.*sign,213.),(1.,.368,.123)if ascent else(.29,.715,1.),8.,212.)
    art('Bulkhead',(-929.,0.,-2.),180.,(.58,1.,.63),'Return')
    tpl('LFT','Headlining',(-675.,0.,48.),0.,(.641,.27,.738))
    tpl('LFT','Floor',(-676.,0.,1.3),0.,(.641,.269,1.))
    for row in range(5):
        x=-884.+row*94.9
        for sign in (-1,1):tpl('LFT','Tile',(x,sign*64.,.3),0.,(1.,1.111,1.))
    block('Tread',(-699.,0.,-9.),(572.,377.,18.))
    block('Head',(-699.,0.,357.),(522.,395.,39.))
    block('Back',(-944.,0.,163.),(32.,394.,437.))
    light('Service',(-749.,0.,288.),(-706.,0.,84.),(.548,.718,1.),143.,118.,64.,428.,True)
    for n in range(2):
        y=-134.+190.*n
        art('RefASeat',(-107.,y,0.),0.,(1.,1.,1.),'Seat_'+str(n))
        block('Bolster_'+str(n),(-107.,y,71.),(97.,88.,147.))
    if ascent:
        art('RoseStem',(-104.,11.,62.),0.,1.,'Pressed')
        light('PetalRim',(-5.,63.,176.),(-94.,6.,98.),(1.,.775,.576),7.6,42.,34.,257.)
    art('PassUp'if ascent else'PassDown',(-485.,.0,353.),0.,.724,'Climber')
    art('PassSit',(-151.,-134.,137.),0.,.278,'CrewSeat')
    art('PassDock'if ascent else'PassBaseExit',(-878.,0.,241.),180.,.714,'Destination')
    # A low-output ceiling practical keeps the hands readable during the dark portion.
    light('Reading',(-88.,-12.,353.),(-83.,-95.,41.),(.96,.879,.734),47.,165.,131.,457.)
    pin('Signal',(-335.,37.,309.),(.348,.64,1.),8.,286.)
    unit0('Climber',LIFT,(0.,0.,0.),CabinSequence=next(a for a in s.actors if isinstance(a,u.LevelSequenceActor)))
def bindride(s):
    a=next(o for o in s.actors if isinstance(o,u.LevelSequenceActor))
    seq=a.get_sequence();cfg=get(a,'playback_settings')
    props(cfg,auto_play=False,pause_at_end=True,disable_camera_cuts=True)
    props(a,playback_settings=cfg)
    result=[]
    for item in seq.get_bindings():
        if not item.get_parent().is_valid():
            name=str(item.get_name())
            a.set_binding(seq.get_binding_id(item),[s[name]],False)
            result.append(name)
    assert len(result)==33
    return len(result)
def run():
    out=dict(source=fingerprint(),levels={})
    for i in (3,5):
        s=Set('LFT',i,(-766.,0.,99.,0.))
        out['slots']=vestibule(s)
        out['bound']=bindride(s)
        corridor(s,i==3)
        out['levels'][MAIN[i]]=s.save()
        actors=ACTORS.get_all_level_actors()
        controller=next(o for o in actors if o.get_class()==cl(LIFT))
        seq=get(controller,'CabinSequence')
        assert seq and not get(get(seq,'playback_settings'),'auto_play'),seq
        out['intact']=fingerprint()
    return out

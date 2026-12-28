"""Station 07, isolated room in its own package. Rebuild touches our tagged set only."""
from actions import *
C=u.LinearColor
A=[]
def actor(cls,label,pos,heading=0.,group='60 | Course'):
    v=create(cls,pos,heading if isinstance(heading,(list,tuple))else(0.,0.,heading))
    v.set_actor_label('PS07_'+label)
    v.set_folder_path(group)
    A.append(v)
    return v
def block(k,xyz0,size,show=False):
    a=actor(u.StaticMeshActor,k,xyz0,0.,'80 | Walkable collision')
    c=a.static_mesh_component
    c.set_static_mesh(load('/Engine/BasicShapes/Cube'))
    c.set_collision_profile_name('BlockAll')
    c.set_visibility(show)
    props(c,hidden_in_game=not show,cast_shadow=False,generate_overlap_events=False,can_ever_affect_navigation=False)
    a.set_actor_scale3d(vector3([i*.01 for i in size]))
    return a
def art(k,pos,rot0=0.,scale=1.,label=None,group='20 | Habitat'):
    a=actor(u.StaticMeshActor,label or k,pos,rot0,group)
    c=a.static_mesh_component;c.set_static_mesh(load(geo(k)))
    nocollide(c)
    a.set_actor_scale3d(vector3([scale]*3 if isinstance(scale,(float,int)) else scale))
    return a
def light(k,p,t,col,n,w,h,r=830.,shadow=False):
    rot0=u.MathLibrary.find_look_at_rotation(vector3(p),vector3(t))
    a=actor(u.RectLight,k,p,(rot0.roll,rot0.pitch,rot0.yaw),'10 | Light')
    c=a.get_component_by_class(u.RectLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_light_color(C(*col,1.),False)
    props(c,intensity_units=u.LightUnits.CANDELAS,source_width=w,source_height=h,attenuation_radius=r)
    c.set_intensity(n*.19);c.set_cast_shadows(shadow)
    return a
def look():
    cube=load('/Engine/MapTemplates/Sky/DaylightAmbientCubemap')
    a=actor(u.SkyLight,'Bounce',(100,200,500),group='10 | Light')
    c=a.get_component_by_class(u.SkyLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    props(c,source_type=u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP,cubemap=cube)
    c.set_intensity(.66)
    v=actor(u.PostProcessVolume,'Lens',(100,200,200),group='10 | Light')
    s=props(u.PostProcessSettings(),override_auto_exposure_method=True,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,
        override_ambient_cubemap_intensity=True,ambient_cubemap_intensity=.64,ambient_cubemap=cube,
        override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,
        override_auto_exposure_bias=True,auto_exposure_bias=.02,override_bloom_intensity=True,bloom_intensity=.141,
        override_motion_blur_amount=True,motion_blur_amount=0.,override_vignette_intensity=True,vignette_intensity=.235,
        override_ambient_occlusion_intensity=True,ambient_occlusion_intensity=1.21,override_ambient_occlusion_radius=True,ambient_occlusion_radius=132.)
    props(v,unbound=True,settings=s)
    fog=actor(u.ExponentialHeightFog,'Polar hazing',(90.,0.,15.),group='10 | Light')
    fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
    props(fc,fog_density=.043,fog_height_falloff=.217,fog_inscattering_luminance=C(.295,.382,.517,1.),start_distance=285.,fog_max_opacity=.41)
    for j,x in enumerate([-40.,850.,1800.]):
        light('BounceCool_'+str(j),(x+139.,-611.,172.),(x+224.,-1100.,489.),(.518,.738,1.),296.,446.,195.,940.)
        light('BounceAmber_'+str(j),(x+57.,643.,176.),(x+63.,1112.,454.),(1.,.769,.518),349.,389.,258.,901.)
        light('BounceCeiling_'+str(j),(x+208.,0.,240.),(x+188.,18.,669.),(.671,.799,1.),241.,421.,346.,1052.)
        light('Center_'+str(j),(x,-285.,582.),(x+154.,60.,0.),(.885,.949,1.),850.,352.,168.,988.,True)
        light('Side_'+str(j),(x+63.,788.,511.),(x+64.,585.,70.),(1.,.67,.374),587.,401.,154.,892.)
        light('Rim_'+str(j),(x,-1020.,472.),(x-78.,-561.,140.),(.423,.712,1.),575.,366.,112.,787.)
    light('FarApron',(1762.,-4.,287.),(2541.,0.,277.),(.661,.829,1.),618.,1312.,376.,1451.)
    light('Beginning',(-16.,27.,244.),(-558.,14.,241.),(.701,.822,1.),332.,1238.,366.,970.)
    light('Start',(-452.,-178.,337.),(8.,96.,114.),(1.,.671,.446),476.,195.,299.,780.)
    light('Key',(451.,331.,423.),(34.,-14.,119.),(.523,.865,1.),381.,270.,157.,766.)
    light('End',(2060.,98.,408.),(2597.,28.,288.),(1.,.668,.411),579.,342.,223.,821.)
def bounds(visible):
    block('Foundation',(1000.,0.,-20.),(3200.,2400.,40.),visible)
    block('Roof',(1000.,0.,760.),(3220.,2440.,40.),visible)
    for i in (-1,1):
        block('Wall_X'+str(i),(1000.+1596.*i,0.,363.),(75.,2400.,760.),visible)
        block('Wall_Y'+str(i),(1000.,1196.*i,363.),(3200.,75.,760.),visible)
    for x in (402.,1186.):
        block('Hurdle_'+str(int(x)),(x,-782.,26.),(66.,412.,52.),visible)
    for x in (514.,1314.):
        block('Bridge_'+str(int(x)),(x,782.,181.),(262.,419.,66.),visible)
        for i in (-1,1):block('Pier_'+str(int(x))+'_'+str(i),(x,782.+192.*i,74.),(262.,36.,148.),visible)
    block('Lock',(2540.,0.,218.),(125.,646.,488.),visible)
    for x in (-526.,2526.):
        for s in [-1,1]:block('Apron'+str(x)+'_'+str(s),(x,747.*s,145.),(126.,577.,290.),visible)
def beacons():
    cls=cl(TARGET)
    coords=[(1100.,0.,163.,0.,0.,0.,False),(772.,-370.,164.,62.,14.,.47,True),(862.,353.,152.,50.,36.,1.24,False),
        (1575.,-250.,281.,154.,21.,1.7,False),(1755.,247.,233.,133.,53.,.64,True),
        (2050.,-758.,171.,134.,33.,3.5,True),(2084.,756.,161.,123.,82.,1.9,False),
        (2270.,0.,337.,283.,77.,2.8,True)]
    for j,(x,y,z,w,h,p,gold) in enumerate(coords):
        a=actor(cls,'Beacon_%02d'%(j+1),(x,y,z),math.degrees(math.atan2(y,x)),'50 | Pulse beacons')
        props(a,SweepWidth=w,VerticalDrift=h,SweepRate=.87+j*.047,PhaseLead=p,Gold=gold)
    return len(coords)
def mode():
    m=setupbp(MODE,u.GameModeBase,{})
    info=dict(default_pawn_class=cl(HERO))
    if AS.does_asset_exist(HUD):info['hud_class']=cl(HUD)
    props(cdo(m),**info);save(m)
    return m.generated_class()
def run():
    modecls=mode()
    if ARG=='mode':return str(modecls)
    ext=E/'Content/Polar/Maps/L_Station07.umap'
    if ext.is_file():
        assert LEVEL.load_level(MAP)
        old=[a for a in ACTORS.get_all_level_actors()if a.get_actor_label().startswith('PS07_')]
        assert len(old)>18
        assert ACTORS.destroy_actors(old)
    else:assert LEVEL.new_level(MAP)
    world=EDITOR.get_editor_world()
    assert world.get_path_name().startswith(MAP+'.')
    props(world.get_world_settings(),default_game_mode=modecls)
    start=actor(u.PlayerStart,'Start',(0.,0.,94.),group='00 | Pilot')
    bounds(ARG=='test')
    look()
    count=beacons()
    if ARG!='test':
        import station
        station.place()
    EDITOR.set_level_viewport_camera_info(V(-290.,-90.,212.),R(yaw=4.,pitch=-4.3))
    ACTORS.set_selected_level_actors([])
    assert LEVEL.save_current_level()
    assert ext.is_file()
    return dict(name=MAP,count=len(A),mode=modecls.get_path_name(),beacons=count,actor_counts={k:sum(1 for a in A if a.get_class().get_name()==k)for k in set(a.get_class().get_name() for a in A)})

def barrel(label,pos,dim,turn):
    a=block(label,pos,(dim[2],dim[1],dim[0]),False)
    comp=a.static_mesh_component
    comp.set_static_mesh(load('/Engine/BasicShapes/Cylinder'))
    comp.set_collision_profile_name('BlockAll')
    a.set_actor_rotation(R(pitch=90.,yaw=turn),True)
    return a


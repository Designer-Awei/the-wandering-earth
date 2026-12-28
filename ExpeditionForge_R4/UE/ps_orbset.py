"""Visit 04. Extend the pressurised end of the authored ORB station and retain its exterior."""
from ps_passage import *
SHIFT=-2740.
def throughway(s):
    from ps_clips import task
    from ps_models import MODELS
    f=B/'Art/Hardware/SM_PS_Throughway.fbx'
    if AS.does_asset_exist(geo('Throughway'))and ARG!='import':
        mesh=load(geo('Throughway'))
    else:
        u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
        kind=u.FBXImportType.FBXIT_STATIC_MESH
        opt=props(u.FbxImportUI(),automated_import_should_detect_type=False,original_import_type=kind,mesh_type_to_import=kind,import_as_skeletal=False,import_mesh=True,import_animations=False,import_textures=False,import_materials=False)
        props(get(opt,'static_mesh_import_data'),convert_scene=True,convert_scene_unit=True,auto_generate_collision=False,generate_lightmap_u_vs=False,combine_meshes=True,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        mesh=task(f,MODELS,u.StaticMesh,opt,True)
    a=s['Tunnel'];c=comp(a)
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
    assert -897.<bounds.min.x<-874. and bounds.max.x<-60.,[xyz(bounds.min),xyz(bounds.max)]
    body=get(mesh,'body_setup')
    if get(body,'collision_trace_flag')!=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
        props(body,collision_trace_flag=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);dirty=True
    if dirty:save(mesh)
    retire(a)
    obj=module('AirlockPassage',mesh,(0.,0.,0.),solid=True)
    return obj
def extend(s):
    # The team bridge at -8.59 m is a sealed cap, and the jacket behind it is
    # solid. Keep the cap and the complete articulated habitat together, aft.
    for k in ['SpinKeel','Neck','Interlock']:
        a=s[k];p,r=pose(a);p[0]+=SHIFT
        if get(comp(a),'mobility')!=u.ComponentMobility.MOVABLE:
            comp(a).set_mobility(u.ComponentMobility.MOVABLE)
        scene(a,p,r)
    for k in ['Collar','Tunnel','Loom','Shroud','PressureDial']+[k for k in s.lookup if k.startswith(('Locker_','Louver_'))]:
        s.echo(k,'Approach',(SHIFT,0.,0.),solid=(k in ('Collar','Tunnel')))
    throughway(s)
    # Ring and pressure leaf are separate to preserve a free bore when open.
    for k in ['Shutter_L','Shutter_R']:retire(s[k])
    for name,x,external in [('AftSeal',-833.,False),('EVASeal',6.8,True)]:
        unit0(name,DOORS,(x,0.,177.),OutsideDoor=external)
    a=tpl('ORB','Collar',(-836.,0.,0.),180.)
    cabin(comp(a))
    block('ReturnDoor',(SHIFT-847.,0.,177.),(30.,618.,590.))
    for j in range(4):
        x=SHIFT-735.+j*201.
        light('Welcome'+str(j),(x,14.,315.),(x+40.,0.,86.),(.511,.763,1.),115.,121.,56.,379.)
    pin('WelcomeWarm',(SHIFT-128.,-124.,202.),(1.,.367,.138),14.,338.)
def glazing(label,center,width,height,heading):
    a=math.radians(heading)
    dims=(1.,width/1059.,height/424.)
    tpl('LFT','Window',(center[0]-284.*math.cos(a),center[1]-284.*math.sin(a),center[2]-254.*dims[2]),heading,dims,label=label)
def hall(s):
    # 18.6 m service volume with both a free zenith and a protected handrail.
    mid=-1815.;z=-199.
    for n in range(3):
        off=-1127.-621.*n
        tpl('LFT','Floor',(off,0.,z),0.,(.791,.952,1.))
        tpl('LFT','Headlining',(off,0.,134.),0.,(.792,.949,1.))
        tpl('LFT','Emergency',(off,0.,119.),0.,(.882,.963,1.))
        tpl('LFT','Trim',(off,0.,z),0.,(.837,.965,1.))
        for i in (-1,1):
            if n==2:
                tpl('LFT','TechBay',(off-45.,i*565.,z),90.*i,(.936,.826,1.56))
            else:
                glazing('Awning'+str(n)+str(i),(off-41.,i*556.,163.),632.,747.,90.*i)
            for h in (-175.,545.):
                art('Conduit',(off-41.,i*527.,h),0.,(1.56,1.,.57),'HeadRail')
            art('Conduit',(off-346.,i*524.,165.),(0.,90.,0.),(1.81,1.,.546),'Strake')
        light('Deck'+str(n),(off-65.,-53.,504.),(off,63.,-99.),(.538,.778,1.),431.,313.,108.,1014.,n==1)
        for m0 in range(6):
            # Selective worn plates over the central cargo rails.
            x=off-310.+103.*m0
            for j in (-1,1):
                tpl('LFT','Tile',(x,j*68.,z),0.,(1.074,1.166,1.))
    block('Floor',(mid,0.,-219.),(1944.,1170.,40.))
    block('LadderBack',(mid,0.,567.),(1932.,1170.,32.))
    for side in [-1,1]:
        block('Side'+str(side),(mid,side*572.,165.),(1932.,28.,791.))
        for x in (-2746.,-876.):
            # Four solids around a clear 2.8 m aperture. The player can only
            # cross through the physical doors and never bypass them at the rim.
            block('Wall',(x,side*361.,165.),(26.,418.,805.))
            block('Rim',(x,0.,177.+side*276.),(25.,315.,244.))
            if x<-2000.:
                art('Bulkhead',(x-30.,side*365.,z),180.,(.564,1.031,1.031),'SealFace')
            else:
                glazing('Observe',(x,side*389.,177.),374.,737.,0.)
                art('Conduit',(x-44.,side*531.,169.),(0.,90.,0.),(1.81,.771,.685),'Corner')
                art('Conduit',(x-40.,side*241.,171.),(0.,90.,0.),(1.81,.751,.523),'Latch')
        for x in ((-2705.,)if side<0 else(-891.,)):
            for h in [-129.,474.]:
                art('Dock',(x,0.,h-64.),0.,(.711,1.066,1.07),'Flange')
        pin('Wheel'+str(side),(-2571.,side*246.,214.),(1.,.341,.081),21.,486.)
    # Match the upper and lower wall beyond the hatch ring.
    for x in [-2720.,-890.]:
        for z0 in [-165.,343.]:
            art('Bulkhead',(x,0.,z0),180. if x<-2000 else 0.,(.451,1.25,.272),'Skirt')
def service(s):
    # Starboard flight desk, port observation flight and the lower work platform.
    tpl('ICE','Console',(-1538.,326.,-125.),0.,(.545,.692,.631))
    block('Desk',(-1038.,321.,147.),(113.,353.,77.))
    art('Dock',(-1045.,344.,37.),0.,(.865,.61,.742),'ConsolePedestal')
    s.echo('Locker_-1_3','Panel',(-276.,290.,-16.),(.791,1.,1.))
    tpl('LFT','N6',(-1398.,440.,24.),180.,.78)
    pin('Desk',(-1256.,429.,249.),(.176,.657,1.),16.,381.)
    pin('Stars',(-971.,-251.,130.),(1.,.31,.066),12.,351.)
    for x in (-2278.,-1878.,-1478.,-1078.):
        art('Rail',(x,-294.,-82.),0.,(1.,1.196,1.),'Track')
        art('Conduit',(x,-416.,-145.),0.,1.,'Spine')
    block('Track',(-1678.,-294.,-88.),(1600.,209.,14.))
    for x,y,z in [(-2276.,-371.,-201.),(-1943.,368.,-201.),(-1560.,376.,-201.),(-2297.,328.,321.)]:
        stock('Pack',x,y,.751,z)
    tpl('LFT','Handrail',(-1502.,-187.,-83.),0.,1.)
    tpl('ORB','Kit1',(-986.,-335.,-24.),-90.,1.)
    tpl('ORB','Kit0',(-1621.,-495.,75.),90.,1.,False)
    marker('Operator',(-1328.,-117.,411.),180.,Roof=568.)
    unit0('Tug',WALK,(-2361.,-296.,-78.7),0.,TravelCM=846.,RestAngle=149.,TransitSecs=6.91,OpenOnPhase=2,DisplayCycle=True)
    for j,(x,y,z,span)in enumerate([(-2096.,-282.,284.,86.),(-1625.,327.,345.,88.),(-1493.,62.,-109.,26.)]):
        unit0('Bag'+str(j),CASE,(x,y,z),(12.-j*17.,14.*j,-17.+j*20.),PhaseOffset=4.13*j,Span=span)
def run():
    s=Set('ORB',4,(-3326.,0.,178.,0.))
    import rv_stage
    extend(s);hall(s);service(s);rv_stage.exterior(s)
    out=s.save();out['intact']=fingerprint()
    return out
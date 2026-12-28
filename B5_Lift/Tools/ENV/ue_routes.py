"""Non-destructive spatial tests in the opened editor worlds. Run in UE Python.
Checks authored environment geometry only, independent of future gameplay logic.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ue_levels import *
K=u.SystemLibrary
TRACE=u.TraceTypeQuery.TRACE_TYPE_QUERY1
DEBUG=u.DrawDebugTrace.NONE
def hit_name(hit):
    if hit is None:return '-'
    try:
        tup=u.GameplayStatics.break_hit_result(hit)
        return tup[9].get_actor_label() if hasattr(tup[9],'get_actor_label') else next(x.get_actor_label() for x in tup if isinstance(x,u.Actor))
    except Exception:
        try:
            return next(x.get_actor_label() for x in hit.to_tuple() if isinstance(x,u.Actor))
        except Exception:return str(hit)[:128]
def survey(name):
    path=LEVEL+'L_'+name
    sub=u.get_editor_subsystem(u.LevelEditorSubsystem)
    if not sub.load_level(path):raise RuntimeError('Missing level '+path)
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    actors=A.get_all_level_actors()
    lookup={a.get_actor_label():a for a in actors}
    tests=[]
    def check(note,passes,detail):
        tests.append({'check':note,'ok':bool(passes),'observed':detail})
        u.log('TWE_PROBE %s %s %s %s'%(name,note,'pass' if passes else 'FAIL',detail))
    def tube(note,a,b,r=.34,h=.90,expected=False):
        hit=K.capsule_trace_single(world,vec(a),vec(b),100.*r,100.*h,TRACE,False,[],DEBUG,True)
        check(note,(hit is not None)==expected,hit_name(hit))
    def on_chassis(a):
        while a:
            if a==lookup.get('Backbone'):return True
            a=a.get_attach_parent_actor()
        return False
    driving=[a for a in actors if on_chassis(a)] if name=='ICE' else []
    def box(note,a,b,e,yaw=0,expected=False):
        hit=K.box_trace_single(world,vec(a),vec(b),u.Vector(*(100.*i for i in e)),ROTS(yaw=-yaw),TRACE,False,driving,DEBUG,True)
        check(note,(hit is not None)==expected,hit_name(hit))
    def line(a,b):
        return K.line_trace_single(world,vec(a),vec(b),TRACE,False,[],DEBUG,True)
    def ray(note,a,b,block=True):
        hit=line(a,b)
        check(note,(hit is not None)==block,hit_name(hit))
    check('PlayerStart',len([a for a in actors if isinstance(a,u.PlayerStart)])==1,len(actors))
    check('Anchors',all(name+'_'+key in lookup for key in ('Start','Reset','Objective','Reveal')),'Start Reset Objective Reveal')
    meshes=[a.static_mesh_component for a in actors if isinstance(a,u.StaticMeshActor)]
    bad=[str(c.get_name()) for c in meshes if not c.static_mesh or not c.get_materials() or not all(c.get_materials())]
    check('MeshSlots',not bad,dict(broken=bad,count=len(meshes)))
    socket_data={}
    for a in actors:
        if not isinstance(a,u.StaticMeshActor):continue
        c=a.static_mesh_component
        for key in c.get_all_socket_names():
            p=c.get_socket_location(key)
            socket_data.setdefault(str(key),[]).append([a.get_actor_label(),round(p.x,3),round(p.y,3),round(p.z,3)])
    def points(names):check('Sockets',all(n in socket_data for n in names),[(n,len(socket_data.get(n,[]))) for n in names])
    if name=='ORB':
        points(['Port_01','Port_02','Tether_01','Tether_02','Egress','PhotoGuide','SafetyEye'])
        tube('Aisle',(-7.56,0,1.77),(-1.12,.572,1.76))
        tube('Departure',(-3.207,.561,1.72),(.9,0.,1.77))
        for y in (-.54,0,.54):tube('Hatch'+str(y),(-1.542,y,1.77),(1.725,y,1.77))
        tube('Coast',(1.63,0,1.77),(4.2,1.033,1.762))
        tube('Translation',(4.2,1.033,1.762),(4.2,-1.05,1.762))
        tube('Brake',(4.2,-1.05,1.762),(9.10,-1.18,1.56))
        tube('Outboard',(9.10,-1.18,1.56),(12.,-1.57,2.61))
        ray('NearWall',(-3.6,0.,1.77),(-3.6,2.5,1.77))
        ray('SightlineEarth',(4.2,-1.05,1.762),(96.,12.5,-12.),False)
        ray('SightlineJove',(4.2,-1.05,1.762),(96.,-25.13,16.),False)
        ray('LockFace',(-5.,0,1.773),(-10.,0,1.773))
        # Close both leaves and restore. State is never saved.
        leaves=[]
        try:
            for t,label in [(1,'Shutter_L'),(-1,'Shutter_R')]:
                a=lookup[label]
                leaves.append((a,a.get_actor_location()))
                a.set_actor_location(vec((.068,t*.81,1.77)),False,True)
            tube('Closed',(-1.,0,1.77),(1.576,0,1.77),expected=True)
        finally:
            for a,old in leaves:a.set_actor_location(old,False,True)
        tube('Reopen',(-1.,0,1.77),(1.576,0,1.77))
    if name=='ICE':
        points(['Seat_Driver','Grip_L','Grip_R','Eye_Driver','SideCam','FrontBumper','TailClear'])
        from layout_contact import course
        # Conservative swept envelope includes the side camera, tyre shoulders
        # at full lock and the 7.32 m whip, leaving only 54 mm above the road.
        e=(11.41,3.53,3.66)
        Z=3.71
        box('StraightOpen',(36.,-6.6,Z),(93.,-6.6,Z),e)
        box('StraightClosed',(36.,5.2,Z),(79.,5.2,Z),e,expected=True)
        box('Divider',(36.,-.7,Z),(81.,-.7,Z),e,expected=True)
        for x in range(0,116,4):
            box('Crab'+str(x),(x,course(x)[0],Z),(x+4,course(x+4)[0],Z),e)
        # Conventional S-turn. Align with each segment's tangent. Inflate
        # both horizontal extents by the largest corner shift across a
        # half-segment, with spare room for the centreline chord error.
        for x in range(0,116,2):
            ay,h0=course(x)
            by,h1=course(x+2.)
            h=course(x+1.)[1]
            margin=.009+11.95*max(abs(h0-h),abs(h1-h))
            box('Conventional'+str(x),(x,ay,Z),(x+2.,by,Z),(e[0]+margin,e[1]+margin,e[2]),degrees(h))
        # Same positions with a 16 degree heading error. Front has cleared
        # but the left wheel of the rear axle sweeps through the centre pier.
        for yaw in (0.,-16.):
            co,si=cos(radians(yaw)),sin(radians(yaw))
            for label,dx in (('Front',8.45),('Last',-8.45)):
                x=dx*co-2.46*si
                y=-6.6+dx*si+2.46*co
                box(label+str(int(yaw)),(68.7+x,y,1.34),(69.2+x,y,1.34),(1.34,.57,1.25),yaw,yaw!=0 and dx<0)
        for x in (0.,16.,59.,70.,93.,115.):ray('Road'+str(x),(x,course(x)[0],.73),(x,course(x)[0],-.63))
        if 'ServiceDeck' in lookup:
            box('OtherHauler',(78.,6.711,2.24),(110.,6.711,2.24),(1.1,.9,.7),expected=True)
            ray('WorkLighting',(87.,1.19,3.11),(87.,1.19,.66))
        monitor=lookup['ICE_RearMonitor'].get_component_by_class(u.SceneCaptureComponent2D)
        panel=lookup['RearDisplay'].static_mesh_component
        screen=next(m for m in panel.get_materials() if m.get_name()=='MI_RearSight')
        rt=monitor.get_editor_property('texture_target')
        check('LiveMirror',u.MaterialEditingLibrary.get_material_instance_texture_parameter_value(screen,'Camera')==rt
              and monitor.get_editor_property('capture_on_movement') and lookup['ICE_RearMonitor'] in driving,rt.get_name())
        for i in range(1,7):
            for side in ('L','R'):
                turn=lookup[f'Steer_{i:02d}_{side}']
                tire=lookup[f'Roll_{i:02d}_{side}']
                check('Axle'+str(i)+side,turn.get_attach_parent_actor()==lookup['Backbone'] and
                      tire.get_attach_parent_actor()==turn and tire.root_component.mobility==u.ComponentMobility.MOVABLE,
                      round(tire.get_actor_rotation().pitch,3))
    if name=='LFT' and 'Seat_07A' in lookup:
        import ride_spec as ride
        points(['Eye','Yoke','Lock_Face'])
        mode=world.get_world_settings().get_editor_property('default_game_mode')
        check('LocalMode',mode and mode.get_name()=='BP_LFT_Mode_C',mode.get_name() if mode else 'None')
        cfg=u.get_default_object(mode)
        check('LocalPawn',cfg.get_editor_property('default_pawn_class').get_name()=='BP_LFT_Traveller_C','First person')
        check('LocalHUD',cfg.get_editor_property('hud_class').get_name()=='BP_LFT_CabinHUD_C','Seat HUD')
        controls=[a for a in actors if isinstance(a,u.LevelSequenceActor)]
        check('SingleTimeline',len(controls)==1,len(controls))
        scene=controls[0]
        cloud=load(MAT+'/M_Stratum')
        mass=load(TEX+'/V_LFT_Convection')
        res=mass.blueprint_get_built_texture_size()
        size=[round(x) for x in (res.x,res.y,res.z)]
        check('NativeCloudResolution',isinstance(mass,u.VolumeTexture) and size==[256]*3,size)
        check('LinearVolume',not mass.get_editor_property('srgb') and
              mass.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP,
              '3D RGBA linear, uncompressed')
        if hasattr(M,'get_used_textures'):
            used=sorted(x.get_name() for x in M.get_used_textures(cloud) if x)
            check('CloudDensityBound','V_LFT_Convection' in used and 'T_LFT_Convection' not in used,used)
            for key in ('PressureVisor','Laminate'):
                reflection=sorted(x.get_name() for x in M.get_used_textures(load(MAT+'/M_'+key)) if x)
                check('WeatherIn'+key,'V_LFT_Convection' in reflection and
                      'T_ORB_Clouds_Mask' not in reflection,reflection)
        old=[k for k in lookup if k.startswith('Bank_') or k in ('CloudHorizon','Condensation')]
        check('NoCloudCards',not old and 'Cumulus' in lookup and 'Stratosphere' in lookup,old)
        check('FullResolutionCloud',cloud.get_editor_property('translucency_pass')==u.MaterialTranslucencyPass.MTP_BEFORE_DOF,
              'before DOF')
        for i in range(2):
            ship=lookup['CloudScout_'+str(i)]
            wake=lookup['Ribbons_'+str(i)]
            check('Trajectory_'+str(i),wake.get_attach_parent_actor()==ship and
                  ship.root_component.mobility==u.ComponentMobility.MOVABLE,
                  wake.static_mesh_component.get_material(0).get_name())
        check('NoAutoplay',not scene.playback_settings.auto_play,'Wait for 07A')
        check('NoCuts',scene.playback_settings.disable_camera_cuts and not scene.get_sequence().find_tracks_by_type(u.MovieSceneCameraCutTrack),'Controller only')
        from sky_path import VIEWS
        for key,fov,_ in VIEWS:
            hits=[a for a in actors if a.actor_has_tag(key)]
            check('Manual_'+key,len(hits)==1 and isinstance(hits[0],u.CameraActor)
                  and hits[0].root_component.mobility==u.ComponentMobility.MOVABLE
                  and abs(hits[0].camera_component.field_of_view-fov)<.01,'One movable mount')
        for tag in ('Seat_07A','Bar_07A','PressureCoat','Helmet07A','Tending','ServicePanels','GloveL','GloveR','ArmL','ArmR','TapeL','TapeR','InertiaReel','LatchL','LatchR','FlightSuit','Confirmed','LoosePetal','WindowRose','Pocket_07B','Airlock','Entry_-1','Entry_1','Capture_L','Pin_R','LastCauseway'):
            hits=[a for a in actors if a.actor_has_tag(tag)]
            check('One_'+tag,len(hits)==1 and hits[0].get_actor_label()==tag,[v.get_actor_label() for v in hits])
        for x in (-11.52,-7.,-5.361,-4.521,-3.412,-2.151,-.78):
            ray('Walkway '+str(x),(x,.0,.644),(x,.0,-.178))
        tube('Bridge',(-11.52,0.,1.23),(-5.21,0.,1.23))
        tube('Threshold',(-5.21,0.,1.23),(-4.111,0.,1.23))
        tube('Slope',(-4.111,0.,1.23),(-2.723,0.,.957))
        tube('Aisle',(-2.723,0.,.952),(-.413,0.,.952))
        for d in (-1,1):
            tube('Rail'+str(d),(-7.11,0.,1.23),(-7.11,2.*d,1.23),expected=True)
        ray('CabinBed',(.921,.01,1.291),(.921,.01,-.533))
        eye=lookup['Seat_07A'].static_mesh_component.get_socket_location('Eye')
        check('EyeDatum',(eye-vec(ride.anchor())).length()<.51,str(eye))
        for j,y in enumerate((-.67,.123,.818)):
            point=(1.53,.248,1.498)
            ray('WindowSight'+str(j),point,(2.71,y,1.532),False)
            ray('WindowGlass'+str(j),point,(4.11,y,1.571))
        check('EmptySeat07B','Seat_07B' in lookup and 'Bar_07B' in lookup,'Near the rose')
        check('PetalOnRose',(lookup['LoosePetal'].get_actor_location()-lookup['WindowRose'].get_actor_location()).length()<.05,'Outer blade starts in blossom')
        check('ReceiverOnTrack',lookup['Airlock'].get_attach_parent_actor()==lookup['HighClamps'],'Berth follows the upper terminal')
        check('GimbalPivot',lookup['Bar_07A'].get_attach_parent_actor()==lookup['Seat_07A'],'Bar on gimbal')
        check('DeckBelowSill',lookup['PierFloor'].get_attach_parent_actor()==lookup['District'],'Pier retracts independently')
    elif name=='LFT':
        points(['Rail_01','GrabBar','Slot_01'])
        tube('Launch',(.169,2.971,1.56),(.568,1.15,2.112))
        tube('Crossing',(.568,1.15,2.112),(.406,-1.182,2.386))
        inspector=lookup['N6']
        dock=inspector.get_actor_location()
        check('N6InSlot',(dock-vec((1.451,-1.417,.831))).length()<.22,str(dock))
        # Verify the end pose, then restore the berth even on a trace error.
        try:
            inspector.set_actor_location(vec((1.451,-1.183,2.39)),False,True)
            tube('MachineShell',(.406,-1.182,2.386),(.64,-1.182,2.386),expected=True)
            ray('FingerReach',(.406,-1.182,2.48),(.82,-1.182,2.68),False)
        finally:inspector.set_actor_location(dock,False,True)
        ray('Floor',(0,.01,1.231),(0,.01,-.531))
        ray('Window',(0,0,1.75),(9.,0,1.747))
    if name=='COR':
        from relay_datum import HEIGHT,EMITTER,DECK
        points(['Lever_01','LeverPivot','Lookout','TrimPoint','Nozzle','BeamEnd'])
        x,y,z=DECK
        z+=HEIGHT+1.06
        tube('Observation',(x,y-3.42,z),(x,y+3.42,z))
        tube('ToTrimPoint',(x-2.01,y,z),(x+1.823,y,z))
        tube('FrontRail',(x+.18,y,z),(x+3.44,y,z),expected=True)
        for sign in (-1,1):
            tube('EndRail'+str(sign),(x,y+sign*2.54,z),(x,y+sign*5.24,z),expected=True)
            ray('Walkway'+str(sign),(x,y+sign*2.54,z),(x,y+sign*2.54,z-1.51))
        for key,extra in [('Nozzle',0.),('BeamEnd',11360.)]:
            m=socket_data.get(key,[])
            check('PolarAxis'+key,len(m)==1 and abs(m[0][1])+abs(m[0][2])<.15 and
                  abs(m[0][3]-(HEIGHT+EMITTER+extra)*100.)<2.,m)
        for a in ('COR_Surface','COR_Nozzle','COR_Orbit'):
            check('Datum'+a,a in lookup and 'ENV_Anchor' in lookup[a].tags,a)
        for s in (-1,1):
            tube('RailPass'+str(s),(-73.,s*1.51,4.446),(-13.,s*1.51,4.446))
            tube('Guard'+str(s),(-24.,0.,4.431),(-24.,s*3.93,4.431),expected=True)
            ray('Handrail'+str(s),(-24.,0.,4.64),(-24.,s*3.93,4.64))
            tube('StepOut'+str(s),(-31.95,.91*s,4.441),(-31.95,5.21*s,4.441))
            ray('Laminate'+str(s),(-31.41,4.51*s,4.132),(-31.41,4.51*s,2.37))
            tube('Balustrade'+str(s),(-30.401,4.123*s,4.423),(-30.401,7.61*s,4.423),expected=True)
        tube('AtLever',(-35.,.05,4.446),(-31.9,.05,4.446))
        for x in (-77.,-41.,-32.,-13.):ray('Deck'+str(x),(x,0.,4.176),(x,0.,2.815))
    return dict(tests=tests,sockets_cm=socket_data)
report={}
for key in os.getenv('TWE_CHECK','ORB').split(','):
    report[key]=survey(key)
target=CACHE/'routes.json'
target.write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
bad=[k+'.'+x['check'] for k,g in report.items() for x in g['tests'] if not x['ok']]
u.log('TWE_ROUTES '+str(sum(len(g['tests']) for g in report.values()))+' failed '+str(bad))
if bad:raise RuntimeError('Failed geometry checks '+str(bad))

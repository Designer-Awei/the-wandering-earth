"""One editable engineering master from the playable LFT sources. Metres, Z up.
No handlers or external driver scripts. Camera and mechanical keys survive a
normal interactive Blender launch. UE-only atmosphere and audio remain in UE.
"""
import sys, math, json, os, re
from pathlib import Path
import bpy
from mathutils import Quaternion, Matrix, Vector, Euler
ENV=Path(__file__).resolve().parent
sys.path.insert(0,str(ENV))
import kit, lift_path as lift, sev_route as ride, ride_spec, sky_path, lift_study, lift_finish
from math import radians
ROOT=ENV.parents[1]
OUT=ROOT/'LocalOnly/LiftQA/production'
RATE=30
LAST=round(42*RATE)+1
def moment(t):
    return max(1,min(LAST,round(RATE*t)+1))

def import_set(code, include):
    meta=json.loads((ENV/'Data'/f'{code}.json').read_text(encoding='utf8'))
    records=[x for x in meta['instances'] if include(x)]
    source=ROOT/meta['source']
    if not source.resolve().is_relative_to(ROOT) or not source.is_file():raise FileNotFoundError(source)
    parts=[x['label'] for x in records]
    points={x['label']:meta['meshes'][x['key']]['sockets'] for x in records}
    tags={name for names in points.values() for name in names}
    with bpy.data.libraries.load(str(source), link=False) as (s,d):
        missing=set(parts)-set(s.objects)
        if missing:raise ValueError((code,missing))
        # Child Empties are not appended by merely requesting the parent mesh.
        extras=[name for name in s.objects if name.split('.')[0] in tags and name not in parts]
        d.objects=parts+extras
    loaded=dict(zip(parts,d.objects[:len(parts)]))
    for x in records:
        o=loaded[x['label']]
        if not o or o.type!='MESH' or o.get('TWE_mesh')!=x['key']:
            raise ValueError((code,x['label'],'mesh ID changed'))
        if (x['parent'] and x['parent'] not in loaded) or o.parent!=loaded.get(x['parent']):
            raise ValueError((code,x['label'],'parent changed'))
        expected=Matrix.LocRotScale(Vector(x['p']),Quaternion(x['q']),Vector(x['s']))
        if any(abs(a-b)>max(.002,abs(b)*1.e-6) for row,ref in zip(o.matrix_basis,expected)
               for a,b in zip(row,ref)):
            raise ValueError((code,x['label'],'unmerged local transform'))
        o['LFT_source']=code
    anchors={o:label for label,o in loaded.items()}
    found=set()
    for name,socket in zip(extras,d.objects[len(parts):]):
        if not socket or socket.parent not in anchors:continue
        key=name.split('.')[0]
        label=anchors[socket.parent]
        pt=points[label].get(key)
        if (socket.type!='EMPTY' or pt is None or (label,key) in found or
                (socket.location-Vector(pt)).length>.001):
            raise ValueError((code,label,key,'incompatible attachment'))
        found.add((label,key))
        socket.name='Socket_'+label+'_'+key
        socket['TWE_socket']=key
        socket['LFT_source']=code
        group('14_Sockets').objects.link(socket)
    expected={(label,key) for label,entries in points.items() for key in entries}
    if expected!=found:raise ValueError((code,'missing anchors',expected-found))
    return [(x,loaded[x['label']]) for x in records]

def group(name):
    c=bpy.data.collections.get(name)
    return c if c is not None else lift_study.group(name)

def attach(objects,o,x,sector,parent=None,prefix=''):
    if not o or o.type!='MESH':raise ValueError(x)
    label=prefix+x['label']
    if label in objects:raise ValueError('Repeated part '+label)
    objects[label]=o
    o.name=label
    group(sector).objects.link(o)
    o.parent=None
    o.matrix_parent_inverse=Matrix.Identity(4)
    o.matrix_basis=Matrix.LocRotScale(Vector(x['p']),Quaternion(x['q']),Vector(x['s']))
    if parent: o.parent=objects[parent]
    if x['key'] in {'PurgeJets','Vortices','FlashSteam'}:
        o.hide_render=True
        o.hide_set(True)
    return o

def collect():
    objects={}
    cabin=import_set('LFT-01',lambda x:x['key'] not in ('Handrail','Washer'))
    car=import_set('LFT-02',lambda x:True)
    wheel=import_set('ORB-02',lambda x:x.get('zone')=='Wheel')
    # All local transforms are the engineering coordinates stored in the
    # manifests. Parents own the motion once, including the 3 relay plants.
    for x,o in sorted(car,key=lambda pair:pair[0]['label']!='District'):
        k=x['key'];zone=x.get('zone')
        region={'Launch':'07_Launch_mechanisms','Strand':'04_Cables','Transit':'08_Induction',
                'Landing':'09_Airlock','LiftPort':'06_Launch_district','Vehicle':'11_Orbital_traffic',
                'Track':'08_Induction'}.get(zone,'02_SEV02')
        if k in ('Rail','Ribbon','Stay'):region='04_Cables'
        if k in ('GuidePods','Shoe','TractionBridge','VectorBells','Chambers'):region='03_Drives'
        if k.startswith('Yard'):region='05_Service_towers'
        if k in ('PurgeJets','Vortices','FlashSteam'):region='30_UE_volume_bounds'
        parent=x['parent']
        if not parent and zone in ('Launch','LiftPort') and k not in ('District','Suspension'):
            parent='District'
        attach(objects,o,x,region,parent)
    for x,o in sorted(cabin,key=lambda pair:pair[0].get('zone')=='Rider'):
        approach=x.get('zone')=='Jetway'
        sector='13_Seat_07A' if x.get('zone')=='Rider' else '07_Launch_mechanisms' if approach else '01_Cabin'
        attach(objects,o,x,sector,
               x['parent'] or ('District' if approach else None))
    console=objects['Repeater']
    console.location=(2.217,-.365,.733)
    console.rotation_euler=(0.,radians(-27.),0.)
    console.scale=(.638,)*3
    for x,o in wheel:
        parent='Link_'+x['parent'] if x['parent'] else 'HighClamps'
        attach(objects,o,x,'12_Wheel',parent,'Link_')
        if not x['parent']:
            o.rotation_euler=(radians(-13.9),radians(-58.47),radians(22.6))
            o.scale=(6.423,)*3
    for o in objects.values():
        if o.data.animation_data or o.animation_data:raise ValueError('Unexpected pre-existing animation '+o.name)
    bounds=group('30_UE_volume_bounds')
    bounds.hide_viewport=True
    bounds.hide_render=True
    return objects

def keys(block, prop, pairs, step=False, index=-1):
    """Add a sampled action. Values remain editable in the graph editor."""
    values=list(pairs)
    for frame,val in values:
        if index<0:setattr(block,prop,val)
        else:getattr(block,prop)[index]=val
        block.keyframe_insert(data_path=prop,frame=frame,index=index)
    owner=block.id_data
    path=block.path_from_id(prop)
    for f in owner.animation_data.action.fcurves:
        if f.data_path==path and (index<0 or f.array_index==index):
            for p in f.keyframe_points:p.interpolation='CONSTANT' if step else 'LINEAR'

def span(fn,lo=0.,hi=42.,stride=3):
    a,b=moment(lo),moment(hi)
    for f in range(a,b,stride):
        yield f,fn((f-1)/RATE)
    yield b,fn((b-1)/RATE)

def passenger(obj):
    """The existing seat-space suit, shown at the end of ue_fit.pull().
    Labels and transforms stay independent of any production character rig.
    """
    def span_piece(label,a,b,length):
        o=obj[label]
        d=Vector(b)-Vector(a)
        o.location=a
        o.scale=(d.length/length,1.,1.)
        o.rotation_mode='QUATERNION'
        o.rotation_quaternion=d.to_track_quat('X','Z')
    obj['FlightSuit'].location=ride_spec.SEAT
    for side,s,join in (('L',1,.0536),('R',-1,-.0283)):
        buckle=(join,-.358,.257)
        wrist=(s*.3521,-.1924,.3501)
        obj['Latch'+side].location=buckle
        obj['Glove'+side].location=wrist
        obj['Glove'+side].rotation_euler=tuple(map(radians,(-s*8.7,-6.4,s*23.48)))
        span_piece('Tape'+side,(s*.276,-.27,.249),buckle,.25)
        span_piece('Arm'+side,(s*.317,.0143,.348),wrist,.252)
    def watch(t):
        # Default view path from the interactive seat, converted to Z up.
        yaw=7.1-9.3*lift.segment(t,3.12,10.61)+8.782*lift.segment(t,12.6,18.634)-6.6*lift.segment(t,28.46,35.172)
        pitch=-4.4
        for a,b,d in ((2.01,5.41,-7.2),(5.46,10.61,16.1),(10.964,15.624,-7.782),
                      (16.29,23.76,-4.64),(28.187,35.69,19.13),(36.12,41.466,-10.67)):
            pitch+=d*lift.segment(t,a,b)
        h=max(-76.,min(55.,(yaw-90.)*.813))
        v=max(-16.,min(21.,pitch*-.749))
        return tuple(map(radians,(v*.43,.513+v*.768,-h)))
    keys(obj['Helmet07A'],'rotation_euler',span(watch,stride=6))


def mechanism(obj):
    passenger(obj)
    def xyz(name,fn,lo=0.,hi=42.,stride=3):
        keys(obj[name],'location',span(fn,lo,hi,stride))
    def move(name,axis,fn,lo=0.,hi=42.,stride=3,step=False):
        keys(obj[name],'location',span(fn,lo,hi,stride),step=step,index=axis)
    move('District',2,lambda t:-lift.ascent(t),stride=2)
    move('HighClamps',2,lambda t:-lift.optical(t),stride=1)
    xyz('CounterCar',lift.downline)
    move('Hauler',2,lift.convoy)
    xyz('Link_SpinKeel',lift.crossing)
    for name,spin in [('Habitat',2.164),('Collector',-.712)]:
        wheel=obj['Link_Spin_'+name]
        az=wheel.rotation_euler.z
        keys(wheel,'rotation_euler',span(lambda t:az-radians(spin*t),stride=90),index=2)
    xyz('Tending',lambda t:lift.service_run(t)[0],stride=3)
    def service_rotation(t):
        p,y,r=lift.service_run(t)[1]
        return (radians(r),radians(-p),radians(-y))
    keys(obj['Tending'],'rotation_euler',span(service_rotation,stride=12))
    def orient(values):
        pitch,yaw,roll=values
        return (radians(roll),-radians(pitch),-radians(yaw))
    xyz('LoosePetal',lambda t:lift.petal(t)[0],27.7,42.,2)
    keys(obj['LoosePetal'],'rotation_euler',span(lambda t:orient(lift.petal(t)[1]),27.7,42.,2))
    flyer=obj['Surveyor']
    base=tuple(flyer.location)
    rot=tuple(flyer.rotation_euler)
    angles=(-math.degrees(rot[1]),-math.degrees(rot[2]),math.degrees(rot[0]))
    xyz('Surveyor',lambda t:lift.surveyor(t,base,angles)[0],2.4,42.,2)
    keys(flyer,'rotation_euler',span(lambda t:orient(lift.surveyor(t,base,angles)[1]),2.4,5.45,2))
    for d in (-1,1):
        side='L' if d>0 else 'R'
        xyz('Capture_'+side,lambda t:lift.capture(t,d),39.5,41.4,1)
        xyz('Pin_'+side,lambda t:lift.pin(t,d),40.7,42.,1)
        origin=obj['FeedHead_'+side].location.y
        move('FeedHead_'+side,1,lambda t:origin+d*lift.retract(t,d),0.,4.,1)
        for k in (0,1):
            name=f'Lock_{d}_{k}'
            origin=obj[name].location.y
            move(name,1,lambda t:origin-.591*d*lift.segment(t,1.36+.127*k,2.361+.117*k),1.2,2.61,1)
        move(f'Entry_{d}',1,lambda t:d*(ride_spec.GATE_OPEN+(ride_spec.GATE_CLOSED-ride_spec.GATE_OPEN)*lift.segment(t,.036,.961)),0.,1.11,1)
        move('ThermalLeaf'+side,1,lambda t:-d*ride.shell_shift(t),0.,42.,2)
    for name in ['Jetway','PierFloor','DockSeal']:
        move(name,0,lambda t:-8.613*lift.segment(t,1.064,2.77),.9,3.,1)
    for n,station in enumerate(lift.STATIONS):
        for k in range(4):
            move(f'Ram_{n}_{k}',2,lambda t:ride.magnet(t,n),station-.52,station+.52,1)
            move(f'Claw_{n}_{k}',0,lambda t:-2.61-ride.STROKE*ride.jaw(t,n),station-1.,station+.61,1)
    # A collar group moves as one rigid unit. Uninterrupted ribbons are fixed.
    for j in (-5,0,5):
        g=lift_study.place(group('04_Cables'),f'Rail phase {j}',None,(0,0,0))
        for i in (-1,1):
            for k in range(j-2,j+3):obj[f'Mag_{i}_{k}'].parent=g
        keys(g,'location',span(lambda t:lift.guide_shift(t,j),stride=1),step=True,index=2)

def finish(objects):
    kit.P.update(json.loads((ENV/'Data/materials.json').read_text(encoding='utf8')))
    # Blender disambiguates names across appended libraries. Resolve duplicates
    # only where the engineering material ID actually matches in the palette.
    used={}
    for mesh in {o.data for o in objects.values()}:
        for j,m in enumerate(mesh.materials):
            if m is None:raise ValueError('Empty material '+mesh.name)
            name=re.sub(r'\.\d{3}$','',m.name)
            if not name.startswith('MAT_') or name[4:] not in kit.P: continue
            if name not in used:
                used[name]=bpy.data.materials.get(name) or m
                used[name].name=name
            if used[name]!=m:mesh.materials[j]=used[name]
    # Match the seven wheel finishes used only by this level. No edits
    # reach the linked orbital source nor the cabin's shared materials.
    from finishes import variants
    variants(kit.P)
    wheel_mats={}
    for obj in group('12_Wheel').objects:
        for idx,mat in enumerate(obj.data.materials):
            key='Lift'+mat.name[4:]
            if key not in kit.P:continue
            if key not in wheel_mats:
                spec=kit.P[key]
                if key=='LiftCells':
                    values=spec['scalar']
                    spec.update(tex=spec['maps']['Artwork'],metal=values['Metal'],
                                rough=values['Rough'],emit=values['Glow'])
                wheel_mats[key]=kit.material(key)
            obj.data.materials[idx]=wheel_mats[key]
    lift_finish.apply(objects.values())
    for mat in used.values():
        spec=kit.P[mat.name[4:]]
        if spec.get('tex'):
            for n in mat.node_tree.nodes:
                if n.type=='TEX_IMAGE':
                    n.image=bpy.data.images.load(str(kit.SOURCES/spec['tex']),check_existing=True)
        bs=mat.node_tree.nodes.get('Principled BSDF')
        if mat.name=='MAT_GoldVisor':
            # Use the unbroken clear top layer on the tinted face plate.
            for channel,value in (('Base Color',(.108,.057,.023,1.)),('Roughness',.131),
                                  ('Metallic',.862),('Coat Weight',.47),('Coat Roughness',.075)):
                port=bs.inputs[channel]
                for link in list(port.links):mat.node_tree.links.remove(link)
                port.default_value=value
        if mat.name in ('MAT_Porthole','MAT_Defrost'):
            bs.inputs['Alpha'].default_value=.072 if mat.name=='MAT_Porthole' else .18
            bs.inputs['Roughness'].default_value=.117
            mat.diffuse_color=(.17,.27,.31,.1)
        if mat.name in ('MAT_Reaction','MAT_Magnet02','MAT_DockReady'):
            if mat.name=='MAT_Reaction':factor=lambda t:.11+9.*ride.thrust(t)
            elif mat.name=='MAT_Magnet02':factor=lambda t:.29+6.73*ride.boost(t)
            else:factor=lambda t:2.47*lift.segment(t,41.,41.56)
            keys(bs.inputs['Emission Strength'],'default_value',span(factor,stride=3))
    import lift_terrain,lift_orbit
    lift_terrain.finish(objects.values())
    lift_orbit.build(bpy.context.scene,group('19_Orbital_environment'),keys,span,moment)
    # Append may create .001 copies across the cabin and railcar files.
    # Coalesce images only when path and interpretation are both identical.
    images={}
    for img in list(bpy.data.images):
        if img.source!='FILE' or not img.filepath or not img.users:continue
        p=kit.SOURCES/Path(img.filepath).name
        if not p.is_file():p=Path(bpy.path.abspath(img.filepath))
        if not p.is_file():raise FileNotFoundError(img.filepath)
        sig=(p.resolve(),img.colorspace_settings.name,img.alpha_mode)
        if sig in images and img.packed_file is None:
            img.user_remap(images[sig])
            if not img.users:bpy.data.images.remove(img)
            continue
        images[sig]=img
        img.filepath='//'+os.path.relpath(p,OUT).replace(os.sep,'/')


def light():
    col=lift_study.lighting()
    for lamp in col.objects:
        if lamp.name.startswith('Jet_reflector'):
            keys(lamp.data,'energy',span(lambda t:16.+643.*ride.thrust(t),stride=3))
        if lamp.name in ('Hangar_Return','Roller_reflector','Ground'):
            peak=lamp.data.energy
            residual=.152 if lamp.name=='Ground' else .026
            keys(lamp.data,'energy',span(lambda t:peak*(1.-(1.-residual)*lift.segment(t,8.,22.)),stride=12))
        if lamp.name=='Late_Sun':
            # Keep the car facing a low raking sun as the valley falls away.
            keys(lamp.data,'energy',span(lambda t:5.15-3.474*lift.segment(t,7.,16.)+
                        2.79*lift.segment(t,21.,35.),stride=12))
    bg=bpy.context.scene.world.node_tree.nodes.get('Background')
    keys(bg.inputs['Strength'],'default_value',span(lambda t:.63-.52*lift.segment(t,12.,26.)+
                .246*lift.segment(t,26.,31.),stride=12))
    # A broad reflected component from the Earth, independent of the sunset.
    light=bpy.data.lights.new('Earth_bounce','SUN')
    light.color=(.386,.601,1.)
    light.angle=radians(31.)
    lift_study.place(col,'Earth_bounce',light,(4.2,-1.75,-8.1),(0.,0.,2.))
    keys(light,'energy',span(lambda t:.083+.474*lift.segment(t,11.5,28.),stride=12))
    for i,(name,xyz,target,power,size,rgb) in enumerate([
        ('Hatch',(-6.2,0.,3.7),(-5.9,0.,1.48),29,(1.6,.11),(1.,.641,.32)),
        ('Aisle',(-1.32,0.,3.03),(-1.32,0.,.1),49,(1.9,.8),(.584,.737,1.)),
        ('Boarding',(-8.3,0.,3.16),(-8.3,0.,.4),103,(4.4,.53),(.71,.8,1.)),
        ('PortRim',(.4,.63,2.84),(1.33,.412,.3),48,(1.6,.471),(1.,.726,.479)),
        ('Window_reflection',(2.148,-.473,2.008),(1.133,.201,1.248),72.,(1.17,.694),(.701,.853,1.)),
        ('Cabin_bounce',(.627,1.127,1.896),(1.12,.233,1.39),43.,(.98,.169),(1.,.568,.297)),
        ('QuaySpill',(11.93,-3.74,6.74),(6.411,0.,1.),4600,(4.13,3.21),(1.,.53,.24))]):
        data=bpy.data.lights.new(name,'AREA')
        data.shape='RECTANGLE'
        data.size,data.size_y=size
        data.color=rgb
        data.energy=power
        o=lift_study.place(col,name,data,xyz,target)
        o.visible_camera=False
        if name in ('Window_reflection','Cabin_bounce'):
            data.spread=radians(92.)
            def cabin_light(t):
                profile=(.27+.57*lift.segment(t,5.,20.)+.35*lift.segment(t,26.,27.8)*
                         (1.-lift.segment(t,29.4,30.8)))
                return power*profile
            keys(data,'energy',span(cabin_light,stride=6))
        if name in ('Boarding','QuaySpill'):o.parent=bpy.data.objects['District']

def camera(label,p,aim,fov,roll=0):
    data=bpy.data.cameras.new(label)
    data.angle=radians(fov)
    data.clip_start=.044;data.clip_end=162000.
    ob=lift_study.place(group('20_Inspection'),label,data,p,aim)
    ob.rotation_mode='QUATERNION'
    ob.rotation_quaternion=(Vector(aim)-Vector(p)).to_track_quat('-Z','Y') @ Quaternion((0,0,1),radians(roll))
    return ob

def cameras(sc):
    camera('Platform',(-19.27,-31.8,4.87),(.03,-.793,5.83),66.)
    camera('Sill',(1.321,-.243,1.503),(9.,-.835,1.31),88.)
    camera('ArrivalWalk',(-11.38,0.,1.528),(-3.22,0.,1.43),74.)
    camera('Quarter',(-36.,-17.53,7.93),(-.68,0.,2.11),55.)
    camera('Balcony',(33.,-17.48,7.01),(-.68,0.,2.13),58.)
    camera('Machinery',(-13.23,-16.74,8.174),(-4.97,-9.02,4.71),49.)
    camera('Overhead',(-22.,-15.,43.),(-.68,0.,2.3),50.)
    camera('Underside',(.74,-4.92,-38.),(-.68,0.,2.3),52.)
    camera('Station',(-103.,-91.,55.),(-.68,0.,1.61),49.)
    for label,fov,route in sky_path.VIEWS:
        cam=camera('Ride_'+label,*sky_path.mount(route,0.)[:2],fov)
        if label=='Trailing':sc.camera=cam
        last=None
        positions=[];rotations=[];lenses=[];apertures=[]
        for frame,(p,target,roll) in span(lambda t:sky_path.mount(route,t),stride=2):
            rot=(Vector(target)-Vector(p)).to_track_quat('-Z','Y') @ Quaternion((0,0,1),radians(roll))
            if last is not None and rot.dot(last)<0.:rot.negate()
            last=rot.copy()
            positions.append((frame,p));rotations.append((frame,rot))
            if label=='Underslung':
                ang,depth=sky_path.close_lens((frame-1)/RATE)
                lenses.append((frame,cam.data.sensor_width*.5/math.tan(radians(ang*.5))))
                apertures.append((frame,1./((1.-depth)/64.+depth/1.72)))
        keys(cam,'location',positions)
        keys(cam,'rotation_quaternion',rotations)
        if lenses:
            keys(cam.data,'lens',lenses)
            cam.data.dof.use_dof=True
            cam.data.dof.focus_distance=2.78
            keys(cam.data.dof,'aperture_fstop',apertures)
    for label,t in [('Boarding',0.),('Release',1.31),('Ignition',2.49),('Free of platform',4.97),
                    ('Climb',8.79),('Relay 01',13.88),('Relay 02',23.26),('Service pass',25.34),
                    ('Relay 03',33.72),('Rendezvous',37.62),('Dock',41.83)]:
        sc.timeline_markers.new(label,frame=moment(t))
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.clip_end=162000.;v.clip_start=.083
            v.overlay.show_overlays=False
            v.shading.color_type='MATERIAL'
            v.shading.show_cavity=True
            v.region_3d.view_location=(-.68,0,2.74)
            v.region_3d.view_distance=30.
            v.region_3d.view_rotation=(Vector((-.68,0,2.74))-Vector((-35.,-17.,7.))).to_track_quat('-Z','Y')
            v.region_3d.view_perspective='PERSP'

def create():
    if not bpy.app.background or bpy.data.filepath:raise RuntimeError('Fresh background session required')
    name=sys.argv[sys.argv.index('--')+1]
    if not re.fullmatch('[a-zA-Z0-9_]+',name):raise ValueError(name)
    global OUT
    if '--publish' in sys.argv:OUT=ROOT/'Blender/Assemblies/LFT'
    OUT.mkdir(exist_ok=True,parents=True)
    dst=OUT/(name+'.blend')
    if dst.exists():raise FileExistsError(dst)
    kit.reset()
    sc=bpy.context.scene
    sc.name='LFT_Assembly'
    sc.render.engine='CYCLES'
    sc.render.fps=RATE;sc.frame_start=1;sc.frame_end=LAST
    sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='METERS'
    objects=collect()
    print('TWE_ASSEMBLY_LAYOUT',len(objects),flush=True)
    mechanism(objects)
    light()
    finish(objects)
    import lift_plume,lift_steam,lift_valley
    lift_plume.build(objects,group('16_Powered_flight'))
    lift_steam.build(objects,group('17_Launch_steam'))
    lift_valley.build(objects,group('18_Valley_cloud'))
    cameras(sc)
    sc.frame_set(moment(5.31))
    sc['Usage']='Metres. Local editable meshes and keyed hardware. Press Home in the Timeline. F150 ascent, F417 first gate, F1130 station.'
    sc['Scope']='Editable machinery, motion, volumetric steam, clouds and curved Earth. UE L_LFT owns the real-time shaders, passengers, controls, HUD and sound.'
    sc['Socket_count']=len(group('14_Sockets').objects)
    sc['Socket_contract']='Local metre offsets, names from the ENV manifests. See collection 14_Sockets.'
    sc.render.filepath='//review/'
    sc.render.film_transparent=False
    for o in bpy.context.selected_objects:o.select_set(False)
    bpy.context.view_layer.objects.active=objects['OuterSkin']
    bpy.context.view_layer.update()
    # Save in the same folder to keep all texture paths relative. Incomplete
    # writes never shadow the canonical filename, and artist edits win races.
    stage=dst.with_name(name+'.working.blend')
    if stage.exists():raise FileExistsError(stage)
    if bpy.ops.wm.save_as_mainfile(filepath=str(stage),compress=True,relative_remap=False,copy=True)!={'FINISHED'}:
        raise RuntimeError('Save failed')
    if dst.exists():raise FileExistsError(dst)
    stage.rename(dst)
    print('TWE_ASSEMBLY_OK',dst,len(objects),len(bpy.data.actions),len(bpy.data.cameras),sc['Socket_count'])
if __name__=='__main__':create()

"""One physical ICE battery, driven by the pilot's chapter clock.

The existing Pod_2 is the load. Leave its attachment completely alone during
the road journey. Release it once, then use the same visual centre that the
pilot camera and objective use. The carrier is part of the garage, never the
truck. L_Return reuses the same rig with the load on the fixed receiving pad.
"""
from journeyset import *
from touch import solid
from ps_models import MAT
from story import curve,ramp,lerp
from ps_western import addasset

MESHES='Console Lever Lamp Receiver Plate Guide Runway Bridge Carrier Risers Jaws'.split()
SLOT='Pod_2'
PAD=(12865.,-674.,0.)
PARK=(10875.,660.,0.)
PALLET=(12865.,-674.,294.)
POD_CENTRE=145.8
MAST=989.
TRUSSES=(10049.,11633.,13217.)
POD=me('FreightPod')
AGE=me('FreightTime')
READY=me('FreightReceived')
GRIP=me('FreightGrip')
OPEN=me('FreightReleased')
PIVOT=me('FreightPosition')
YAW=me('FreightAngle')

def prepare():
    assert W.name=='B5_Horizon' and E==W/'PolarShift_R4'
    # Never silently bind the aft pod if this delivery changes.
    info=read(B/'Data/Location_ICE.json')
    row,=[r for r in info if SLOT in r.get('tags',())]
    assert row['mesh']=='SM_ICE_01_Pod' and not row['collides']
    assert math.dist(row['pos'],[8.4,0.,387.4])<.05
    assert math.dist(row['bounds'][0],[8.4,0.,533.2])<.05
    return {k:addasset('Freight'+k,False,ARG=='freight') for k in MESHES}

def clear_ceiling():
    """Keep the authored garage intact. Recess only those overhead conduit
    banks which enter the crane's travel. Never save an ICE source map.
    """
    assert W.name=='B5_Horizon' and E==W/'PolarShift_R4'
    report=[]
    conduit=load(geo('Conduit'),u.StaticMesh)
    for chapter in (1,6):
        key=storyworld(chapter)
        assert key in ('/Game/Polar/Maps/L_Road','/Game/Polar/Maps/L_Return')
        assert LEVEL.load_level(key)
        world=EDITOR.get_editor_world()
        assert world.get_path_name().startswith(key+'.')
        actors=list(ACTORS.get_all_level_actors())
        pod,=[a for a in actors if SLOT in map(str,get(a,'tags'))]
        assert isinstance(pod,u.StaticMeshActor) and comp(pod).static_mesh.get_name()=='SM_ICE_01_Pod'
        assert get(comp(pod),'mobility')==u.ComponentMobility.MOVABLE
        controls,=[a for a in actors if a.get_class()==cl(TRUCK)]
        assert get(controls,'TruckBackbone')
        banks=[a for a in actors if a.get_actor_label().startswith('PS07_Truss')
               and isinstance(a,u.StaticMeshActor) and comp(a).static_mesh==conduit]
        changes=[]
        for x in TRUSSES:
            bank,=[a for a in banks if abs(a.get_actor_location().x-x)<.3 and abs(a.get_actor_location().y)<.3]
            p=bank.get_actor_location()
            size=bank.get_actor_scale3d()
            assert abs(size.x-6.754)<.01 and abs(size.y-1.6)<.01
            if abs(p.z-1075.)<.05 and abs(size.z-.32)<.001:continue
            assert abs(p.z-1062.)<.05 and abs(size.z-1.85)<.001,(key,x,p.z,size.z)
            changes.append(dict(label=bank.get_actor_label(),x=x,old=[p.z,size.z],new=[1075.,.32]))
            bank.modify()
            bank.set_actor_scale3d(V(size.x,size.y,.32))
            bank.set_actor_location(V(p.x,p.y,1075.),False,True)
            assert abs(bank.get_actor_location().z-1075.)<.05
        record=dict(map=key,changes=changes,pod=pod.get_actor_label(),control=controls.get_actor_label(),
                    ceiling_cm=1060.88,beam_bottom_cm=1055.48,load_top_cm=1047.58,clear_aisle_y=0.)
        if changes:
            assert u.EditorLoadingAndSavingUtils.save_map(world,key)
        report.append(record)
    return report

def fields(p):
    group='04   Emergency power transfer'
    p['FreightPod']=(BL.get_object_reference_type(u.Actor),None,group)
    vars0(p,'FreightTime FreightAngle FreightGrip FreightMoor FreightRetract',group)
    vars0(p,'FreightPosition FreightPickup FreightControlPoint',group,VEC,None)
    vars0(p,'FreightReceived FreightReleased FreightDetached FreightParked FreightLights',group,FLAG,False)

def configure(bp):
    def part(key,asset,pos=(0.,0.,0.),yaw=0.,parent='',size=(1.,1.,1.),flux=False):
        c=sub(bp,key,u.StaticMeshComponent,parent)
        c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_static_mesh(load(geo('Freight'+asset),u.StaticMesh))
        nocollide(c)
        props(c,relative_location=V(*pos),relative_rotation=R(yaw=yaw),
              relative_scale3d=V(*size),cast_shadow=not flux,cast_hidden_shadow=False)
        if flux:c.set_material(0,load(MAT+'/M_PS_Flux',u.Material))
    def light(key,pos,rgb,reach,parent=''):
        c=sub(bp,key,u.PointLightComponent,parent)
        c.set_mobility(u.ComponentMobility.MOVABLE)
        props(c,relative_location=V(*pos),attenuation_radius=reach,source_radius=14.,
              intensity_units=u.LightUnits.CANDELAS,affect_translucent_lighting=False)
        c.set_light_color(u.LinearColor(*rgb,1.),False)
        c.set_cast_shadows(False);c.set_intensity(0.)
    part('FreightPanel','Console',(0.,-345.,152.),90.)
    part('FreightHandle','Lever',(-14.,0.,-10.4),0.,'FreightPanel')
    part('FreightIndicator','Lamp',(-13.,0.,-28.4),0.,'FreightPanel',flux=True)
    light('FreightAmber',(-27.,0.,7.),(1.,.403,.078),174.,'FreightPanel')
    light('FreightGreen',(-25.,0.,-13.),(.066,1.,.435),158.,'FreightPanel')
    part('FreightStand','Receiver',PAD)
    part('FreightPlaque','Plate',(12865.,-396.,58.),-90.)
    part('FreightReady','Lamp',(12865.,-388.,101.),-90.,size=(1.16,3.16,2.52),flux=True)
    light('FreightDockLight',(12856.,-356.,125.),(.119,1.,.413),427.)
    solid(bp,'FreightBarrier',(12865.,-674.,74.),(266.,271.,74.))
    # The standing load follows its own shape above the raised pad, leaving
    # the approach along y=0 and the base threshold completely clear.
    solid(bp,'FreightBody',(12865.,-674.,294.),(257.,252.,144.))
    part('FreightWay','Guide',(12298.,0.,2.72),flux=True)
    part('FreightRails','Runway',(11406.,0.,1012.))
    part('FreightSpan','Bridge',(PARK[0],0.,MAST))
    part('FreightCrab','Carrier',(PARK[0],PARK[1],MAST))
    part('FreightStems','Risers',(PARK[0],PARK[1],924.),size=(1.,1.,.65))
    part('FreightClamp','Jaws',(PARK[0],PARK[1],924.))
    light('FreightWork',(10875.,660.,886.),(1.,.623,.295),667.)

def watts(key,amount):
    return call('LightComponent.SetIntensity',me(key),amount)

def begin():
    # One lookup at BeginPlay. Do not search every frame or touch Pod_1.
    return [
        bind('freightPods',g('GetAllActorsWithTag',q(SLOT))),
        iff(eq(call('KismetArrayLibrary.Array_Length','freightPods'),1),
            put('FreightPod',call('|GetArrayItem','freightPods'))),
        put('FreightPickup',vector(PARK[0],PARK[1],533.2)),
        put('FreightRetract',choose(eq(sattr('Chapter'),6),1.,0.)),
        tint('FreightIndicator',vector(1.,.306,.034)),
        tint('FreightReady',vector(1.,.386,.038)),
        tint('FreightWay',vector(.055,.943,.489)),
        mat('FreightReady','Power',.427),mat('FreightWay','Power',.019)]

def desk():
    return fn('FreightDesk',
        at('FreightPanel',me('FreightControlPoint'),compose(me('Axes'),rot(0.,90.)),True),
        at('FreightHandle',vector(-14.,0.,-10.4),rot(mix(2.,78.,curve(GRIP)))),
        iff(READY,iff(inv(me('FreightLights')),[
            put('FreightLights',True),
            tint('FreightIndicator',vector(.039,.97,.333)),
            tint('FreightReady',vector(.039,.97,.333)),
            mat('FreightReady','Power',3.24),mat('FreightIndicator','Power',2.82),
            mat('FreightWay','Power',1.75),watts('FreightDockLight',47.),
            watts('FreightGreen',7.4),watts('FreightAmber',0.)
        ]),[
            bind('lampLevel',choose(OPEN,plus(2.2,mul(.77,m('Sin',mul(AGE,12.8)))),
                 choose(me('FreightParked'),plus(1.43,mul(2.3,GRIP)),.126))),
            mat('FreightIndicator','Power','lampLevel'),
            watts('FreightAmber',mul(3.17,'lampLevel'))]))

def lift():
    # Travel is controlled by CargoFocus, the same vector as the camera.
    # Top frame and tips are rigid. Only the polished riser tubes extend.
    return fn('FreightHoist',
        bind('(bx by bz)',m('BreakVector',PIVOT)),
        bind('head',plus('bz',54.2)),
        bind('stowedZ',mix('head',924.,me('FreightRetract'))),
        bind('clampZ',mix(924.,'stowedZ',ramp(AGE,0.,.48))),
        bind('grabAt',vector('bx','by','clampZ')),
        at('FreightSpan',vector('bx',0.,MAST),rot(),True),
        at('FreightCrab',vector('bx','by',MAST),rot(0.,YAW),True),
        at('FreightClamp','grabAt',rot(0.,YAW),True),
        at('FreightStems','grabAt',rot(0.,YAW),True),
        component('FreightStems','SetWorldScale3D',vector(1.,1.,mul(.01,peak(1.,minus(MAST,'clampZ'))))),
        at('FreightWork',vector('bx',minus('by',336.),minus('clampZ',84.)),rot(),True),
        watts('FreightWork',choose(both(OPEN,inv(READY)),135.,choose(me('FreightParked'),24.,0.))))

def delivery():
    def pilot0(k):return call(HERO+'.'+k,'freightPilot')
    return fn('FreightTransfer',
        bind('freightPilot',cast(HERO,g('GetPlayerCharacter',0))),
        iff(both(isvalid('freightPilot'),isvalid(POD)),[
            put('FreightReceived',either(eq(sattr('Chapter'),6),pilot0('PowerDocked'))),
            put('FreightReleased',either(READY,pilot0('CargoFreed'))),
            put('FreightGrip',choose(OPEN,1.,clamp(pilot0('CargoGrip')))),
            put('FreightTime',choose(READY,6.,pilot0('UnloadingAge'))),
            put('FreightParked',both(eq(sattr('Chapter'),1),inv(pilot0('Driving')),eq(pilot0('Checkpoint'),5))),
            put('FreightControlPoint',plus(sattr('CabinOrigin'),m('GreaterGreater_VectorRotator',vector(0.,-345.,152.),me('Axes')))),
            user('FreightDesk'),
            iff(OPEN,[
                iff(inv(me('FreightDetached')),[
                    call('Actor.K2_DetachFromActor',POD,q('KeepWorld'),q('KeepWorld'),q('KeepWorld')),
                    put('FreightDetached',True)]),
                put('FreightPosition',cvec(READY,vector(*PALLET),
                    cvec(gt(AGE,0.),pilot0('CargoFocus'),me('FreightPickup')))),
                put('FreightAngle',mul(sattr('LoadAngle'),minus(1.,ramp(AGE,.52,1.63)))),
                iff(READY,sm('FreightRetract',1.,.83,True)),
                call('Actor.K2_SetActorLocationAndRotation',POD,minus(PIVOT,vector(0.,0.,POD_CENTRE)),rot(0.,YAW),False,False),
                at('FreightBody',PIVOT,rot(0.,YAW),True),
                user('FreightHoist')
            ],[
                iff(me('FreightParked'),put('FreightPickup',plus(sattr('CabinOrigin'),
                    m('GreaterGreater_VectorRotator',vector(8.4,0.,533.2),me('Axes'))))),
                sm('FreightMoor',select(me('FreightParked')),1.18,True),
                put('FreightPosition',lerp(vector(PARK[0],PARK[1],533.2),me('FreightPickup'),curve(me('FreightMoor')))),
                put('FreightAngle',mul(sattr('LoadAngle'),curve(me('FreightMoor')))),
                at('FreightBody',plus(actorpos(POD),vector(0.,0.,POD_CENTRE)),me('Axes'),True),
                user('FreightHoist')
            ])
        ]))

def functions():
    return [desk(),lift(),delivery()]

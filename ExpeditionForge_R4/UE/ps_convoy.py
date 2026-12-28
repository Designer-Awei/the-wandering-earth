"""Drive the *actual movable actors* of the teammate's ICE map. The second 8-axle tipper stays separate."""
from journeyset import *
from touch import *
from story import ramp
import kit
import freight_lift
AXES=[(i,j,'_%02d_'%i+j) for i in range(1,7)for j in 'LR']
WHEELS=['Steer'+k for i,j,k in AXES]+['Roll'+k for i,j,k in AXES]
SPRAY=['Mist'+k for i,j,k in AXES]
LIGHTS=['Stop_1','Stop_-1']
PARTS=['Backbone','Yoke','Wiper_L','Wiper_R','Rime','Console','FreightShutter']+WHEELS+SPRAY
def partkey(k):return 'Truck'+k.replace('_','').replace('-','N')
def piece(k):return me(partkey(k))
def comp0(k):return call('StaticMeshActor.StaticMeshComponent',piece(k))
def orient(k,r):return call('Actor.K2_SetActorRelativeRotation',piece(k),r,False,False)
def paint(k,key,v):return call('MeshComponent.SetScalarParameterValueOnMaterials',comp0(k),q(key),v)
def off(p):
    return plus(sattr('CabinOrigin'),*(scale(b(me('Axes')),v)for b,v in zip((forward,right,up),p) if v))
def stamp():
    return fn('PrintTracks',
        bind('delta',minus(sattr('TravelOdo'),me('MarkAt'))),
        iff(ge(ab('delta'),76.788),[
            bind('mark',minus(off((-845.,0.,-.34)),me('MarkVector'))),
            bind('length',vsize('mark')),
            iff(both(gt('length',42.),lt('length',208.)),[
                bind('frame',m('FindLookAtRotation',me('MarkVector'),off((-845.,0.,-.34)))),
                bind('footprint',plus(me('MarkVector'),scale('mark',.5),vector(0.,0.,1.1))),
                *(call('InstancedStaticMeshComponent.AddInstance',me('Tracks'),m('MakeTransform',
                    plus('footprint',scale(right(me('Axes')),k*246.)),'frame',vector(mul('length',.013315),1.,1.)),True)for k in [-1.,1.])
            ]),
            put('MarkAt',sattr('TravelOdo')),put('MarkVector',off((-845.,0.,-.34))),
            put('MarkNumber',plus(me('MarkNumber'),1)),
            iff(gt(me('MarkNumber'),310),[call('InstancedStaticMeshComponent.ClearInstances',me('Tracks')),put('MarkNumber',0)])]))
def axlework(rot0):
    a=sattr('Steer')
    turn=[]
    for i,j,k in AXES:
        angle=choose(sattr('Crab'),a,mul(a,[1.,.607,.205,-.205,-.607,-1.][i-1]))
        turn.extend([orient('Steer'+k,rot(0.,angle)),orient('Roll'+k,rot(plus('spin',rot0['Roll'+k])))])
    return fn('WheelSet',
        bind('spin',angle0(mul(-.4275803,sattr('TravelOdo')))),*turn)
def angle0(a):return m('NormalizeAxis',a)
def weather():
    # Start above the atmosphere, then cut through a bank of blown ice and
    # settle to driving visibility as the player takes the seat.
    node='sky'
    def set0(n,x):return call('ExponentialHeightFogComponent.Set'+n,node,x)
    t=sattr('CutTime')
    return fn('StormFront',
        iff(both(isvalid(me('AirColumn')),inv(me('Calm'))),[
            bind('sky',call('ExponentialHeightFog.Component',me('AirColumn'))),
            iff(sattr('Cutscene'),[
                bind('cold',minus(1.,ramp(t,14.,18.59))),
                bind('haze',choose(lt(t,9.665),0.,plus(.038,mul('cold',plus(.145,mul(.016,m('Sin',mul(1.343,t)))))))),
                set0('FogCutoffDistance',choose(lt(t,9.665),31900.,0.)),
                set0('VolumetricFogExtinctionScale',choose(lt(t,9.665),.001,mix(.576,.814,'cold'))),
                set0('FogDensity','haze')
            ],[set0('FogDensity',.038),set0('VolumetricFogExtinctionScale',.576),set0('FogCutoffDistance',0.),put('Calm',True)])
        ]))
def cockpit():
    duration=me('WiperPhase')
    gg=clamp(div(duration,1.654))
    return fn('Glass',
        increment('WiperPhase',me('StepSeconds')),increment('ClearTime',me('StepSeconds')),
        iff(either(gt(duration,mix(5.82,3.2,clamp(mul(ab(sattr('RouteSpeed')),.00074)))),both(tap('R'),gt(duration,1.632))),[put('WiperPhase',0.),iff(both(inv(sattr('Cutscene')),sattr('OnRoad')),play('Wipe',choose(eq(sattr('CameraID'),0),.163,.093),.944))]),
        bind('onGlass',both(sattr('OnRoad'),eq(sattr('CameraID'),0),inv(sattr('Cutscene')))),
        bind('driverBody',both(sattr('OnRoad'),inv('onGlass'))),
        bind('parked',both(sattr('Cutscene'),eq(sattr('Chapter'),1))),
        bind('stroke',choose('parked',.071,mul(.5,minus(1.,m('Cos',mul(6.28318531,gg)))))),
        iff(gt('stroke',.81),put('ClearTime',0.)),
        orient('Yoke',rot(-32.085638,0.,sattr('Signal'))),
        orient('Wiper_L',rot(16.348172,0.,mul(88.,'stroke'))),
        orient('Wiper_R',rot(16.348172,0.,mul(-88.,'stroke'))),
        paint('Rime','Stroke','stroke'),
        paint('Rime','Wiped',choose('parked',.18,minus(1.,mul(.68,clamp(mul(.24,me('ClearTime'))))))),
        paint('Rime','Density',choose('parked',.953,.827)),
        at('Driver',off(TCP['driver']),me('Axes'),True),
        *armupdate('Driver','onGlass',div(plus(32.,sattr('Signal')),15.)),
        at('PilotBody',off(TCP['driver']),me('Axes'),True),
        *armupdate('PilotBody','driverBody',div(plus(32.,sattr('Signal')),15.)),
        *kit.show('driverBody',False),
        increment('CabClock',me('StepSeconds')),
        iff(ge(me('CabClock'),.121),[
            put('CabClock',0.),
            iff('onGlass',[
                paint('Console','SpeedKph',mul(.036,ab(sattr('RouteSpeed')))),
                paint('Console','RearDistance',peak(0.,minus(73.6,mul(.01,dot(sattr('CabinOrigin'),vector(1.,0.,0.)))))),
                *(paint('Console','Steer%02d'%i,choose(sattr('Crab'),sattr('Steer'),mul(sattr('Steer'),factor))) for i,factor in enumerate([1.,.607,.205,-.205,-.607,-1.],1)),
                call('SceneCaptureComponent2D.CaptureScene',call('SceneCapture2D.CaptureComponent2D',me('Blindspot')))]),
            bind('mist',mul(.01,ab(sattr('RouteSpeed')))),
            *(paint(k,'Speed','mist')for k in SPRAY),*(paint(k,'Slip',sattr('BrakeEff'))for k in SPRAY)
        ]))
def run():
    if ARG=='rails':
        assert W.name=='B5_Horizon' and E==W/'PolarShift_R4'
        return {k:freight_lift.addasset('Freight'+k,False,True) for k in ('Runway','Bridge')}
    if ARG=='sill':
        assert W.name=='B5_Horizon' and E==W/'PolarShift_R4'
        freight_lift.addasset('FreightConsole',False,True)
    freight=freight_lift.prepare()
    p={'RouteNode':(sceneclass(NODE),None,'01   Drive')}
    for k in PARTS:
        p[partkey(k)]=(BL.get_object_reference_type(u.StaticMeshActor.static_class()),None,'02   ICE parts',k,True)
    p['AirColumn']=(BL.get_object_reference_type(u.ExponentialHeightFog.static_class()),None,'02   ICE parts','Station fog',True)
    p['Blindspot']=(BL.get_object_reference_type(u.SceneCapture2D.static_class()),None,'02   ICE parts','ICE_RearMonitor',True)
    vars0(p,'Axes','03   Chassis',ROT,None);vars0(p,'MarkVector','03   Chassis',VEC,None)
    vars0(p,'MarkNumber','03   Chassis',INT,0)
    vars0(p,'StepSeconds CabClock MarkAt WiperPhase ClearTime Seal','03   Chassis')
    vars0(p,'Started Calm','03   Chassis',FLAG,False)
    freight_lift.fields(p)
    rows=read(B/'Data/Location_ICE.json')
    rot0={r['label']:r['rot'][1]for r in rows}
    table=[stamp(),axlework(rot0),cockpit(),weather(),*freight_lift.functions()]
    b=setupbp(TRUCK,u.Actor,p,graphlabels(table))
    def config():
        gloves(b,'Driver',TCP['driver'])
        gloves(b,'PilotBody',TCP['driver'],full=True);kit.pieces(b)
        k=sub(b,'Tracks',u.InstancedStaticMeshComponent)
        k.set_static_mesh(load(path('ICE','Stamp')));nocollide(k)
        k.set_mobility(u.ComponentMobility.MOVABLE)
        k.set_cast_shadow(False);k.set_cull_distances(5500,7150)
        hull=solid(b,'WalkAround',(0.,0.,376.),(1110.,324.,355.))
        freight_lift.configure(b)
        defaults(b,p)
    config();build(b)
    # Tick after the player's movement. Steering, hands and eyes see one state.
    begin=ev('self.ReceiveBeginPlay',*routequery(),*armstart('Driver','Yoke'),*armstart('PilotBody','RiderCab'),*kit.connections('PilotBody'),*kit.show(False,False),
        bind('pilot',g('GetPlayerCharacter',0)),iff(isvalid('pilot'),user('AddTickPrerequisiteActor','pilot')),
        put('WiperPhase',2.861),iff(isvalid(me('RouteNode')),[
            put('Seal',select(eq(sattr('Chapter'),6))),*freight_lift.begin()]))
    tick=ev('self.ReceiveTick',put('StepSeconds','DeltaSeconds'),
        iff(isvalid(me('RouteNode')),iff(both(inv(sattr('Paused')),isvalid(piece('Backbone'))),[
            sm('Seal',select(sattr('DriveDoor')),.323,True),
            call('Actor.K2_SetActorLocation',piece('FreightShutter'),vector(6200.,660.,mul(1120.,minus(1.,me('Seal')))),False,False),
            setattr0('GateAlpha',minus(1.,me('Seal'))),
            put('Axes',rot(sattr('Grade'),sattr('LoadAngle'),sattr('RollCab'))),
            call('Actor.K2_SetActorLocationAndRotation',piece('Backbone'),sattr('CabinOrigin'),me('Axes'),False,False),
            at('WalkAround',off((0.,0.,376.)),me('Axes'),True),
            user('FreightTransfer'),
            user('WheelSet'),user('Glass'),user('PrintTracks'),iff(eq(sattr('Chapter'),1),user('StormFront'))
        ])))
    out=graph(b,form([*table,begin,tick]))
    config();save(b)
    return dict(size=len(out),parts=PARTS,freight=freight,garage=freight_lift.clear_ceiling())


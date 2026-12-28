"""Offline motion and behaviour for occupied and remote maintenance units."""
from sector import *
import kit,cutdriver,rg_pose,rg_tactics,rg_contact
from ps_models import MAT
D=me('StepSeconds');AGE=me('Clock');U=me('Unit');SP=me('Vacuum');AL=me('Alert')
PR=me('Prowler');DOWN=me('Dormant');AIM=me('Focusing')
ROOT=actorpos()
HOT=vector(1.,.012,.004)
RIG='RigBody'
def defs():
    p={}
    for k,w in [('Radius',127.),('Speed',.765),('FloatSpan',116.),('CloseRange',1685.),('Period',3.66),('Offset',.36),('Force',9.),('WarningTime',1.21)]:
        p[k]=(REAL,w,'01   Route',k,True)
    p['FirstStage']=(INT,0,'01   Route','Wait for mission step',True)
    p['Prowler']=(FLAG,False,'01   Route','Free-flyer or suit',True)
    p['RouteNode']=(sceneclass(NODE),None,'02   Condition')
    p['Unit']=(BL.get_object_reference_type(u.Character),None,'02   Condition')
    vars0(p,'SurfaceFound Focusing Alert Vacuum ClearSight Flew Dormant DownSignal EnabledOnMap','02   Condition',FLAG,False)
    vars0(p,'Discharges Confirmed','02   Condition',INT,0)
    vars0(p,'Clock PatrolPhase Stride Pace WalkWeight Intensity Delay LockTime Integrity FullStrength Distance Shock DownTime FlashAge WaitAge RedFlash StepSeconds FocusLevel AimUpper AimLower DamageClock Shift Pocket Reaction','02   Condition')
    vars0(p,'Origin Destination LockPoint LaserEnd Indicator Erupt AttackOrigin MotionVector Toss WallSpot','02   Condition',VEC,None)
    return rg_tactics.fields(cutdriver.fields(p))
def addbody(b):
    c=sub(b,'Casing',u.CapsuleComponent)
    c.set_capsule_size(33.,89.5,False);c.set_collision_profile_name('BlockAllDynamic')
    props(c,can_ever_affect_navigation=False,hidden_in_game=True,generate_overlap_events=False)
    v=skeletal(sub(b,RIG,u.SkeletalMeshComponent),False)
    props(v,relative_location=V(0.,0.,-91.5),cast_hidden_shadow=False)
    kit.fit(v,True)
    for name,geom,fx in [('Shell','Drone',False),('Tool','Ion',False),('Supply','Cell',False),('Trail','Filament',True),('Scatter','Wave',True),('Warning','Wave',True)]:
        o=prop(b,name,geom,False,fx);props(o,cast_hidden_shadow=False)
        if name in ('Trail','Scatter','Warning'):
            o.set_static_mesh(load('/Engine/BasicShapes/Plane',u.StaticMesh))
            o.set_material(0,load(MAT+('/M_PS_Sparks' if name=='Scatter' else '/M_PS_Flash')))
            props(o,receives_decals=False,visible_in_ray_tracing=False,affect_distance_field_lighting=False)
    for name,model,x,size in [('Optic','NavInstrument',24.,.642),('SensorHoop','NavTorus',23.,.714)]:
        lens=debug_mesh(b,name,model,(x,0.,0.),(size,size,size))
        nocollide(lens)
    kit.pieces(b,True)
    cutdriver.contact_body(b)
    v.set_anim_instance_class(cl(rg_pose.ASSET))
    rg_contact.components(b)
def start():
    rig=[]
    for name,j in [('Tool','hand_r'),('Supply','hand_l')]:
        v=read(B/'Data/Hands.json')[j];r,p,y=v['rotation']
        rig.extend(attachat(name,RIG,j,v['translate'],[p,y,r]))
    return ev('self.ReceiveBeginPlay',*routequery(),
        put('Origin',ROOT),put('Unit',g('GetPlayerCharacter',0)),
        iff(isvalid(me('RouteNode')),[put('Vacuum',sattr('IsVacuum')),put('EnabledOnMap',True)]),
        put('Delay',plus(1.28,m('Percent_FloatFloat',me('Offset'),1.4))),put('FlashAge',6.),put('DamageClock',9.),
        put('FullStrength',choose(PR,2.85,5.57)),put('Integrity',me('FullStrength')),
        call('CapsuleComponent.SetCapsuleSize',me('Casing'),choose(PR,38.75,34.),choose(PR,39.5,89.75),False),
        *rig,*kit.connections(RIG,True),*kit.show(inv(PR),True),*cutdriver.prepare(),*rg_tactics.initial(),
        visible('Shell',PR),visible('Optic',PR),visible('SensorHoop',PR),
        iff(PR,call('ActorComponent.SetComponentTickEnabled',me('RigBody'),False)),*(visible(k,inv(PR))for k in (RIG,'Tool')),visible('Supply',False),
        *(visible(k,False)for k in ['Warning','Trail','Scatter']),
        *(tint(k,HOT)for k in ['Tool','Supply','Trail','Scatter','Warning','Shell']),
        mat('Tool','Level',1.),mat('Warning','Power',4.2),user('StatusLamps'))
def status():return cutdriver.lights()
def guard():
    return fn('Watch',
        put('Unit',g('GetPlayerCharacter',0)),
        put('Destination',plus(actorpos(U),vector(0.,0.,15.))),
        put('Distance',vsize(minus(me('Destination'),ROOT))),
        put('Alert',both(sattr('Alarm'),ge(sattr('Phase'),me('FirstStage')),lt(me('Distance'),me('CloseRange')))),
        put('ClearSight',False),
        iff(AL,[
            bind('(obstacle got)',sysop('LineTraceSingle',me('AttackOrigin'),me('Destination'),q('TraceTypeQuery1'),False,'_',q('None'),True)),
            bind('(blocking initial tm len0 point impact slope normal physical who)',g('BreakHitResult','obstacle')),
            put('ClearSight',either(inv('got'),isvalid(cast('Character','who'))))
        ]))
def walk():
    return fn('WalkRoute',
        bind('air0',either(PR,SP)),
        iff(PR,[at('SensorHoop',vector(23.,0.,0.),rot(0.,0.,mul(22.,m('Sin',mul(AGE,1.31))))),at('Optic',vector(24.,0.,0.),rot(mul(-5.,me('Shock')),0.,mul(-15.,m('Sin',mul(AGE,1.31)))))]),
        bind('u',plus(mul(AGE,me('Speed')),me('Offset'))),
        put('PatrolPhase','u'),
        bind('hover',mul(m('Sin',plus(mul('u',1.57),.73)),me('FloatSpan'))),
        bind('swing',mul(m('Sin','u'),me('Radius'))),
        bind('shift',mul(m('Sin',plus(mul('u',.69),2.06)),choose(PR,81.,31.))),
        bind('newLoc',plus(me('Origin'),vector('shift','swing',choose('air0','hover',0.)))),
        bind('dir',minus('newLoc',ROOT)),
        put('MotionVector','dir'),put('Pace',div(vsize('dir'),peak(D,.001))),
        put('Stride',roll(plus(me('Stride'),div(vsize('dir'),124.0)))),
        user('K2_SetActorLocation','newLoc',False,False),
        bind('face',m('FindLookAtRotation',ROOT,me('Destination'))),
        bind('(roll0 pitch0 yaw0)',m('BreakRotator','face')),
        put('AimUpper',clamp(div('pitch0',30.))),put('AimLower',clamp(div('pitch0',-30.))),
        bind('yaw',choose(gt(me('Distance'),84.),'yaw0',180.)),
        bind('bank',choose('air0',plus(mul(10.,m('Sin',mul('u',1.23))),mul(17.,me('Shock'))),0.)),
        bind('tilt',choose('air0',plus(choose(PR,'pitch0',mul(.74,'pitch0')),mul(-16.,me('Shock'))),0.)),
        user('K2_SetActorRotation',m('RInterpTo',user('K2_GetActorRotation'),rot('tilt','yaw','bank'),D,9.),False),
        put('AttackOrigin',plus(ROOT,vector(0.,0.,choose(PR,0.,41.)))),
        put('Indicator',plus(me('AttackOrigin'),scale(user('GetActorForwardVector'),choose(PR,31.,78.)))))
def animate_suit():return cutdriver.motion(rg_pose.ASSET,rg_pose.drivers())
def connect():
    # The telegraph commits to a spot. Resolution uses the subsequent swept game trace.
    return fn('Release',
        put('Focusing',False),put('FocusLevel',0.),put('FlashAge',0.),increment('Discharges'),
        put('Delay',me('Period')),put('Erupt',me('Indicator')),
        put('LaserEnd',plus(me('AttackOrigin'),scale(normalize(minus(me('LockPoint'),me('AttackOrigin'))),4550.))),
        bind('(actual hit)',sysop('LineTraceSingle',me('AttackOrigin'),me('LaserEnd'),q('TraceTypeQuery1'),False,'_',q('None'),True)),
        bind('(block overlap t0 distance loc contact surface axis phys touched)',g('BreakHitResult','actual')),
        put('SurfaceFound','hit'),iff('hit',[
            put('LaserEnd','contact'),
            iff(isvalid(cast('Character','touched')),[
                increment('Confirmed'),g('ApplyDamage','touched',me('Force'),pc(),call('ActorComponent.GetOwner',me('Casing')),'_')
            ])
        ]),
        iff(SP,play('IonV3',mix(.071,.243,clamp(minus(1.,div(me('Distance'),2170.)))),.912),play('IonD2',mix(.095,.27,clamp(minus(1.,div(me('Distance'),2170.)))),.892)))
def engage():
    return fn('Challenge',
        iff(both(AL,me('ClearSight'),lt(me('Shock'),.09)),[
            iff(AIM,[
                increment('LockTime',D),put('FocusLevel',clamp(div(me('LockTime'),me('WarningTime')))),
                iff(lt(me('FocusLevel'),.39),put('LockPoint',me('Destination'))),
                iff(ge(me('FocusLevel'),1.),user('Release'))
            ],[
                increment('Delay',mul(-1.,D)),
                iff(both(le(me('Delay'),0.),inv(me('Stepping'))),[
                    put('LockPoint',me('Destination')),put('Focusing',True),put('LockTime',0.),iff(PR,play('Warning',.322,1.075),iff(SP,play('D17WindVac',.313,.954),play('D17Wind',.381,1.)))
                ])
            ])
        ],[
            iff(AIM,put('Delay',.727)),put('Focusing',False),put('FocusLevel',0.)
        ]))
def fx():
    def prop0(k,origin,scope,period,size,power):
        return [visible(k,scope),iff(scope,[
            at(k,origin,m('MakeRotFromZ',minus(call('PlayerCameraManager.GetCameraLocation',g('GetPlayerCameraManager',0)),origin)),True),
            component(k,'SetWorldScale3D',vector(size,size,1.)),
            mat(k,'Phase',period),mat(k,'Power',power)])]
    return fn('Display',
        *prop0('Warning',me('Indicator'),both(AIM,inv(DOWN)),.11,plus(.314,mul(.73,me('FocusLevel'))),plus(.61,mul(2.84,me('FocusLevel')))),
        *prop0('Trail',me('Erupt'),lt(me('FlashAge'),.107),clamp(div(me('FlashAge'),.107)),1.191,7.42),
        *prop0('Scatter',me('LaserEnd'),both(me('SurfaceFound'),lt(me('FlashAge'),.271)),clamp(div(me('FlashAge'),.271)),1.28,3.05))
def struck():return cutdriver.hit()
def offline():
    return fn('Withdraw',
        increment('DownTime',D),
        iff(SP,[
            user('K2_AddActorWorldOffset',scale(me('Toss'),mul(D,m('Exp',mul(-.416,me('DownTime'))))),False,True),
            user('K2_AddActorLocalRotation',rot(mul(D,7.3),mul(D,6.1),mul(D,10.99)),False,True)
        ],iff(PR,[
            put('Toss',plus(me('Toss'),vector(0.,0.,mul(-652.,D)))),
            bind('(ex ey ez)',m('BreakVector',ROOT)),
            iff(gt('ez',34.),[
                bind('(ox oy oz)',m('BreakVector',plus(ROOT,scale(me('Toss'),D)))),
                user('K2_SetActorLocation',vector('ox','oy',peak('oz',34.)),False,False),
                user('K2_AddActorLocalRotation',rot(mul(D,86.),0.,mul(D,-142.)),False,True)
            ])
        ])),
        iff(both(either(SP,PR),gt(me('DownTime'),6.)),[user('SetActorHiddenInGame',True),user('SetActorTickEnabled',False)]))
def tick():
    return ev('self.ReceiveTick',
        put('StepSeconds','DeltaSeconds'),put('Unit',g('GetPlayerCharacter',0)),
        iff(both(me('EnabledOnMap'),isvalid(U)),[
            iff(both(inv(sattr('Paused')),either(DOWN,inv(either(sattr('Broken'),sattr('Completed'))))),[
                increment('Clock',D),increment('FlashAge',D),increment('DamageClock',D),increment('StaggerAge',D),sm('Shock',0.,4.2,True),
                iff(DOWN,user('Withdraw'),iff(gt(me('TacticalId'),0),
                    iff(sattr('Cutscene'),user('MeetDispatch'),user('CargoWatch')),
                    [iff(either(PR,SP),user('WalkRoute'),user('SideStep')),user('Watch'),user('Challenge')])),
                rg_tactics.update(),
                user('StatusLamps'),user('Display'),user('Dissolve'),iff(inv(PR),user('SuitPose'))
            ],iff(inv(sattr('Paused')),[visible('Warning',False),visible('Trail',False),visible('Scatter',False)]))
        ]))
def run():
    animation=rg_pose.run()
    rg_contact.audio()
    funcs=[status(),guard(),walk(),animate_suit(),connect(),engage(),fx(),offline(),cutdriver.step(),cutdriver.arrival(),cutdriver.flashes(),*rg_tactics.funcs()]
    p=defs()
    bp=setupbp(FOE,u.Actor,p,graphlabels(funcs))
    addbody(bp);build(bp)
    result=graph(bp,form(funcs+[start(),struck(),tick()]))
    addbody(bp);defaults(bp,p);props(cdo(bp),tags=[u.Name('PS_Warden')]);save(bp)
    return dict(path=FOE,count=len(result),variables=len(p),animation=animation)



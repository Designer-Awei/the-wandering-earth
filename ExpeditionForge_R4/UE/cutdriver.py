"""Animation, visibility contacts and telegraph timing for the opposition crew."""
from sector import *
from ps_cutanim import D17,D17_MESH,DRIVE
from ps_models import MAT
RIG='RigBody'
PR=me('Prowler');SP=me('Vacuum');S=me('StepSeconds')
DOWN=me('Dormant');AL=me('Alert');AIM=me('Focusing')
focus=me('FocusLevel');age=me('DamageClock');stagger=me('StaggerAge')
RED=vector(1.,.046,.009);COLD=vector(.11,.864,1.);COPPER=vector(1.,.194,.026)
def fields(d):
    vars0(d,'LastContact PatrolAxis FacingBase','D17  Contact',VEC,None)
    d['InCloseup']=(FLAG,False,'D17  Motion','Foreground crossing on cue 21',True)
    vars0(d,'BarDown ArcBreak Stunned PreviousCue FromLeft LeadFoot Stepping MovePositive','D17  State',FLAG,False)
    vars0(d,'ContactIndex Drops FootMarks','D17  State',INT,0)
    vars0(d,'StaggerAge StepT RootStep SideBlend StepRest IdlePhase CueWeight HeldSignal LastCue ReleaseMix StaggerMix TurnBias LampValue CutDelay','D17  State')
    d['FirstLook']=(REAL,1.88,'D17  Motion','Delay before first signal',True)
    d['PaceBias']=(FLAG,False,'D17  Motion','Reverse the opening side step',True)
    d['PaceEnabled']=(FLAG,True,'D17  Motion','Enable side motion',True)
    d['TurnLimit']=(REAL,145.,'D17  Motion','Weight shift before the next search',True)
    return d
def points():
    table=read(B/'Data/Spine.json')['Ready']
    def loc(k):return V(*table[k][0])
    def node(key,bone,origin,stop,r):
        a=loc(bone);angle=table[bone][1]
        tr=u.Transform(location=a,rotation=R(roll=angle[0],pitch=angle[1],yaw=angle[2]))
        turn=u.MathLibrary.make_rot_from_z(stop-origin)
        final=u.Transform(location=(origin+stop)*.5,rotation=turn)
        rel=u.MathLibrary.make_relative_transform(final,tr)
        rot0=rel.rotation.rotator()
        return key,bone,xyz(rel.translation),[rot0.pitch,rot0.yaw,rot0.roll],r,(stop-origin).length()*.5+r
    out=[]
    for name,bone,base,end,r in [
        ('Helmet','head',(2.,0.,.7),(2.,0.,8.),13.86),
        ('Torso','spine_02',(0.,0.,-6.),(0.,0.,18.),18.54),
        ('Webbing','spine_03',(12.,0.,-7.),(12.,0.,4.),9.8),
        ('Lining','pelvis',(0.,-6.,1.),(0.,6.,1.),13.7),
        ('Frame','spine_03',(-28.,0.,-11.),(-28.,0.,12.),15.84)]:
        out.append(node('Panel'+name,bone,loc(bone)+V(*base),loc(bone)+V(*end),r))
    for s in ('l','r'):
        for j,(a,b,R0,f,g0)in enumerate([('upperarm','lowerarm',10.8,.016,.926),('lowerarm','hand',9.37,.018,.886),('hand','middle_01',6.08,.012,.96),('thigh','calf',11.23,.045,.975),('calf','foot',9.71,.033,.963)]):
            a+='_'+s;b+='_'+s
            off=loc(b)-loc(a)
            out.append(node('Panel'+s.upper()+str(j),a,loc(a)+off*f,loc(a)+off*g0,R0))
    return out
def contact_body(b):
    mesh=sub(b,RIG,u.SkeletalMeshComponent)
    mesh.set_skeletal_mesh_asset(load(D17_MESH));mesh.set_anim_instance_class(cl(D17))
    props(mesh,override_materials=[])
    for n,k,o,d,r,h in points():
        v=sub(b,n,u.CapsuleComponent)
        v.set_capsule_size(r,h,False)
        v.set_collision_profile_name('NoCollision')
        empty=v.get_collision_response_to_channel(u.CollisionChannel.ECC_VISIBILITY)
        solid=sub(b,'Casing',u.CapsuleComponent).get_collision_response_to_channel(u.CollisionChannel.ECC_WORLD_STATIC)
        assert empty!=solid,(str(empty),str(solid))
        v.set_collision_enabled(u.CollisionEnabled.QUERY_ONLY)
        v.set_collision_response_to_all_channels(empty)
        v.set_collision_response_to_channel(u.CollisionChannel.ECC_VISIBILITY,solid)
        props(v,cast_shadow=False,hidden_in_game=True,generate_overlap_events=False,can_ever_affect_navigation=False)
    for n,k in [('Dissipate','D17Spall'),('EscapeArc','D17Break')]:
        c=prop(b,n,'Wave',False,True)
        c.set_static_mesh(load('/Engine/BasicShapes/Plane',u.StaticMesh))
        c.set_material(0,load(MAT+'/M_PS_'+k))
        props(c,cast_hidden_shadow=False,receives_decals=False,visible_in_ray_tracing=False,affect_distance_field_lighting=False)
def prepare():
    coll=[];free=[]
    for n,k,v,r,_,_2 in points():
        coll+=attachat(n,RIG,k,v,r)
        free.append(call('PrimitiveComponent.SetCollisionEnabled',me(n),q('NoCollision')))
    return [
        put('StaggerAge',4.),put('StepRest',plus(.245,mul(.55,me('Offset')))),
        put('IdlePhase',roll(mul(me('Offset'),.27))),put('MovePositive',inv(me('PaceBias'))),
        put('PatrolAxis',user('GetActorRightVector')),put('FacingBase',user('GetActorForwardVector')),
        put('Delay',me('FirstLook')),put('LastContact',actorpos()),
        iff(PR,free,[call('PrimitiveComponent.SetCollisionResponseToChannel',me('Casing'),q('ECC_Visibility'),q('ECR_Ignore')),*coll]),
        visible('Dissipate',False),visible('EscapeArc',False),
        tint('Dissipate',vector(.62,.84,1.)),tint('EscapeArc',COLD)]
def ease0(x):return mul(x,x,minus(3.,mul(2.,x)))
def arrival():
    # The two transfers advance by the motion profile in D17PaceR; this is the same choreography as X03.
    clock=sattr('CutTime')
    def stride(x):return ease0(clamp(div(minus(x,.074),.848)))
    return fn('MeetDispatch',
        put('IdlePhase',roll(plus(me('IdlePhase'),div(S,3.8)))),
        iff(me('InCloseup'),[
            bind('u',clamp(div(minus(clock,5.57),3.07))),
            bind('cycle',div(mul(2.,plus(mul('u',74.),2.)),78.)),
            bind('move',plus(-36.,mul(52.,plus(stride('cycle'),stride(minus('cycle',1.)))))),
            put('StepT',choose(ge(clock,5.57),roll('cycle'),0.)),put('MovePositive',True),
            put('StepRest',.69),put('Stepping',False),
            bind('next0',plus(me('Origin'),scale(me('PatrolAxis'),'move'))),
            put('MotionVector',minus('next0',actorpos())),user('K2_SetActorLocation','next0',False,False),
            iff(both(gt(clock,5.57),lt(minus(clock,S),5.57)),play('D17Stamp',.271,.93))
        ]),
        put('AttackOrigin',plus(actorpos(),vector(0.,0.,41.))),
        put('Indicator',component('Tool','K2_GetComponentLocation')))
def step():
    t=me('StepT')
    move=me('Stepping')
    allow=both(me('PaceEnabled'),gt(me('Radius'),1.),inv(AIM),gt(age,.584),gt(me('FlashAge'),.732),gt(me('Delay'),.827))
    return fn('SideStep',
        put('Destination',plus(actorpos(me('Unit')),vector(0.,0.,35.))),
        bind('(rs pitch0 heading)',m('BreakRotator',m('FindLookAtRotation',actorpos(),me('Destination')))),
        iff(inv(move),[
            put('IdlePhase',roll(plus(me('IdlePhase'),div(S,3.8)))),
            increment('StepRest',mul(S,-1.)),
            iff(both(allow,le(me('StepRest'),0.)),[
                put('Stepping',True),put('StepT',0.),put('LeadFoot',False),
                put('RootStep',0.),put('FootMarks',0),
                put('Origin',actorpos()),put('PatrolAxis',user('GetActorRightVector'))
            ])
        ]),
        iff(move,[
            increment('StepT',div(S,1.1)),put('StepT',clamp(t)),
            bind('u',clamp(div(minus(t,.074),.848))),
            put('RootStep',mul(choose(me('MovePositive'),52.,-52.),ease0('u'))),
            bind('dest',plus(me('Origin'),scale(me('PatrolAxis'),me('RootStep')))),
            put('MotionVector',minus('dest',actorpos())),user('K2_SetActorLocation','dest',False,False),
            iff(either(both(eq(me('FootMarks'),0),ge(t,.531)),both(eq(me('FootMarks'),1),ge(t,.881))),[
                increment('FootMarks'),play('D17Stamp',mix(.332,.058,clamp(div(me('Distance'),1710.))),choose(me('MovePositive'),1.082,.942))]),
            iff(ge(t,1.),[put('Stepping',False),put('StepRest',plus(1.07,mul(.373,me('Offset')))),put('MovePositive',inv(me('MovePositive')))])
        ],[
            put('StepT',0.),put('MotionVector',vector()),
            iff(both(gt(me('Distance'),83.),gt(age,.22)),user('K2_SetActorRotation',m('RInterpTo',user('K2_GetActorRotation'),rot(0.,'heading',0.),S,5.41),False))
        ]),
        put('AttackOrigin',plus(actorpos(),vector(0.,0.,41.))),
        put('Indicator',component('Tool','K2_GetComponentLocation')))
def motion(asset=D17,extras=None):
    fall=me('DownTime');dt=me('StepT')
    result=dict(WatchPhase=me('IdlePhase'),MoveT=dt,MoveMix=alpha(dt,.086,.086),MoveLeft=select(inv(me('MovePositive'))),
        FloatMix=select(SP),FloatT=roll(plus(mul(me('Clock'),.231),me('Offset'))),DriftSide=me('Shift'),
        SignalT=me('HeldSignal'),SignalMix=me('CueWeight'),LetGoT=clamp(div(me('FlashAge'),.8)),LetGoMix=me('ReleaseMix'),
        StaggerT=clamp(mul(stagger,1.5)),OverloadT=clamp(div(stagger,.9)),LeftSide=select(me('FromLeft')),IsHeavy=select(me('Stunned')),
        StaggerMix=me('StaggerMix'),FallT=clamp(mul(fall,.6)),CoastT=clamp(div(fall,34./30.)),DefeatMix=choose(DOWN,ease0(clamp(div(fall,.157))),0.))
    assert set(result)==set(DRIVE)
    if extras:result.update(extras)
    return fn('SuitPose',
        bind('rig',cast(asset,animate(RIG))),
        sm('Shift',select(lt(dot(me('MotionVector'),user('GetActorRightVector')),0.)),7.6),
        iff(AIM,put('HeldSignal',focus)),
        sm('CueWeight',select(AIM),choose(AIM,13.2,11.6),True),
        sm('ReleaseMix',select(both(lt(me('FlashAge'),.724),gt(age,.34),inv(DOWN))),13.,True),
        bind('strikeT',clamp(div(stagger,choose(me('Stunned'),.90,.667)))),
        put('StaggerMix',alpha('strikeT',.048,.212)),
        *(seton(asset,'rig',k,v)for k,v in result.items()))
def lights():
    sc=choose(AIM,plus(2.6,mul(focus,9.28),mul(1.61,m('Sin',mul(19.5,focus)))),plus(1.18,mul(.381,m('Sin',mul(2.95,me('Clock'))))))
    return fn('StatusLamps',bind('bloom',clamp(minus(1.,div(age,.124)))),
        put('Intensity',choose(DOWN,mul(1.89,clamp(minus(1.,mul(5.77,me('DownTime'))))),plus(sc,mul('bloom',6.81)))),
        bind('led',cvec(gt('bloom',.28),COLD,cvec(AIM,RED,COPPER))),
        iff(me('Prowler'),[v for name in ['Shell','Optic','SensorHoop']for v in [mat(name,'Power',me('Intensity')),tint(name,'led')]], [v for name in ['FlightPack','Comms','Harness','Tool']for v in [mat(name,'Power',me('Intensity')),tint(name,'led')]]))

def suit_report(stem,air_gain,air_pitch,vac_gain,vac_pitch):
    # Choose only assets available at graph build time. A clean install that
    # lacks a new take keeps the original sound and has no missing references.
    def variants(suffix,gain,pitch):
        base=stem+suffix
        expr=play(base,gain,pitch)
        for i in (2,3):
            alternate=stem+str(i)+suffix
            if AS.does_asset_exist(tone(alternate)):
                expr=iff(eq(m('Percent_IntInt',me('TacticalId'),3),i-1),
                    play(alternate,gain,pitch),expr)
        return expr
    return iff(SP,variants('Vac',vac_gain,vac_pitch),variants('',air_gain,air_pitch))
def hit():
    health=me('Integrity')
    touch=me('LastContact')
    # Damage logic advances for every impact. Body animation has its own refractory window.
    return ev('self.ReceiveAnyDamage',iff(inv(DOWN),[
        put('ArcBreak',both(inv(me('BarDown')),le(minus(health,'Damage'),mul(.517,me('FullStrength'))))),
        iff(me('ArcBreak'),put('BarDown',True)),
        put('PreviousCue',either(AIM,both(gt(me('TacticalId'),0),gt(me('BurstLeft'),0)))),put('BurstLeft',0),increment('ContactIndex'),put('Integrity',peak(0.,minus(health,'Damage'))),
        put('Shock',1.),put('DamageClock',0.),
        iff(either(me('ArcBreak'),gt(stagger,choose(me('Stunned'),.69,.438))),[
            put('StaggerAge',0.),put('Stunned',me('ArcBreak')),
            put('FromLeft',lt(dot(minus(touch,actorpos()),user('GetActorRightVector')),0.))]),
        put('LockTime',0.),put('FocusLevel',0.),put('Focusing',False),put('Delay',choose(me('ArcBreak'),1.69,1.11)),
        iff(le(health,0.),[
            put('Dormant',True),put('MarkVisible',False),put('DownTime',0.),user('SetActorEnableCollision',False),
            put('Toss',plus(scale(user('GetActorForwardVector'),-112.),vector(0.,0.,44.))),
            iff(isvalid(me('RouteNode')),seton(NODE,me('RouteNode'),'Losses',plus(sattr('Losses'),1))),
            suit_report('D17Off',.677,.974,.69,1.01)
        ],iff(me('ArcBreak'),suit_report('D17Tear',.61,1.04,.652,.981)))
    ]))
def flashes():
    hits=[]
    for comp,big,duration in [('Dissipate',False,.162),('EscapeArc',True,.293)]:
        mode=both(lt(age,duration),either(me('ArcBreak'),DOWN)if big else inv(either(me('ArcBreak'),DOWN)))
        t=clamp(div(age,duration))
        cam=call('PlayerCameraManager.GetCameraLocation',g('GetPlayerCameraManager',0))
        norm=normalize(minus(cam,me('LastContact')))
        size=mix(.718 if big else .413,1.37 if big else .781,t)
        hits.extend([visible(comp,mode),iff(mode,[
            at(comp,plus(me('LastContact'),scale(norm,4.1)),m('MakeRotFromZ',norm),True),
            component(comp,'SetWorldScale3D',vector(size,size,1.)),
            mat(comp,'Phase',t),mat(comp,'Power',3.1 if big else 2.22),
            tint(comp,cvec(DOWN,vector(1.,.438,.167),COLD if big else vector(.52,.729,1.)))])])
    return fn('Dissolve',*hits)

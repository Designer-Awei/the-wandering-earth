"""Deploy both EVA detachments. The editor builds one reusable suit class.

A route reference is the only shared authority. The mission ships, objectives
and evacuation gates never depend on the survival of these optional squads.
"""
from rv_fx import *
from story import ramp
from ps_cutanim import D17
from eva_plan import SQUAD,RED_MESH,BLUE_MESH,RED,BLUE,ROSTER
import kit,cutdriver
import eva_flight as fly
import eva_burst as fire

TAG='01   EVA formation'
ATT=BASE+'/Audio/ATT_PS_EVA'
A=me('Allied');ID=me('TacticalId');SELF=call('ActorComponent.GetOwner',me('RigBody'))
P=actorpos()
def group():
    from journeyset import unit0
    crew={}
    for side,lanes,allied in [('Red',RED,False),('Blue',BLUE,True)]:
        tag=u.Name('PS_EVAAlly'if allied else'PS_EVAFoe')
        for i,lane in enumerate(lanes,1):
            a=unit0('EVA_'+side+('_%02d'%i),SQUAD,lane.home,0. if allied else 180.,
                Allied=allied,TacticalId=i,Approach=vector3(lane.breach),Patrol=vector3(lane.patrol),
                Flank=vector3(lane.flank),Takeoff=lane.deploy,Offset=lane.offset,Period=lane.period,
                FullStrength=lane.hp,Banking=lane.bank)
            props(a,tags=[tag])
            crew[allied,i]=a
    for (allied,i),a in crew.items():
        lane=(BLUE if allied else RED)[i-1]
        props(a,Rival=crew[not allied,lane.rival],Backup=crew[not allied,((i-1)^1)+1],
            Overwatch=crew[not allied,((i-1)^2)+1])
    return len(crew)
def audio():
    a=new(ATT,u.SoundAttenuation,u.SoundAttenuationFactory())
    s=get(a,'attenuation')
    props(s,attenuate=True,spatialize=True,attenuation_shape_extents=V(800.,0.,0.),falloff_distance=6200.)
    props(a,attenuation=s);save(a)
def fields():
    actor=BL.get_object_reference_type(u.Actor)
    p={'RouteNode':(sceneclass(NODE),None,TAG),'Unit':(BL.get_object_reference_type(u.Character),None,TAG)}
    vars0(p,'Allied',TAG,FLAG,False,True)
    vars0(p,'TacticalId',TAG,INT,0,True)
    vars0(p,'Approach Patrol Flank',TAG,VEC,None,True)
    vars0(p,'Period Takeoff Offset FullStrength Banking',TAG,REAL,0.,True)
    vars0(p,'Rival Backup Overwatch',TAG,actor,None,True)
    vars0(p,'Adversary','02   Maneuver',actor,None)
    vars0(p,'StepSeconds Distance SightAge MotionT EgressAge Dodge Thrust DriftSide','02   Maneuver')
    vars0(p,'Origin WaveBase LastPosition Course Travel Velocity Indicator AimPoint MotionAxis','02   Maneuver',VEC,None)
    vars0(p,'WaveSeen','02   Maneuver',INT,0)
    vars0(p,'Attackable MarkVisible InPlay Engaged Egress','02   Maneuver',FLAG,False)
    fire.declare(p)
    return p
def contacts():
    # Live visibility volumes on the actual suit bones. The friendly silhouettes
    # never block player aim or traversal. No overlaps, rigid simulation or nav.
    return [q0 for q0 in cutdriver.points() if not q0[0].endswith('2')]
def layout(bp):
    body=skeletal(sub(bp,'RigBody',u.SkeletalMeshComponent),False)
    body.set_skeletal_mesh_asset(load(RED_MESH));body.set_anim_instance_class(cl(D17))
    props(body,relative_location=V(0.,0.,-91.5),cast_hidden_shadow=False,cast_shadow=False,
           visible_in_ray_tracing=False,can_ever_affect_navigation=False,override_materials=[])
    kit.pieces(bp,True)
    for k in ['Tool','FlightPack','Comms','Harness']:
        c=prop(bp,k,'Ion')if k=='Tool' else sub(bp,k,u.StaticMeshComponent)
        props(c,cast_shadow=False,cast_hidden_shadow=False,visible_in_ray_tracing=False,
               can_ever_affect_navigation=False,affect_distance_field_lighting=False)
    for n,k,loc,d,r,h in contacts():
        v=sub(bp,n,u.CapsuleComponent)
        v.set_capsule_size(r,h,False)
        v.set_collision_profile_name('NoCollision')
        v.set_collision_enabled(u.CollisionEnabled.QUERY_ONLY)
        v.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
        v.set_collision_response_to_channel(u.CollisionChannel.ECC_VISIBILITY,u.CollisionResponseType.ECR_BLOCK)
        props(v,cast_shadow=False,hidden_in_game=True,generate_overlap_events=False,can_ever_affect_navigation=False)
    gleam(bp,'Warden',(.665,.844,1.),271.)
    for k in ('Pulse','PortJet','StarJet'):flare(bp,k,mesh0='Filament')
    for k,material in [('Discharge','Flash'),('Tell','Flash'),('Spark','Sparks'),('Leak','Outgas')]:
        flare(bp,k,material)
def start():
    register=[]
    for j,key in enumerate(ROSTER):
        register.append(iff(both(A if j>=8 else inv(A),eq(ID,1+j%8)),setattr0(key,SELF)))
    hands=read(B/'Data/Hands.json')['hand_r'];r,p,y=hands['rotation']
    ff=[];ef=[]
    for k,base,pos,d,_,_2 in contacts():
        ff.append(call('PrimitiveComponent.SetCollisionEnabled',me(k),q('NoCollision')))
        ef.extend(attachat(k,'RigBody',base,pos,d))
    light=cvec(A,vector(.034,.73,1.),vector(1.,.052,.008))
    return ev('self.ReceiveBeginPlay',*routequery(),
        iff(isvalid(me('RouteNode')),register),
        put('Unit',g('GetPlayerCharacter',0)),put('Origin',P),put('LastPosition',P),put('WaveBase',P),
        put('Course',P),put('Adversary',me('Rival')),put('Indicator',plus(P,vector(0.,0.,89.))),
        put('Integrity',me('FullStrength')),put('DamageClock',8.),put('FlashAge',8.),put('StrikeAge',8.),
        put('ImpactAge',8.),put('SightAge',mul(.029,me('Offset'))),put('Delay',plus(.18,mul(me('Offset'),.371))),
        iff(A,[call('SkeletalMeshComponent.SetSkeletalMeshAsset',me('RigBody'),ref(BLUE_MESH)),
            mesh('FlightPack','Jet'),mesh('Comms','Crown'),mesh('Harness','Yoke'),*ff],ef),
        *attachat('Tool','RigBody','hand_r',hands['translate'],[p,y,r]),*kit.connections('RigBody',True),
        iff(inv(A),call('LightComponent.SetLightColor',me('Warden'),color(1.,.417,.191,1.),True)),
        *(tint(k,light)for k in ('FlightPack','Comms','Harness','Tool','Pulse','Discharge','Tell')),
        *(mat(k,'Power',choose(A,3.614,4.64))for k in ('FlightPack','Comms','Harness','Tool')),
        *(tint(k,vector(.351,.822,1.))for k in ('PortJet','StarJet','Leak')),
        tint('Spark',vector(.948,.561,.209)),mat('Tool','Level',1.),
        user('SetActorHiddenInGame',True),user('SetActorEnableCollision',False),
        call('ActorComponent.SetComponentTickEnabled',me('RigBody'),False))
def tick():
    return ev('self.ReceiveTick',iff(isvalid(me('RouteNode')),
        iff(both(ge(sattr('Phase'),5),inv(sattr('Paused')),inv(sattr('Broken')),inv(sattr('Completed'))),[
            put('StepSeconds','DeltaSeconds'),
            iff(inv(me('InPlay')),[put('InPlay',True),user('SetActorHiddenInGame',False),
                 call('ActorComponent.SetComponentTickEnabled',me('RigBody'),True)]),
            iff(me('Dormant'),user('Untethered'),[
                iff(both(sattr('Severed'),inv(me('Egress'))),[put('Egress',True),put('WaveBase',P),user('StandDown')]),
                user('Formation'),user('CrossCheck'),user('BankAndTurn'),
                iff(me('Engaged'),user('CoverFire'))]),
            user('CoastPose'),user('ColdJets'),user('FlashAndTracer'),
            # Station flood spill catches the three close defenders and two attackers.
            iff(either(both(A,ist(ID,[3,5,6])),both(inv(A),ist(ID,[3,6]))),[
                at('Warden',plus(P,vector(-114.,-49.,67.)),rot(),True),
                intensity('Warden',choose(either(me('Dormant'),me('Egress')),0.,
                    plus(5.71,mul(2.94,me('Thrust')),mul(14.12,minus(1.,ramp(me('FlashAge'),.028,.196))))))])])))
def run():
    for path in (RED_MESH,BLUE_MESH):
        assert AS.does_asset_exist(path),path
    audio()
    p=fields()
    fns=fly.graphs()+fire.graphs(ATT)
    bp=setupbp(SQUAD,u.Actor,p,graphlabels(fns));layout(bp);build(bp)
    s=graph(bp,form(fns+[start(),tick(),fire.incoming()]))
    layout(bp);defaults(bp,p);props(cdo(bp),can_be_damaged=True);save(bp)
    return dict(path=SQUAD,size=len(s),actors=len(ROSTER),functions=len(fns),
        contact_volumes=len(contacts()),red=RED_MESH,blue=BLUE_MESH,
        audio=fire.available(),animation=D17)


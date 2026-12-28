"""Single-node watchstander cues for orbital handoff, lift, and garage. Never takes control of the pilot."""
from touch import *
from story import ramp
from ps_rider import curvepath
from kit import MODELS0
from berth_rows import CREW,curvepath as baypath
OFFICER=GAME+'/BP_PS_Watch'
BODY='Watchstander'
DT=me('StepSeconds')
AGE=me('OfficerAge')
HEROREF='riderPilot'
LEG=me('OfficerLeg')
TRAIL=me('EscortOffset')
def pilot(k):return call(HERO+'.'+k,HEROREF)
def follows():return either(pilot('IsPassenger'),inv(pilot('AtReturnTrip')))
def gear(lift):
    return [(n,k)for k,n in MODELS0.items()if k!='Jet'or not lift]
def declare(p):
    vars0(p,'OfficerShown Disembarked GuideStarted','09   Watch',FLAG,False)
    vars0(p,'OfficerAge EscortOffset EscortRate SettleTime','09   Watch')
    vars0(p,'OfficerLeg','09   Watch',INT,0)
def configure(bp,lift=True):
    start=CREW if lift else(-1248.,373.,76.)
    mesh=gloves(bp,BODY,start,rot0=(0.,90. if lift else 0.,0.),full=True)
    props(mesh,cast_hidden_shadow=False,hidden_in_game=True,generate_overlap_events=False,can_ever_affect_navigation=False)
    for name,kind in gear(lift):
        c=prop(bp,name,kind)
        c.set_mobility(u.ComponentMobility.MOVABLE)
        props(c,hidden_in_game=True,cast_hidden_shadow=False)
def tickmesh(when):
    return call('ActorComponent.SetComponentTickEnabled',me(BODY),when)
def attachgear(lift=True):
    data=read(B/'Data/FlightSockets.json')
    out=[call('ActorComponent.AddTickPrerequisiteActor',me(BODY),call('ActorComponent.GetOwner',me(BODY))),
         visible(BODY,False),tickmesh(False)]
    for name,k in gear(lift):
        d=data[k]
        out.extend(attachat(name,BODY,d['socket'],d['at'],d['rot']))
        out.extend([tint(name,vector(.045,.702,.62)),mat(name,'Power',1.78),visible(name,False)])
    return out
def show(officer,lift=True):
    a=[put('OfficerShown',officer),tickmesh(officer),visible(BODY,officer)]
    a.extend(visible(n,both(officer,eq(sattr('Chapter'),4))if k=='Jet'else officer)for n,k in gear(lift))
    return iff(ne(me('OfficerShown'),officer),a)
def playleg(key,num,time):
    return [iff(ne(LEG,num),[
        call('SkeletalMeshComponent.PlayAnimation',me(BODY),ref(animpath('Rider'+key)),False),
        call('SkeletalMeshComponent.SetPlayRate',me(BODY),0.),
        put('OfficerLeg',num)]),call('SkeletalMeshComponent.SetPosition',me(BODY),time,False)]
def motion(key,t):
    def sample(k):
        dst=baypath('Egress'if k=='Anchor'else'Face')if key=='Exit'else curvepath(key,k)
        return call('CurveVector.GetVectorValue',ref(dst),t)
    pitch,yaw,roll=[key+'Officer'+a for a in ('Pitch','Yaw','Roll')]
    return [bind('('+pitch+' '+yaw+' '+roll+')',m('BreakVector',sample('Aim'))),
            at(BODY,sample('Anchor'),rot(pitch,yaw,roll),True)]
def advance(k,duration,loop=0.):
    clock=me(k)
    return [increment(k,DT),iff(ge(clock,duration),put(k,minus(clock,duration-loop)))]
def fixed(key,num,age,duration,loop):
    return [*advance(age,duration,loop),*playleg(key,num,me(age)),*motion(key,me(age))]
def ready():
    return [bind(HEROREF,cast(HERO,g('GetPlayerCharacter',0)))]
def lift_tick():
    # Seat -> free shoulders -> reverse round the rail -> cabin threshold. Wait for the actual aperture.
    gate=sattr('GateAlpha')
    started=me('Disembarked')
    enabled=both(me('Returning'),follows())
    neutral=choose(lt(AGE,2.8),0.,5.6)
    seat=[iff(sattr('Landing'),sm('OfficerAge',neutral,5.17,True),advance('OfficerAge',5.6)),
        *playleg('Seat',2,AGE)]
    step=[iff(both(sattr('Landing'),gt(gate,.81),ge(sattr('Phase'),2),inv(started)),[
              put('Disembarked',True),put('OfficerAge',0.)]),
         iff(started,iff(gt(gate,.8),fixed('Exit',3,'OfficerAge',11.8,9.4)),seat)]
    return [*ready(),iff(isvalid(HEROREF),[show(enabled),iff(enabled,step)])]
def station_tick():
    # The pilot position constrains an arc-length parameter, never a straight line through the crew bay.
    px='riderX'
    target=choose(lt(px,-3318.),2137.,clamp(mul(minus(-1497.,px),1.091),197.,2137.))
    phase=sattr('Phase')
    moveok=both(sattr('Boarded'),either(eq(phase,3),eq(phase,11)))
    pace=choose(lt(TRAIL,235.),161.,choose(gt(TRAIL,1891.),138.,483.))
    go=[bind('riderTarget',peak(TRAIL,target)),
        bind('riderRate',least(pace,mul(4.98,minus('riderTarget',TRAIL)))),
        sm('EscortRate','riderRate',4.72),
        put('EscortOffset',least('riderTarget',plus(TRAIL,mul(DT,me('EscortRate')))))]
    return [*advance('OfficerAge',4.8),iff(moveok,go,put('EscortRate',0.)),
            *playleg('Drift',1,AGE),*motion('Flight',TRAIL)]
def garage_tick():
    return [iff(lt('riderX',13895.),put('GuideStarted',True)),
        iff(me('GuideStarted'),advance('OfficerAge',15.9,13.5)),
        *playleg('Guide',4,AGE),*motion('Guide',AGE)]
def crew():
    p={'RouteNode':(sceneclass(NODE),None,'01   Journey')}
    vars0(p,'StepSeconds','09   Watch')
    declare(p)
    bp=setupbp(OFFICER,u.Actor,p)
    configure(bp,False);build(bp)
    station=eq(sattr('Chapter'),4)
    active=either(station,both(eq(sattr('Chapter'),6),follows()))
    player=[show(active,False),iff(active,[
        bind('(riderX riderY riderZ)',m('BreakVector',actorpos(HEROREF))),
        iff(station,station_tick(),garage_tick())])]
    out=graph(bp,form([ev('self.ReceiveBeginPlay',*routequery(),*attachgear(False),
            bind('pilotBase',g('GetPlayerCharacter',0)),iff(isvalid('pilotBase'),user('AddTickPrerequisiteActor','pilotBase'))),
        ev('self.ReceiveTick',put('StepSeconds','DeltaSeconds'),*ready(),
            iff(both(isvalid(HEROREF),isvalid(me('RouteNode'))),iff(inv(sattr('Paused')),player)))]))
    configure(bp,False);defaults(bp,p);save(bp)
    return dict(asset=OFFICER,size=len(out))
def place():
    # Re-running after a team map rebuild only adds the missing tagged actor. No scene objects are removed.
    result={}
    for label in ('Orbit','Return'):
        path=BASE+'/Maps/L_'+label
        assert LEVEL.load_level(path)
        actors=ACTORS.get_all_level_actors();cls=cl(OFFICER)
        items=[a for a in actors if a.get_class()==cls]
        assert len(items)<=1
        if not items:
            node=create(cls,(0.,0.,0.))
            node.set_actor_label('PS07_Watchstander')
            node.set_folder_path('40 | Crew')
            ACTORS.set_selected_level_actors([])
            assert LEVEL.save_current_level()
        else:node=items[0]
        result[label]={'actor':node.get_actor_label(),'created':not items}
    return result


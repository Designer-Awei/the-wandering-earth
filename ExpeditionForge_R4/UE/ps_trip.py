"""Motor controller for the supplied Level Sequence, cabin leaves and 70-bone seat clip."""
from journeyset import *
from touch import *
from petal import drift
import rider_motion as watch
from berth_rows import BACK_RIDE
LIFT=GAME+'/BP_PS_Climber'
def run():
    p={'RouteNode':(sceneclass(NODE),None,'01   Journey'),
        'CabinSequence':(BL.get_object_reference_type(u.LevelSequenceActor.static_class()),None,'01   Journey','Environment sequence from the LFT scene',True)}
    vars0(p,'Initiated LeftStop OnHold TravelDone Returning','02   Motion',FLAG,False)
    vars0(p,'StepSeconds Aperture','02   Motion')
    p['Aperture']=(REAL,1.,'02   Motion')
    watch.declare(p)
    b=setupbp(LIFT,u.Actor,p)
    def config():
        for i,j in [(-1,'L'),(1,'R')]:
            v=sub(b,'Entry'+j,u.StaticMeshComponent)
            v.set_static_mesh(load(path('LFT','Leaf')))
            v.set_mobility(u.ComponentMobility.MOVABLE);nocollide(v)
            props(v,relative_location=V(-448.2,i*211.,172.9),relative_rotation=R(yaw=180. if i<0 else 0.))
            solid(b,'Touch'+j,(-448.2,211.*i,172.9),(13.4,68.61,157.54))
        gloves(b,'Rider',(BACK_RIDE[0],BACK_RIDE[1]-12.1,9.8),(0.,90.,0.))
        watch.configure(b)
        c=prop(b,'FallingPetal','MacroPetal')
        c.set_mobility(u.ComponentMobility.MOVABLE)
        props(c,relative_location=V(-92.5,3.15,99.45),cast_hidden_shadow=False)
        defaults(b,p)
    def engine(n,*args):return call('MovieSceneSequencePlayer.'+n,'player',*args)
    def seek(t):
        return engine('SetPlaybackPosition',struct(Time=float(t),PositionType=q('Time'),UpdateMethod=q('Jump')))
    def playdir():return iff(me('Returning'),engine('PlayReverse'),engine('Play'))
    def exitframe():return iff(me('Returning'),seek(0.),seek(42.))
    config();build(b)
    cue=[iff(inv(me('Initiated')),[
        put('Returning',eq(sattr('Chapter'),5)),put('Initiated',True),
        engine('SetPlayRate',choose(me('Returning'),1.5,1.)),
        iff(me('Returning'),seek(42.),seek(0.))]),
        iff(both(sattr('Landing'),inv(me('TravelDone'))),[
            engine('StopAtCurrentTime'),exitframe(),put('TravelDone',True)
        ],iff(both(sattr('Boarded'),ge(sattr('LaunchTime'),1.27),inv(me('TravelDone'))),[
            iff(inv(me('LeftStop')),[put('LeftStop',True),playdir()]),
            iff(ne(me('OnHold'),sattr('Paused')),[
                put('OnHold',sattr('Paused')),iff(me('OnHold'),engine('Pause'),playdir())])]))]
    aperture=me('Aperture')
    actuate=[sm('Aperture',select(inv(sattr('HatchOpen'))),1.03,True),bind('width',plus(68.644,mul(142.36,aperture,aperture,minus(3.,mul(2.,aperture))))),setattr0('GateAlpha',aperture)]
    for s,j in [(-1.,'L'),(1.,'R')]:
        for name in ('Touch','Entry'):actuate.append(move(name+j,vector(-448.2,mul(s,'width'),172.9)))
    out=graph(b,form([ev('self.ReceiveBeginPlay',*routequery(),*armstart('Rider','Seat'),*watch.attachgear(),
            bind('passenger',g('GetPlayerCharacter',0)),iff(isvalid('passenger'),user('AddTickPrerequisiteActor','passenger'))),
        ev('self.ReceiveTick',put('StepSeconds','DeltaSeconds'),
            iff(isvalid(me('RouteNode')),[
                iff(isvalid(me('CabinSequence')),[
                    bind('player',call('LevelSequenceActor.GetSequencePlayer',me('CabinSequence'))),
                    iff(isvalid('player'),cue)]),
                iff(inv(sattr('Paused')),[*actuate,
                    *armupdate('Rider',both(sattr('Boarded'),gt(sattr('LaunchTime'),.969),inv(sattr('Cutscene'))),
                        clamp(mul(minus(sattr('LaunchTime'),.969),1.22),0.,1.193)),
                    *watch.lift_tick(),
                    visible('FallingPetal',inv(me('Returning'))),
                    iff(inv(me('Returning')),[*drift(sattr('CutTime')),at('FallingPetal','petalpos','petalrot')])])]))]))
    config();save(b)
    return dict(size=len(out),name=LIFT)

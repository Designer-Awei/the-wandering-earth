import rs_presence
from pilot import *
import impetus
import storyfilm
from equipment import *
from sector import route_init,shortcuts
from vacuum import all_flight
def run():
    orbital=both(me('InStory'),eq(me('Chapter'),4))
    pre=[prefs(),inspect()]
    aux=[trial(),steer(),route_init(),shortcuts(),*all_flight(),*operation.operations(),*gallery.funcs(),*story.script(),*keeper.funcs(),*calibration.funcs()]
    athletic=[choose_model(),recharge(),emit()]
    walking=[motor(),altitude(),gait(),footfall()]
    post=[rs_presence.freepose(),cam(),cadence.camera(),bounce.bounce(),sync(False),sync(True),visibility()]
    funcs=pre+athletic+post+walking+aux+suit_cues.functions0()+[poses(),rs_presence.representation()]
    functions0=[raw_input(),perspective(),connect(),visual(),meter(),resolve(),fire(),*plumes.funcs(),*impetus.funcs(),*footwork.funcs(),cadence.reset(),cadence.recoil(),feedback.ticknote(),feedback.endnote(),feedback.impact(),feedback.sound(),*storymix.funcs(),clearcount(),reset(),*funcs]
    init=[user('ScreenPolicy'),user('FindStation'),user('LaunchMission'),user('FindSite'),user('Mount'),user('Install'),user('ClearCounters'),user('StartChapter'),*rs_presence.initial(),iff(both(me('InStory'),me('InCut')),user('StoryCamera')),user('PrestreamTextures',10.,True,0),*feedback.begin(),*particles.begin()]
    def execute(seq):return [user(k.split('`')[1])for k in seq]
    tick=[put('StepSeconds','DeltaSeconds'),iff(inv(me('UseFrameInput')),user('GatherInput')),user('Locations'),iff(me('InGallery'),user('ReviewSite'),iff(inv(me('InField')),user('TimeTrial'))),iff(inv(me('ShowCameras')),[*execute(pre),iff(me('AllowDisplay'),user('ReviewPicture')),
        iff(me('InField'),user('Operation')),iff(both(orbital,inv(me('FreezePose')),inv(me('InBriefing'))),user('StowEquipment')),
        user('SightResponse'),
        iff(inv(either(me('InBriefing'),me('ObserverCamera'))),iff(me('InSpace'),user('Gimbal'),user('Look'))),
        iff(inv(either(me('FreezePose'),operation.LOCKED,me('InBriefing'),me('ObserverCamera'))),[iff(rs_presence.armed(),execute(athletic)),iff(me('InSpace'),iff(inv(me('FlightHold')),user('InertialFlight')),execute(walking)),user('Counterweight'),user('Soles'),user('UpperBody')]),
        *execute(post),iff(orbital,user('ExposureMeter')),iff(inv(me('FreezePose')),user('Afterglow')),iff(me('InStory'),user('StoryCamera')) ]),user('SuitProjection'),user('Headset'),iff(me('InStory'),user('ExpeditionSound'))]
    names=[s.split('`')[1]for s in functions0]
    bp=load(HERO)if ARG=='repair'else setupbp(HERO,u.Character,P,names)
    if ARG!='repair':info=rig(bp)
    if ARG=='convert':
        for n in 'RayOrigin RayEnd RayStart SurfaceAxis'.split():
            BL.change_member_variable_type(bp,n,P[n][0])
        build(bp)
    output=form(functions0+[ev('self.ReceiveBeginPlay',*init),ev('self.ReceiveTick',*tick,storyfilm.tick()),storyfilm.end(),operation.damage()])
    result=graph(bp,output)
    if ARG!='repair':info=rig(bp)
    if ARG=='repair':info=rig(bp)
    save(bp)
    return dict(path=HERO,rig=info,functions=names,nodes=len(result),variables=len(P))

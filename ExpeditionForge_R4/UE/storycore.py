"""Station 07 | A manual command, the walk afterwards and one optional dispatch."""
from story import *
import storyfilm
import bodycams
HINGE=(-3097.4,-22.6,449.1)
GRIP=(-3122.,-29.,461.)
HELM=(-3038.,465.,446.)
GLASS=(-1350.,0.,434.)
ARCH=(-4730.,0.,444.)
ARC=me('CourseSelect');TRIM=me('CourseActual');DEMAND=me('CourseAim');HOLD=me('CourseStable')
SPEED=me('CourseRate');ACTIVE=me('HasBurn');SIDE=me('GoRight')
def properties(p):
    storyfilm.properties(p)
    vars0(p,'ChartWithin ExitWithin GarageWithin CourseStepping PushBack','21   Engine',FLAG,False)
    p['CourseSelect']=(INT,1,'21   Engine')
    vars0(p,'CourseAim CourseActual CourseStable CourseRate ChartAge EngineSeconds ManeuverTime Windup','21   Engine')
def index(b,a,c):return m('SelectInt',a,c,b)
def chartcamera():return both(ismap(7),ge(S,3))
def target():return choose(eq(ARC,1),-.41,choose(eq(ARC,2),.28,.66))
def fadeup(i):
    return both(lt(minus(T,D),i),ge(T,i))
def stationary():
    return fn('CatchTheShaft',
        put('CourseSelect',index(both(ge(me('SavedCourse'),1),le(me('SavedCourse'),3)),me('SavedCourse'),1)),
        put('CourseAim',target()),put('CourseActual',clamp(me('PastCorrection'),-1.,1.)),
        put('StageRatio',select(ACTIVE)),setattr0('Ignited',ACTIVE),
        *focus(2.2,-2.18),
        iff(ACTIVE,[*step(2,False),put('EngineSeconds',24.),setattr0('BurnTime',24.),setattr0('CoreTemp',1.)]),
        *storyfilm.preview())
def begin():
    return fn('ReachTheStand',*goal(GRIP,177.),
        iff(both(NEAR,EKEY),[
            put('SeatEntry',plus(POS,vector(0.,0.,69.))),setattr0('AtStarter',True),
            *step(1,False),*cut(71,10.8),put('EngineSeconds',0.),setattr0('ArmTime',0.)]))
def pressure():
    return fn('EngineImpulse',
        put('EngineSeconds',T),setattr0('ArmTime',clamp(T,0.,4.86666)),setattr0('BurnTime',T),
        setattr0('LoadAngle',mul(ramp(T,1.2666667,2.50),minus(1.,ramp(T,3.3666667,4.4666667)))),
        setattr0('Ignited',ge(T,2.488)),setattr0('CoreTemp',ramp(T,3.14,8.85)))
def wake():
    return fn('OpenPromenade',
        put('EngineSeconds',10.8),setattr0('Ignited',True),setattr0('AtStarter',False),
        setattr0('LoadAngle',0.),setattr0('ArmTime',4.8666667),setattr0('BurnTime',10.8),setattr0('CoreTemp',1.),
        put('HasBurn',True),put('StageRatio',1.),*step(2,False),*focus(6.71,9.07),
        user('RecordItinerary'),play('Clear',.612,.795))
def finale():
    return [setattr0('ChartOpen',False),setattr0('ViewGlobe',True),
        *cut(72,storyfilm.DURATION),*storyfilm.launch()]
def deck():
    return fn('FollowThrust',
        put('ChartWithin',lt(dist(HELM),183.)),put('ExitWithin',lt(dist(GLASS),231.)),
        put('GarageWithin',lt(dist(ARCH),192.)),
        bind('towards',cvec(both(lt(dist(HELM),464.),inv(me('SavedArc'))),v(HELM),v(GLASS))),
        *goal('towards',117.,False),
        put('CanSync',either(me('GarageWithin'),me('ChartWithin'),me('ExitWithin'))),
        put('InReach',me('CanSync')),
        iff(both(EKEY,gt(EL,.25)),[
            iff(me('GarageWithin'),jump(6),iff(me('ExitWithin'),finale(),iff(me('ChartWithin'),[
                put('ChartAge',0.),setattr0('ChartOpen',True),setattr0('ViewGlobe',True),*step(3),play('View',.533,.891)])))]))
def shortlist():
    return fn('NextCourse',
        bind('across',choose(gt(ab(SIDE),.417),SIDE,minus(select(tap('D','Right')),select(tap('A','Left'))))),
        iff(both(gt(ab('across'),.61),inv(me('CourseStepping'))),[
            put('CourseSelect',index(gt('across',0.),index(eq(ARC,1),2,index(eq(ARC,2),3,1)),
                index(eq(ARC,1),3,index(eq(ARC,2),1,2)))),
            put('CourseAim',target()),play('Tick',.45,.962)]),
        put('CourseStepping',gt(ab('across'),.417)),
        iff(both(EKEY,gt(EL,.238)),[
            put('CourseActual',choose(me('SavedArc'),clamp(me('PastCorrection'),-.92,.92),0.)),
            put('CourseRate',0.),put('CourseStable',0.),put('ManeuverTime',0.),*step(4)]))
def vectoring():
    # Planetary drift trails the input and damps after release; an overshoot is reversible.
    return fn('PolarGuidance',
        increment('ManeuverTime',D),sm('CourseRate',mul(.384,SIDE),choose(gt(ab(SIDE),.1),4.761,5.45)),
        put('CourseActual',clamp(plus(TRIM,mul(D,SPEED)),-1.,1.)),
        bind('isLocked',both(le(ab(minus(TRIM,DEMAND)),.078),lt(ab(SPEED),.042))),
        iff('isLocked',[
            iff(both(lt(HOLD,.999),ge(plus(HOLD,div(D,.72)),.999)),play('OnTrack',.531,1.004)),
            put('CourseStable',clamp(plus(HOLD,div(D,.72))))],
            put('CourseStable',0.)),
        iff(both(EKEY,ge(HOLD,.999)),[
            put('SavedArc',True),put('SavedCourse',ARC),put('PastCorrection',TRIM),put('CourseRate',0.),
            *step(5,False),user('RecordItinerary'),play('Clear',.56,1.12)]))
def sequence():
    back=either(tap('BackSpace'),me('PressExit'))
    return fn('ShortVoyage',
        increment('ChartAge',D),
        setattr0('BrakeEff',TRIM),setattr0('Signal',HOLD),setattr0('BurnStep',ARC),
        iff(both(back,inv(me('PushBack')),gt(EL,.166)),[
            iff(isstep(4),step(3),[
                setattr0('ChartOpen',False),setattr0('ViewGlobe',False),
                *focus(91.,-4.41),*step(2),put('PostAge',0.)])],
            iff(isstep(3),user('NextCourse'),iff(isstep(4),user('PolarGuidance'),iff(both(EKEY,gt(EL,.22)),finale())))),
        put('PushBack',pressed('BackSpace')))
def later():
    return fn('AfterExpedition',
        iff(both(either(me('PressNext'),me('PressExit')),gt(EL,.342)),[
            *step(2,False),setattr0('ViewGlobe',False),put('PostAge',0.),*focus(7.,4.)]))
def cutout():
    return [user('ReleaseDeparture'),*step(6,False),setattr0('ChartOpen',False),setattr0('ViewGlobe',True),
        iff(inv(storyfilm.PREVIEW),user('RecordItinerary'))]
def main():
    return fn('ReactorVisit',
        iff(ACTIVE,[increment('EngineSeconds',D),setattr0('BurnTime',me('EngineSeconds'))]),
        iff(isstep(0),user('ReachTheStand'),iff(isstep(2),user('FollowThrust'),
            iff(isstep(6),user('AfterExpedition'),iff(ge(S,3),user('ShortVoyage'))))))
def starter():
    # The vibration reaches the sleeve ahead of the light. Camera motion is in centimetres.
    return fn('FireReel',
        bind('strike',mul(me('CameraSway'),ramp(T,2.423,2.548),minus(1.,ramp(T,3.24,5.51)))),
        bind('vib',mul('strike',plus(mul(.57,m('Sin',mul(35.25,T))),mul(.17,m('Cos',mul(63.04,T)))))),
        bodycams.rim(4.73,7.426),
        iff(lt(T,4.73),bodycams.take('Ignition',T,vector(mul(.48,'vib'),mul(.216,'vib'),mul(.57,'vib')),mul(-.313,'vib')),
            iff(lt(T,7.426),bodycams.timed('C01',4.73,7.426),
                bodycams.timed('C02',7.426,10.8))))
def deep():
    return fn('DepartureReel',
        iff(both(CUT,le(T,D)),bodycams.cutnow()),
        *bodycams.take('C03',ramp(choose(CUT,T,16.4),0.,15.9,False)))
def globe():
    return fn('ViewVector',
        bind('az',plus(.662,mul(.108,TRIM),mul(.054,DEMAND),mul(.018,m('Sin',mul(.21,me('ChartAge')))))),
        bind('px',vector(mul(-3238000.,m('Cos','az')),mul(-3238000.,m('Sin','az')),plus(5651422.,mul(323422.,TRIM)))),
        *sho('px',(0.,0.,2985000.),90.7,-13.15),
        put('DollyView',compose(me('DollyView'),rot(-4.6,-11.82))))
def paint():
    return [iff(ismap(7),iff(CUT,iff(eq(K,71),user('FireReel'),user('DepartureReel')),
                iff(isstep(6),user('DepartureReel'),user('ViewVector'))))]
def funcs():
    return [*storyfilm.funcs(),stationary(),begin(),pressure(),wake(),deck(),shortlist(),vectoring(),sequence(),later(),main(),starter(),deep(),globe()]


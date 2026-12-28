"""Portable readouts. Every transform and visibility gate is freshly sampled by ReceiveDrawHUD."""
from glass_kit import *
from field_display import counter,status,mobile
def braking():
    # Stopping clearance uses the existing free-flight damping model. A short
    # sweep along inertia tests the actual forward obstacle, not distance to a mission pin.
    vel=P('Inertia')
    return pilotfn('StoppingRange',
        iff(both(EVA,gt(P('DriftSpeed'),204.),inv(either(MOUNT,P('FlightHold'),P('Recapture'),P('OrbitActive')))),[
            bind('initial',actorpos('pilot')),
            bind('brake',div(peak(0.,minus(P('DriftSpeed'),2.3)),peak(.1,P('BrakeGain')))),
            bind('ray',plus('initial',scale(normalize(vel),plus(49.,'brake',mul(.181,P('DriftSpeed')))))),
            bind('ignore',g('GetAllActorsOfClass',q('/Game/Polar/Logic/BP_PS_Pilot.BP_PS_Pilot_C'))),
            bind('(stopHit wall)',sysop('SphereTraceSingle','initial','ray',39.,q('TraceTypeQuery1'),False,'ignore',q('None'),True)),
            iff('wall',[
                bind('(struck overlap ratio cm last wallPoint normal surface)',g('BreakHitResult','stopHit')),
                iff(both(inv('overlap'),lt(dot('normal',normalize(vel)),-.28)),[
                    put('GlassAlarm',True),
                    iff(P('Braking'),view('BrakeDist',Paper,125.,1.),announce('Brake',125.,1.)),
                    *number_at(least(99.,mul(plus(5.,'brake'),.1)),mid(-6.),midy(157.),.68,2,GOLD),
                    box(mid(-7.),midy(162.),2.4,2.4,GOLD),stamp('UnitBrake',mid(18.),midy(158.),.9,GOLD)])])]))
def locator():
    # Single pilot-space direction, with a single rear-hemisphere edge marker.
    # Keep headings clear of the scope, the caption lane and the active sight.
    return pilotfn('PositionGlass',
        *offset(me('GlassTarget'),'obj'),
        bind('right',dot('objDir',right(FRAME))),bind('rise',dot('objDir',up(FRAME))),
        bind('reverse',clamp(mul(-1.,'objDot'))),
        bind('spread',plus('right',mul('reverse',choose(ge('right',0.),.55,-.55)))),
        bind('deg',m('DegAtan2',mul(-1.,'rise'),'spread')),
        bind('cos',m('DegCos','deg')),bind('sin',m('DegSin','deg')),
        bind('span',least(div(minus(mul(W,.5),sc(102.)),peak(ab('cos'),.001)),
                    div(minus(mul(H,.5),sc(131.)),peak(ab('sin'),.001)))),
        put('GlassDist',vsize(minus(me('GlassTarget'),CAM))),
        put('GlassVisible',spot(me('GlassTarget'),'obj',110.,127.)),
        put('GlassHeading','deg'),
        put('GlassScreenX',choose(me('GlassVisible'),'objX',plus(mid(),mul('cos','span')))),
        put('GlassScreenY',choose(me('GlassVisible'),'objY',plus(midy(),mul('sin','span')))))
def beacon():
    from wayfinding import compass
    origin=m('SelectVector',P('CabPos'),actorpos('pilot'),DRIVE)
    return pilotfn('ShowGlassPin',
        *compass(me('GlassTarget'),origin,CAM,FRAME,W,H,S,me('GlassSignal'),
                 combat=ist(me('GlassSignal'),[18,19,31,48]),record=True,driving=DRIVE))
def pin(n,spot=None):
    return [put('GlassTarget',spot or P('TargetSpot')),put('GlassSignal',n),user('ShowGlassPin')]
def funcs():
    return [sample(),counter(),status(),mobile(),braking(),locator(),beacon(),safety()]

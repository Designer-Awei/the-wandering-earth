"""Orbital signage follows the hatch, the living relay and the current camera.
All state below belongs to the HUD. No mission actor receives a command from it.
"""
from glass_flight import CAN
from glass_watch import *
import bastion_plan as plan
from bs_hud import center as btype
from story import ramp
N=relay('BastionCount');R=relay('BastionRunning');FIRE=relay('BastionCharging')
FLY=relay('BastionAirborne');HIT=relay('BastionHitAge');TARGET=relay('BastionTracked')
KIND=relay('BastionClass');RW=P('RaidWave');EXIT=P('BastionLeaving')
CYCLE=both(gt(N,0),gt(relay('BastionReload'),.001))
BASE=both(eq(RW,3),P('ThreatActive'),inv(P('FleetOver')))
SHIELD=lt(P('ShieldLoss'),3)
def hatch():
    # Face the next door in travel order. Pressure belongs on the latch,
    # and only while a gas transfer can keep the next door closed.
    x='gateX';y='gateY';cx='gaugeX';cy='gaugeY'
    def move(k):return plus('gatePos',vector(0.,0.,k))
    def lights():
        z=[]
        for j in [-1,1]:
            for i in range(3):
                label='port'+str(i)+('a' if j==-1 else 'b')
                p=plus('gatePos',vector(0.,j*(76.+i*21.),159.-i*14.))
                z.extend([bind_project(p,label),
                    iff(both(visible_at(label,16.,16.),gt('clearing',.09+i*.26)),
                        stamp('Bead',label+'X',label+'Y',1.67,COOL))])
        return z
    return pilotfn('LatchGlass',
        bind('inner',ist(STEP,[2,3,4,9,10])),
        bind('gatePos',vector(choose('inner',-835.7,0.),0.,177.)),
        bind('clearing',choose('inner',P('InnerClear'),P('OuterClear'))),
        bind('run',ist(STEP,[5,9])),
        bind('pressure',mul(101.,clamp(P('ShellPressure')))),
        bind('away',vsize(minus('gatePos',CAM))),
        *offset(move(172.),'gate'),
        *offset(plus('gatePos',vector(0.,choose('inner',181.,-181.),127.)),'gauge'),
        iff(both('run',spot('', 'gauge',75.,102.),gt('away',146.)),[
            *instrument(cx,cy,'Baro','pressure',.84,True),
            iff(le(P('SealAge'),.003),stamp('Seal',cx,addy(cy,55.),.89),
                iff(ph(5),stamp('Vent',cx,addy(cy,55.),.9),stamp('Refill',cx,addy(cy,55.),.9)))],
            iff(both(inv('run'),spot('', 'gate',64.,53.),gt('away',196.),lt('away',1040.)),[
                iff(ist(STEP,[4,6,8,10]),[
                    iff(lt('clearing',.244),stamp('Open',x,y,.89),stamp('Free',x,y,.92)),
                    iff(lt('clearing',.951),lights())],
                    iff(ist(STEP,[2,3]),stamp('Seal',x,y,.931)))])))
INNER_BEACON=vector(-835.7,0.,244.)
RETURN_BEACON=vector(0.,0.,211.)
OFFER=both(P('BastionOffered'),inv(P('FleetOver')))
def pressure():
    return pilotfn('StationGlass',
        iff(ist(STEP,[2,3,4,5,6,8,9,10]),user('LatchGlass')),
        # There is no walkable destination during either sealed pressure cycle.
        branch([(le(STEP,3),pin(20,INNER_BEACON)),
                (both(ist(STEP,[4,8]),inv(P('ThroatCaptured'))),pin(9)),
                (ph(6),pin(47,vector(512.,0.,177.))),(ph(10),pin(7))],iff(ph(11),pin(13))),
        iff(both(ist(STEP,[2,3]),P('NearHatch'),CAN,facing(vector(1.,0.,0.),.53)),announce('Check',125.)),
        iff(both(ph(8),P('ThroatCaptured'),isvalid(LINK)),iff(inv(relay('CrewInSeal')),view('Joining',Paper,104.,.92))),
        iff(both(ph(11),P('AtReturn'),CAN,facing(vector(-1.,0.,0.),.46)),announce('Rider',138.)))
def recover():
    # Photo output owns the viewport while it is exposed. Its completion
    # message can coexist with the new return bearing after the shutter.
    return pilotfn('RescueGlass',
        iff(P('PhotoBusy'),hint('PrintWait'),[
            iff(gt(P('PhotoNotice'),0.),
                branch([(eq(P('PhotoResult'),2),hint('PrintMade')),(eq(P('PhotoResult'),3),hint('PrintFault'))],hint('PrintCancel'))),
            iff(P('Rescued'),[
                *pin(12,RETURN_BEACON),
                iff(both(P('NearHatch'),facing(vector(-1.,0.,0.),.49)),announce('Return',127.,cond=both(CAN,gt(P('HandoffAge'),.42))),
                    iff(both(lt(P('HandoffAge'),1.361),inv(BUSY),inv(UNDER)),view('Pairing',Paper,110.,.86)))],[
                *pin(11),
                iff(both(P('AtMooring'),towards(P('TargetSpot'))),announce('Pair',116.,cond=CAN))])]))
def select():
    # One visible receiver wins. Use a small hysteresis while moving the
    # camera. Stale registrations and a shielded core can never win.
    checks=[]
    for j in range(4,8):
        a='unit'+str(j);raw='slot'+str(j);vec='to'+str(j);weight='rank'+str(j)
        def val(k):return call(RAIDER+'.'+k,a)
        cls=5 if j==7 else 4
        ready=inv(SHIELD) if cls==5 else SHIELD
        checks.extend([bind(raw,relay('Contact'+str(j))),
            iff(both(ready,isvalid(raw)),[
                bind(a,cast(RAIDER,raw)),
                iff(isvalid(a),[
                    iff(both(inv(val('Dormant')),val('Targetable'),eq(val('Squadron'),RW),eq(val('Design'),cls)),[
                        bind(vec,normalize(minus(actorpos(a),CAM))),
                        bind(weight,plus(dot('sight',vec),choose(eq(me('GlassLock'),j),.018,0.),choose(val('MarkVisible'),.325,0.))),
                        iff(gt(weight,me('GlassFit')),[
                            put('GlassFit',weight),put('GlassCandidate',j),put('GlassRole',cls),
                            put('GlassValid',True),put('GlassPoint',actorpos(a)),put('GlassTracking',val('MarkVisible'))])])])])])
    return pilotfn('Receiver',
        put('GlassFit',-2.),put('GlassCandidate',0),put('GlassRole',0),
        bind('sight',forward(FRAME)),*checks,put('GlassLock',me('GlassCandidate')))
def occluded(x,y):
    # The AI line test ends at the exterior. It cannot detect the near-field
    # silhouette of the cockpit inside the player's camera. Account for the
    # changing sight aperture before drawing any world-space tag.
    side=ab(minus(x,mid()))
    limit=plus(choose(lt(side,sc(193.)),34.,68.),mul(clamp(P('BastionScope')),48.))
    here=both(MOUNT,either(inv(EXIT),lt(P('BastionExit'),.137)),gt(y,midy(limit)))
    handheld=both(inv(MOUNT),inv(P('QuietZone')),inv(P('ThirdPerson')),lt(P('Stowed'),.19),
        gt(x,mid(-34.)),lt(x,mid(515.)),gt(y,midy(62.)))
    return either(here,handheld)
def track():
    # Keep one bearing throughout a dismount. There is no distance or
    # lock through solid geometry. If the spot is hidden, cue direction only.
    a=me('GlassPoint');k=me('GlassRole')
    return pilotfn('FollowReceiver',
        user('Receiver'),
        iff(me('GlassValid'),[
            put('GlassTarget',a),put('GlassSignal',m('SelectInt',18,19,eq(k,4))),
            user('PositionGlass'),
            iff(me('GlassVisible'),[
                put('GlassMasked',occluded(me('GlassScreenX'),me('GlassScreenY'))),
                iff(both(me('GlassTracking'),inv(me('GlassMasked'))),[
                    bind('x',me('GlassScreenX')),bind('y',me('GlassScreenY')),
                    bind('clear',both(lt(ab(minus('x',mid())),sc(53.)),lt(ab(minus('y',midy())),sc(55.)))),
                    iff(inv('clear'),stamp('Brackets','x','y',.84,GOLD)),
                    iff(inv(me('GlassAlarm')),iff(eq(k,4),stamp('LinkNode','x',addy('y',-56.),.93),
                        stamp('Reactor','x',addy('y',-60.),.95)))],
                    iff(inv(me('GlassAlarm')),stamp('Edge',mid(mul(84.,m('DegCos',me('GlassHeading')))),
                       midy(mul(54.,m('DegSin',me('GlassHeading')))),.81,GOLD,me('GlassHeading'))))],
                stamp('Edge',me('GlassScreenX'),me('GlassScreenY'),1.,GOLD,me('GlassHeading')))]))
def approach():
    # Use one current destination. Never keep a station label on a depleted device.
    duty=OFFER
    return pilotfn('ExteriorGlass',
        iff(BASE,user('FollowReceiver'),iff(duty,pin(10,P('BastionHandle')),
            iff(both(inv(P('FleetOver')),P('ThreatActive')),pin(31)))),
        iff(both(duty,P('BastionNear'),CAN,towards(P('BastionHandle'),.14),inv(me('GlassAlarm')),lt(P('Zoom'),.49)),
            announce('Mount',114.,1.)))
def register():
    # Project the four positions from the two 15.20 x 6.02 cm BGCockpit
    # plates. Keep the readout tangent to the actual bolt-on bezel through
    # telescope motion, vibration, FOV changes and the two return strokes.
    import math
    axis=rot(P('BastionPitch'),P('BastionYaw'))
    a=math.radians(19.5)
    x0=-103.5-3.98*math.cos(a)-7.29*math.sin(a)
    z0=193.+3.98*math.sin(a)-7.29*math.cos(a)
    def loc(y):
        return plus(vector(*plan.PIVOT),m('GreaterGreater_VectorRotator',vector(x0,y,z0),axis))
    def fitted(i,x,y):
        b,v,w,h=INDEX['Counter0']['uv'];stride=INDEX['Counter1']['uv'][0]-b
        return stamp('Counter0',x,y,'mult',turn='slope',uv=[plus(b,mul(stride,i)),v,w,h])
    def state(a,b,z,edge=False):
        angle=0. if edge else 'slope'
        def icon(n):
            return stamp(n,a,b,z,turn=angle)
        dx=mul(z,minus(-19.5,mul(me('GlassStroke'),16.)))
        moving=[icon('Carriage'),stamp('Catch',addx(a,mul(dx,m('DegCos',angle))),
                    addy(b,mul(dx,m('DegSin',angle))),z,turn=angle)]
        return branch([(P('FleetOver'),icon('Handover')),(FIRE,icon('Boost')),
            (eq(N,0),icon('Handover')),(CYCLE,moving),
            (both(R,TARGET),icon('UnitOk'))],icon('ReturnBolt'))
    return pilotfn('BridgeRegister',
        bind_project(loc(-9.41),'port'),bind_project(loc(9.41),'star'),
        bind('dx',minus('starX','portX')),bind('dy',minus('starY','portY')),
        bind('size',div(m('Sqrt',plus(mul('dx','dx'),mul('dy','dy'))),S)),
        bind('slope',m('DegAtan2','dy','dx')),
        bind('mult',mul('size',15.92/(18.82*138.))),
        bind('safe',both(gt('size',75.),lt('size',429.),lt(ab('slope'),9.),gt('portZ',0.),gt('starZ',0.))),
        # Clip at the extents of the engraved numerals, not the bevel. At
        # the very last frame of induction the rim can leave the window.
        bind('margin',mul(19.8,'mult')),
        bind('inside',both('safe',lt(peak('portY','starY'),minus(H,sc('margin'))))),
        bind('mechanism',mul(relay('BastionCycling'),plan.CYCLE)),
        put('GlassStroke',mul(ramp('mechanism',.30,.617),minus(1.,ramp('mechanism',1.421,2.50)))),
        iff('inside',[
            put('GlassRegister',1),
            fitted(clamp(dec(N),0.,5.),'portX','portY'),fitted(6.,'starX','starY'),
            state('starX','starY',mul('mult',1.21))]),
        iff(both(inv('inside'),inv(P('FleetOver'))),[
            put('GlassRegister',2),
            read_count(N,mid(174.),midy(93.),1.09),
            state(mid(174.),midy(124.),.99,True)]),
        # The fifth empty cell cannot refill. Its visual stroke never
        # invents an additional reload lock or discards the remaining target.
        iff(both(eq(N,0),inv(FIRE),inv(P('FleetOver')),CAN,ge(P('BastionAge'),.35)),
            announce('Dismount',127.,1.085)))
def lock():
    r=relay('BastionDistance')
    x='pointX';y='pointY'; z=choose(FIRE,mix(1.34,.91,relay('BastionCharge')),1.19)
    return pilotfn('OpticGlass',
        stamp('Sight',mid(),midy(),.933),
        iff(both(inv(FLY),gt(HIT,.347),gt(N,0),either(FIRE,both(R,TARGET)),
               inv(both(BASE,eq(KIND,5),SHIELD))),[
            *offset(relay('BastionMark'),'point'),
            iff(both(spot('','point',122.,107.),inv(occluded(x,y))),[
                put('GlassFocus',True),
                stamp('Brackets',x,y,z,GOLD),
                bind('rangeM',least(999.,mul(.01,plus(r,50.)))),
                bind('width',addx(x,79.)),bind('raise',addy(y,-33.)),
                iff(lt('rangeM',100.),number_at('rangeM','width','raise',.776,2),
                    number_at('rangeM',addx('width',-5.85),'raise',.776,3)),
                stamp('Unit',addx('width',22.),'raise',1.05),
                iff(eq(KIND,4),stamp('LinkNode',x,addy(y,-64.),.95),
                    iff(eq(KIND,5),stamp('Reactor',x,addy(y,-64.),.96)))])]),
        iff(both(gt(relay('BastionScore'),0),rangeof(HIT,.115,.452),inv(FLY)),stamp('Fall',mid(),midy(),1.55,color(1.,.612,.24,clamp(div(minus(.452,HIT),.225))))),
        iff(both(BASE,inv(me('GlassFocus')),either(inv(FLY),eq(N,0))),user('FollowReceiver')))
def mounted():
    return pilotfn('BatteryGlass',
        iff(both(gt(P('BastionAge'),.823),inv(EXIT)),[
             iff(inv(P('FleetOver')),user('OpticGlass')),user('BridgeRegister'),
             iff(both(gt(relay('BastionComms'),0),inv(BUSY)),iff(eq(relay('BastionComms'),1),
                btype('StationCall',mid(),midy(194.)),btype('LastCall',mid(),midy(194.))))],
            iff(BASE,user('FollowReceiver'))))
def orbit():
    return pilotfn('IslandGlass',
        iff(both(ph(7),isvalid(LINK)),iff(MOUNT,user('BatteryGlass'),
            iff(P('EvacClear'),user('RescueGlass'),user('ExteriorGlass'))),user('StationGlass')))
def funcs():
    return [hatch(),pressure(),recover(),select(),track(),approach(),register(),lock(),mounted(),orbit()]

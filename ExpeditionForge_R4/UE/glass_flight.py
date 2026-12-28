"""Truck instruments, escort, both cabin journeys and the polar observatory."""
from glass_watch import *
import glass_kit

CAN=both(inv(P('HoldUse')),inv(P('PressUse')),inv(pressed('E')),inv(P('JumpQueued')))
def local_truck(x,y,z):
    return plus(P('CabPos'),m('GreaterGreater_VectorRotator',vector(x,y,z),P('CabOrient')))
def velocimeter():
    # SM_ICE auxiliary register. The stamped MPa face behind the wheel is separate.
    x='dialX';y='dialY'
    here=both(eq(V,0),spot('', 'dial',70.,64.),lt(ab(P('RoadLook')),43.),lt(ab(P('RoadTilt')),30.))
    return pilotfn('Dashboard',
        bind('km',mul(.036,ab(P('RoadSpeed')))),
        *offset(local_truck(968.85,-155.08,448.64),'dial'),
        iff(here,[
            *instrument(x,y,'RoadDial','km',.97),
            iff(P('CrabMode'),stamp('CrabOn',addx(x,100.),addy(y,-19.),.84)),
            iff(lt(P('RoadSpeed'),-18.5),stamp('Reverse',addx(x,99.),addy(y,11.),.84))],
            iff(both(gt('km',.74),either(P('AtPortal'),P('AtBay'),ph(4),both(P('Icy'),gt('km',39.)),P('HoldRise'),
                  gt('km',58.))),[
                *number_at(least(99.,plus('km',.5)),mid(-218.),midy(185.),1.01,2),
                stamp('KMH',mid(-179.),midy(188.),1.,Paper)])))
def snow_guide():
    # Surveyed landmarks. A navigation card never uses the rolling steering
    # sample from HaulTarget, which stays 49.3 m ahead of a moving vehicle.
    from storyroad import rd
    tx=P('TruckX')
    branch_b=eq(P('SavedBranch'),2)
    def mark(n,point):
        return [put('GlassCard',n),put('GlassObjective',point)]
    def landmark(x0,a,b):
        def checkpoint(i):
            y,z,*_=rd.route(x0,i)
            return vector(x0,y,z+578.)
        return mark(m('SelectInt',b,a,branch_b),m('SelectVector',checkpoint(1),checkpoint(0),branch_b))
    route=branch([(lt(tx,p-1570.),landmark(p,a,b)) for p,a,b in [
        (-51100.,35,36),(-41300.,42,43),(-30800.,44,45)]],landmark(-17450.,46,46))
    return pilotfn('RoadLandmark',
        branch([(ph(0),mark(37,vector(-59500.,0.,599.))),
                (ph(1),route),(ph(2),mark(1,vector(6200.,660.,615.)))],
               mark(m('SelectInt',26,52,P('PowerDocked')),vector(10875.,660.,294.))))
def road_marker():
    return pilotfn('RoadMarker',
        iff(inv(both(ph(4),P('CanPark'))),[user('RoadLandmark'),
            *pin(me('GlassCard'),me('GlassObjective'))]))
def drive():
    tx=P('TruckX');s=ab(P('RoadSpeed'))
    problem=both(rangeof(tx,3625.,7711.),P('PortalBad'))
    danger=branch([
        (both(problem,lt(P('DoorRatio'),.8)),view('Seal',Paper,-101.,.99)),
        (both(problem,lt(P('ClearLeft'),0.)),stamp('LeftSide',mid(-190.),midy(-52.),.974)),
        (both(problem,lt(P('ClearRight'),0.)),stamp('RightSide',mid(190.),midy(-52.),.974)),
        (P('OffShoulder'),view('Warning',Paper,-103.,.97))],
        iff(both(P('Icy'),gt(s,1091.),lt(P('BrakeLevel'),.16)),view('Frost',Paper,-98.,.9)))
    def notice(label,depth,cond=True,grip=False):
        y=midy(depth)
        close=both(me('GlassPinned'),lt(ab(minus(me('GlassScreenX'),mid())),sc(212.)),
                    lt(ab(minus(me('GlassScreenY'),y)),sc(77.)))
        side=choose(lt(me('GlassScreenY'),midy(133.)),81.,-81.)
        lay=[put('GlassKeyY',choose(close,addy(me('GlassScreenY'),side),y)),
             stamp('Port'+label,mid(),me('GlassKeyY')),put('GlassOccupied',True)]
        if grip:
            lay+=[glass_kit.grip(mid(INDEX['Port'+label]['dx']),me('GlassKeyY'),P('CargoGrip'))]
        return iff(both(inv(UNDER),cond),lay)
    correction=branch([
            (ge(tx,11347.),notice('Reverse',74.)),
            (ge(ab(P('TruckHeading')),5.7),notice('Straighten',74.)),
            (ge(P('TruckY'),785.),notice('AlignL',74.)),
            (le(P('TruckY'),535.),notice('AlignR',74.)),
            (le(tx,10403.),notice('Advance',74.))],[])
    operations=branch([
        (both(PORT,ph(4),inv(P('PowerDocked'))),notice('Parked',68.,CAN)),
        (PORT,announce('Exit',68.,1.,cond=CAN)),
        (both(ph(4),lt(s,18.5),gt(tx,8890.),inv(P('CanPark'))),correction),
        (both(either(P('AtBay'),both(ph(4),rangeof(tx,10376.,11401.))),ge(s,18.5)),
             announce('Stop',59.,1.,cond=inv(P('HoldRise')))),
        (both(ph(0),lt(tx,-65900.),lt(s,20.),inv(BUSY),gt(me('GlassWait'),2.),inv(pressed('W'))),
             announce('Ready',61.,.94))],
        [])
    cab=m('SelectVector',P('AltGoal'),P('TargetSpot'),ph(5))
    approach=branch([
        (both(P('InReach'),PORT,inv(P('CargoArmed'))),notice('ResetGrip',131.,gt(AT,.42))),
        (both(P('InReach'),PORT,gt(P('CargoGrip'),0.)),notice('Grip',131.,True,True)),
        (both(P('InReach'),PORT),notice('Release',131.,gt(AT,.35)))],[])
    walk=branch([(both(P('NearTruck'),towards(cab,.10),PORT),
                    announce('Climb',132.,1.,cond=both(CAN,gt(AT,.535),either(inv(ph(5)),ASK,gt(AT,2.81))))),
        (both(ph(5),P('PowerDocked'),P('InReach')),notice('UnlockGate',117.,both(CAN,gt(AT,.49))))],[])
    foot=branch([
        (inv(ph(5)),[*pin(3),walk]),
        (P('PowerDocked'),[*pin(51),walk]),
        (P('CargoFreed'),iff(inv(P('TrackFreight')),pin(50))),
        ],[*pin(49),approach])
    return pilotfn('ConvoyGlass',iff(DRIVE,[user('Dashboard'),user('RoadMarker'),danger,operations],foot))
def identity():
    # Use the AI's own sight test. Only the current hostile may own the
    # chevron. A friendly ring has no arrow point, even in monochrome.
    import rg_layout
    step=P('PrioritySlot')
    selections=[]
    for j in range(1,len(rg_layout.ENEMIES)+1):
        k='guard'+str(j)
        def field(name):return call(FOE+'.'+name,k)
        selections.append(iff(eq(step,j),[
            bind(k,cast(FOE,relay('DockGuard'+str(j)))),
            iff(isvalid(k),[
                iff(both(field('MarkVisible'),inv(field('Dormant'))),[
                    put('GlassAnchor',plus(actorpos(k),vector(0.,0.,115.))),
                    put('GlassNear',field('Focusing')),put('GlassValid',True)])])]))
    return pilotfn('IdentifyLocal',
        *selections,
        iff(me('GlassValid'),[
            *offset(me('GlassAnchor'),'threat'),
            iff(both(spot('','threat',25.,43.),inv(UNDER),gt('threatDot',.58),
                either(gt(ab(minus('threatX',mid())),sc(58.)),lt('threatY',midy(-38.))),
                either(me('GlassNear'),lt(P('Zoom'),.51))),
                iff(me('GlassNear'),stamp('Danger','threatX',addy('threatY',-11.),.89,ALERT),
                    stamp('Enemy','threatX',addy('threatY',-10.),.77,ALERT)))])
        )
def ground():
    guide=plus(relay('GuideSpot'),vector(0.,0.,105.))
    # World-space contact on each rig from rg_rig, not its walk-up trigger.
    import rg_layout
    def control(row):return vector(rg_layout.TERMINALS[row][0]+11.11,-1672.16,100.2)
    button=m('SelectVector',control(1),control(0),eq(P('BypassStep'),1))
    return pilotfn('BreachGlass',
        iff(both(ph(1),P('AtSwitch'),P('InSidePath'),PORT),posted('Access',button,'panel',CAN)),
        iff(isvalid(LINK),[
            iff(ge(STEP,2),[
                bind('(gx gy gz)',m('BreakVector',P('TargetSpot'))),
                iff(lt('gx',-1000.),pin(24),iff(ph(2),pin(38),pin(5)))],
                iff(ph(1),[
                    iff(P('InSidePath'),iff(eq(P('BypassStep'),1),pin(41),pin(40)),
                       iff(gt(P('PrioritySlot'),0),pin(48),pin(39))),
                    iff(both(gt(P('PrioritySlot'),0),P('InSidePath')),user('IdentifyLocal')),
                    iff(both(lt(P('Zoom'),.25),gt(vsize(guide),121.),lt(vsize(minus(guide,CAM)),1684.)),[
                        *offset(guide,'cart'),
                        iff(both(spot(guide,'cart'),gt('cartDot',.739),gt(ab(minus('cartX',mid())),sc(75.)),lt('cartY',midy(166.)),
                              either(gt(ab(minus('cartX',me('GlassScreenX'))),sc(72.)),gt(ab(minus('cartY',me('GlassScreenY'))),sc(68.)))),
                            stamp('Friend','cartX','cartY',.847,COOL))])]))]),
        iff(both(ph(3),PORT,facing(vector(1.,0.,0.))),announce('Dispatch',121.,1.,cond=CAN)))
def cabin():
    # BoardCabin accepts E in the aisle. The compass separates the visual
    # anchor on the boarding spline from this actual interaction radius.
    return pilotfn('CabinGlass',
        iff(both(SIT,ph(2),PORT,CAN),announce('Release',139.)),
        iff(inv(SIT),[
            iff(ph(0),iff(ch(3),pin(6,vector(111.4,-23.5,147.)),pin(32)),iff(ph(3),pin(7))),
            iff(both(ph(0),PORT,towards(vector(111.4,-233.,148.))),announce('ReturnSeat',122.,cond=CAN)),
            iff(both(ph(3),PORT,CAN,facing(vector(-1.,0.,0.))),iff(ch(3),announce('ToOrbit',122.),announce('ToHome',122.)))]))
def garage_window():
    return pilotfn('GarageGlass',
        bind('(gx gy gz)',m('BreakVector',P('TargetSpot'))),
        iff(ph(0),pin(2),iff(lt('gy',-400.),pin(34),pin(24))),
        iff(both(PORT,towards(P('TargetSpot'),.15)),announce('Core',117.,cond=both(CAN,either(ph(1),both(ph(2),gt(AT,.41)))))))
def sky():
    # Keep the actual damped correction, tolerance and stable flag authoritative.
    def shift(n):return mid(mul(250.,clamp(P(n),-1.,1.)))
    choice=[]
    for i in [1,2,3]:
        choice.append(iff(eq(P('CourseSelect'),i),[
            stamp('Flight'+str(i),mid(),midy(163.),1.04),centered('Arc'+str(i),mid(),midy(116.),.93)]))
    no_step=both(inv(P('CourseStepping')),inv(pressed('A')),inv(pressed('D')))
    return pilotfn('HelmGlass',
        *choice,
        iff(ph(3),[
            stamp('TurnA',mid(-145.),midy(163.)),stamp('TurnD',mid(145.),midy(163.)),
            announce('SelectArc',234.,cond=both(CAN,no_step,gt(AT,.238)))],
            iff(ph(5),[view('TrimDone',Paper,223.),announce('Epilogue',290.,cond=both(CAN,gt(AT,.22)))],[
                stamp('Director',mid(),midy(246.)),
                stamp('TargetSlot',shift('CourseAim'),midy(240.)),
                stamp('DirectorPin',shift('CourseActual'),midy(231.)),
                iff(ge(P('CourseStable'),.999),announce('ConfirmTrim',316.,cond=CAN),
                    iff(le(ab(minus(P('CourseActual'),P('CourseAim'))),.078),
                        iff(lt(ab(P('CourseRate')),.042),view('Align',Paper,316.),view('Sweep',Paper,316.)),
                        iff(gt(P('CourseActual'),P('CourseAim')),announce('FinePort',316.,cond=inv(pressed('A'))),
                            announce('FineStar',316.,cond=inv(pressed('D'))))))])))
def engine():
    import storycore
    use=branch([(both(P('GarageWithin'),facing(vector(-1.,0.,0.))),announce('Home',136.)),
                (both(P('ExitWithin'),facing(vector(1.,0.,0.))),announce('Epilogue',136.))],
               iff(both(P('ChartWithin'),towards(vector(*storycore.HELM),.12)),announce('Sky',136.)))
    walk=[iff(ph(0),pin(15),iff(ph(2),[
            bind('(deskX deskY deskZ)',m('BreakVector',P('TargetSpot'))),
            iff(gt('deskY',330.),pin(16),pin(33))])),
        iff(both(PORT,CAN),iff(ph(0),announce('Burn',127.,cond=towards(P('TargetSpot'),.12)),iff(both(ph(2),gt(AT,.25)),use)))]
    return pilotfn('IgnitionGlass',iff(ph(6),user('EndJourney'),iff(rangeof(STEP,3,6),user('HelmGlass'),walk)))
def funcs():
    return [velocimeter(),snow_guide(),road_marker(),drive(),identity(),ground(),cabin(),garage_window(),sky(),engine()]

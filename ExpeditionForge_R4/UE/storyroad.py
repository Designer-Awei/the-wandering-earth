"""Heavy transport. Signed speed, changing grade/traction, crab steer and swept body-to-portal clearance."""
from story import *
import wharf
sys.path.append(str(B));import roads as rd
X=me('TruckX');Y=me('TruckY');Z=me('TruckZ');H=me('TruckHeading')
V0=me('RoadSpeed');T0=me('TurnInput');R0=me('CrabMode');BV=me('VehicleView')
DRV=me('Driving');IB=me('Icy');WAY=me('SavedBranch');BW=eq(WAY,2)
LOC=me('CabPos');FRAME=me('CabOrient');SPEED=ab(V0);CROSS=me('CrossWind')
AX=me('GoForward');AY=me('GoRight');BRAKE=me('HoldRise')
PLATE=me('CanPark');BAY=me('AtBay')
def setup(p):
    wharf.declare(p)
    vars0(p,'Driving CrabMode CanPark AtBay Icy NearTruck AutoBrake AtPortal PortalBad Flake RoadClosed OffShoulder','19   Driver',FLAG,False)
    vars0(p,'VehicleView RigZone','19   Driver',INT,0)
    vars0(p,'TruckX TruckY TruckZ TruckHeading RoadSpeed TurnInput CrossWind ClearLeft ClearRight DoorRatio BumpAge DrivePitch DriveBank DriveSteer LookIdle RoadLook RoadTilt Odometer BrakeLevel TreadSlip GuideAhead GradeOffset LaneWidth GuideMid GuideTilt AimHeight LookLead WheelYaw SpeedLoss FloorAt TruckClear DriftLat TravelSlope RideEnergy MountAge','19   Driver')
    p['CabPos']=(VEC,None,'19   Driver');p['CabOrient']=(ROT,None,'19   Driver')
def decide(flag,a,b):return m('SelectInt',a,b,flag)
def shape(k,p):
    return plus(*(mul(float(v),ramp(p,a,b))for a,b,v in k))
def lane(x):
    return choose(BW,shape(rd.B,x),shape(rd.A,x))
def hill(x):
    return choose(BW,shape(rd.ZB,x),shape(rd.ZA,x))
def between(v,a,b):return both(ge(v,float(a)),le(v,float(b)))
def driver():
    return fn('StartTransport',*wharf.begin(),
        put('BumpAge',9.),put('MountAge',2.),put('DoorRatio',choose(ismap(1),1.,0.)),
        iff(ismap(1),[
            put('TruckX',rd.START),put('TruckY',0.),put('TruckZ',0.),
            put('VehicleView',0),put('Driving',True),put('CrabMode',False),
            put('RoadLook',0.),put('RoadTilt',0.),put('SavedBranch',0),
            *cut(11,18.8)
        ],[
            put('Driving',False),put('RoadClosed',True),
            put('TruckX',me('LotX')),put('TruckY',me('LotY')),put('TruckHeading',me('LotYaw')),
            iff(me('FromCore'),[user('K2_SetActorLocation',vector(7961.,-925.,98.),False,True),*focus(84.,-1.),*step(2,False)],[*focus(180.,-1.38)])]),
        user('VehiclePose'))
def terrain():
    return fn('RoadProfile',
        iff(both(eq(WAY,0),ge(X,-59500.)),[
            put('SavedBranch',decide(either(gt(Y,26.),both(ge(Y,-26.),gt(T0,.18))),2,1)),
            *step(1),setattr0('ActiveRoute',WAY)]),
        iff(both(lt(X,-62100.),ne(WAY,0)),[put('SavedBranch',0),*step(0,False)]),
        put('AtBay',both(BW,between(X,-42060.,-41225.),lt(ab(minus(Y,3910.)),195.),lt(ab(H),7.5))),
        put('Icy',both(inv(BW),between(X,-37300.,-22800.))),
        bind('gust',mul(ramp(X,-57200.,-47900.),minus(1.,ramp(X,-29600.,-20600.)))),
        bind('gap',mul(ramp(X,-17400.,-10800.),minus(1.,ramp(X,2530.,4655.)))),
        put('CrossWind',plus(mul('gust',choose(BW,2.21,24.1),m('Sin',plus(.73,mul(.597,A)))),mul('gap',9.504,m('Sin',mul(.734,A))))),
        put('GuideMid',choose(lt(X,-18000.),lane(X),mul(660.,ramp(X,400.,4100.)))),
        put('LaneWidth',choose(both(BW,between(X,-51900.,-31400.)),815.,1060.)),
        bind('fwd',plus(X,910.)),bind('back',minus(X,910.)),
        put('GuideAhead',choose(lt(X,-18000.),lane('fwd'),mul(660.,ramp('fwd',400.,4100.)))),
        put('TravelSlope',m('DegAtan',div(minus(hill('fwd'),hill('back')),1820.))),
        put('GuideTilt',m('DegAtan',div(minus(me('GuideAhead'),me('GuideMid')),910.))),
        put('DriftLat',minus(Y,me('GuideMid'))))
def throttle():
    return fn('Diesel',
        increment('BumpAge',D),increment('MountAge',D),
        iff(me('PressSelect'),[put('CrabMode',inv(R0)),play('Latch',.4,choose(R0,1.207,.942))]),
        iff(me('PressView'),[
            put('VehicleView',decide(eq(BV,0),1,0)),
            put('RoadLook',0.),put('RoadTilt',0.),play('View',.39,1.05)]),
        iff(me('PressTrial'),[put('VehicleView',0),put('RoadLook',0.),put('RoadTilt',0.),put('LookIdle',0.)]),
        bind('running',gt(SPEED,22.)),
        bind('reversing',both('running',lt(mul(AX,V0),0.))),
        bind('forced',either(BRAKE,'reversing',lt(me('BumpAge'),.184))),
        bind('limit',choose(gt(X,7630.),543.,choose(gt(X,3180.),853.,choose(BW,1350.,1780.)))),
        bind('command',choose(lt(AX,0.),-419.,choose(gt(AX,0.),'limit',0.))),
        bind('veer',choose('forced',0.,'command')),
        bind('stopping',choose(IB,266.,choose(BRAKE,497.,421.))),
        bind('coast',choose(IB,40.4,94.5)),
        bind('grade',mul(923.,m('DegSin',me('TravelSlope')))),
        bind('braking',either('forced',eq(AX,0.),gt(SPEED,'limit'))),
        bind('bite',choose('forced','stopping',choose(eq(AX,0.),'coast',choose(gt(SPEED,'limit'),151.,choose(lt(AX,0.),155.,231.))))),
        bind('before',V0),
        sm('RoadSpeed','veer','bite',True),
        iff(both(gt(SPEED,12.),inv(BRAKE)),put('RoadSpeed',clamp(minus(V0,mul('grade',D)),-520.,2030.))),
        sm('BrakeLevel',select('forced'),6.58),
        sm('SpeedLoss',clamp(div(minus(V0,'before'),peak(.02,mul(467.,D))),-1.,1.),5.86),
        sm('TurnInput',AY,choose(eq(AY,0.),2.98,4.41),True),
        sm('TreadSlip',plus(mul(select(IB),.441),mul(.51,me('BrakeLevel')),mul(.41,ab(T0))),2.1))
def steertruck():
    return fn('TurningCircle',
        bind('approach',gt(X,2900.)),
        bind('laneSpeed',clamp(div(SPEED,905.))),
        bind('agility',clamp(div(SPEED,1120.),.0,1.36)),
        bind('axis',choose(lt(V0,0.),-1.,1.)),
        bind('assist',choose(lt(X,-18300.),mul(me('GuideTilt'),.784),choose(gt(X,3800.),0.,mul(.19,me('GuideTilt'))))),
        bind('return',choose(lt(X,-18800.),clamp(mul(-.012,me('DriftLat')),-8.23,8.23),0.)),
        bind('bias',choose('approach',choose(gt(X,4570.),14.8,22.),29.1)),
        bind('steering',mul(T0,'axis','bias')),
        bind('want',choose(R0,0.,clamp(plus('assist','return','steering'),-35.,35.))),
        bind('rate',mul(choose(IB,1.378,2.267),'agility')),
        bind('maxWheel',choose('approach',16.5,29.4)),
        bind('wantRate',clamp(mul(minus('want',H),'rate'),mul(-1.,'agility','maxWheel'),mul('agility','maxWheel'))),
        put('TruckHeading',clamp(plus(H,mul('wantRate',D)),-35.,35.)),
        bind('crabAngle',mul(T0,choose(gt(X,3540.),19.2,24.7))),
        bind('rotation',choose(R0,'crabAngle',clamp(plus(mul(1.04,'axis','wantRate'),mul(6.,T0)),-31.,31.))),
        sm('DriveSteer','rotation',6.431),
        bind('forward',plus(H,mul(choose(R0,.996,.103),me('DriveSteer')))),
        bind('lateral',mul(CROSS,'laneSpeed',choose(IB,2.785,1.664))),
        put('LookLead','forward'),
        sm('DriveBank',plus(mul(T0,'laneSpeed',1.321),mul(CROSS,.0237)),2.573),
        sm('DrivePitch',minus(me('TravelSlope'),mul(.694,me('SpeedLoss'))),5.23),
        increment('Odometer',mul(V0,D)),
        put('TruckX',clamp(plus(X,mul(D,V0,m('DegCos','forward'))),-70600.,11696.)),
        put('TruckY',plus(Y,mul(D,plus('lateral',mul(V0,m('DegSin','forward')))))),
        put('TruckZ',hill(X)))

def bump():
    return fn('Nudge',
        iff(ge(me('BumpAge'),.26),[
            put('BumpAge',0.),play('SuitKnock',.61,.712),play('Land',.47,.609),
            put('RoadSpeed',mul(-.113,clamp(V0,-441.,920.))),
            put('SpeedLoss',-.886)]))
def collide():
    # Range of the vehicle's cross-section in the 6.1m-deep portal. True rigid half-width
    # 329 cm; glow cards and projected flare do not count as bodywork. 34 mm paint buffer.
    return fn('TruckClearance',
        bind('sinH',m('DegSin',H)),bind('cosH',m('DegCos',H)),
        bind('long',plus(mul(1118.,'cosH'),mul(331.,ab('sinH')))),
        bind('reach',mul(332.4,ab('sinH'))),
        bind('aft',clamp(div(minus(minus(5898.,X),'reach'),'cosH'),-1118.,1118.)),
        bind('front',clamp(div(plus(minus(6501.,X),'reach'),'cosH'),-1118.,1118.)),
        bind('loEdge',least(mul('aft','sinH'),mul('front','sinH'))),
        bind('hiEdge',peak(mul('aft','sinH'),mul('front','sinH'))),
        put('ClearLeft',minus(plus(Y,'loEdge'),522.4)),
        put('ClearRight',minus(797.6,plus(Y,'hiEdge'))),
        put('AtPortal',both(ge(plus(X,'long'),5898.),le(minus(X,'long'),6501.))),
        put('PortalBad',either(lt(me('ClearLeft'),0.),lt(me('ClearRight'),0.))),
        iff(both(me('AtPortal'),me('PortalBad')),[
            # Reject the offending pose. Steering and reverse stay available while stopped.
            put('TruckX',me('GradeOffset')),put('TruckY',me('FloorAt')),put('TruckHeading',me('WheelYaw')),user('Nudge')]),
        bind('slope',m('DegSin',minus(H,choose(lt(X,-18200.),me('GuideTilt'),0.)))),
        bind('room',peak(162.,minus(minus(me('LaneWidth'),345.),mul(825.,ab('slope'))))),
        bind('mid',choose(lt(X,-17900.),choose(eq(WAY,0),0.,lane(X)),0.)),
        bind('span',plus(332.,mul(1110.,ab(m('DegSin',H))))),
        bind('lowY',choose(lt(X,-17900.),minus('mid','room'),choose(gt(X,7591.),plus(21.,'span'),minus('span',1170.)))),
        bind('highY',choose(lt(X,-17900.),plus('mid','room'),minus(1192.,'span'))),
        put('OffShoulder',either(lt(Y,'lowY'),gt(Y,'highY'))),
        iff(both(me('OffShoulder'),inv(me('AtPortal'))),[
            put('TruckY',clamp(Y,'lowY','highY')),
            sm('TruckHeading',choose(lt(X,-17900.),me('GuideTilt'),0.),5.73),
            put('RoadSpeed',m('FInterpTo',V0,clamp(V0,-229.,439.),D,4.34)),
            iff(both(gt(SPEED,382.),gt(me('BumpAge'),.958)),[play('SuitKnock',.346,.732),put('BumpAge',.245)])]),
        iff(either(both(le(X,-70599.),lt(V0,0.)),both(ge(X,11695.),gt(V0,0.))),user('Nudge')),
        put('CanPark',both(lt(ab(minus(X,10875.)),472.),lt(ab(minus(Y,660.)),125.),lt(ab(H),5.7),lt(SPEED,18.5))))
def motor():
    return fn('VehiclePose',
        put('CabPos',vector(X,Y,Z)),
        put('CabOrient',rot(me('DrivePitch'),H,me('DriveBank'))),
        setattr0('OnRoad',DRV),setattr0('CabinOrigin',LOC),
        setattr0('LoadAngle',H),setattr0('Grade',me('DrivePitch')),setattr0('RollCab',me('DriveBank')),
        setattr0('RouteSpeed',V0),setattr0('Steer',me('DriveSteer')),setattr0('Crab',R0),
        setattr0('TravelOdo',me('Odometer')),setattr0('BrakeEff',me('TreadSlip')),
        setattr0('Signal',mul(32.,T0)),setattr0('DriveDoor',me('RoadClosed')),
        setattr0('CameraID',BV),put('DoorRatio',sattr('GateAlpha')))
def safe():
    # Recover at the most recent safe road section, keeping the chosen branch.
    return fn('Recovery',
        bind('end',ge(X,7650.)),bind('pass',between(X,-19700.,7650.)),
        bind('fork',both(ne(WAY,0),lt(X,-19700.))),
        put('TruckX',choose('end',9425.,choose('pass',-2810.,choose('fork',-52062.,rd.START)))),
        put('TruckY',choose('end',660.,choose('fork',lane(X),0.))),put('TruckZ',hill(X)),
        put('TruckHeading',0.),put('DriveSteer',0.),put('TurnInput',0.),
        put('RoadSpeed',0.),put('RoadLook',0.),put('RoadTilt',0.),put('DrivePitch',0.),put('DriveBank',0.),
        put('VehicleView',0),put('BumpAge',8.),put('PostAge',0.),play('Latch',.438,.841))
def point(point0,limit=0.):
    return [put('TargetSpot',point0),put('ObjectiveRange',vsize(minus(point0,LOC))),setattr0('GoalSpot',me('TargetSpot'))]
def guide():
    return fn('HaulTarget',
        bind('section',decide(ge(X,7665.),4,decide(ge(X,4432.),3,decide(ge(X,-18000.),2,decide(ne(WAY,0),1,0))))),
        iff(ne(S,'section'),step('section',False)),
        iff(isstep(0),[*point(vector(-59800.,0.,358.)),put('AltGoal',vector(-57720.,1380.,488.))]),
        iff(isstep(1),[
            bind('leadX',least(-17700.,plus(X,4930.))),
            *point(vector('leadX',lane('leadX'),plus(261.,hill('leadX')))),
            put('AltGoal',vector(-41600.,3910.,574.))]),
        iff(isstep(2),point(vector(6200.,660.,511.))),
        iff(isstep(3),point(vector(7680.,660.,306.))),
        iff(isstep(4),point(vector(10875.,660.,198.))),
        put('CanSync',either(PLATE,both(BAY,lt(SPEED,18.5)))),
        put('InReach',me('CanSync')),put('NearTruck',False),
        put('StageRatio',ramp(X,-68200.,10875.,False)),
        iff(both(me('CanSync'),EKEY),[
            put('Driving',False),put('RoadClosed',PLATE),put('RoadSpeed',0.),put('VehicleView',0),
            put('ThirdPerson',False),put('TurnInput',0.),put('DriveSteer',0.),
            put('PostAge',0.),
            iff(PLATE,[
                put('LotX',X),put('LotY',Y),put('LotYaw',H),
                user('K2_SetActorLocation',vector(plus(X,686.),0.,104.),False,True),
                *wharf.leave_vehicle(),*step(5)
            ],[
                user('K2_SetActorLocation',vector(plus(X,582.),3072.,570.),False,True),
                *focus(2.,-3.21),*step(6)]),
            user('Perspective'),play('Free',.61,.852)]))
def garage():
    return fn('ReleaseBay',
        iff(isstep(0),[*goal((11541.,0.,105.),434.,False),
            iff(either(NEAR,lt(dot(POS,vector(1.,0.,0.)),11396.)),step(1))]),
        iff(isstep(1),[
            bind('ahead',gt(dot(POS,vector(1.,0.,0.)),8473.)),
            *goal(cvec('ahead',vector(7910.,0.,105.),vector(7961.,-1171.,127.)),236.,inv('ahead')),
            iff(both(EKEY,NEAR,inv('ahead')),jump(7))]),
        iff(isstep(2),[
            put('AltGoal',vector(11541.,0.,105.)),*goal((7961.,-1171.,127.),311.),
            iff(both(NEAR,EKEY,gt(EL,.41)),jump(7))]),
        put('StageRatio',clamp(div(minus(13980.,dot(POS,vector(1.,0.,0.))),5654.))))

def roadcam():
    def local(vec0):return m('TransformLocation','cabin',vec0)
    def follow(n,eye0,at0,lens):
        return iff(eq(BV,n),sho(local(eye0),local(at0),lens))
    return fn('DashView',
        bind('focal',mix(94.7,99.6,clamp(div(SPEED,1850.)))),
        bind('cabin',m('MakeTransform',LOC,FRAME,vector(1.,1.,1.))),
        bind('recoil',mul(me('CameraSway'),minus(1.,ramp(me('BumpAge'),0.,.538)),m('Sin',mul(me('BumpAge'),27.8)))),
        bind('bob',mul(me('CameraSway'),clamp(div(SPEED,1500.)),plus(mul(.446,m('Sin',mul(A,19.42))),mul(.196,m('Sin',mul(A,48.12)))))),
        iff(gt(plus(ab(me('MouseDX')),ab(me('MouseDY'))),.161),put('LookIdle',0.),increment('LookIdle',D)),
        iff(either(gt(me('LookIdle'),1.574),me('HoldBrake')),[
            sm('RoadLook',0.,4.981),sm('RoadTilt',0.,4.981)],[
            put('RoadLook',clamp(plus(me('RoadLook'),mul(me('MouseDX'),me('LookScale'))),-93.,93.)),
            put('RoadTilt',clamp(plus(me('RoadTilt'),mul(me('MouseDY'),me('LookScale'))),-47.,35.))]),
        bind('tilt',plus(-10.6,me('RoadTilt'),mul('recoil',2.65),mul('bob',.1407),mul(-.686,me('SpeedLoss')))),
        bind('pan',plus(1.736,me('RoadLook'),mul(.449,T0))),
        bind('inside',ramp(X,4350.,5815.)),
        iff(eq(BV,0),[
            put('Dolly',local(vector(plus(885.,mul(2.85,'recoil')),-104.,plus(472.,'bob',mul(1.93,'recoil'))))),
            put('DollyView',compose(FRAME,rot('tilt','pan'))),put('Focal','focal')]),
        # Chase camera moves above the rear axle before reaching the doorway.
        follow(1,vector(mix(-2613.,-1490.,'inside'),mix(-397.,-122.,'inside'),mix(1074.,891.,'inside')),vector(633.,0.,368.),71.6))
def sceneopen():
    # The cold open passes the station horizon and then lands beside the playable truck.
    import bodycams
    return fn('IceReel',bodycams.rim(232./24.,345./24.),
        iff(lt(T,98./24.),bodycams.timed('G00',0.,98./24.),
            iff(lt(T,232./24.),bodycams.timed('G01',98./24.,232./24.),
                iff(lt(T,345./24.),bodycams.timed('G02',232./24.,345./24.),
                    bodycams.timed('G03',345./24.,18.8)))))
def route():
    return fn('Haulage',
        iff(DRV,[
            user('RoadProfile'),
            iff(tap('BackSpace'),user('Recovery')),
            put('GradeOffset',X),put('FloorAt',Y),put('WheelYaw',H),
            user('Diesel'),user('TurningCircle'),user('TruckClearance'),user('HaulTarget')
        ],user('CrewLane')),
        user('VehiclePose'),iff(DRV,user('DashView')))
def funcs():
    return [driver(),terrain(),throttle(),steertruck(),bump(),collide(),motor(),safe(),guide(),wharf.feet(),wharf.handle(),wharf.follow(),garage(),roadcam(),sceneopen(),route()]


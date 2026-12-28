"""Station defenders. Goal selection reacts to occlusion, being interrupted,
the pilot's approach, and the bypass relay. Existing practice drones never use it.
"""
from sector import *
import rg_pose,rg_contact,rg_breaker
D=me('StepSeconds');ID=me('TacticalId')
AGE=me('Clock');ROOT=actorpos();U=me('Unit')
S=me('Stride');H=me('Integrity');A=me('Alert')
AM=me('Focusing');DN=me('Dormant');DM=me('DamageClock')
TR=me('TraversingPost');BURST=me('BurstLeft')
def fields(p):
    tag='R4   Station guard'
    rg_breaker.fields(p)
    vars0(p,'TacticalId SquadNo',tag,INT,0,True)
    vars0(p,'AdvancePost SidePost BracePost',tag,VEC,None,True)
    vars0(p,'StrideRate ArmorRating',tag,REAL,0.,True)
    vars0(p,'PostOrder TraversingPost MarkVisible InFight AfterPulse Acknowledged SignalDown LockedSuit SideChanging',tag,FLAG,False)
    vars0(p,'PostRest PostSpeed CoverAge OcclusionAge BurstClock TagAge OverloadAge BraceTime',tag)
    vars0(p,'BurstLeft PostNo PostCount SeenHits',tag,INT,0)
    vars0(p,'GuardHome PostTarget',tag,VEC,None)
    vars0(p,' '.join(rg_pose.EXTRA),tag)
    return p

def initial():
    return [*rg_contact.initial(),
        iff(gt(ID,0),[
            put('GuardHome',ROOT),put('PostTarget',ROOT),
            put('FullStrength',me('ArmorRating')),put('Integrity',me('FullStrength')),
            put('PostRest',choose(eq(me('SquadNo'),1),plus(.694,mul(me('Offset'),.184)),plus(.103,mul(me('Offset'),.128)))),
            put('GaitT',roll(mul(.722,me('Offset')))),put('IdlePhase',roll(mul(.32,me('Offset')))),
            put('TagAge',mul(.01,me('Offset'))),put('BraceTime',9.),
            iff(isvalid(U),user('AddTickPrerequisiteActor',U))])]
def target():
    # Each vertex is paired with a verified connecting segment. Motion toward
    # occupied space stops short and repicks instead of passing through a pilot.
    slot=me('PostNo')
    return fn('PickDockPost',
        bind('(px py pz)',m('BreakVector',actorpos(U))),
        bind('bypassing',both(eq(ID,5),lt('py',-802.))),
        bind('cutoff',both(lt(me('Distance'),412.),lt(abs_dot(),.731))),
        bind('preferSide',either(me('PaceBias'),gt('py',320.))),
        bind('crossChoice',m('SelectInt',2,1,'preferSide')),
        bind('other',m('SelectInt',1,2,eq(slot,2))),
        bind('nextPost',m('SelectInt','crossChoice',m('SelectInt',0,'other',eq(slot,3)),eq(slot,0))),
        bind('forced',either(lt(DM,.451),'cutoff')),
        bind('action',m('SelectInt',3,m('SelectInt',1,'nextPost',both('bypassing',ne(slot,1))),
                         both('forced',ne(slot,3)))),
        put('PostNo',m('SelectInt',0,'action',eq('action',slot))),
        put('PostTarget',cvec(eq(slot,1),me('AdvancePost'),cvec(eq(slot,2),me('SidePost'),
            cvec(eq(slot,3),me('BracePost'),me('GuardHome'))))),
        put('TraversingPost',True),increment('PostCount'),
        put('PostRest',plus(1.043,mul(.411,m('Sin',plus(AGE,me('Offset')))))) )

def abs_dot():
    return ab(dot(normalize(minus(actorpos(U),ROOT)),user('GetActorForwardVector')))
def walk():
    return fn('MoveDockPost',
        bind('toward',minus(me('PostTarget'),ROOT)),
        bind('dist',vsize('toward')),
        bind('dir',normalize('toward')),
        bind('cartDelta',minus(plus(sattr('GuideSpot'),vector(0.,0.,65.)),ROOT)),
        bind('blocked',either(
            both(lt(me('Distance'),129.),gt(dot('dir',normalize(minus(actorpos(U),ROOT))),.18)),
            both(lt(vsize('cartDelta'),133.),gt(dot('dir',normalize('cartDelta')),.18)))),
        bind('sprint',mul(me('StrideRate'),choose(AM,.425,1.),choose(lt(DM,.146),.272,1.))),
        sm('PostSpeed',least('sprint',plus(74.,mul(3.7,'dist'))),1230.,True),
        bind('stepLength',least('dist',mul(me('PostSpeed'),D))),
        iff('blocked',[
            put('TraversingPost',False),put('PostRest',.192),
            put('MotionVector',vector()),put('PostSpeed',0.)
        ],[
            put('MotionVector',scale('dir','stepLength')),
            iff(le('dist',plus(.3,'stepLength')),[
                put('TraversingPost',False),put('PostSpeed',0.),
                put('PostRest',plus(1.59,mul(.488,m('Sin',plus(mul(AGE,1.05),me('Offset'))))))]),
            user('K2_SetActorLocation',plus(ROOT,me('MotionVector')),False,False)
        ]))
def locomotion():
    # Foot phase follows measured displacement in the pawn's local axes. The
    # physical stride lengths are the same lengths that generated the source clips.
    tg=me('GaitT');moved=me('MotionVector');stride=me('GaitFast')
    return fn('DriveBoots',
        put('Pace',div(vsize(moved),peak(.0001,D))),
        sm('GaitWeight',clamp(div(me('Pace'),113.)),8.731,True),
        sm('GaitFast',clamp(div(minus(me('Pace'),137.),139.)),6.81),
        sm('FoldWeight',select(both(gt(me('CoverAge'),0.),inv(TR),inv(AM),le(BURST,0),gt(me('Delay'),.311))),4.72,True),
        put('CoverWeight',me('FoldWeight')),
        iff(gt(me('Pace'),3.),[
            bind('forwardL',dot(moved,user('GetActorForwardVector'))),
            bind('across',dot(moved,user('GetActorRightVector'))),
            sm('GaitBack',select(lt('forwardL',0.)),16.),
            sm('GaitLeft',select(lt('across',0.)),16.),
            sm('GaitAcross',clamp(div(ab('across'),peak(.0001,plus(ab('forwardL'),ab('across'))))),13.),
            bind('long',mix(mix(147.,127.,me('GaitBack')),mix(268.,219.,me('GaitBack')),stride)),
            bind('short',mix(124.,216.,stride)),
            bind('cycle',mix('long','short',me('GaitAcross'))),
            put('GaitT',roll(plus(tg,div(vsize(moved),'cycle')))),
            iff(ne(me('LeadFoot'),ge(tg,.50)),[
                put('LeadFoot',ge(tg,.50)),increment('FootMarks'),
                rg_contact.spatial('D17Stamp',ROOT,mix(.102,.235,stride),choose(me('LeadFoot'),1.109,.953))])
        ]))
def think():
    can_step=both(inv(TR),inv(AM),le(BURST,0),gt(me('FlashAge'),.168),gt(DM,.048))
    return fn('IssueDockOrders',
        increment('BraceTime',D),
        iff(ne(me('SeenHits'),me('ContactIndex')),[
            put('SeenHits',me('ContactIndex')),put('PostRest',0.),put('CoverAge',1.035),
            put('BraceTime',0.),put('BurstLeft',0)]),
        iff(me('PostOrder'),[
            put('InFight',True),
            increment('PostRest',mul(-1.,D)),
            iff(both(can_step,either(le(me('PostRest'),0.),both(A,gt(me('OcclusionAge'),.624)))),
                user('PickDockPost')),
            iff(both(inv(TR),inv(me('ClearSight')),lt(me('OcclusionAge'),.328)),put('CoverAge',.266))
        ]),
        put('CoverAge',peak(0.,minus(me('CoverAge'),D))),
        put('MotionVector',vector()),
        iff(both(TR,inv(me('BusAiming'))),user('MoveDockPost')),
        iff(me('BusAiming'),put('PostSpeed',0.)),
        user('DriveBoots'),
        bind('to',m('FindLookAtRotation',ROOT,me('Destination'))),
        bind('(roll pitch yaw)',m('BreakRotator','to')),
        iff(both(gt(me('Distance'),83.),gt(DM,.12),either(A,TR,lt(me('Distance'),2240.))),
            user('K2_SetActorRotation',m('RInterpTo',user('K2_GetActorRotation'),rot(0.,'yaw',0.),D,7.57),False)))
def shutdown():
    # The two service terminals interrupt the suits' network. Survivors lower
    # without awarding damage or adding to the player's confirmed defeats.
    return fn('IsolateSuit',
        put('Alert',False),put('InFight',False),put('MarkVisible',False),
        put('Focusing',False),put('FocusLevel',0.),put('BurstLeft',0),
        put('MotionVector',vector()),put('TraversingPost',False),user('DriveBoots'),
        increment('OverloadAge',D),
        iff(inv(me('SignalDown')),[
            put('SignalDown',True),put('ArcBreak',True),put('Stunned',True),
            put('StaggerAge',0.),put('LastContact',worldpos('PanelTorso')),put('DamageClock',0.)]),
        iff(gt(me('OverloadAge'),plus(.282,mul(.072,m('Conv_IntToDouble',ID)))),[
            put('LockedSuit',True),put('Dormant',True),put('DownTime',0.),
            user('SetActorEnableCollision',False)]))
def advance():
    return fn('CargoWatch',
        put('StepT',0.),
        put('IdlePhase',roll(plus(me('IdlePhase'),div(D,3.8)))),
        iff(eq(sattr('DockBypass'),2),user('IsolateSuit'),[
            user('ReadDockContact'),iff(eq(ID,rg_breaker.SLOT),user('CheckLiftLine')),
            user('IssueDockOrders'),iff(me('BusAiming'),user('CutPowerFeed'),user('DockPressure'))]))
def update():
    return iff(gt(ID,0),[
        iff(DN,[
            put('MarkVisible',False),put('InFight',False),put('Alert',False),
            put('BurstLeft',0),put('Focusing',False),
            iff(gt(me('DownTime'),2.32),[
                call('ActorComponent.SetComponentTickEnabled',me('RigBody'),False),
                user('SetActorTickEnabled',False)])
        ]),
        user('IncomingLight')])
def funcs():
    return [target(),walk(),locomotion(),think(),shutdown(),advance(),rg_breaker.eligible(),rg_breaker.release(),*rg_contact.funcs()]


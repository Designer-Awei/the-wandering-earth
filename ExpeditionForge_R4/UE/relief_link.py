"""A short, obstacle-aware excursion trail for the recovered watchstander.
Player identity is never transferred. Only the independent recovery actor moves."""
from rider_motion import *
from story import ramp,lerp
P=actorpos(me('RecoveryBody'));T=me('TetherSpot');F=me('HabPoint')
PH=sattr('Phase');N=me('TrailDepth');BUCKET=20
def slot(i):return 'TrackPoint'+str(i)
def schema(p):
    name='12   Assisted translation'
    vars0(p,' '.join([slot(i)for i in range(BUCKET)]+['TrackLast','TowGoal','ReturnAim','TowDirection','DeflectAt']),name,VEC,None)
    vars0(p,'TrailDepth ContactCount Recoveries Detours',name,INT,0)
    vars0(p,'SweptClear SweptContact OverrideTow LinkReady',name,FLAG,False)
    vars0(p,'TrailSlack TowSpeed HoldOff LostTime FollowSpan RestoreStamp',name)
    p['RestoreStamp']=(REAL,-1.,name)
def add():
    # One point per 48 cm, ordered oldest first. Reset to a single visible
    # anchor on straight runs. The queue builds only when an obstruction intervenes.
    return fn('QueueTransfer',
        iff(both(lt(N,BUCKET),either(eq(N,0),gt(vsize(minus(P,me('TrackLast'))),48.))),[
            put('TrackLast',P),*(iff(eq(N,j),put(slot(j),me('TrackLast'))) for j in range(BUCKET)),increment('TrailDepth')]))
def pop():
    return fn('AdvanceTransfer',
        iff(gt(N,0),[*(put(slot(i),me(slot(i+1)))for i in range(BUCKET-1)),put('TrailDepth',minus(N,1))]))
def probe(a,b,r=47.,h=104.):
    # Only the recovered suit and the pilot are excluded. Movable leaves
    # and the collision copies of the real station are both queried.
    return sysop('CapsuleTraceSingle',a,b,r,h,q('TraceTypeQuery1'),False,'pilotOnly',q('None'),True)
def track():
    return fn('FlyEscort',
        bind('pilotOnly',g('GetAllActorsOfClass',classpath(HERO))),
        bind('(direct obstructed)',probe(F,T)),
        put('SweptClear',inv('obstructed')),
        put('FollowSpan',vsize(minus(F,P))),
        iff('obstructed',[
            iff(both(gt(N,0),lt(vsize(minus(me(slot(0)),F)),26.)),user('AdvanceTransfer')),
            user('QueueTransfer'),
            put('TowGoal',cvec(gt(N,0),me(slot(0)),T)),put('HoldOff',0.),
            iff(inv(me('OverrideTow')),increment('Detours')),put('OverrideTow',True)
        ],[
            put('OverrideTow',False),put('TrailDepth',1),put('TrackPoint0',P),put('TrackLast',P),
            put('TowGoal',T)]),
        # The trail never writes a transform directly. Even the portion
        # between two saved points is swept before moving to it.
        bind('dest',minus(me('TowGoal'),F)),bind('length',vsize('dest')),
        bind('dir',normalize('dest')),
        bind('rest',peak(0.,minus('length',me('HoldOff')))),
        bind('inside',ge(PH,8)),
        bind('lambda',choose('inside',10.42,7.32)),
        bind('alpha',minus(1.,m('Exp',mul(-1.,DT,'lambda')))),
        bind('travel',least(mul('rest','alpha'),mul(DT,choose('inside',1872.,1582.)))),
        bind('endPoint',plus(F,scale('dir','travel'))),
        put('SweptContact',False),put('TowDirection','dir'),
        iff(gt('travel',.001),[
            bind('(first collided)',probe(F,'endPoint',45.5,102.)),
            iff('collided',[
                bind('(hit overlap time0 distance body surface normal outward)',g('BreakHitResult','first')),
                bind('room',peak(0.,minus('distance',.86))),
                bind('safe',plus(F,scale('dir','room'))),
                bind('remaining',minus('endPoint','safe')),
                bind('slide',minus('remaining',scale('normal',least(0.,dot('remaining','normal'))))),
                bind('tryTo',plus('safe','slide',scale('normal',.95))),
                bind('(second touched)',probe('safe','tryTo',45.5,102.)),
                put('HabPoint',cvec('touched','safe','tryTo')),
                put('SweptContact',True),put('DeflectAt','surface'),increment('ContactCount'),
                increment('LostTime',DT),
                # A vertex on the outer edge of a tight corner may never be
                # reached by a larger capsule. Retire it only after a real
                # obstruction. The next candidate also requires a new sweep.
                iff(both(gt(me('LostTime'),.267),gt(N,1)),[user('AdvanceTransfer'),put('LostTime',0.)])
            ],[put('HabPoint','endPoint'),put('LostTime',0.)])
        ]),
        put('TowSpeed',div('travel',peak(DT,.001))))
def navigate():
    # In vacuum the recovered officer follows the last unobstructed line
    # behind the actual travel direction. Funnel through each seal in order.
    return fn('EscortToCollar',
        bind('(px py pz)',m('BreakVector',P)),
        bind('(ax ay az)',m('BreakVector',F)),
        bind('nearLock',both(lt('px',510.),gt('px',-25.),lt(vsize(vector(0.,'py',minus('pz',177.))),232.))),
        put('HoldOff',choose(both(eq(PH,7),inv('nearLock')),184.,0.)),
        put('TetherSpot',P),
        iff(both(eq(PH,7),'nearLock'),put('TetherSpot',vector(plus('px',183.),12.,181.))),
        iff(eq(PH,8),[
            put('TetherSpot',vector(clamp(plus('px',168.),-520.,882.),9.,179.)),
            iff(both(gt('ax',182.),gt(vsize(vector(0.,'ay',minus('az',177.))),93.)),put('TetherSpot',vector(256.,0.,177.)))]),
        iff(eq(PH,9),put('TetherSpot',vector(-133.,17.,177.))),
        iff(eq(PH,10),put('TetherSpot',vector(clamp(plus('px',157.),-1155.,-114.),10.,177.))),
        iff(eq(PH,11),[
            bind('progress',clamp(mul(minus(-1333.,'px'),1.064),0.,2137.)),
            bind('pose1',call('CurveVector.GetVectorValue',ref(curvepath('Flight','Anchor')),'progress')),
            put('TetherSpot',lerp(vector(plus('px',166.),14.,177.),plus('pose1',vector(0.,0.,99.)),ramp('px',-1293.,-1797.)))]),
        # A manual Backspace recovery restores both occupants to the same
        # safe side. This is the only reset allowed while under tow.
        iff(ne(sattr('RendezvousTime'),me('RestoreStamp')),[
            iff(me('LinkReady'),[
                put('HabPoint',cvec(le(PH,8),vector(539.,0.,177.),cvec(le(PH,10),vector(-231.,0.,177.),vector(-1362.,0.,177.)))),
                put('TrailDepth',0),put('LostTime',0.),increment('Recoveries')]),
            put('LinkReady',True),put('RestoreStamp',sattr('RendezvousTime'))]),
        user('FlyEscort'),
        bind('(cx cy cz)',m('BreakVector',F)),
        setattr0('CrewInSeal',both(lt('cx',-112.),gt('cx',-712.),lt(ab('cy'),84.),lt(ab(minus('cz',177.)),72.))),
        bind('(roll tilt yaw)',m('BreakRotator',m('FindLookAtRotation',F,P))),
        bind('view',rot(clamp('tilt',-13.,13.),'yaw',mul(-2.6,m('Sin',mul(sattr('LinkAge'),1.73))))),
        bind('desired',m('SelectRotator',rot(-3.,180.,0.),'view',either(ge(PH,8),'nearLock'))),
        put('Bearing',m('RInterpTo',me('Bearing'),'desired',DT,5.02)))
def functions0():return [add(),pop(),track(),navigate()]

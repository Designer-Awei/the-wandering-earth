"""Canvas primitives for the actual sight, seat controls and projecting transponders.
Positions are taken from the current local player's camera, never screen captures.
"""
from storyhud import *
from rv_marks import dispatch as relay,actorpos,NODE,RAIDER,FOE,VEC,ROT,isvalid
from sector import scale
INDEX=read(B/'Art/Flight/engraved.json')
SHEETGLASS=GAME+'/T_PS_Instrument'
FIELD=read(B/'Art/Flight/Field.json')
FIELDTEX=GAME+'/T_PS_Field'
INDEX.update(FIELD)
COOL=color(.33,.81,.905,.99)
GOLD=color(1.,.56,.163,1.)
ALERT=color(1.,.241,.085,1.)
FOAM=color(.005,.011,.017,.94)
CAM=me('TagEye');FRAME=me('TagFrame')
LINK=P('RouteNode')
TIME=P('OpTime')
BUSY=both(gt(P('VoiceCode'),0),lt(P('VoiceAge'),P('VoiceLength')))
MOUNT=P('OnBastion')
BACK=me('GlassLocate')
ASK=gt(BACK,0.)
WAIT=rangeof(m('Percent_FloatFloat',me('GlassIdle'),21.),7.4,12.24)
WANT=either(WAIT,ASK)
UNDER=me('GlassOccupied')
def dec(x):return m('Conv_IntToDouble',x)
def stamp(n,x=None,y=None,z=1.,dye=Paper,turn=0.,uv=None):
    info=INDEX[n];a,b=info['wh']
    def size(v):return sc(v*z if isinstance(z,(int,float))else mul(float(v),z))
    x0=minus(mid()if x is None else xx(x),size(.5*a))
    y0=minus(midy()if y is None else yy(y),size(.5*b))
    return user('DrawTexture',ref(FIELDTEX if n in FIELD else SHEETGLASS),x0,y0,size(a),size(b),*(uv or info['uv']),dye,q('BLEND_Translucent'),1.,False,turn,m('MakeVector2D',.5,.5))
def view(s,dye=Paper,depth=112.,z=1.):return stamp(s,mid(),midy(depth),z,dye)
def number_at(a,x,y,z=.72,nd=2,ink0=Paper):
    base,v,du,dv=INDEX['Digit0']['uv'];stride=INDEX['Digit1']['uv'][0]-base
    cells=[]
    for j in range(nd):
        digit=m('Percent_IntInt',m('FTrunc',div(a,10.**(nd-1-j))),10)
        uv=[plus(base,mul(stride,dec(digit))),v,du,dv]
        cells.append(stamp('Digit0',addx(x,(j-(nd-1)*.5)*15.*z),y,z,ink0,uv=uv))
    return cells
def read_count(n,x,y,z=1.):
    base,v,du,dv=INDEX['Count0']['uv'];stride=INDEX['Count1']['uv'][0]-base
    return stamp('Count0',x,y,z,uv=[plus(base,mul(stride,clamp(dec(n),0.,5.))),v,du,dv])
def grip(x,y,state):
    d=INDEX['Hold0'];u,v,w,h=d['uv']
    i=m('FTrunc',mul(48.,clamp(state)))
    tx=plus(u,mul(dec(m('Percent_IntInt',i,13)),INDEX['Hold1']['uv'][0]-u))
    ty=plus(v,mul(dec(m('FTrunc',div(dec(i),13.))),INDEX['Hold13']['uv'][1]-v))
    return stamp('Hold0',x,y,uv=(tx,ty,w,h))
def instrument(x,y,n,reading,z,small=False):
    phase=plus(142.,mul(256.,clamp(div(reading,101. if small else 80.))))
    def point(angle,l):return (addx(x,mul(l*z,m('DegCos',angle))),addy(y,mul(l*z,m('DegSin',angle))))
    a,b=point(phase,24.);u,v=point(phase,52.)
    return [stamp(n,x,addy(y,-10*z),z),line(a,b,u,v,FOAM,3.7*z),line(a,b,u,v,GOLD,1.7*z),
        *number_at(least(101. if small else 99.,plus(.5,reading)),x,addy(y,-14.4*z),z*(.794 if small else .864),3 if small else 2)]
def announce(n,depth=136.,z=1.,x=None,cond=True):
    # Only one instruction owns this frame. No queued instruction survives a view change.
    y=midy(depth)
    rows=[]
    if x is None and n in ('Ready','Stop','Exit','Climb','EnterBay','Dispatch','ReturnSeat','ToOrbit','ToHome','Core',
                            'Burn','Home','Epilogue','Sky','Check','Rider','Return','Pair','Mount'):
        # Reserve a second line beside the live marker only when their rectangles
        # would meet. The objective stays on its world anchor at close range.
        w=INDEX[n]['wh'][0]*z*.5+82.
        near=both(me('GlassPinned'),lt(ab(minus(me('GlassScreenX'),mid())),sc(w)),
                  lt(ab(minus(me('GlassScreenY'),y)),sc(75.)))
        # Driving radio captions occupy the lower windscreen.
        offset=-77. if n in ('Ready','Stop','Exit') else 77.
        rows=[put('GlassKeyY',choose(near,addy(me('GlassScreenY'),offset),y))]
        y=me('GlassKeyY')
    return iff(both(inv(UNDER),cond),[*rows,stamp(n,x,y,z),put('GlassOccupied',True),put('GlassChoice',1+list(INDEX).index(n))])
def facing(axis,threshold=.34):
    # Broad doors have no single usable pixel, especially up against the leaf.
    # Use the door normal there. A passenger can still use the existing input
    # anywhere the actual door controller accepts it.
    return both(inv(me('GlassTurn')),gt(dot(forward(FRAME),axis),threshold))
def towards(pt,threshold=.29):
    return facing(normalize(minus(pt,CAM)),threshold)
def posted(n,pt,k,cond=True):
    # Sample the switch and both ends of the physical console. A partially
    # visible bezel still carries the prompt. No pixels on screen means no key.
    def projected(j):
        return both(gt(j+'Z',0.),gt(j+'X',sc(-12.)),lt(j+'X',plus(W,sc(12.))),
                    gt(j+'Y',sc(2.)),lt(j+'Y',yy(-3.)))
    left=k+'L';right=k+'R'
    def coord(p):
        return choose(k+'Centre',k+p,choose(k+'Left',left+p,right+p))
    x=k+'BadgeX';y=k+'BadgeY'
    clear=both(gt(x,mid(-272.)),lt(x,mid(127.)),lt(ab(minus(y,midy(41.))),sc(110.)))
    return iff(both(cond,inv(UNDER),inv(me('GlassTurn'))),[
        bind_project(pt,k),bind_project(minus(pt,vector(82.,0.,0.)),left),
        bind_project(plus(pt,vector(82.,0.,0.)),right),
        bind(k+'Centre',projected(k)),bind(k+'Left',projected(left)),
        iff(either(k+'Centre',k+'Left',projected(right)),[
            bind(x,clamp(coord('X'),sc(89.),xx(-89.))),
            bind(y,clamp(addy(coord('Y'),-78.),sc(87.),yy(-190.))),
            stamp(n,x,choose(clear,midy(-87.),y)),put('GlassOccupied',True),
            put('GlassChoice',1+list(INDEX).index(n))])])
def bind_project(pt,key='projected'):
    return bind('('+key+'X '+key+'Y '+key+'Z)',m('BreakVector',user('Project',pt,True)))
def visible_at(k,d=50.,v=50.):
    return both(gt(k+'Z',0.),gt(k+'X',sc(d)),lt(k+'X',xx(-d)),gt(k+'Y',sc(v)),lt(k+'Y',yy(-v)))
def offset(pt,k='ck'):
    return [bind(k+'Dir',normalize(minus(pt,CAM))),bind(k+'Dot',dot(forward(FRAME),k+'Dir')),bind_project(pt,k)]
def spot(pt,k='ck',d=99.,h=62.):
    return both(gt(k+'Dot',.02),visible_at(k,d,h))
def declare(p):
    group='R4   Instrument glass'
    vars0(p,'GlassRegister',group,INT,0)
    vars0(p,'GlassMasked',group,FLAG,False)
    vars0(p,'GlassStroke GlassMapTime GlassKeyY',group)
    vars0(p,'GlassLocate GlassIdle GlassLastClock GlassBest GlassFit GlassStop GlassArc GlassWait GlassContact GlassPulse GlassDist GlassScreenX GlassScreenY GlassHeading GlassGateTime GlassAimX GlassAimY GlassLastLife GlassDamage GlassSpeed GlassSharp GlassYaw',
        group)
    vars0(p,'GlassLastStep GlassLastMap GlassLastView GlassLastWave GlassSignal GlassSubject GlassState GlassRole GlassLastCount GlassLight GlassCandidate GlassEpoch GlassSlot GlassLock GlassWrist GlassGate GlassNote GlassCard GlassChoice',group,INT,0)
    vars0(p,'GlassOccupied GlassVisible GlassValid GlassHint GlassAlarm GlassForward GlassTracking GlassNear GlassPinned GlassShown GlassRun GlassChanged GlassZoomed GlassLow GlassFocus GlassMuted GlassHasContact GlassInside GlassTurn',group,FLAG,False)
    vars0(p,'GlassTarget GlassPast GlassAnchor GlassFar GlassPoint GlassObjective GlassVelocity GlassReticle',group,VEC,None)
def sample():
    # Use view/phase changes to clear every temporary reading. A saved game gets
    # a new HUD, so previous focus, dwell and route requests cannot cross loads.
    return pilotfn('ReadOpticalState',
        bind('watch',g('GetPlayerCameraManager',0)),put('TagEye',call('PlayerCameraManager.GetCameraLocation','watch')),
        put('TagFrame',call('PlayerCameraManager.GetCameraRotation','watch')),
        put('GlassOccupied',False),put('GlassAlarm',False),put('GlassValid',False),put('GlassVisible',False),
        put('GlassTracking',False),put('GlassFocus',False),put('GlassHint',False),put('GlassSlot',0),
        put('GlassShown',False),put('GlassPinned',False),put('GlassSignal',-1),put('GlassChoice',0),put('GlassKeyY',0.),
        put('GlassRegister',0),put('GlassStroke',0.),put('GlassMasked',False),
        bind('dt',clamp(P('StepSeconds'),0.,.095)),
        bind('look',plus(ab(P('MouseDX')),ab(P('MouseDY')))),
        bind('place',m('SelectVector',P('CabPos'),actorpos('pilot'),DRIVE)),
        bind('mode',m('SelectInt',4,m('SelectInt',P('VehicleView'),m('SelectInt',3,2,P('ThirdPerson')),DRIVE),MOUNT)),
        bind('new',either(ne(me('GlassLastStep'),STEP),ne(me('GlassLastMap'),C),ne('mode',me('GlassLastView')),
            ne(P('RaidWave'),me('GlassLastWave')),lt(TIME,me('GlassLastClock')),gt(minus(TIME,me('GlassLastClock')),.42),
            ne(P('Rescued'),me('GlassRun')),ne(P('OfflineCount'),me('GlassLastCount')))),
        put('GlassChanged','new'),put('GlassLastMap',C),put('GlassLastStep',STEP),put('GlassLastView','mode'),
        put('GlassLastWave',P('RaidWave')),put('GlassRun',P('Rescued')),put('GlassLastCount',P('OfflineCount')),put('GlassLastClock',TIME),
        iff('new',[put('GlassLocate',0.),put('GlassIdle',0.),put('GlassWait',0.),put('GlassBest',P('ObjectiveRange')),
                    put('GlassLastLife',HP),put('GlassGateTime',0.),put('GlassLock',0),put('GlassPast','place')]),
        put('GlassLocate',peak(0.,minus(BACK,'dt'))),
        put('GlassWait',plus(me('GlassWait'),'dt')),
        bind('closer',lt(plus(P('ObjectiveRange'),117.),me('GlassBest'))),
        iff('closer',put('GlassBest',P('ObjectiveRange'))),
        iff(either('closer',PORT,BUSY,MOUNT,SIT,gt('look',68.),P('PhotoBusy'),P('PressUse'),both(DRIVE,gt(ab(P('RoadSpeed')),200.))),
            put('GlassIdle',0.),put('GlassIdle',plus(me('GlassIdle'),'dt'))),
        put('GlassTurn',gt('look',78.)),
        put('GlassDamage',choose(either('new',ge(P('WoundAge'),.52)),HP,
            peak(me('GlassLastLife'),me('GlassDamage')))),
        put('GlassLastLife',HP))
def safety():
    import response_hud
    return pilotfn('Knock',*response_hud.shield())
def nullgraph():return fn('GlassNeutral',put('GlassOccupied',False))

"""Shared IFF layer for Freight and Orbit. The relay supplies the actor slots, each
actor owns its visibility trace. Project in the actual camera frame, including roll."""
from storyhud import *
from sector import RAIDER,FOE,NODE,VEC,ROT,isvalid,actorpos
from rv_plan import CABLE
from rg_layout import ENEMIES as DOCK_CREW
from response_hud import symbol
def dispatch(k):return call(NODE+'.'+k,P('RouteNode'))
def declare(p):
    tag='Intravehicular and exterior identification'
    vars0(p,'TagPoint TagEye',tag,VEC,None)
    vars0(p,'TagFrame',tag,ROT,None)
    vars0(p,'TagRole',tag,INT,0)
    vars0(p,'TagFiring TagPrimary',tag,FLAG,False)
    vars0(p,'BuddyX BuddyY TagArmor TagHeat TagSpan LastTagX LastTagY TagPixelX TagPixelY TagEdgeValue TagEdgeX TagEdgeY TagSpin TagSize FlagHealth',tag)
    vars0(p,'TagEdgeFlash',tag,FLAG,False)
def pose(spot):
    return [bind('(px py depth)',m('BreakVector',user('Project',spot,True))),
        bind('offset',minus(spot,me('TagEye'))),
        bind('range',peak(80.,vsize('offset'))),
        bind('axis',normalize('offset')),
        bind('ahead',dot('axis',forward(me('TagFrame')))),
        bind('visible',both(gt('ahead',.03),gt('px',sc(56.)),lt('px',xx(-56.)),
            gt('py',sc(112.)),lt('py',yy(-118.)))),
        bind('distX',ab(minus('px',mid()))),bind('distY',ab(minus('py',midy())))]
def plate(role,x,y,tone,edge=Shade):
    return pad('IFFName'+str(role),x,y,12.,2.,1.,tone,edge)
def bearing():
    # Only the most urgent *visible-to-the-player* off-camera shooter gets a
    # direction arrow. A guard behind a crate or a fighter behind the airlock
    # never broadcasts its position through a wall.
    return fn('SaveBearing',
        bind('axis',normalize(minus(me('TagPoint'),me('TagEye')))),
        bind('elevation',mul(-1.,dot('axis',up(me('TagFrame'))))),
        bind('side',dot('axis',right(me('TagFrame')))),
        bind('aft',clamp(mul(-1.,dot('axis',forward(me('TagFrame')))))),
        bind('lateral',plus('side',mul('aft',choose(ge('side',0.),.56,-.56)))),
        bind('angle',m('DegAtan2','elevation','lateral')),
        put('TagSpin','angle'),
        put('TagEdgeX',plus(mid(),sc(mul(m('DegCos','angle'),551.)))),
        put('TagEdgeY',plus(midy(),sc(mul(m('DegSin','angle'),245.)))),
        put('TagEdgeFlash',me('TagFiring')))
def arrow(n):
    a=INK[n]
    return user('DrawTexture',ref(SHEET0),addx(me('TagEdgeX'),-15.5),addy(me('TagEdgeY'),-15.5),sc(31.),sc(31.),
        *a['uv'],Paper,q('BLEND_Translucent'),1.,False,me('TagSpin'),m('MakeVector2D',.5,.5))
def hostile():
    k=me('TagRole')
    focus=me('TagFiring')
    return pilotfn('HostileMark',
        *pose(me('TagPoint')),
        # Pixels per angular size. Fixed small offsets on ground keep the inverted
        # triangle attached to the crown and away from a close-range headshot.
        bind('lift',choose(eq(k,0),17.,clamp(div(me('TagSpan'),'range'),29.,112.))),
        bind('my',clamp(addy('py',mul(-1.,'lift')),sc(139.),yy(-132.))),
        bind('close',both(lt('distX',sc(64.)),lt('distY',sc(97.)))),
        iff('visible',[
            iff(both('close',lt('distY',sc(64.)),gt('my',midy(-48.)),lt('my',midy(5.))),
                put('TagSize',midy(-48.)),put('TagSize','my')),
            # The tracked point and the lock meter share a common safe offset.
            put('TagPixelX','px'),put('TagPixelY','py'),
            iff(either(inv(P('OnBastion')),both(lt('my',midy(18.)),
                either(inv(dispatch('BastionTracked')),gt('distX',sc(152.)),gt('distY',sc(144.))))),user('PaintHostile'))],[
            bind('value',plus(choose(focus,3.,0.),me('TagHeat'),choose(me('TagPrimary'),.87,0.),
                choose(eq(k,4),.78,0.),div(400.,'range'))),
            iff(gt('value',me('TagEdgeValue')),[put('TagEdgeValue','value'),user('SaveBearing')])]))
def shape():
    k=me('TagRole');firing=me('TagFiring')
    text=[(eq(k,r),plate(r,'mx',addy('my',-30.),Paper))for r in (0,1,2,3,4,5)]
    emblem=branch([(eq(k,0),centered('IFFGuard','mx','my',1.,'fade')),
        (eq(k,4),centered('IFFFeed','mx','my',1.17,'fade')),
        (eq(k,5),centered('IFFHeart','mx','my',1.23,'fade')),
        (eq(k,6),centered('IFFBlind','mx','my',1.07,'fade'))],
        centered('IFFHull','mx','my',1.,'fade'))
    return pilotfn('PaintHostile',
        bind('mx',me('TagPixelX')),bind('py',me('TagPixelY')),
        bind('my',me('TagSize')),
        bind('close',both(lt(ab(minus('mx',mid())),sc(63.)),lt(ab(minus('py',midy())),sc(90.)))),
        bind('open',either(gt(ab(minus('mx',me('LastTagX'))),sc(96.)),gt(ab(minus('my',me('LastTagY'))),sc(55.)))),
        bind('showName',both('open',either('close',both(eq(k,0),me('TagPrimary'),lt(P('StatusAge'),9.1),lt(P('Zoom'),.39))))),
        bind('expand',either(firing,'showName',lt(me('TagArmor'),.99),ge(k,4))),
        bind('alpha',choose('expand',1.,choose(gt(P('Zoom'),.39),.47,.911))),
        bind('fade',color(1.,1.,1.,'alpha')),
        symbol('Red','mx','my',choose('expand',1.,.847),'fade'),
        emblem,
        iff('expand',[
            box(addx('mx',-21.),addy('my',-16.),42.,6.,color(.014,.017,.022,.87)),
            iff(eq(k,6),box(addx('mx',-20.),addy('my',-14.6),40.,3.,color(.348,.62,1.,1.)),
                box(addx('mx',-20.),addy('my',-14.6),mul(40.,clamp(me('TagArmor'))),3.,color(1.,.21,.113,1.)))]),
        iff('showName',[put('LastTagX','mx'),put('LastTagY','my'),branch(text,plate(6,'mx',addy('my',-30.),Paper))]),
        iff(firing,[
            centered('IFFTrace','mx','my'),
            box(addx('mx',-24.),addy('my',11.),48.,6.,color(.078,.014,.011,.902)),
            box(addx('mx',-23.),addy('my',12.5),mul(clamp(me('TagHeat')),46.),3.1,Warn)]))

def contact(i,sky):
    key='interceptor' if sky else 'operator'
    raw=key+'Actor'+str(i);a=key+str(i)
    cls=RAIDER if sky else FOE
    def val(k):return call(cls+'.'+k,a)
    pos=actorpos(a)
    role=val('Design') if sky else 0
    watch=val('Targetable') if sky else True
    # Select the mark from the shield state on the relay, even before the
    # first deflected hit. A broken node is never reported as targetable.
    role=m('SelectInt',6,role,both(eq(role,5),lt(P('ShieldLoss'),3)))if sky else role
    primary=either(eq(me('TagRole'),4),eq(me('TagRole'),5))if sky else eq(P('PrioritySlot'),i)
    height=choose(ge(me('TagRole'),4),520000.,choose(eq(me('TagRole'),2),153000.,125000.)) if sky else 0.
    return [bind(raw,dispatch(('Contact' if sky else 'DockGuard')+str(i))),
        iff(isvalid(raw),[
            bind(a,cast(cls,raw)),
            iff(both(inv(val('Dormant')),watch,val('MarkVisible')),[
                put('TagRole',role),put('TagPrimary',primary),put('TagSpan',height),
                put('TagArmor',clamp(div(val('Integrity'),peak(.01,val('FullStrength'))))),
                put('TagFiring',val('Focusing')),put('TagHeat',val('FocusLevel')),
                put('TagPoint',pos if sky else plus(pos,vector(0.,0.,108.))),
                user('HostileMark')])])]
def team():
    def companion(left):
        # Separate lane under the optional terminal indicator. This is a
        # formation reference, never drawn on the weapon or the sight.
        x=83. if left else -83.
        y=midy(165.)
        return [put('BuddyX',xx(x)),put('BuddyY',y),centered('IFFFriend',x,y,.892),*plate(15 if left else 16,x,addy(y,26.),Paper)]
    return pilotfn('FriendMark',*pose(me('TagPoint')),
        bind('mx','px'),bind('my',clamp(minus('py',sc(19.)),sc(154.),yy(-156.))),
        bind('clean',both(lt(P('Zoom'),.32),either(gt('distX',sc(65.)),gt('distY',sc(91.))))),
        iff(both('visible',gt('range',108.)),[
            iff(eq(me('TagRole'),7),[
                put('BuddyX','mx'),put('BuddyY','my'),symbol('Blue','mx','my',1.087),centered('IFFFriend','mx','my'),
                iff(both(lt(P('Zoom'),.41),lt('range',2900.)),
                    branch([(dispatch('GuideAtPanel'),plate(9,'mx',addy('my',29.),Paper)),
                        (dispatch('GuideWaiting'),plate(8,'mx',addy('my',29.),Paper))],plate(7,'mx',addy('my',29.),Paper)))],
                iff('clean',[symbol('Blue','mx','my',.923),centered('IFFFriend','mx','my',.89),
                    iff(eq(me('TagRole'),11),plate(11,'mx',addy('my',-26.),Paper),plate(14,'mx',addy('my',-26.),Paper))]))],
            iff(both(eq(me('TagRole'),7),ph(1),lt(P('Zoom'),.26),lt('range',2970.),
                either(lt(AT,6.),dispatch('GuideWaiting'),lt('range',1220.))),
                iff(lt(dot('axis',right(me('TagFrame'))),0.),companion(True),companion(False)))))
def roster():
    def group(air):
        units=[]
        for i in range(1,8 if air else len(DOCK_CREW)+1):units.extend(contact(i,air))
        return pilotfn('VacuumIFF' if air else 'CargoIFF',*units)
    # The green cross on the tether marks friendly infrastructure. Keep it
    # unobtrusive in the firefight and suppress it entirely during photography.
    rail=vector(CABLE[0],CABLE[1],1289.)
    ground=[iff(ph(1),user('CargoIFF')),
        iff(both(gt(vsize(dispatch('GuideSpot')),101.),inv(PORT)),[
            put('TagPoint',plus(dispatch('GuideSpot'),vector(0.,0.,91.))),
            put('TagRole',7),user('FriendMark')]),
        iff(both(gt(STEP,1),inv(PORT)),[put('TagPoint',vector(-751.,0.,301.)),
            put('TagRole',14),user('FriendMark')])]
    orbital=[
        # A name belonging to the escort must never sit inside the heavy lock.
        iff(both(ph(7),P('ThreatActive'),inv(both(P('OnBastion'),
             either(dispatch('BastionCharging'),dispatch('BastionAirborne'),lt(dispatch('BastionHitAge'),1.11),
                    both(dispatch('BastionTracked'),le(P('RaidWave'),2)))))),user('VacuumIFF')),
        user('ShipboardIFF'),
        iff(both(ph(7),either(lt(P('TimeOutside'),3.4),P('EvacClear')),inv(P('PhotoBusy'))),[
            put('TagPoint',rail),put('TagRole',11),user('FriendMark')])]
    return [group(False),group(True),
        pilotfn('Affiliations',
            bind('cm',g('GetPlayerCameraManager',0)),
            put('TagFrame',call('PlayerCameraManager.GetCameraRotation','cm')),
            put('TagEye',call('PlayerCameraManager.GetCameraLocation','cm')),
            put('BuddyX',-500.),put('BuddyY',-500.),
            put('TagEdgeValue',0.),put('LastTagX',-300.),put('LastTagY',-300.),
            iff(isvalid(P('RouteNode')),iff(ch(2),ground,orbital)),
            iff(gt(me('TagEdgeValue'),0.),iff(me('TagEdgeFlash'),arrow('IFFEdgeHot'),arrow('IFFEdge'))))]
def quarter():
    # The capital meter remains readable through a roll. No progress from a
    # shield hit. The anchor and projectile collision use the same slot.
    core=dispatch('Contact7')
    return pilotfn('CapitalMeter',
        iff(isvalid(core),[
            bind('boss',cast(RAIDER,core)),
            put('FlagHealth',clamp(div(call(RAIDER+'.Integrity','boss'),peak(.01,call(RAIDER+'.FullStrength','boss'))))),
            ink('IFFReactor',-261.,86.),
            box(-244.,124.,mul(me('FlagHealth'),190.),5.,Error)]))
def funcs():return [bearing(),shape(),hostile(),team(),quarter(),*roster()]


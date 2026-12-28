"""Exterior choreography on gameplay time, triggered by the actual hatch and
fleet events. No camera handover or player movement is imposed by this actor.
All visible craft and wreck sections are independently moving meshes.
"""
from rv_stage import PROJECTOR
from rv_fx import *
from story import ramp,lerp
D=me('StepSeconds');A=me('ReliefTime');T=me('BattleTime')
PH=sattr('Phase');WAVE=sattr('RaidWave')
DIVE=[
 # depart, flight s, curve control positions, initial bank, final bank, scale
 (0.,4.618,[(-7164.,-3145.,2457.),(183.,-672.,648.),(5643.,-571.,676.),(25644.,8524.,3702.)],-23.,54.,1.24),
 (.263,4.244,[(-6572.,-2652.,1946.),(167.,-128.,1154.),(4714.,-1231.,1215.),(25932.,3827.,3381.)],-29.,45.,1.166),
 (.781,4.677,[(-6229.,4712.,2941.),(128.,848.,1713.),(8541.,376.,-1336.),(24011.,-5336.,-5626.)],27.,-63.,1.16)]
BANK=[
 ('Belly','RVCutter',(18.,-17.,-164.),(-3.2,2.1,6.3)),
 ('Port','RVDrivePort',(481.,289.,542.),(-18.,13.,28.)),
 ('Star','RVDriveStar',(-557.,-297.,-184.),(9.,-19.,-32.)),
 ('Hub','RVConning',(-46.,-245.,866.),(31.,18.,-17.))]
BURNS=[
 (4.08,(-443.,-417.,317.),20.3,(1.,.82,.66)),(4.231,(-517.,-88.,155.),28.2,(1.,.96,.78)),
 (4.574,(401.,-392.,287.),21.5,(1.,.569,.32)),(4.977,(80.,-966.,-38.),24.,(1.,.702,.53)),
 (5.278,(63.,-1014.,-116.),28.5,(.688,.795,1.))]
def mount0(b):
    for j in range(len(DIVE)):
        i=str(j)
        f=prop(b,'Sortie'+i,'RVPilotWing')
        props(f,cast_shadow=False,hidden_in_game=True,visible_in_ray_tracing=False,receives_decals=False)
        for k in ('NozzleL','NozzleR','Repeater'):flare(b,k+i,mesh0='Filament')
        flare(b,'Bore'+i,'Flash');flare(b,'Thruster'+i,'Flash')
    for part,asset,*_ in BANK:
        o=prop(b,'Section'+part,asset)
        props(o,hidden_in_game=True,cast_shadow=False,receives_decals=False,visible_in_ray_tracing=False)
    for j in range(len(BURNS)):
        flare(b,'Outgas'+str(j),'Outgas')
    for n in ('Arc','Backwash','EngineFlare','Idler'):
        flare(b,n,'Shear' if n=='Arc'else 'Flash')
    for n in ('Spear','SpearReturn','FinA','FinB'):
        flare(b,n,mesh0='Filament')
    flare(b,'SparkFan',mesh0='RVCinders')
    flare(b,'ShearedSkin',mesh0='RVHusk')
    gleam(b,'OverloadLight',(1.,.415,.155),3430.)
def start():
    return ev('self.ReceiveBeginPlay',*routequery(),
        *(tint(k+str(j),vector(.193,.687,1.))for j in range(len(DIVE))for k in ('Sortie','Thruster','NozzleL','NozzleR','Bore','Repeater')),
        *(mat('Sortie'+str(j),'Power',6.24)for j in range(len(DIVE))),
        *(tint(k,vector(.211,.796,1.))for k in ('Spear','Arc','Idler')),
        *(tint(k,vector(1.,.162,.033))for k in ('SpearReturn','FinA','FinB','EngineFlare')),
        *(tint('Outgas'+str(j),vector(*q[3]))for j,q in enumerate(BURNS)),
        tint('SparkFan',vector(1.,.244,.023)),tint('Backwash',vector(1.,.713,.436)))
def arcpath(points):
    p,q,r,s=[vector(*x)for x in points]
    return [
        bind('p0',lerp(p,q,'u')),bind('p1',lerp(q,r,'u')),bind('p2',lerp(r,s,'u')),
        bind('q0',lerp('p0','p1','u')),bind('q1',lerp('p1','p2','u')),
        bind('point',lerp('q0','q1','u')),bind('axis',normalize(minus('q1','q0'))),
        bind('bearing',m('MakeRotFromX','axis'))]
def lead(j):
    i=str(j)
    start,span,points,bank1,bank2,sc=DIVE[j]
    gear='Sortie'+i
    # Two short salvos by each craft, aimed along a separate outer flight path.
    discharge=both('live',ge('clock',1.816),lt('clock',3.46),lt('cycle',.376))
    return fn('Sweep'+i,
        bind('clock',minus(A,start)),bind('u',clamp(div('clock',span))),
        bind('live',both(ge('clock',0.),lt('clock',span))),visible(gear,'live'),
        *arcpath(points),
        bind('roll',mix(bank1,bank2,ramp('u',.12,.98))),
        bind('pose',compose('bearing',rot(0.,0.,'roll'))),
        bind('shrink',mul(sc,minus(1.,ramp('u',.895,.999)))),
        bind('wake',minus('point',scale('axis',mul(209.,'shrink')))),
        bind('span0',scale(right('pose'),mul(137.,'shrink'))),
        bind('valveL',minus('wake','span0')),bind('valveR',plus('wake','span0')),
        bind('gas',scale('axis',mul(plus(394.,mul(94.,m('Cos',mul(8.17,'clock')))),'shrink'))),
        iff('live',[at(gear,'point','pose',True),mot(gear,vector('shrink','shrink','shrink'))]),
        *beam('NozzleL'+i,'valveL',minus('valveL','gas'),mul(18.7,'shrink'),6.37,'live'),
        *beam('NozzleR'+i,'valveR',minus('valveR','gas'),mul(18.7,'shrink'),6.37,'live'),
        *halo('Thruster'+i,'wake',mul(4.21,'shrink'),.224,3.016,both('live',gt('u',.33)),.547),
        bind('cycle',m('Percent_FloatFloat',minus('clock',1.816),.711)),
        bind('punch',clamp(div('cycle',.376))),
        bind('bow',plus('point',scale('axis',213.*sc))),
        bind('outer',plus('bow',scale('axis',10638.))),
        *beam('Repeater'+i,lerp('bow','outer',peak(0.,minus('punch',.129))),
            lerp('bow','outer','punch'),9.91,12.61,discharge),
        *halo('Bore'+i,'bow',5.11,clamp(div('punch',.305)),3.187,both(discharge,lt('punch',.31))),
        # Only the nearest pass from this formation is audible.
        iff(both('live',inv(me('Skirted')),lt(vsize(minus(cam(),'point')),2450.)),[
            put('Skirted',True),quiet('FleetPass','FlyV',.275,.958+j*.033)]))
def joint(part,asset,velocity,spin):
    k='Section'+part
    a,b,c=spin
    return [
        visible(k,'moving'),
        iff('moving',[
            bind('pivot'+part,plus('pos',scale(vector(*velocity),'free'))),
            at(k,'pivot'+part,compose('carrier',rot(mul(a,'free'),mul(b,'free'),mul(c,'free'))),True),
            mot(k,vector('mag','mag','mag'))])]
def breakage():
    bits=[]
    for i,(when,at0,w,clr)in enumerate(BURNS):
        k=str(i);age='burn'+k
        bits.extend([bind(age,ramp(T,when,when+1.12+i*.137,False)),
            *halo('Outgas'+k,plus('pos',vector(*at0)),mul(w,plus(.747,'freeA')),age,
                3.78,both(ge(T,when),lt(age,1.)),.781+i*.045,57.61*i)])
    return fn('Overload',
        bind('pos',me('Quarter')),bind('free',peak(0.,minus(T,4.12))),bind('freeA',ramp(T,4.12,5.34)),
        *bits,
        bind('quench',ramp(T,4.047,5.576,False)),
        bind('hit',plus('pos',vector(-267.,-463.,148.))),
        bind('burst',both(ge(T,4.076),lt('quench',.996))),
        *halo('Backwash','hit',61.2,'quench',8.11,'burst'),
        *halo('Arc','hit',mix(14.,134.,'quench'),'quench',2.52,'burst',.916),
        bind('fan',plus(.47,mul(31.13,'quench'))),
        visible('SparkFan','burst'),
        iff('burst',[
            at('SparkFan','hit',rot(15.,36.,-17.),True),mot('SparkFan',vector('fan','fan','fan')),
            mat('SparkFan','Power',mul(6.,minus(1.,'quench')))]),
        bind('shards',both(ge(T,4.127),lt(T,7.38))),
        visible('ShearedSkin','shards'),iff('shards',[
            bind('jet',plus(2.81,mul('freeA',6.37))),
            at('ShearedSkin',plus('hit',scale(vector(-627.,16.,107.),'free')),rot(21.,54.,mul('free',6.13)),True),
            mot('ShearedSkin',vector('jet','jet','jet'))]),
        at('OverloadLight','hit',rot(0.,0.,0.),True),
        intensity('OverloadLight',choose('burst',mul(216838.,minus(1.,'quench')),0.)),
        iff(both('burst',inv(me('Ruptured'))),[put('Ruptured',True),quiet('HullShock','Shell',.413,.772)]))


def cross():
    parts=[item for row in BANK for item in joint(*row)]
    return fn('HeavyPass',
        bind('moving',both(gt(T,.001),lt(T,18.56))),
        bind('mag',mul(1.051,ramp(T,0.,1.02),minus(1.,ramp(T,16.91,18.56)))),
        bind('free',peak(0.,minus(T,4.12))),bind('freeA',ramp(T,4.12,5.34)),
        bind('pos',plus(vector(13897.,-14997.,3021.),scale(vector(-192.,3342.,-137.),T))),
        put('Quarter','pos'),
        bind('carrier',rot(-2.35,93.29,mix(-9.4,13.57,ramp(T,.91,3.98)))),
        *parts,
        # Momentary exhaust plumes on the drive nacelles before separation.
        bind('running',both('moving',lt(T,4.278))),
        bind('exhaust',minus('pos',scale(forward('carrier'),1781.))),
        bind('beamA',plus('exhaust',scale(right('carrier'),675.))),
        bind('beamB',minus('exhaust',scale(right('carrier'),675.))),
        *beam('FinA','beamA',minus('beamA',scale(forward('carrier'),684.)),96.,5.01,'running'),
        *beam('FinB','beamB',minus('beamB',scale(forward('carrier'),781.)),89.,6.01,'running'),
        *halo('EngineFlare','exhaust',17.46,.081,3.714,'running'),
        # Muzzle, recoil path and delayed impact all occupy the same line of flight.
        bind('launch',vector(-5821.,-7764.,2714.)),
        bind('damage',vector(12849.,-1834.,2607.)),
        bind('skill',ramp(T,3.287,4.08,False)),
        *halo('Idler','launch',11.14,.186,3.42,both(gt(T,3.281),lt(T,3.552))),
        *beam('Spear',lerp('launch','damage',peak(0.,minus('skill',.37))),
            lerp('launch','damage','skill'),27.14,15.27,both(gt(T,3.287),lt(T,4.073))),
        bind('retaliate',ramp(T,2.047,2.708,False)),
        bind('cannon',plus('pos',vector(0.,1684.,-17.))),
        bind('battery',vector(-8914.,-4218.,4721.)),
        *beam('SpearReturn',lerp('cannon','battery',peak(0.,minus('retaliate',.191))),
            lerp('cannon','battery','retaliate'),19.6,8.627,both(gt(T,2.047),lt(T,2.708))),
        iff(both(ge(T,4.041),lt(T,7.566)),user('Overload')))
def run():
    p={'RouteNode':(sceneclass(NODE),None,'01   Strike')}
    vars0(p,'StepSeconds ReliefTime BattleTime','01   Strike')
    vars0(p,'Quarter','01   Strike',VEC,None)
    vars0(p,'HatchPass Skirted Ruptured CutClear EscortClear','01   Strike',FLAG,False)
    fns=[*(lead(i)for i in range(len(DIVE))),breakage(),cross()]
    bp=setupbp(PROJECTOR,u.Actor,p,graphlabels(fns));mount0(bp);build(bp)
    tick=ev('self.ReceiveTick',put('StepSeconds','DeltaSeconds'),
        iff(isvalid(me('RouteNode')),iff(inv(either(sattr('Paused'),sattr('Broken'))),[
            iff(both(inv(me('HatchPass')),either(eq(PH,7),both(eq(PH,6),gt(sattr('LaunchTime'),.689)))),put('HatchPass',True)),
            iff(both(me('HatchPass'),inv(me('EscortClear'))),[
                increment('ReliefTime',D),*(user('Sweep'+str(j))for j in range(len(DIVE))),
                iff(gt(A,5.531),put('EscortClear',True))]),
            iff(both(ge(WAVE,2),inv(me('CutClear'))),[
                increment('BattleTime',D),user('HeavyPass'),
                iff(ge(T,18.58),[put('CutClear',True),user('SetActorTickEnabled',False)])])])))
    r=graph(bp,form(fns+[start(),tick]));mount0(bp);defaults(bp,p);save(bp)
    return dict(path=PROJECTOR,size=len(r),craft=len(DIVE)+1,rigid=len(BANK))


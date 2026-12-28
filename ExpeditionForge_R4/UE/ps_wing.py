"""Support craft perform 3D looping manoeuvres outside the live targets.
Hostile escorts are optional targets. They have their own armour and hit
volumes but never advance or block the critical objective.
No alpha cards for the hulls. Every engine, formation and salvo follows a
world-space path, so the player sees real parallax when boosting or rolling.
"""
from rv_stage import FLIGHT,unit0
from rv_fx import *
import orbit_armor as armor
import fleet_audio as sound
from story import ramp,lerp
D=me('StepSeconds');F=sattr('FleetClock');G=sattr('Phase');END=sattr('Severed')
ALLY=me('Relief');HEAVY=me('Capital')
A=me('Slide');OFF=me('Offset');ROOT=actorpos()
CAM=cam();DIR=user('GetActorForwardVector');LIVE=me('Interception')
WORLD=me('WorldLocation')
def group():
    # Series of canted corvette orbits with different inclinations and a
    # counter-rotating picket. Paths are continuous through the hatch reveal.
    c=[
      (1,(16447.,9771.,3368.),(9826.,7463.,1911.),.151,1.15,1.041),
      (1,(11287.,-12162.,-3744.),(6621.,4216.,3211.),.212,5.46,1.111),
      (1,(-6051.,7150.,11311.),(10132.,6277.,2960.),.151,2.54,1.338),
      (1,(32862.,-13549.,9937.),(10281.,8035.,6141.),.094,4.134,1.534),
      (0,(22726.,-5689.,-5431.),(3180.,8828.,2853.),-.147,1.956,1.081),
      (0,(32214.,11826.,-9325.),(5141.,10841.,3324.),-.152,2.48,1.514),
      (0,(27550.,1026.,9978.),(6827.,14780.,4366.),-.118,2.833,1.184),
      (0,(20867.,-13651.,6227.),(3285.,8046.,3621.),.168,4.821,1.278)]
    # Two close sweeps, dogfights above and below the airlock axis, and a
    # background screen. Wingmen trail the lead on offset versions of the arc.
    f=formations()
    return place(c,f)
def formations():
    return [
      (1,(7862.,-918.,653.),(3652.,6676.,2456.),.625,4.702,.941,3),
      (1,(7833.,2331.,1957.),(4324.,6037.,2623.),.656,1.226,1.071,2),
      (1,(14663.,3327.,-3966.),(7491.,10948.,3518.),.387,3.126,1.12,3),
      (1,(20267.,-3294.,4758.),(7854.,15135.,4011.),.321,3.727,1.55,4),
      (1,(-1507.,4248.,1050.),(10356.,9768.,7482.),-.419,4.7,1.27,2),
      (0,(19442.,6441.,4772.),(5488.,7432.,2752.),-.418,1.067,1.44,3),
      (0,(17892.,-1474.,-3716.),(2917.,9674.,2911.),.434,6.14,1.622,3),
      (0,(22133.,-3644.,5281.),(5601.,9141.,5293.),.37,4.46,1.38,3),
      (0,(20070.,4344.,-1779.),(4560.,12651.,4593.),-.473,5.41,1.3,4)]
def place(c,f):
    counter=0
    for heavy,allied,p,arc,speed,phase,sc,n in [(True,*v,1)for v in c]+[(False,*v)for v in f]:
        for j in range(n):
            era=phase-.164*j*math.copysign(1.,speed)
            x,y,z=p
            p1=(x+j*127.,y+j*141.,z+(-1 if counter%2 else 1)*j*286.)
            unit0('Relief_'+str(counter),FLIGHT,p1,0.,Relief=bool(allied),Capital=heavy,
                Circuit=vector3(arc),Rate=speed,Offset=era,FlightSize=sc,
                SweepTime=5.34+counter*.17 if heavy else 1.94+.715*(counter%5),
                Barrel=1914.*sc if heavy else (241. if allied else 173.)*sc)
            counter+=1
    return counter
def config(bp):
    sound.config(bp)
    body=prop(bp,'Vessel','RVSpear');props(body,receives_decals=False,affect_distance_field_lighting=False,visible_in_ray_tracing=False,
        cast_hidden_shadow=False,cast_shadow=False)
    for k in ('Keel','LeftPod','RightPod'):
        o=sub(bp,k,u.BoxComponent)
        o.set_box_extent(V(61.,33.,27.),False)
        response=u.CollisionResponseType.ECR_IGNORE
        o.set_collision_profile_name('BlockAllDynamic')
        props(o,can_ever_affect_navigation=False,generate_overlap_events=False,hidden_in_game=True)
        o.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN,response)
    flare(bp,'Disintegrate','Outgas');flare(bp,'Metal','Sparks');flare(bp,'Failure','Flash')
    flare(bp,'Molten',mesh0='RVCinders')
    for n in ('BowFlash','Engine','Rip'):
        flare(bp,n,'Flash' if n!='Rip'else 'Sparks')
    for n in ('Cannon','DriveA','DriveB'):
        flare(bp,n,mesh0='Filament')
def start():
    storm=vector(1.,.081,.013);col=vector(.146,.635,.937)
    def bound(box,d,m0,pos):
        ext=cvec(HEAVY,vector(*d),vector(*m0))
        point=cvec(HEAVY,vector(*pos[0]),vector(*pos[1]))
        return [call('BoxComponent.SetBoxExtent',me(box),scale(ext,me('FlightSize')),False),
            move(box,scale(point,me('FlightSize')))]
    return ev('self.ReceiveBeginPlay',*routequery(),put('Home',ROOT),put('LastPosition',ROOT),
        *sound.prepare([t[4] for t in formations()]),
        user('SetActorEnableCollision',False),
        put('Integrity',choose(HEAVY,armor.PATROL,2.72)),put('FullStrength',me('Integrity')),put('StrikeAge',10.),
        *bound('Keel',(1690.,327.,446.),(174.,77.,67.),((24.,0.,36.),(1.,0.,1.))),
        *bound('LeftPod',(944.,241.,316.),(121.,101.,49.),((-791.,-644.,-24.),(-23.,-142.,6.))),
        *bound('RightPod',(944.,241.,316.),(121.,101.,49.),((-791.,644.,-24.),(-23.,142.,6.))),
        tint('Disintegrate',vector(1.,.71,.64)),tint('Metal',vector(1.,.73,.381)),
        tint('Molten',vector(1.,.205,.053)),tint('Failure',vector(1.,.628,.251)),
        iff(HEAVY,iff(ALLY,mesh('Vessel','RVSpear'),mesh('Vessel','RVGalley')),
            iff(ALLY,mesh('Vessel','RVPilotWing'),mesh('Vessel','RVHook'))),
        mot('Vessel',vector(me('FlightSize'),me('FlightSize'),me('FlightSize'))),
        *(tint(k,cvec(ALLY,col,storm))for k in ('Vessel','BowFlash','Cannon','Engine','DriveA','DriveB')),
        tint('Rip',vector(1.,.4,.063)),mat('Vessel','Power',5.1))
def path():
    return fn('LongSweep',
        bind('(rx ry rz)',m('BreakVector',me('Circuit'))),
        put('Slide',plus(mul(F,me('Rate')),OFF)),
        bind('sine',m('Sin',A)),bind('cosine',m('Cos',A)),
        bind('parallel',plus(mul(1.81,A),mul(.732,OFF))),
        bind('travel',vector(mul('rx','cosine'),mul('ry','sine'),mul('rz',m('Sin','parallel')))),
        bind('course',scale(vector(mul(-1.,'rx','sine'),mul('ry','cosine'),mul('rz',1.81,m('Cos','parallel'))),me('Rate'))),
        bind('ease',ramp(sattr('CollapseAge'),.51,7.14)),
        bind('departure',vector(mul(42331.,'ease'),mul(32626.,m('Sin',OFF),'ease'),mul(19728.,'ease'))),
        bind('exit',both(END,inv(ALLY))),
        put('WorldLocation',plus(me('Home'),'travel',cvec('exit','departure',vector()))),
        bind('nose',m('MakeRotFromX',plus('course',cvec('exit','departure',vector())))),
        bind('bank',mul('sine',choose(HEAVY,12.48,39.1))),
        user('K2_SetActorLocationAndRotation',WORLD,compose('nose',rot(0.,0.,'bank')),False,False),
        put('Interception',both(gt(G,2),inv(END))),
        bind('could',both(inv(ALLY),eq(G,7),inv(END),gt(sattr('RaidWave'),0))),
        iff(ne(me('Attackable'),'could'),[put('Attackable','could'),user('SetActorEnableCollision','could')]),
        iff(both(inv(ALLY),gt(me('StrikeAge'),.39),lt(me('StrikeAge'),10.)),[visible('Metal',False),mat('Vessel','Power',5.1),put('StrikeAge',10.)]),
        iff(lt(me('StrikeAge'),.42),[
            increment('StrikeAge',D),mat('Vessel','Power',mix(18.61,5.1,ramp(me('StrikeAge'),0.,.415))),
            *halo('Metal',me('StrikePosition'),choose(HEAVY,19.1,6.5),ramp(me('StrikeAge'),0.,.42,False),8.14,True)]))
def streak():
    # Short bright exhaust and a tapered impression of hot particles. Neither
    # can collide; the three actual incoming bolts belong to the combat actor.
    out=[]
    for k,i in [('DriveA',-1.),('DriveB',1.)]:
        a=plus('aft',scale(user('GetActorRightVector'),mul(i,choose(HEAVY,691.,141.),me('FlightSize'))))
        out.extend(beam(k,a,minus(a,scale(DIR,'plume')),choose(HEAVY,69.,15.6),5.12,'seen'))
    return fn('HotExhaust',
        bind('aft',minus(ROOT,scale(DIR,mul(me('Barrel'),choose(HEAVY,.957,.934))))),
        bind('seen',gt(dot(normalize(minus('aft',CAM)),DIR),-.592)),
        bind('beat',m('Sin',mul(A,7.316))),
        bind('plume',mul(me('FlightSize'),plus(choose(HEAVY,627.,223.),mul(47.,'beat')))),
        *out,*halo('Engine','aft',mul(me('FlightSize'),choose(HEAVY,17.36,3.34)),.162,3.4,'seen',.693))
def gun():
    return fn('Crossfire',
        bind('local',m('Percent_FloatFloat',plus(F,OFF),me('SweepTime'))),
        bind('flight',choose(HEAVY,.826,.562)),bind('hot',both(LIVE,lt('local','flight'))),
        iff(both('hot',inv(me('InSalvo'))),[
            put('Muzzle',plus(ROOT,scale(DIR,me('Barrel')))),
            sound.callout(),
            bind('turn',m('Sin',plus(F,OFF))),
            bind('cross',m('Cos',OFF)),
            put('Reach',cvec(ALLY,vector(plus(16760.,mul(4813.,'turn')),mul(7361.,'cross'),mul(4517.,'turn')),
                vector(plus(1521.,mul(3330.,'turn')),mul(8831.,'cross'),mul(3018.,'turn'))))]),
        sound.arrival(),put('InSalvo','hot'),
        bind('f',clamp(div('local','flight'))),
        bind('a',lerp(me('Muzzle'),me('Reach'),peak(0.,minus('f',choose(HEAVY,.193,.128))))),
        bind('b',lerp(me('Muzzle'),me('Reach'),'f')),
        *beam('Cannon','a','b',choose(HEAVY,18.,8.76),8.82,'hot'),
        *halo('BowFlash',me('Muzzle'),choose(HEAVY,13.51,3.84),ramp('f',0.,.41,False),9.61,both('hot',lt('f',.403))),
        bind('after',minus('local','flight')),
        *halo('Rip',me('Reach'),choose(HEAVY,12.81,4.29),ramp('after',0.,.424,False),4.814,both(LIVE,ge('after',0.),lt('after',.421),gt(vsize(me('Reach')),1.))))
def striking():
    return ev('self.ReceiveAnyDamage',
        iff(both(me('Attackable'),inv(ALLY),inv(me('Dormant')),gt('Damage',0.)),[
            put('StrikeAge',0.),*armor.apply(HEAVY),
            iff(le(me('Integrity'),0.),[
                put('Dormant',True),put('FailureAge',0.),user('SetActorEnableCollision',False),
                put('Momentum',scale(user('GetActorForwardVector'),choose(HEAVY,661.,1482.))),
                *(visible(k,False) for k in ('BowFlash','Engine','Rip','Cannon','DriveA','DriveB','Metal')),
                quiet('HullShock','Shell',.425,choose(HEAVY,.839,1.019))],
                iff(me('ArcBreak'),quiet('D17Tear3Vac','D17TearVac',.548,1.01)))]))
def tumble():
    t=me('FailureAge')
    return fn('UnpoweredDrift',
        increment('FailureAge',D),
        user('K2_AddActorWorldOffset',scale(me('Momentum'),D),False,False),
        user('K2_AddActorLocalRotation',rot(mul(-29.,D),mul(17.,D),mul(44.,D)),False,False),
        bind('size',mul(me('FlightSize'),choose(HEAVY,44.,10.8))),
        bind('progress',ramp(t,0.,1.61,False)),
        *halo('Disintegrate',ROOT,mul('size',plus(.91,'progress')),'progress',4.069,lt(t,1.609),.86,OFF),
        *halo('Failure',ROOT,'size',ramp(t,.063,.794,False),10.31,lt(t,.795)),
        visible('Vessel',lt(t,choose(HEAVY,.432,.273))),
        visible('Molten',lt(t,1.074)),
        bind('c',mul('size','progress',.911)),
        mot('Molten',vector('c','c','c')),mat('Molten','Power',mul(5.32,minus(1.,'progress'))),
        iff(gt(t,1.65),[user('SetActorHiddenInGame',True),user('SetActorTickEnabled',False)]))
def run():
    p={'RouteNode':(sceneclass(NODE),None,'01   Formation')}
    vars0(p,'Relief Capital','01   Formation',FLAG,False,True)
    vars0(p,'SweepTime Rate Offset FlightSize Barrel','01   Formation',REAL,0.,True)
    vars0(p,'Circuit','01   Formation',VEC,None,True)
    vars0(p,'Home WorldLocation LastPosition Muzzle Reach','02   Flight',VEC,None)
    vars0(p,'StepSeconds Slide','02   Flight')
    vars0(p,'Interception InSalvo','02   Flight',FLAG,False)
    vars0(p,'Integrity StrikeAge FailureAge FullStrength BeforeStrike','03   Patrol')
    vars0(p,'Momentum StrikePosition','03   Patrol',VEC,None)
    vars0(p,'Dormant Attackable ArcBreak','03   Patrol',FLAG,False)
    sound.declare(p)
    fns=[path(),streak(),gun(),tumble(),sound.pass_by()]
    bp=setupbp(FLIGHT,u.Actor,p,graphlabels(fns));config(bp);build(bp)
    tick=ev('self.ReceiveTick',put('StepSeconds','DeltaSeconds'),iff(isvalid(me('RouteNode')),[sound.pause(),
        iff(inv(either(sattr('Paused'),sattr('Broken'))),iff(me('Dormant'),user('UnpoweredDrift'),[
            user('LongSweep'),user('HotExhaust'),user('Crossfire'),
            iff(me('CloseFlight'),user('FlypastMix')),
            iff(both(inv(ALLY),ge(sattr('CollapseAge'),7.16)),[user('SetActorHiddenInGame',True),user('SetActorTickEnabled',False)])]))]))
    r=graph(bp,form(fns+[start(),tick,striking()]));config(bp);defaults(bp,p);props(cdo(bp),tags=[u.Name('PS_Outrider')]);save(bp)
    return dict(path=FLIGHT,size=len(r))


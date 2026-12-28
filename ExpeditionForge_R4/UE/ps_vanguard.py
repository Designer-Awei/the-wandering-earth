"""Boarding frigates escort real mission craft. Never advance or gate the
chapter by themselves. The formation separates even if the player ignores them."""
from rv_fx import *
from story import ramp,lerp
import bastion_plan as plan
import orbit_armor as armor
import fleet_audio as sound
W=sattr('RaidWave');T=sattr('RaidAge');K=me('Order');P=actorpos();D=me('StepSeconds')
SECOND=eq(K,2);ON=me('Attackable');DRIFT=me('Receding');DEAD=me('Dormant')
B=me('BreachAge');H=me('Integrity');Q=me('StrikeAge')
FACING=user('GetActorForwardVector');LATERAL=user('GetActorRightVector');DORSAL=user('GetActorUpVector')
SELF=call('ActorComponent.GetOwner',me('Keel'))
# Mesh, separation velocity in local coordinates, spin per second and fracture lag.
PIECES={
 'Keel':('RVCutter',(183.,-73.,-218.),(3.,1.7,-6.4),.33),
 'Bridge':('RVConning',(-64.,222.,521.),(19.,-14.,27.),.21),
 'NacelleP':('RVDrivePort',(-531.,-494.,253.),(-13.,17.,-29.),.31),
 'NacelleS':('RVDriveStar',(-637.,598.,-132.),(6.,-12.,35.),.65),
 'RackingP':('RVBSRackP',(228.,-779.,-191.),(8.,-12.,19.),.26),
 'RackingS':('RVBSRackS',(119.,706.,431.),(-17.,16.,-14.),.43),
 'Magazine':('RVBSForge',(483.,130.,-449.),(9.,7.,43.),.01)}
EXTRA={'TugBlock':('RVBSStern',(-416.,-381.,211.),(1.4,2.1,9.4),.702),
       'Citadel':('RVBSCitadel',(-473.,-31.,572.),(-9.7,-5.2,16.2),.986),
       'Collector':('RVBSCollector',(245.,-493.,-113.),(9.8,19.,-8.1),.042)}
AFT={'TugBox':((-2880.,0.,68.),(1284.,1128.,673.)),
     'TowerBox':((-2834.,0.,1112.),(561.,414.,331.)),
     'PowerBox':((-661.,-1522.,-6.),(504.,312.,474.))}
PIECES.update(EXTRA)
BURSTS=[((1826.,0.,114.),.0,13.84),((458.,-1110.,313.),.145,19.3),
        ((-776.,610.,105.),.32,13.28),((-271.,1176.,111.),.574,19.1),
        ((-864.,-496.,-132.),.927,19.8),((-221.,-36.,314.),1.134,29.16)]
LIGHTCOUNT=len(BURSTS)
BURSTS+=[((-611.,-1634.,-43.),.04,19.15),((-2074.,-1271.,476.),.471,16.4),
         ((-2834.,454.,-71.),.773,24.5),((-3506.,-713.,44.),1.016,28.62),
         ((-2948.,-386.,1236.),1.236,21.67),((-4117.,104.,68.),1.427,18.6)]
def mounted(x,y,z):
    return plus(P,scale(FACING,mul(x,me('HullScale'))),scale(LATERAL,mul(y,me('HullScale'))),scale(DORSAL,mul(z,me('HullScale'))))
def layout(bp):
    for k,(asset,*_) in PIECES.items():
        a=prop(bp,k,asset)
        props(a,cast_hidden_shadow=False,can_ever_affect_navigation=False,visible_in_ray_tracing=False,
              affect_distance_field_lighting=False,receives_decals=False)
    for k in ('MainBox','LedgeP','LedgeS',*AFT):
        c=sub(bp,k,u.BoxComponent);c.set_collision_profile_name('BlockAllDynamic')
        props(c,can_ever_affect_navigation=False,generate_overlap_events=False,hidden_in_game=True)
        c.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN,u.CollisionResponseType.ECR_IGNORE)
    for k in ('L','R'):
        for n in ('Drive','Fuse','Pulse'):flare(bp,n+k,mesh0='Filament')
        flare(bp,'Peak'+k,'Flash')
    for k,mat0 in [('Primer','Flash'),('HullHit','Sparks'),('AtTarget','Outgas'),('Fragment','Sparks')]:
        flare(bp,k,mat0)
    for j in range(len(BURSTS)):
        flare(bp,'Break'+str(j),'BSPlasma' if j%3==1 else 'Outgas')
        if j%2:flare(bp,'Shards'+str(j),mesh0='RVBSCloud')
    gleam(bp,'Reactor',(1.,.255,.028),3499.)
    gleam(bp,'Incandescent',(1.,.313,.058),3770.)
    gleam(bp,'Duct',(1.,.059,.014),1447.)
def install():
    def box(k,cen,ext):
        return [move(k,scale(vector(*cen),me('HullScale'))),call('BoxComponent.SetBoxExtent',me(k),scale(vector(*ext),me('HullScale')),False)]
    return ev('self.ReceiveBeginPlay',*routequery(),user('SetActorHiddenInGame',True),user('SetActorEnableCollision',False),
        put('HullScale',choose(SECOND,1.268,1.)),put('FullStrength',choose(SECOND,armor.BEAM,armor.PROW)),put('Integrity',me('FullStrength')),
        put('StrikeAge',87.),put('BreachAge',87.),put('Launch',P),put('Pilot',g('GetPlayerCharacter',0)),
        put('Side',choose(SECOND,-1.,1.)),put('RunTime',choose(SECOND,3.8,3.4)),
        put('Anchor',cvec(SECOND,vector(*plan.CONTACTS[1]),vector(*plan.CONTACTS[0]))),
        *box('MainBox',(116.,0.,38.),(1963.,321.,381.)),
        *box('LedgeP',(-106.,-955.,48.),(1308.,372.,367.)),*box('LedgeS',(-106.,955.,48.),(1308.,372.,367.)),
        *(visible(k,SECOND)for k in EXTRA),
        iff(SECOND,[*(op for k,(point,extent)in AFT.items() for op in box(k,point,extent))],
             [*(call('PrimitiveComponent.SetCollisionEnabled',me(k),q('NoCollision'))for k in AFT)]),
        *(mot(k,vector(me('HullScale'),me('HullScale'),me('HullScale')))for k in PIECES),
        *(tint(k,vector(1.,.044,.011)) for k in ('RackingP','RackingS','TugBlock','Collector','Magazine','FuseL','FuseR','DriveL','DriveR')),
        *(tint(k,vector(1.,.283,.047)) for k in ('PulseL','PulseR','Fragment','PeakL','PeakR','Primer','HullHit')),
        tint('AtTarget',vector(1.,.721,.613)),
        *(tint('Break'+str(j),vector(1.,.729,.61)) for j in range(len(BURSTS))),
        *(tint('Shards'+str(j),vector(1.,.308,.056)) for j in range(1,len(BURSTS),2)),
        at('Incandescent',vector(864.,0.,357.)),
        at('Reactor',vector(-2698.,-1594.,781.)),
        at('Duct',cvec(SECOND,vector(-824.,-2719.,-47.),vector(2340.,0.,144.))))
def start():
    return fn('StartRun',put('Entered',True),setattr0('Vanguard',SELF),setattr0('VanguardWave',K),
        setattr0('VanguardWreck',False),setattr0('VanguardOpen',False),user('SetActorHiddenInGame',False),
        put('Angle',mul(me('Side'),-21.)),put('ExitTime',0.))
def fly():
    # Approach drifts across the line of sight instead of moving along the sight axis.
    return fn('Glide',
        bind('r',ramp(div(T,me('RunTime')),0.,1.)), 
        bind('f',ramp(T,4.,26.)),bind('w',mul(T,.329)),bind('shy',m('Sin','w')),
        bind('drift',vector(mul(721.,'f','shy'),mul(me('Side'),'f',-1192.),mul('shy',266.))),
        bind('course',plus(lerp(me('Launch'),me('Anchor'),'r'),'drift')),
        bind('base',plus(180.,me('Angle'),mul(me('Side'),-19.,'f'),mul(3.61,'shy'))),
        # Second ship rolls abreast to reveal its port collector and deployment deck.
        bind('abreast',ramp(T,.375,4.71)),
        bind('yaw',choose(SECOND,plus(207.,mul(43.4,'abreast'),mul(4.1,'shy'),mul(16.74,'f')),
            plus('base',mul(me('Side'),-47.,ramp(T,26.,39.))))),
        bind('bank',mul(me('Side'),plus(7.4,mul(6.1,m('Cos','w')),mul(10.21,'abreast',select(SECOND))))),
        user('K2_SetActorLocationAndRotation','course',rot(mul(-4.1,'shy'),'yaw','bank'),False,False),
        put('Boiler',cvec(SECOND,mounted(-645.,-1829.,-11.),mounted(2013.,0.,112.))),
        setattr0('VanguardSpot',P),setattr0('VanguardHotspot',me('Boiler')),
        setattr0('VanguardHP',div(H,me('FullStrength'))),setattr0('VanguardAge',T),
        iff(both(inv(ON),ge(T,.38)),[put('Attackable',True),setattr0('VanguardOpen',True),user('SetActorEnableCollision',True),
            iff(inv(SECOND),[*(call('PrimitiveComponent.SetCollisionEnabled',me(k),q('NoCollision'))for k in AFT)])]),
        increment('StrikeAge',D),
        put('WeakSoundGap',peak(0.,minus(me('WeakSoundGap'),D))),
        bind('hurt',minus(1.,ramp(Q,.018,.236))),
        mat('Magazine','Power',plus(choose(SECOND,1.78,6.34),mul('hurt',17.1))),
        iff(SECOND,[mat('Collector','Power',plus(7.914,mul(13.1,'hurt'))),mat('TugBlock','Power',3.763),
             intensity('Reactor',plus(3947.,mul(5748.,'hurt')))]),
        *halo('HullHit',me('LastContact'),12.69,ramp(Q,0.,.371,False),10.614,lt(Q,.37)),
        intensity('Duct',plus(2263.,mul('hurt',3567.))),
        *[v for n,s in [('L',-1.),('R',1.)] for v in beam('Drive'+n,mounted(choose(SECOND,-4381.,-1768.),s*684.,0.),mounted(choose(SECOND,mix(-6016.,-5323.,'r'),mix(-3448.,-2253.,'r')),s*684.,0.),choose(SECOND,94.,71.),3.57,True)])

def salvo():
    # Lock a predicted impact *once*, then respect cover. Most shots are suppressive;
    # a player who stays still at the indicated point can take a single glancing hit.
    rows=[];U=me('Pilot')
    for name,sg in [('L',-1.),('R',1.)]:
        start=me('Port'+name);tail='tail'+name;lead='head'+name
        end=plus(me('Destination'),vector(0.,sg*131.,sg*45.))
        rows += [bind(tail,lerp(start,end,clamp(minus('ratio',.19)))),bind(lead,lerp(start,end,'ratio')),
            *beam('Pulse'+name,tail,lead,23.1,9.1,'shooting'),
            *beam('Fuse'+name,start,lerp(start,end,mul(.419,'wind')),3.98,mix(.7,3.57,'wind'),'aiming'),
            *halo('Peak'+name,start,plus(3.4,mul(7.1,'wind')),ramp('beat',1.11,1.474,False),6.228,both('hot',lt('beat',1.477)))]
    return fn('Barrage',
        bind('beat',m('Percent_FloatFloat',peak(0.,minus(T,5.61)),7.812)),
        bind('hot',both(gt(T,5.61),lt('beat',2.397))),
        iff(both('hot',inv(me('Committed'))),[
            put('Committed',True),put('Resolved',False),put('AudibleShot',False),
            put('PortL',mounted(1554.,-825.,236.)),put('PortR',mounted(1554.,825.,236.)),
            put('Destination',cvec(sattr('BastionCrewed'),vector(1370.,1044.,607.),actorpos(U)))]),
        iff(inv('hot'),put('Committed',False)),
        bind('aiming',both('hot',lt('beat',1.11))),
        bind('shooting',both('hot',ge('beat',1.11),lt('beat',1.83))),
        iff(both('shooting',inv(me('AudibleShot'))),[
            put('AudibleShot',True),sound.played('Broadside',me('Boiler'),choose(SECOND,.861,1.))]),
        bind('wind',ramp('beat',0.,1.11)),
        bind('ratio',ramp('beat',1.11,1.83,False)),*rows,
        *halo('Primer',me('Boiler'),plus(6.62,mul('wind',7.34)),.16,4.58,'aiming',.71),
        iff(both('hot',ge('beat',1.83),inv(me('Resolved'))),[
            put('Resolved',True),setattr0('VanguardSalvos',plus(sattr('VanguardSalvos'),1)),
            sound.played('Spall',me('Destination'),choose(SECOND,.837,.97),1.1,sound.NEAR),
            iff(both(inv(sattr('BastionCrewed')),lt(vsize(minus(actorpos(U),me('Destination'))),287.)),[
                bind('(trace ok)',sysop('LineTraceSingle',me('Boiler'),actorpos(U),q('TraceTypeQuery1'),False,'_',q('None'),True)),
                bind('(blocked startpen fraction span center point normal face surface obstacle)',g('BreakHitResult','trace')),
                iff(either(inv('ok'),m('EqualEqual_ObjectObject','obstacle',U)),[
                    g('ApplyDamage',U,7.34,pc(),SELF,'_'),increment('Strikes')])])]),
        *halo('AtTarget',me('Destination'),10.71,ramp('beat',1.83,2.38,False),4.01,both('hot',gt('beat',1.83))))
def quieting():
    return [*(visible(k,False)for k in ('PeakL','PeakR','PulseL','PulseR','FuseL','FuseR','Primer','DriveL','DriveR','HullHit','AtTarget')),
        put('Attackable',False),user('SetActorEnableCollision',False),intensity('Duct',0.),intensity('Reactor',0.),
        iff(eq(K,sattr('VanguardWave')),setattr0('VanguardOpen',False))]
def strike():
    return ev('self.ReceiveAnyDamage',iff(both(ON,inv(DEAD),inv(DRIFT),gt('Damage',0.)),[
        put('MagazineStrike',both(armor.handheld(),lt(vsize(minus(me('LastContact'),me('Boiler'))),mul(me('HullScale'),choose(SECOND,543.,430.))))),
        iff(me('MagazineStrike'),[increment('MagazineHits'),
            iff(le(me('WeakSoundGap'),0.),[sound.weak(),put('WeakSoundGap',.236)])]),
        *armor.apply(True,me('MagazineStrike'),.58),put('StrikeAge',0.),
        iff(le(H,0.),[
            *quieting(),put('Dormant',True),put('BreachAge',0.),put('Wreck',P),setattr0('VanguardHP',0.),
            setattr0('VanguardWreck',True),setattr0('VanguardSunk',plus(sattr('VanguardSunk'),1)),
            put('HeavyBreak',gt('Damage',20.)),
            *(put('Pierce'+str(i),mounted(*at0))for i,(at0,_,_) in enumerate(BURSTS)),
            iff(inv(me('HeavyBreak')),quiet('HullShock','Shell',.538,.704))],
            iff(me('ArcBreak'),quiet('D17Tear3Vac','D17TearVac',.52,.877)))]))
def fracture():
    heavy=me('HeavyBreak')
    # The kinetic impulse passes through the bus before secondary tanks ignite.
    # Hot panels shear free promptly. The massive hull keeps some inertia.
    pieces=[bind('impulse',select(heavy))];fires=[]
    for j,(k,(_,v,w,t0)) in enumerate(PIECES.items()):
        speed='drag'+str(j)
        mass={'Keel':.23,'TugBlock':.48,'Magazine':1.18,'RackingS':.92,'RackingP':.89}.get(k,.704)
        pieces.extend([bind(speed,mix(mul(peak(0.,minus(B,t0)),ramp(B,t0,t0+.573)),
            mul(peak(0.,minus(B,t0*.747)),ramp(B,t0*.747,t0*.747+.123),1.+mass),'impulse')),
            at(k,scale(vector(*v),speed),rot(*(mul(c,speed)for c in w))),
            mat(k,'Power',mul(4.1,minus(1.,ramp(B,t0,t0+.26))))])
    for i,(pos,t,size)in enumerate(BURSTS):
        j=str(i);pt='site'+j;ph='part'+j;hot='burn'+j
        fires.extend([bind(ph,ramp(B,t,t+1.263,False)),bind(hot,both(SECOND if i>=LIGHTCOUNT else True,ge(B,t),lt(ph,.997))),
            bind(pt,plus(me('Pierce'+j),scale(vector(choose(heavy,371.,-83.),53.*(i%3-1),-141.),B))),
            *halo('Break'+j,pt,mul(size,me('HullScale'),plus(.917,mul(.71,ph)),choose(heavy,1.236,1.)),ph,
                  choose(heavy,3.41 if i%3==1 else 2.71,4.1),hot,.76+.138*(i%3),i*121.)])
        if i%2:
            speed='spread'+j
            fires.extend([visible('Shards'+j,hot),iff(hot,[
                bind(speed,mul(size,plus(.067,mul(ph,.851)))),at('Shards'+j,pt,rot(i*31.,i*73.,i*-56.),True),
                mot('Shards'+j,vector(speed,speed,speed)),mat('Shards'+j,'Power',mul(5.7,minus(1.,ph)))])])
    return [fn('BreakKeel',*pieces),fn('Volatile',*fires),
        fn('FallAway',increment('BreachAge',D),
            bind('knock',mul(select(heavy),minus(1.,ramp(B,.041,.687)))),
            user('K2_AddActorWorldOffset',scale(vector(plus(choose(heavy,293.,-102.),mul('knock',618.)),mul(me('Side'),-217.),-191.),D),False,False),
            user('K2_AddActorLocalRotation',rot(mul(plus(-7.,mul(-23.,'knock')),D),mul(5.,D),mul(plus(9.,mul(16.,me('Side'),'knock')),D)),False,False),
            user('BreakKeel'),iff(lt(B,2.9),user('Volatile')),
            *halo('Fragment',me('Wreck'),41.61,ramp(B,.21,1.97,False),5.582,both(ge(B,.21),lt(B,1.96))),
            bind('blink',mul(plus(.671,mul(.323,m('Cos',mul(B,15.1)))),minus(1.,ramp(B,1.11,3.31)))),
            intensity('Incandescent',mul(94142.,'blink')),
            iff(SECOND,intensity('Reactor',mul(117327.,'blink',ramp(B,.297,.873)))) ,
            iff(both(ge(B,1.09),inv(me('Aftershock'))),[put('Aftershock',True),quiet('HullShock','Shell',.283,.677)]),
            iff(ge(B,12.9),[user('SetActorHiddenInGame',True),user('SetActorTickEnabled',False)]))]
def leave():
    return fn('LeaveFront',iff(inv(DRIFT),[put('Receding',True),*quieting()]),
        increment('ExitTime',D),bind('thrust',ramp(me('ExitTime'),0.,3.37)),
        user('K2_AddActorWorldOffset',scale(vector(2591.,mul(-6142.,me('Side')),3917.),mul(D,'thrust')),False,False),
        user('K2_AddActorLocalRotation',rot(mul(6.4,D),mul(17.1,D,me('Side')),mul(-4.1,D)),False,False),
        iff(ge(me('ExitTime'),7.3),[user('SetActorHiddenInGame',True),user('SetActorTickEnabled',False)]))
def run():
    p={'RouteNode':(sceneclass(NODE),None,'Escort'),'Pilot':(BL.get_object_reference_type(u.Character),None,'Escort')}
    vars0(p,'Order','Escort',INT,0,True)
    vars0(p,'Attackable Dormant Receding Committed Resolved HeavyBreak Aftershock Entered ArcBreak','Escort',FLAG,False)
    vars0(p,'Strikes MagazineHits','Escort',INT,0)
    vars0(p,'MagazineStrike AudibleShot','Escort',FLAG,False)
    vars0(p,'BeforeStrike WeakSoundGap','Escort')
    vars0(p,'FullStrength Integrity RunTime Side HullScale StepSeconds BreachAge StrikeAge Angle ExitTime','Escort')
    vars0(p,'Launch Anchor Wreck Boiler Destination PortL PortR LastContact '+' '.join('Pierce'+str(j)for j in range(len(BURSTS))),'Escort',VEC,None)
    fns=[start(),fly(),salvo(),*fracture(),leave()]
    bp=setupbp(plan.FRIGATE,u.Actor,p,graphlabels(fns));layout(bp);build(bp)
    tick=ev('self.ReceiveTick',put('StepSeconds','DeltaSeconds'),iff(both(isvalid(me('RouteNode')),isvalid(me('Pilot'))),[
        iff(inv(either(sattr('Paused'),sattr('Broken'))),[
            iff(both(inv(me('Entered')),eq(W,K)),user('StartRun')),
            iff(me('Entered'),iff(DEAD,user('FallAway'),iff(eq(W,K),[user('Glide'),user('Barrage')],user('LeaveFront'))))])]))
    result=graph(bp,form(fns+[install(),strike(),tick]))
    layout(bp);defaults(bp,p);props(cdo(bp),tags=[u.Name('PS_Vanguard')]);save(bp)
    return dict(path=plan.FRIGATE,length=len(result),vars=len(p))

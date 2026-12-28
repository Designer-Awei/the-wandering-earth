"""Preallocated burst geometry and scene illumination. The flight tracer has one head."""
from rv_fx import *
from story import ramp,lerp
from bs_target import STROKE as B,CH,INFLIGHT,L,Q,TIP,DELAY as H
import bastion_plan as plan
TIP0=me('Nozzle');SHOT=me('Launch');AIM=me('Ordnance')
ICE=(.482,.825,1.);WHITE=(.923,.974,1.);EMBER=(1.,.361,.094);CRUST=(1.,.766,.497)
LAYERS={
    'Iris':('BSInductor',WHITE),'Condenser':('BSSpike',ICE),'Rings':('BSShell',WHITE),
    'Pinch':('BSShell',(.383,.728,1.)),'BoreWarp':('BSDensity',None),
    'Collar':('BSShell',ICE),'BreachWarp':('BSDensity',None),
    'Vents':('BSJet',(.784,.945,1.)),'Glare':('BSSpike',WHITE),'Mouth':('Flash',WHITE),
    'Drill':('Flash',WHITE),'Wake':('BSSpike',ICE),'Arc':('BSShell',(.757,.926,1.)),
    'Silica':('Sparks',CRUST),'SparkCore':('BSJet',CRUST),'MarkerFlash':('BSSpike',(1.,.785,.458)),
    'Combustion':('BSPlasma',WHITE),'Hemisphere':('BSShell',(1.,.73,.415)),
    'Splinters':('BSSpray',(1.,.899,.81)),'Backdraft':('BSPlasma',(1.,.81,.655)),
    'Fan':('BSSpray',(1.,.667,.283))}
MESHF={
    'Helix':('RVBSSpiral',ICE),'Fractures':('RVBSCloud',EMBER),'Chaff':('RVBSCloud',CRUST),
    'CoreTrail':('Filament',WHITE),'BurnTrail':('Filament',(.092,.614,.932)),
    'Dust':('RVBSCloud',ICE),'FeedP':('Filament',ICE),'FeedS':('Filament',ICE)}
def config(bp):
    for k,(shape,_)in LAYERS.items():flare(bp,k,shape)
    for k,(item,_)in MESHF.items():flare(bp,k,mesh0=item)
    for i in range(3):flare(bp,'Jump'+str(i),mesh0='Filament')
    gleam(bp,'Igniter',(.412,.702,1.),2087.)
    gleam(bp,'Magnetic',(.117,.41,1.),955.)
    gleam(bp,'Firelight',(1.,.407,.103),5116.)
    gleam(bp,'JetLight',(.446,.81,1.),1588.)
def init():
    return [*(tint(k,vector(*c))for k,(_,c)in {**LAYERS,**MESHF}.items() if c),
        *(tint('Jump'+str(i),vector(*ICE))for i in range(3))]
def horizontal(k,spot,size,age,power,live,crop=1.):
    return [visible(k,live),iff(live,[
        at(k,spot,m('MakeRotFromZX',minus(cam(),spot),right(sattr('BastionView'))),True),
        mot(k,vector(size,mul(size,crop),1.)),mat(k,'Phase',age),mat(k,'Power',power)])]
def coil():
    def rail(x,y,z):return plus(vector(*plan.PIVOT),m('GreaterGreater_VectorRotator',vector(x,y,z),'axis'))
    feeds=[]
    for name,side in [('FeedP',-72.),('FeedS',72.)]:
        feeds.extend(beam(name,rail('chase',side,99.),rail('runner',side,99.),plus(2.7,mul(3.81,'energy')),
                          mul(6.54,'load','surge'),both(CH,gt('surge',.041))))
    return fn('Induction',
        bind('charge',me('Voltage')),bind('energy',mul('charge','charge')),bind('load',plus(.31,mul('energy',1.27))),
        bind('axis',rot(me('ServoPitch'),me('ServoYaw'))),
        bind('cycle',m('Percent_FloatFloat',mul('charge',3.),1.)),
        bind('surge',mul(ramp('cycle',0.,.21),minus(1.,ramp('cycle',.736,1.)))),
        bind('runner',mix(282.,1229.,'cycle')),bind('chase',peak(179.,minus('runner',249.))),
        bind('amber',minus(1.,ramp(L,.017,.176))),
        bind('field',plus(mul(483.,'energy'),mul(938.,'amber'),mul(306.,'surge','charge'))),
        at('Magnetic',rail(plus(176.,mul('cycle',536.)),0.,183.),rot(),True),
        intensity('Magnetic','field'),
        bind('hot',plus(2.76,mul(21.,'energy'),mul('amber',34.),mul('surge','charge',14.))),
        mat('Pitch','Power','hot'),mat('Slide','Power','hot'),
        mat('Cockpit','Power',plus(2.94,mul('energy',5.31))),
        *feeds,
        bind('focus',plus(TIP0,scale(up('axis'),66.))),
        *halo('Iris','focus',mix(13.7,9.1,'energy'),'charge',plus(1.64,mul('energy',1.17)),CH,.984),
        *halo('Pinch','focus',15.72,minus(1.,'charge'),mul(.537,'load'),CH,.981),
        *horizontal('Condenser','focus',plus(6.,mul('energy',17.)),.19,mul(2.64,'energy'),CH,.39),
        visible('Helix',CH),iff(CH,[
            at('Helix',minus(TIP0,scale(forward('axis'),133.)),compose('axis',rot(0.,0.,mul(486.,B))),True),
            bind('shrink',mix(2.76,1.32,'charge')),
            mot('Helix',vector(2.86,'shrink','shrink')),mat('Helix','Power',mul(5.65,'energy'))]))
def muzzle():
    return fn('BarrelWake',
        bind('alpha',ramp(L,0.,.458,False)),bind('thr',minus(1.,'alpha')),
        bind('ripple',ramp(L,.0,.559,False)),bind('hot',lt(L,.456)),
        bind('halo',ramp(L,0.,.267,False)),bind('bright',lt(L,.266)),
        bind('pre',lt(L,.163)),bind('burst',ramp(L,.0,.166,False)),
        *halo('Mouth',SHOT,15.67,'burst',12.71,'pre'),
        *halo('Rings',SHOT,39.73,'ripple',2.01,lt(L,.558),.978),
        *halo('BoreWarp',SHOT,39.73,'ripple',1.12,lt(L,.558),.978),
        *halo('Vents',SHOT,18.74,'halo',2.61,'bright',.993,23.6),
        *horizontal('Glare',SHOT,51.9,'burst',4.43,'pre',.437),
        visible('Dust','hot'),iff('hot',[
            at('Dust',SHOT,sattr('BastionView'),True),
            bind('reach',plus(.607,mul(8.47,'alpha'))),
            mot('Dust',vector(mul('reach',1.719),'reach','reach')),
            mat('Dust','Power',mul(6.61,'thr'))]),
        at('Igniter',plus(SHOT,scale(me('TrackNormal'),81.)),rot(),True),
        intensity('Igniter',mul(26748.,minus(1.,ramp(L,.027,.291)))))
def flight():
    return fn('Accelerator',
        bind('t',me('Travel')),bind('head',AIM),
        # One physical trajectory. The ion channel cools from the breech forwards
        # after the bolt lands. Advecting it in world coordinates preserves parallax.
        bind('after',choose(INFLIGHT,0.,ramp(H,0.,.527,False))),
        bind('core',minus(1.,ramp('after',.036,.378))),
        bind('fade',minus(1.,'after')),
        bind('base',lerp(SHOT,'head',mul(.826,'after','after'))),
        bind('heel',lerp(SHOT,'head',mul(.74,'after'))),
        *beam('BurnTrail','base','head',plus(2.,mul(93.,'fade','fade')),mul(1.82,'fade','fade'),lt('after',.998)),
        *beam('CoreTrail','heel','head',mul(54.8,'core'),mul(18.32,'core'),gt('core',.016)),
        *halo('Drill','head',15.87,.083,14.38,INFLIGHT),
        *horizontal('Wake','head',36.71,.131,5.17,INFLIGHT,.39),
        bind('phase',ramp(L,.092,.664,False)),
        bind('cross',both(gt(L,.092),lt(L,.663))),
        visible('Collar','cross'),iff('cross',[
            at('Collar',lerp(SHOT,TIP,plus(.193,mul(.413,'phase'))),m('MakeRotFromZ',me('TrackNormal')),True),
            mot('Collar',vector(30.52,30.52,1.)),mat('Collar','Phase','phase'),mat('Collar','Power',1.16)]),
        at('JetLight','head',rot(),True),intensity('JetLight',choose(INFLIGHT,21971.,0.)))
def shock():
    link=[]
    for i in range(3):
        m0=.097+.163*i;k=str(i)
        j=me('Jumper'+k)
        link.extend(beam('Jump'+k,TIP,j,18.9,11.6,both(me('Overload'),gt(H,m0),lt(H,m0+.35),gt(vsize(minus(TIP,j)),97.))))
    return fn('SpallVolume',
        bind('scale',choose(me('CoreShot'),1.51,choose(eq(Q,1),choose(eq(me('VanguardAtRelease'),2),1.219,1.),
                     choose(eq(Q,6),clamp(div(vsize(minus(SHOT,TIP)),14200.),1.51,2.58),choose(eq(Q,4),1.12,.561))))),
        bind('rise',ramp(H,0.,.47,False)),bind('fire',ramp(H,.012,2.027,False)),
        bind('ripple',ramp(H,0.,1.39,False)),bind('strike',ramp(H,0.,.289,False)),
        bind('twist',mul(62.,m('Conv_IntToDouble',me('Spent')))),
        bind('flare',minus(TIP,scale(me('TrackNormal'),mul(198.,'scale')))),
        *halo('SparkCore','flare',mul('scale',35.18),'rise',3.837,lt(H,.469),.94,'twist'),
        *halo('Arc','flare',mul('scale',129.43),'ripple',2.01,lt(H,1.389),.976),
        *halo('BreachWarp','flare',mul('scale',129.43),'ripple',1.49,lt(H,1.389),.976),
        *halo('Hemisphere','flare',mul('scale',183.61),ramp(H,.058,1.121,False),2.241,
            both(gt(H,.058),lt(H,1.12)),.292,choose(eq(Q,1),17.,-27.)),
        *horizontal('MarkerFlash','flare',mul('scale',179.4),'strike',5.27,lt(H,.288),.406),
        *halo('Silica','flare',mul('scale',51.26),'rise',5.82,lt(H,.469),.937,'twist'),
        *halo('Splinters','flare',mul('scale',99.47),ramp(H,0.,1.181,False),4.74,lt(H,1.18),.83,'twist'),
        *halo('Combustion','flare',mul('scale',plus(37.1,mul('fire',26.16))),'fire',3.28,both(ge(H,.012),lt(H,2.025)),.907,'twist'),
        # Vent a second, slower bloom downrange. Delay matches the secondary
        # detonation in the heavy-hit sample and the first engine breakup.
        bind('fuel',ramp(H,.312,2.617,False)),
        bind('plume',plus('flare',scale(me('TrackNormal'),mul('scale',plus(491.,mul('fuel',1436.)))),
                          scale(vector(0.,361.,412.),'scale'))),
        *halo('Backdraft','plume',mul('scale',plus(36.74,mul('fuel',25.87))),'fuel',3.51,
                both(gt(H,.312),lt(H,2.615)),.714,plus(41.,'twist')),
        *halo('Fan','plume',mul('scale',97.65),ramp(H,.312,1.772,False),5.12,
                both(gt(H,.312),lt(H,1.771)),.491,plus('twist',93.)),
        bind('stream',ramp(H,.01,2.198,False)),
        bind('wave',mul('scale',plus(.507,mul(61.1,'stream')))),
        visible('Fractures',lt(H,2.197)),iff(lt(H,2.197),[
            at('Fractures','flare',rot(51.7,'twist',-11.4),True),
            mot('Fractures',vector('wave','wave','wave')),
            mat('Fractures','Power',mul(7.8,minus(1.,'stream')))]),
        bind('step',ramp(H,.313,3.11,False)),
        bind('wake',mul('scale',plus(.28,mul('step',49.)))),
        bind('flecks',both(ge(H,.313),lt(H,3.109))),
        visible('Chaff','flecks'),iff('flecks',[
            at('Chaff',plus('flare',scale(vector(-712.,326.,204.),'step')),rot(-143.,27.,'twist'),True),
            mot('Chaff',vector('wake',mul('wake',1.178),mul('wake',.55))),
            mat('Chaff','Power',mul(6.6,minus(1.,'step')))]),
        at('Firelight','flare',rot(),True),
        intensity('Firelight',mul(105123.,'scale',plus(minus(1.,ramp(H,.042,.351)),
            mul(.63,ramp(H,.282,.363),minus(1.,ramp(H,.381,1.19)))))),
        *link)
def allfx():return [coil(),muzzle(),flight(),shock()]

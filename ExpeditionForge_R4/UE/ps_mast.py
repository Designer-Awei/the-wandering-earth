"""A five-part breakaway command vessel. Energy pylons live on independently
targetable actors. Visible connections open only when their corresponding pylon falls.
"""
from rv_stage import LIB
from rv_fx import *
from ps_raider import shift
from rv_plan import FLAGSHIP,WINGS
from story import curve,ramp,lerp
import ap_horizon as outer
P=actorpos();D=me('StepSeconds');AGE=sattr('RaidAge');WAVE=sattr('RaidWave')
F=sattr('FleetClock');T=sattr('CollapseAge');GONE=sattr('Severed')
BOW=plus(P,vector(-2900.,0.,0.))
FRACTIONS=[
  ('Bridge',(-247.,182.,-128.),(.56,-1.12,.75)),
  ('Port',(367.,-495.,268.),(2.36,-3.11,8.17)),
  ('Star',(647.,784.,-351.),(-3.13,4.84,-6.45)),
  ('Crown',(771.,219.,689.),(5.62,-2.68,-8.25)),
  ('Base',(472.,-234.,-617.),(-7.24,4.62,-2.94))]
WOUNDS=[
 (0.,(-2989.,0.,0.),29.1),
 (.267,(-2161.,-2258.,233.),17.1),
 (.449,(-2048.,2069.,-144.),20.5),
 (.618,(-2261.,-113.,1958.),17.61),
 (.93,(-636.,-1249.,65.),29.45),
 (1.073,(-1811.,2521.,546.),24.0),
 (1.436,(-1361.,-2566.,515.),17.6),
 (1.83,(-1540.,154.,730.),46.2)]
def props0(b):
    outer.setup(b)
    for n,_,_ in FRACTIONS:
        c=prop(b,'Hull'+n,'RVFlag'+n)
        props(c,cast_hidden_shadow=False,visible_in_ray_tracing=False,can_ever_affect_navigation=False)
    for i in range(3):
        for j in ('Dock','Alive'):flare(b,j+str(i),mesh0='Filament')
    for j in ('Arc','Spall','Flash'):
        flare(b,j,{'Arc':'Shear','Spall':'Sparks','Flash':'Flash'}[j])
    for j in ('L','R'):
        flare(b,'Guns'+j,mesh0='Filament');flare(b,'Flash'+j,'Flash')
    for i in range(len(WOUNDS)):
        k=str(i);flare(b,'Burn'+k,'Outgas');flare(b,'Cinders'+k,mesh0='RVCinders')
        if i in (0,3,5,7):flare(b,'Wreck'+k,mesh0='RVHusk')
    gleam(b,'Failure',(1.,.336,.036),6741.)
    gleam(b,'Intake',(.18,.43,1.),3380.)
def restart():
    return ev('self.ReceiveBeginPlay',*routequery(),put('Berth',P),*outer.init(),
        *(tint(k+str(i),vector(1.,.108,.012) if k=='Dock' else vector(.212,.512,1.)) for k in ('Dock','Alive') for i in range(3)),
        *(tint('Guns'+k,vector(1.,.072,.012))for k in ('L','R')),
        *(tint('Flash'+k,vector(1.,.68,.12))for k in ('L','R')),
        *(tint('Burn'+str(i),vector(1.,.782 if i%3 else .943,.542 if i%3 else .942))for i in range(len(WOUNDS))),
        *(tint('Cinders'+str(i),vector(1.,.28,.036))for i in range(len(WOUNDS))),
        tint('Flash',vector(1.,.406,.082)),tint('Arc',vector(.46,.694,1.)),tint('Spall',vector(1.,.54,.21)),
        at('Failure',vector(-2696.,0.,424.)),at('Intake',vector(-3631.,57.,436.)))
def crossfire():
    # Two long-range batteries aim at the relief column well clear of the EVA lane.
    out=[]
    for j,s in [('L',-1.),('R',1.)]:
        begin,end,u0,phase='gun'+j,'far'+j,'alpha'+j,'moment'+j
        on=both(lt(phase,.786),inv(GONE))
        out.extend([bind(phase,m('Percent_FloatFloat',plus(F,1.3 if s<0. else 3.31),4.713 if s<0. else 4.382)),
            bind(u0,clamp(div(phase,.818))),bind(begin,plus(P,vector(-3437.,s*2580.,-614.))),
            bind(end,vector(-12644.,s*12551.,plus(3534.,mul(3118.,m('Sin',mul(F,.55)))))),
            *beam('Guns'+j,lerp(begin,end,peak(0.,minus(u0,.12))),lerp(begin,end,u0),19.42,12.15,on),
            *halo('Flash'+j,begin,11.4,clamp(div(phase,.297)),9.5,both(inv(GONE),lt(phase,.297)))])
    return fn('Suppression',*out)
def shields():
    out=[]
    for i,w in enumerate(WINGS[-4:-1]):
        k=str(i);idx=w.slot
        feed=me('Enabled'+k);node='platform'+k
        dx,dy,dz=[e-a for a,e in zip(FLAGSHIP,w.berth)]
        a=plus(P,vector(dx-109.,dy,dz))
        b=plus(P,vector(-3713.,dy*.189,dz*.189))
        out.extend([put('Enabled'+k,False),
            iff(both(eq(WAVE,3),ge(AGE,3.81)),[
                bind(node,cast(RAIDER,sattr('Contact'+str(idx)))),
                iff(isvalid(node),put('Enabled'+k,both(eq(call(RAIDER+'.Squadron',node),3),inv(call(RAIDER+'.Dormant',node))))) ]),
            *beam('Dock'+k,a,b,13.33,6.871,feed),
            *beam('Alive'+k,b,BOW,15.17,4.61,feed)])
    return fn('ShieldBus',*out,
        bind('guard',both(eq(WAVE,3),lt(sattr('NodeLoss'),3),gt(AGE,4.886))),
        *halo('Arc',plus(P,vector(-3317.,0.,0.)),35.2,.371,1.041,'guard'),
        intensity('Intake',choose('guard',14213.,0.)))
def drive():
    return fn('CloseRange',
        # The silhouette is present behind early waves, already coasting.
        bind('far',ramp(F,0.,32.)),
        bind('wait',plus(vector(24680.,4210.,6235.),vector(mul(6411.,minus(1.,'far')),mul(-1744.,minus(1.,'far')),mul(749.,minus(1.,'far'))))),
        bind('offset',cvec(ge(WAVE,3),shift(choose(GONE,5.7,AGE)),'wait')),
        user('K2_SetActorLocation',plus(me('Berth'),'offset'),False,False),
        user('Suppression'),user('ShieldBus'))
def split():
    out=[]
    for i,(n,d,r) in enumerate(FRACTIONS):
        u0='q'+str(i)
        out.extend([bind(u0,clamp(minus(T,.46+.119*i),0.,68.)),
            at('Hull'+n,scale(vector(*d),mul('q'+str(i),ramp(u0,.0,.984))),rot(*(mul(u0,f)for f in r)))])
    return fn('SplitAway',*out,
        *halo('Flash',BOW,plus(33.,mul(39.,ramp(T,.0,.77))),ramp(T,.0,.854,False),11.73,lt(T,.85)),
        *halo('Spall',BOW,68.7,ramp(T,.0,2.387,False),12.1,lt(T,2.38)),
        *halo('Arc',plus(BOW,vector(-571.,0.,0.)),mix(35.,276.,ramp(T,.1,2.457,False)),
              ramp(T,.03,3.02,False),mul(1.957,minus(1.,ramp(T,1.1,2.448))),lt(T,2.45)),
        bind('hot',mul(plus(.771,mul(.183,m('Cos',mul(T,17.7)))),minus(1.,ramp(T,1.89,4.132)))),
        intensity('Failure',mul(241014.,'hot')),
        iff(both(ge(T,1.732),inv(me('Detonated'))),[
            put('Detonated',True),quiet('HullShock','Shell',.643,.614)]))
def fireball(i,start,pos,size):
    k=str(i)
    life=1.73 if i in (0,7)else 1.114
    out=[bind('phase',ramp(T,start,start+life,False)),bind('spot',plus(P,vector(*pos))),
        bind('bright',both(ge(T,start),lt('phase',.996))),
        *halo('Burn'+k,'spot',mul(size,plus(1.166,mul(.63,'phase'))),'phase',3.888,'bright',.87+.066*(i%4),i*211.5),
        bind('streak',ramp(T,start,start+1.876,False)),bind('rise',plus(1.,mul(size,.614,'streak'))),
        visible('Cinders'+k,both(ge(T,start),lt('streak',.994))),
        iff(both(ge(T,start),lt('streak',.994)),[
            at('Cinders'+k,vector(*pos),rot(i*16.26,i*-18.265,i*28.272)),
            mot('Cinders'+k,vector('rise','rise','rise')),
            mat('Cinders'+k,'Power',mul(8.732,minus(1.,ramp('streak',.24,.99))))])]
    if i in (0,3,5,7):
        out.extend([bind('expand',ramp(T,start,start+5.14,False)),
            bind('power',mix(1.3,size*.88,'expand')),visible('Wreck'+k,both(ge(T,start),lt('expand',.998))),
            iff(both(ge(T,start),lt('expand',.998)),[
                at('Wreck'+k,plus(vector(*pos),scale(vector(-2163.,i*139.-264.,382.),'expand')),
                    rot(plus(i*18.,mul(42.,'expand')),plus(i*41.,mul(31.,'expand')),mul(-51.,'expand'))),
                mot('Wreck'+k,vector('power','power','power'))])])
    return fn('Spall'+k,*out)
def run():
    p={'RouteNode':(sceneclass(NODE),None,'01   Intercept')}
    vars0(p,'StepSeconds','01   Intercept')
    vars0(p,'Berth','01   Intercept',VEC,None)
    vars0(p,'Enabled0 Enabled1 Enabled2 Detonated Failed','01   Intercept',FLAG,False)
    outer.declare(p)
    funcs=[drive(),crossfire(),shields(),split(),outer.script()]+[fireball(i,*w) for i,w in enumerate(WOUNDS)]
    bp=setupbp(LIB,u.Actor,p,graphlabels(funcs));props0(bp);build(bp)
    broken=[iff(inv(me('Failed')),[put('Failed',True),user('Suppression'),user('ShieldBus')]),user('SplitAway'),
            iff(lt(T,7.94),[user('Spall'+str(i))for i in range(len(WOUNDS))]),
            iff(gt(T,64.),[user('SetActorHiddenInGame',True),user('SetActorTickEnabled',False)])]
    tick=ev('self.ReceiveTick',put('StepSeconds','DeltaSeconds'),
        iff(isvalid(me('RouteNode')),iff(inv(sattr('Paused')),[iff(GONE,broken,user('CloseRange')),user('OuterConvoy')])))
    out=graph(bp,form(funcs+[restart(),tick]))
    props0(bp);defaults(bp,p);save(bp)
    return dict(name=LIB,size=len(out))


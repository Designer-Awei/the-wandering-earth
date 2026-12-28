"""Actuate all 27 latches, the three full rotor rings, the existing telemetry,
the two scales of the plume and the additional world-space pilot's hands.
A relay resolves the current clock on BeginPlay and after a checkpoint restore.
"""
from journeyset import *
from touch import *
from story import curve,ramp
BORE=GAME+'/BP_PS_Commutator'
GROUPS=['Base','Middle','Upper']
LATCHES=[0,3,6,9,11,13,15,18,21]
LOCKS=[[k+'_%02d_Ram'%j for j in LATCHES]for k in GROUPS]
VENT=['Summit_Vortex','Summit_Exhaust','Summit_Stream','COR_Jet','COR_Glow','COR_Boundary']
from summit import FIELD
OTHER=['Distant'+k+str(i+1)for i in range(len(FIELD))for k in ('Jet','Halo')]
LENSES=['AirLens'+str(i)for i in range(8)]
HOT=['Thermal_%02d'%i for i in range(0,12,2)]
PARTS=['Plinth','Handle','Release']+[k+'Rotor'for k in GROUPS]+[k+'Filament'for k in GROUPS]+sum(LOCKS,[])+VENT+OTHER+HOT+LENSES
ARMP=(-3155.,-42.7,345.4)
def part(k):return 'Reactor'+k.replace('_','')
def hub(k):return me(part(k))
def panel(k,s,v):
    return call('MeshComponent.SetScalarParameterValueOnMaterials',call('StaticMeshActor.StaticMeshComponent',hub(k)),q(s),v)
def local(k,r):return call('Actor.K2_SetActorRelativeRotation',hub(k),r,False,False)
def shift(k,p):return call('Actor.K2_SetActorRelativeLocation',hub(k),p,False,False)
def intensity(k,v):return call('LightComponent.SetIntensity',me(k),v)
def spin(t,i):
    # A finite acceleration ties the integrated phase continuously to the pressure rise.
    x=peak(0.,minus(t,3.72+i*.681))
    return mul([12.63,-16.815,19.9][i],minus(x,mul(1.54,minus(1.,m('Exp',mul(-.64935,x))))))
def group(i,k):
    t=sattr('BurnTime');f='Release'+k
    z=2.983+.637*i
    return fn('Cycle'+k,
        bind('rate',ramp(t,z,z+2.68)),
        bind('ram',mul(154.,ramp(t,z,z+.73))),
        iff(inv(me(f)),[
            *(shift(tag,vector('ram',0.,0.))for tag in LOCKS[i]),
            iff(ge('ram',153.999),put(f,True))]),
        local(k+'Rotor',rot(0.,spin(t,i))),
        iff(inv(me('FullLoad')),[
            panel(k+'Filament','Load','rate'),panel(k+'Filament','Bypass',minus(1.,'rate'))]))
def vanguard(start,end):
    t=sattr('BurnTime')
    notes=[]
    for i in range(start,min(end,len(FIELD))):
        _,_,w,h,power,delay=FIELD[i]
        age='delay'+str(i);glow='energy'+str(i);swell='fountain'+str(i)
        notes.extend([bind(age,minus(t,7.426+delay)),
            bind(glow,mul(power,ramp(age,0.,.217),plus(.62,mul(.25,m('Exp',mul(-2.9,peak(0.,minus(age,.211)))))))),
            bind(swell,vector(w,w,mul(h,mix(.001,1.,ramp(age,.01,1.267)))))])
        for k in OTHER[2*i:2*i+2]:
            notes+=[panel(k,'Load',glow),call('Actor.SetActorScale3D',hub(k),swell)]
    return fn('Horizon'+str(start),*notes)
def plume():
    t=sattr('BurnTime')
    return fn('Overpressure',
        bind('shock',plus(mul(.058,ramp(t,8.23,8.38),minus(1.,ramp(t,8.39,8.56))),
            mul(ramp(t,8.609,8.798),plus(1.,mul(1.162,m('Exp',mul(-3.36,peak(0.,minus(t,8.808))))))))),
        bind('heat',mul(5.17,ramp(t,8.219,8.69),m('Exp',mul(-1.014,peak(0.,minus(t,8.897)))))),
        *(panel(k,'Heat','heat') for k in LENSES),
        bind('bottom',ramp(t,2.714,6.51)),
        *(panel(k,'Load','shock')for k in VENT),
        *(user('Horizon'+str(i))for i in range(0,len(FIELD),5)),
        *(panel(k,'Load','bottom')for k in HOT),
        panel('Plinth','Brake',sattr('CoreTemp')),panel('Plinth','Phase',sattr('CoreTemp')),
        panel('Plinth','Coast',mul(.229,minus(1.,sattr('CoreTemp')),'bottom')),
        intensity('WellFlash',mul(43975.,'bottom',plus(1.,mul(.682,minus(1.,ramp(t,6.44,8.03)))))),
        intensity('DeckFlash',mul(392.,ramp(t,5.61,6.844))),
        intensity('Choice',mix(2.,34.17,sattr('CoreTemp'))),
        iff(ge(t,16.63),put('FullLoad',True)))
def run():
    p={'RouteNode':(sceneclass(NODE),None,'01   Coupling')}
    for k in PARTS:p[part(k)]=(BL.get_object_reference_type(u.StaticMeshActor.static_class()),None,'02   Existing mechanisms',k,True)
    vars0(p,'StepSeconds SetTime UpdateAge','03   Shaft')
    vars0(p,'FullLoad HandsActive ForceRefresh ' + ' '.join('Release'+k for k in GROUPS),'03   Shaft',FLAG,False)
    tasks=[group(i,k)for i,k in enumerate(GROUPS)]+[vanguard(i,i+5)for i in range(0,len(FIELD),5)]+[plume()]
    b=setupbp(BORE,u.Actor,p,graphlabels(tasks))
    def config():
        gloves(b,'SwitchHand',ARMP)
        for name,pos,col,rad,falloff in [
            ('WellFlash',(0.,0.,-2241.),(.17,.57,1.),320.,7115.),
            ('DeckFlash',(-1744.,-179.,649.),(.21,.589,1.),177.,2653.),
            ('Choice',(-3004.,478.,543.),(.26,.791,1.),37.,302.)]:
            c=sub(b,name,u.PointLightComponent)
            c.set_mobility(u.ComponentMobility.MOVABLE)
            props(c,relative_location=V(*pos),attenuation_radius=falloff,source_radius=rad,intensity_units=u.LightUnits.CANDELAS,volumetric_scattering_intensity=.674)
            c.set_light_color(u.LinearColor(*col,1.),False);c.set_intensity(0.);c.set_cast_shadows(False)
        defaults(b,p)
    config();build(b)
    begin=ev('self.ReceiveBeginPlay',*routequery(),*armstart('SwitchHand','Ignite'),
        bind('watch',g('GetPlayerCharacter',0)),iff(isvalid('watch'),user('AddTickPrerequisiteActor','watch')),
        put('ForceRefresh',True))
    t=sattr('BurnTime')
    tick=ev('self.ReceiveTick',put('StepSeconds','DeltaSeconds'),
        iff(isvalid(me('RouteNode')),iff(both(inv(sattr('Paused')),isvalid(hub('Handle'))),[
            bind('duty',sattr('LoadAngle')),
            bind('useArms',both(sattr('AtStarter'),lt(sattr('ArmTime'),4.73))),
            iff(either(sattr('AtStarter'),me('HandsActive'),me('ForceRefresh')),[
                *armupdate('SwitchHand','useArms',sattr('ArmTime')),put('HandsActive','useArms'),
                local('Handle',rot(mix(32.,-18.,'duty'),0.)),
                shift('Release',vector(-3122.9,2.5,minus(452.,mul(1.55,ramp('duty',.846,.981)))))]),
            iff(either(me('ForceRefresh'),gt(t,2.54)),[
                *(user('Cycle'+k)for k in GROUPS),
                iff(inv(me('FullLoad')),user('Overpressure')),
                put('ForceRefresh',False)])])))
    table=tasks+[begin,tick]
    out=graph(b,form(table));config();save(b)
    return dict(path=BORE,size=len(out),latches=len(sum(LOCKS,[])),refs=PARTS)


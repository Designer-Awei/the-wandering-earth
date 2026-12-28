"""Station 07. Hero cargo, mechanism and 70-bone arms share one cinematic clock."""
from touch import *
from story import ramp
HOIST=GAME+'/BP_PS_Freight'
CUES=[('Warning',(82.,78.,303.),(1.,.064,.021),648.,21.,71.,.0),
      ('Reverb',(1612.,108.,336.),(1.,.042,.009),514.,14.,86.,.192),
      ('AlarmBounce',(764.,124.,263.),(1.,.097,.018),646.,25.,79.,.28)]
def run():
    p={'RouteNode':(sceneclass(NODE),None,'01   Cargo')}
    vars0(p,'TravelClock BeaconAge','01   Cargo')
    b=setupbp(HOIST,u.Actor,p)
    def config():
        for k,mesh in [('Crate','Lander'),('Spreader','Spreader')]:
            a=prop(b,k,mesh)
            a.set_mobility(u.ComponentMobility.MOVABLE)
            props(a,relative_location=V(0.,0.,22.),relative_scale3d=V(1.,1.,1.),
                relative_rotation=R(),override_materials=[],cast_hidden_shadow=False)
        gloves(b,'Loader',(-140.5,0.,0.))
        for tag,pos,tint0,rad,area,intensity,bias in CUES:
            c=sub(b,tag,u.PointLightComponent)
            c.set_mobility(u.ComponentMobility.MOVABLE)
            props(c,relative_location=V(*pos),attenuation_radius=rad,source_radius=area,intensity_units=u.LightUnits.CANDELAS)
            c.set_light_color(u.LinearColor(*tint0,1.),False)
            c.set_intensity(0.);c.set_cast_shadows(False)
        defaults(b,p)
    config();build(b)
    t=me('TravelClock')
    def flash(tag,p,c,rad,area,intensity,bias):
        age=minus(me('BeaconAge'),bias)
        q0=plus(.5,mul(.5,m('Sin',mul(age,9.34))))
        power=mul(intensity,ramp(age,0.,.31),plus(.07,mul(.93,q0,q0)),choose(sattr('Cutscene'),1.,.371))
        return call('LightComponent.SetIntensity',me(tag),choose(either(sattr('Cleared'),sattr('GateClear')),0.,power))
    out=graph(b,form([ev('self.ReceiveBeginPlay',*routequery(),*armstart('Loader','Unload'),
        bind('passenger',g('GetPlayerCharacter',0)),iff(isvalid('passenger'),user('AddTickPrerequisiteActor','passenger'))),
        ev('self.ReceiveTick',iff(isvalid(me('RouteNode')),iff(inv(sattr('Paused')),[
            put('TravelClock',choose(sattr('Cutscene'),sattr('CutTime'),8.64)),
            bind('u',ramp(t,.2,2.14,False)),
            bind('z0',mul(22.,minus(1.,mul('u','u',minus(2.4,mul(1.4,'u')))))),
            move('Crate',vector(0.,0.,'z0')),
            move('Spreader',vector(0.,0.,plus('z0',mul(154.,ramp(t,2.42,3.74))))),
            *armupdate('Loader',both(sattr('Cutscene'),lt(t,3.43)),clamp(t,0.,3.43333)),
            iff(ge(t,3.731),[
                increment('BeaconAge','DeltaSeconds'),*(flash(*row)for row in CUES)])
        ])))]))
    config();save(b)
    return dict(asset=HOIST,size=len(out))


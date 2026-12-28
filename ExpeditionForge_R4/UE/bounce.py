"""Local, softly coloured bounce. Channel 1 is limited to the interactive suit and its equipment."""
from sector import *
def channels(world):
    return props(u.LightingChannels(),channel0=world,channel1=True,channel2=False)
def install(b):
    for n,r,col,source in [('Albedo',611.,(184,213,254),81.),('Lintel',553.,(246,229,197),52.)]:
        l=sub(b,n,u.PointLightComponent)
        props(l,intensity_units=u.LightUnits.CANDELAS,intensity=0.,cast_shadows=False,
              attenuation_radius=r,light_color=u.Color(*col,255),lighting_channels=channels(False),
              source_radius=source,indirect_lighting_intensity=0.,volumetric_scattering_intensity=0.,specular_scale=.248)
def rig(b,body):
    props(body,lighting_channels=channels(True))
    for n in ('Sleeves','Emitter','Pack','Core','Cartridge','FlightPack','Comms','Harness'):
        klass=u.SkeletalMeshComponent if n=='Sleeves' else u.StaticMeshComponent
        props(sub(b,n,klass),lighting_channels=channels(True))
def bounce():
    ey=me('SiteId')
    ref=eq(ey,3)
    exterior=both(me('InStory'),eq(me('Chapter'),4),me('OutsideHull'))
    sky=choose(ref,1.,me('SuitBounceMix'))
    snow=eq(ey,1);motor=eq(ey,4)
    def arc(a,b):
        # Preserve lamp radius while changing direction. A linear cross-fade of
        # world positions would pull the rim light inside the near helmet.
        p0=vector(*a);p1=vector(*b)
        curr=plus(scale(p0,minus(1.,sky)),scale(p1,sky))
        return scale(normalize(curr),mix(sum(t*t for t in a)**.5,sum(t*t for t in b)**.5,sky))
    def source(n,offset,strength):
        return [component(n,'K2_SetWorldLocation',plus(actorpos(),offset),False,False),
            call('LightComponent.SetIntensity',me(n),strength)]
    return fn('BounceLight',
        sm('SuitBounceMix',select(exterior),6.6),
        *source('Albedo',arc((-135.,184.,-128.),(-216.,-196.,-144.)),
                mix(choose(snow,3.52,choose(motor,1.24,1.972)),8.05,sky)),
        *source('Lintel',arc((183.,-243.,114.),(-87.,256.,196.)),
                mix(choose(snow,2.54,choose(motor,1.18,2.54)),10.56,sky)))

"""Park the team's ICE-01 tractor and ICE-02 cab in the unloading hall.

The service shutter is lower than the outdoor vehicle with its aerials up.
Keep the six axle centres and authored wheel angles from the driving section
and apply one uniform scale for the whole assembly. Use the common hard-stop
envelope from rg_layout. Never enable 12 complex rotating collision shapes.
"""
from journeyset import *
import rg_layout as layout
from collections import Counter
SCALE=.94
DATUM=.276
MODULES='Backbone Knuckle Power Pod Outfit Racks CabFrame Tire Windows Console Yoke Auxiliaries WiperL WiperR'.split()
def parts():
    for source in read(B/'Data'/'Location_ICE.json'):
        if source.get('tags',[''])[0:1] not in (['ICE-01'],['ICE-02']):continue
        mesh=source.get('mesh','').rsplit('_',1)[-1]
        if mesh not in MODULES:continue
        x,y,z=source['pos']
        if abs(x)>=1200. or abs(y)>=500.:continue
        roll,pitch,yaw=source['rot']
        tx,ty,tz=layout.TRUCK
        yield mesh,source['label'],(tx-x*SCALE,ty-y*SCALE,tz+z*SCALE+DATUM),(roll,pitch,yaw+180.)

def park():
    count=Counter()
    for key,label,pos,rot0 in parts():
        a=tpl('ICE',key,pos,rot0,SCALE,label='H47_'+label)
        count[key]+=1
        if key in ('Windows','Console','Yoke','Auxiliaries','WiperL','WiperR'):
            comp(a).set_cast_shadow(False)
    expected=Counter(MODULES);expected.update(Knuckle=11,Tire=11,Pod=1)
    assert count==expected,('Unexpected station hauler assembly',count,expected)
    # Each working group sits 4 cm in front of the row of 3 halogen lenses.
    # Aim into the free loading lane, with no point-light spill into the cab.
    x,y,z=layout.TRUCK
    for side in (-1,1):
        p=(x-1103.4*SCALE,y+side*202.*SCALE,z+229.*SCALE+DATUM)
        t=(x-1706.*SCALE,y+side*234.*SCALE,12.)
        rot0=u.MathLibrary.find_look_at_rotation(vector3(p),vector3(t))
        lamp=actor(u.SpotLight,'H47_LowBeam_'+str(side),p,(rot0.roll,rot0.pitch,rot0.yaw),'10 | Light')
        c=lamp.get_component_by_class(u.SpotLightComponent)
        c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_light_color(u.LinearColor(.819,.898,1.,1.),False)
        props(c,intensity_units=u.LightUnits.CANDELAS,source_radius=9.,source_length=17.,
              inner_cone_angle=12.,outer_cone_angle=31.,attenuation_radius=1028.)
        c.set_intensity(117.);c.set_cast_shadows(False)
    light('H47_CabKey',(-6399.,834.,526.),(-5710.,1148.,216.),(.694,.829,1.),497.,237.,69.,953.,True)
    light('H47_Beam',(-5033.,792.,382.),(-4880.,1150.,117.),(.899,.827,.681),284.,395.,74.,809.,True)

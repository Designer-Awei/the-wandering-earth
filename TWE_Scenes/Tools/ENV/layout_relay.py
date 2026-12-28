"""Connect COR-08 to the same world Z axis as the main rotor.
The oblique low-orbit sight and the service platform see a single object.
"""
from ue_levels import *
from relay_datum import *
def datum(p):return p[0],p[1],p[2]+HEIGHT
def surface(s):
    folder='42_Polar/Plateau'
    stage={}
    channels=u.LightingChannels()
    channels.set_editor_properties(dict(channel0=False,channel1=True,channel2=False))
    def cold(a,far=25900.,order=None):
        c=a.static_mesh_component
        c.set_editor_property('lighting_channels',channels)
        c.set_cull_distance(float(far*100.))
        if order is not None:
            c.set_editor_property('translucency_sort_priority',order)
        return a
    for x in s.data['COR-08']['instances']:
        key=x['key']
        a=s.part('COR-08',key,label='COR_'+key,p=datum(x['p']),q=x['q'],scale=x['s'],folder=folder,
                 shade=x.get('shade',True),move=x['movable'])
        stage[key]=cold(a,far=(30390. if key!='UpperSky' else 36400.),order={'Jet':-6,'Glow':-5,'Boundary':-2}.get(key))
    for x in s.data['ICE-08']['instances']:
        key=x['key']
        if key not in ('Stack','Fins','Inlets','Firn','Annex','Vortex','Stream','Exhaust'):continue
        # Relative to the snowfield engine, also at grade -4 m.
        p=datum((0.,0.,x['p'][2]))
        name='Summit_'+x['label']
        override={'Stream':'PolarFire','Exhaust':'PolarHalo','Vortex':'PolarStorm'}.get(key)
        a=s.part('ICE-08',key,label=name,p=p,q=x['q'],scale=x['s'],folder='42_Polar/Engine',
                 shade=x.get('shade',True),collide=False,material={0:override} if override else None)
        cold(a,22400. if key not in ('Fins','Inlets','Annex') else 10140.,
             {'Stream':-9,'Exhaust':-8,'Vortex':-10}.get(key))
    for k,factor,order in [('Terra',1.,None),('Cirrus',1.00315,-16),('Atmos',1.0059,-15)]:
        d=RADIUS*factor/100.
        p=datum((0.,0.,-RADIUS-2.72))
        a=s.part('ORB-03',k,label='Summit_'+k,p=p,scale=(d,d,d),folder='42_Polar/Globe',
                 shade=False,collide=False,material={0:'Polar'+k})
        a.set_actor_rotation(ROTS(pitch=-26.,yaw=-78.,roll=17.),True)
        cold(a,34520.,order)
    # Cold daylight is routed only to the surface channel. Keep the room key unchanged.
    sun=spawn(u.DirectionalLight,'SummitKey','42_Polar/Worklight',datum((-260.,36.,172.)),ROTS(pitch=-8.97,yaw=151.4,roll=0.))
    c=sun.get_component_by_class(u.DirectionalLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_editor_property('lighting_channels',channels)
    c.set_editor_property('light_source_angle',4.12)
    c.set_editor_property('indirect_lighting_intensity',0.)
    c.set_intensity(4.73)
    c.set_light_color(color((1.,.663,.376)))
    sky=spawn(u.DirectionalLight,'SummitFill','42_Polar/Worklight',datum((-312.,41.,215.)),ROTS(pitch=-34.,yaw=-23.,roll=0.))
    c=sky.get_component_by_class(u.DirectionalLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_editor_property('lighting_channels',channels)
    c.set_editor_property('cast_shadows',False)
    c.set_editor_property('indirect_lighting_intensity',0.)
    c.set_intensity(.967)
    c.set_light_color(color((.511,.732,1.)))
    for j in (-1,1):
        p=datum((DECK[0]+2.21,DECK[1]+j*2.878,DECK[2]+1.127))
        light=s.lamp('Blink_'+str(j),p,(1.,.471,.191),19.,3.2,soft=.142,scatter=0.)
        light.get_component_by_class(u.PointLightComponent).set_editor_property('lighting_channels',channels)
    for tag,p in [('Surface',(-435.74,-22.27,35.052)),('Nozzle',(0.,0.,EMITTER)),('Orbit',(-7012.,-1616.,2877.))]:
        spawn(u.TargetPoint,'COR_'+tag,'00_Handoff',datum(p),aim(p,(.0,.0,247.)),('COR-08','COR_'+tag,'ENV_Anchor'))
    for tag,p,t,fov,roll in [
        ('PolarRim',(-435.74,-22.27,35.052),(.0,46.8,132.),77.,0.),
        ('Lookout',(-434.697,-24.78,35.052),(.0,17.,169.),91.,0.),
        ('Mast',(-435.972,-18.41,35.052),(.0,111.,96.5),67.,0.),
        ('Volcano',(-638.,-421.,256.),(.0,-3.1,94.16),63.,0.),
        ('Summit',(-236.,134.,188.),(.0,.0,123.),82.,0.),
        ('Burn',(-482.,117.,633.),(.0,.0,137.),69.,-21.),
        ('Thermosphere',(-2761.,-719.,1321.),(615.,124.,126.),72.,-12.),
        ('LowOrbit',(-7012.,-1616.,2877.),(1517.,73.,331.),65.,-16.),
        ('PolarHigh',(-4311.,-5152.,6514.),(1914.,-611.,649.),62.,21.),
        ('Dawn',(-12916.,-7138.,5343.),(13.,-214.,-1172.),66.,-11.),
        ('PolarArc',(-17113.,-11152.,4834.),(631.,-5469.,-3107.),58.,-19.),
        ('Home',(-24472.,-11819.,9217.),(78.,21.,-8324.),56.,-21.)]:
        s.camera(tag,datum(p),datum(t),fov,roll)

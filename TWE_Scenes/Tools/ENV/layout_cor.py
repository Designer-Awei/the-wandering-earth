"""Service bridge and rotor chamber. The centre of the rotary column is the world origin."""
from ue_levels import *
POS=(-30.9,0.,3.454)
STAGES=[('Base',-43.1,30.8),('Middle',-25.6,27.1),('Upper',-9.39,21.4)]
def corner(r,th,z):return (r*cos(th),r*sin(th),z)
def console(s):
    for x in s.data['COR-04']['instances']:
        p=tuple(a+b for a,b in zip(POS,x['p']))
        s.part('COR-04',x['key'],p=p,q=x['q'],scale=x['s'],move=x['movable'],label=x['label'],folder='31_Watch/Trim')
    s.lamp('Status',(-31.48,-.426,4.671),(1.,.474,.166),.89,1.39,soft=.139,scatter=0)
    s.lamp('ConsoleKey',(-31.121,1.239,6.299),(.824,.917,1.),31.84,4.58,(-31.123,.131,4.156),42,.231,True,scatter=.053)
    s.lamp('Rake',(-30.066,-1.18,5.318),(.561,.774,1.),14.62,3.18,(-30.993,.172,4.492),37,.181,False,scatter=.23)
    s.lamp('Lip',(-31.8,.489,4.573),(1.,.478,.166),1.27,1.06,(-30.9,.312,4.513),43.,.144,False,scatter=0)
    s.start((-32.139,.011,4.434),(-30.66,.029,4.02),(-30.974,.226,4.491),(-30.861,-.387,4.652),eye=(-32.139,.011,5.102),look=(-30.812,.027,4.647))
    s.camera('Brake',(-32.139,.011,5.102),(-30.812,.027,4.647),91)
    s.camera('Grip',(-31.782,.318,4.949),(-30.726,-.079,4.739),78)
    s.camera('Monitor',(-31.482,-.338,4.827),(-30.862,-.389,4.642),69)
    s.camera('Reach',(-31.779,.178,5.07),(-30.822,-.105,4.671),86)
    s.camera('Watch',(-32.24,.029,5.029),(-25.621,.104,4.311),92)
    s.camera('Machine',(-31.64,.011,5.081),(-27.058,-.189,5.877),98)
    s.camera('Telemetry',(-31.467,.594,4.895),(-30.859,.653,4.713),59.)
    s.camera('Hands',(-32.061,.023,4.987),(-30.872,.053,4.727),89.)
    s.camera('Impulse',(-31.731,-.611,4.782),(-30.96,.078,4.626),72)
    s.camera('OnDeck',(-31.65,1.167,5.017),(-31.,-.161,4.263),79)
def layout(s):
    s.asset('COR-01',folder='20_Environment/Bore')
    s.asset('COR-02',folder='25_Powertrain')
    s.asset('COR-03',folder='27_Calipers')
    console(s)
    s.post(-.295,.578,.321,.804)
    sky=s.sky(.414,(.537,.681,.896))
    sky.get_component_by_class(u.SkyLightComponent).set_editor_properties(dict(source_type=u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP,cubemap=load(TEX+'/T_PH_Snowfield')))
    s.sun((-47,139,0),.472,(.591,.733,.917),4.1).get_component_by_class(u.DirectionalLightComponent).set_cast_shadows(False)
    s.fog(.0569,(.136,.178,.217),3.16,.093,.671,148.,319.)
    for label,pos,point,power,tint,cone,rad,scatter in [
        ('North',(51.,46.,51.),(8.,29.,-4.),105749.,(.641,.784,1.),36.,122.,1.184),
        ('West',(-32.,51.,42.),(-8.,25.,1.),40137.,(.49,.753,1.),47.,111.,.547),
        ('Fresnel',(43.,-17.,61.),(-3.,-1.,12.),46316.,(.563,.801,1.),29.,121.,1.143),
        ('Maintenance',(-32.,-21.,43.),(-18.,2.,-11.),16236.,(.713,.838,1.),41.,86.,.42),
        ('Spill',(-52.,-11.,21.),(-31.,0.,2.),6947.,(.709,.824,.927),36.,68.,.421)]:
        s.lamp(label,pos,tint,power,rad,point,cone,.986 if label!='Spill' else .637,label in ('North','Spill'),scatter=scatter)
    for i in range(6):
        t=(i+.451)*pi/3
        s.lamp('Exchanger_'+str(i),corner(23.,t,-55.5),(1.,.276,.084),23831.,41.6,corner(31.,t,-27.),53.,1.414,False,scatter=1.59)
        s.lamp('Well_'+str(i),corner(36.,t,-4.72),(.431,.619,.813),1687.,31.3,corner(32.,t,-21.),43.,.721,False,scatter=.716)
        s.lamp('Fire_'+str(i),corner(21.,t,-63.),(1.,.352,.122),5961.,36.,soft=.83,scatter=1.63)
    for i in range(4):
        t=i*pi*.5+.314
        s.lamp('WallWash_'+str(i),corner(54.,t,19.),(.321,.551,.844),21804.,53.4,corner(86.,t,9.17),54.,1.65,False,scatter=.811)
        s.lamp('Waist_'+str(i),corner(19.,t,26.),(.485,.677,1.),5359.,36.,corner(7.,t,8.),37.,.769,False,scatter=.741)
        s.lamp('RotorWash_'+str(i),corner(29.,t,-18.),(.637,.728,.821),1629.,34.3,soft=.928,scatter=.811)
        s.lamp('Manifold_'+str(i),corner(25.,t,-35.),(1.,.551,.336),3487.,40.,soft=1.33,scatter=1.05)
    if 'COR-07' in s.data:
        from layout_relief import banks
        banks(s)
    if 'COR-08' in s.data:
        from layout_relay import surface
        surface(s)
    for key,pos,point,fov in [
        ('Span',(-64.,.29,5.07),(-15.4,.32,6.711),87.),
        ('Pedestrian',(-46.,-1.45,5.12),(-24.,.37,4.334),88.),
        ('Spindle',(-22.,-.31,5.071),(-3.,.0,12.),91.),
        ('Wall',(-31.81,1.3,5.12),(-63.,-1.,3.82),94.),
        ('Below',(-30.,1.993,5.132),(-16.,13.147,-18.6),91.),
        ('Mezzanine',(-30.591,5.826,5.056),(-24.421,7.717,-11.328),94.),
        ('Footwell',(-30.795,4.516,5.058),(-30.45,4.618,-8.731),89.),
        ('Bypass',(-31.549,-4.757,5.031),(-30.371,-4.811,-2.723),92.),
        ('Observation',(-29.183,-5.893,5.092),(-13.416,-24.171,-22.331),95.),
        ('Switch',(-30.812,5.888,5.09),(-26.084,-2.819,3.883),88.),
        ('Above',(-31.672,3.019,5.049),(-25.167,8.917,-28.19),87.),
        ('Rail',(-27.11,-2.194,5.042),(-19.17,-14.816,-23.187),89.),
        ('Rim',(-38.,2.139,5.02),(-24.,26.,-.981),91.),
        ('Hub',(-16.,-.119,5.039),(-3.,.014,26.719),90.),
        ('Platform',(-27.,-9.194,7.12),(-22.,.45,3.741),72.),
        ('Cylinder',(-43.,-49.,49.),(-11.,6.,-2.6),66.7),
        ('Column',(-38.231,-56.3,51.1),(-10.8,5.3,-3.6),65.),
        ('Top',(-37.,-47.,48.64),(-9.051,4.,-.31),75.),
        ('Depth',(-9.,-24.,18.),(.1,4.,-16.),74.),
        ('Rotor',(-34.878,-7.162,-41.21),(-8.,3.,-12.),83.),
        ('Arc',(-23.,-23.,-31.),(-6.099,-15.,-21.761),84.),
        ('Banks',(-17.,-21.,-3.7),(-2.,2.,-27.),83.),
        ('Well',(-26.,-14.,-56.),(4.,1.,-22.),88.),
        ('Dog',(-25.,-2.179,-6.774),(-21.211,-.05,-8.44),69.),
        ('Pin',(-20.47,3.48,-7.214),(-22.,-.03,-7.78),63.),
        ('Side',(-39.,-2.51,5.062),(-27.46,-.31,4.267),74.)]:
        s.camera(key,pos,point,fov)

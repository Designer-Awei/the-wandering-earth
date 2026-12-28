"""Local, floating-origin-friendly lens stages in L_ORB. No collision on distant shots."""
from ue_levels import *
ORIGIN=(0.,26000.,0.)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,t):return tuple(x*t for x in a)
def station_space(p):return add(ORIGIN,p)
def axial(x,y,z):return (.6742879*y-.7384686*z,.7384686*y+.6742879*z,x)
def lens(s,prefix,location,key,center,radius,material='',rotation=None):
    x=next(m for m in s.data['ORB-03']['instances'] if m['key']==key)
    name=prefix+key
    a=s.part('ORB-03',key,p=add(location,center),scale=(radius/100.,)*3,label=name,q=rotation or x['q'],folder='15_Atmosphere/'+prefix,move=True,shade=False,collide=False,material={0:material} if material else None)
    a.static_mesh_component.set_cull_distance(528000.)
    order={'Cirrus':-6,'Atmos':-5,'Aerosol':-8}.get(key)
    if order: a.static_mesh_component.set_editor_property('translucency_sort_priority',order)
    return a
def planet(s,prefix,loc,p,r,style='',jovian=False,rotation=None):
    parts=[('Jove',1.),('Aerosol',1.008)] if jovian else [('Terra',1.),('Cirrus',1.0013),('Atmos',1.0059)]
    for key,m in parts:
        lens(s,prefix,loc,key,p,r*m,(style+key) if style else '',rotation)
def optical_stack(camera,key):
    comp=camera.camera_component
    pp=comp.get_editor_property('post_process_settings')
    entry=u.WeightedBlendable()
    mat=load(MAT+'/MI_'+key)
    if not mat:raise RuntimeError(key)
    entry.set_editor_properties(dict(weight=1.,object=mat))
    values=u.WeightedBlendables()
    values.set_editor_property('array',[entry])
    pp.set_editor_property('weighted_blendables',values)
    comp.set_editor_property('post_process_settings',pp)
    comp.set_editor_property('post_process_blend_weight',1.)
def light_group(index):
    l=u.LightingChannels()
    l.set_editor_properties(dict(channel0=index==0,channel1=index==1,channel2=index==2))
    return l
def area(name,place,sun,strength,rgb,index,shadow=True,angle=1.):
    a=spawn(u.DirectionalLight,name,'10_Light/Optical',add(place,mul(sun,200)),aim(sun,ZERO))
    c=a.get_component_by_class(u.DirectionalLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_editor_property('lighting_channels',light_group(index))
    c.set_intensity(strength);c.set_light_color(color(rgb))
    c.set_cast_shadows(shadow)
    c.set_editor_property('light_source_angle',angle)
    return a
def floating(s,zone,place,prefix,channel,flight=False):
    for x in s.data['ORB-02']['instances']:
        if x.get('zone')!='Wheel':continue
        if channel==1 and x['key'] in ('Peripheral','LongCell','RadialDock'):continue
        if x['key']=='Rigging' and channel!=2:continue
        if zone=='Typhoon' and x['key']=='Propulsion':continue
        parent=s.actors.get(prefix+x['parent']) if x['parent'] else None
        pos=x['p'] if parent else add(place,add(x['p'],(0,-360.,0)))
        q=x['q'];scale=x['s']
        if zone=='Typhoon':
            if not parent:scale=(1.,1.,.719)
            if x['label']=='Spin_Collector':scale=(.841,.841,1.187)
        if flight:
            if not parent:
                q=(.744256,-.142888,.628673,.169125)
                scale=(1.,1.,1.174)
            if x['label']=='Spin_Collector':pos=(0,0,.61);scale=(.836,.836,1.)
            if x['label']=='Spin_Habitat':pos=(0,0,-66.17);scale=(.91,.91,1.);q=(cos(.271),.0,.0,sin(.271))
        elif channel==2 and x['label']=='Spin_Collector':
            pos=(0,0,-43.8);scale=(1.069,1.069,1.)
        a=s.part('ORB-02',x['key'],p=pos,q=q,scale=scale,parent=parent,move=True,label=prefix+x['label'],folder='40_Exterior/'+zone,shade=x.get('shade',True),collide=False)
        if zone=='Typhoon' and x['key']=='CollectorArc':
            for j,mat in enumerate(a.static_mesh_component.get_materials()):
                if mat and mat.get_name() in ('MI_Cells','MI_SunGlass'):
                    a.static_mesh_component.set_material(j,load(MAT+'/MI_Baffle'))
        a.static_mesh_component.set_cull_distance(258000.)
        a.static_mesh_component.set_editor_property('lighting_channels',light_group(channel))
    if channel==1 and zone!='Typhoon':
        for key in ('Exhaust','DriveHalo'):
            s.part('ORB-03',key,parent=s.actors[prefix+'SpinKeel'],move=True,label=prefix+key,folder='40_Exterior/'+zone,shade=False,collide=False)
def wheel(s):
    approach(s)
    moon(s)
    rendezvous(s)
    typhoon(s)
    north=(0,36600.,0)
    floating(s,'Wheel',ORIGIN,'Study_',1)
    floating(s,'Parallax',north,'Geo_',2)
    area('ArcticKey',ORIGIN,(.833,-.548,.393),8.416,(.663,.821,1.),1,True,.864)
    area('BounceJ',ORIGIN,(-.576,.71,-.361),1.071,(.737,.828,1.),1,False)
    area('NearEarth',ORIGIN,(-.551,-.821,.449),3.497,(.598,.799,1.),1,False)
    area('CoastKey',north,axial(1.,-1.,1.24),7.924,(1.,.968,.927),2,True,1.5)
    area('CoastBlue',north,axial(-.91,1.,-.427),4.741,(.471,.693,1.),2,False)
    def shot(k,p,t,fov,roll=0):
        above=k in ('Axial','Parabola','Pylon','Bearing','Pedestal','Survey','Shaft','Globe','Planet','Ark')
        loc=north if above else ORIGIN
        a=s.camera(k,add(loc,p),add(loc,t),fov,roll)
        optical_stack(a,'Terrestrial' if above else 'Spectral')
        return a
    lens(s,'Ext_',ORIGIN,'Field',ZERO,4410.,'OrbitField')
    planet(s,'Ext_',ORIGIN,(1587.,1299.5,-567.9),768.,'Storm',True)
    planet(s,'Ext_',ORIGIN,(1778.,151.,319.),24.17,'Cradle')
    for key in ('Aureole','Gyre'):
        s.part('ORB-03',key,p=ORIGIN,move=True,label=key,folder='15_Atmosphere/Ext_',shade=False,collide=False)
    lens(s,'Axial_',north,'Field',ZERO,4410.,'OrbitField')
    planet(s,'Axial_',north,axial(-327.,116.,-1934.),913.,'Oceans')
    shot('Planet',axial(17.,7.,247.),axial(3.,1.1,-75.),55.17,4.18)
    shot('Globe',axial(9.,2.,236.421),axial(6.,.3,-17.),52.7,3.22)
    shot('Ark',axial(13.,1.,239.),axial(6.,2.,-51.),56.2,3.26)
    shot('Shaft',axial(16.,4.,222.),axial(8.,-1.7,-56.),57.4,1.11)
    shot('Survey',axial(4.,0.,182.),axial(-5.,0.,-85.),56,-11.4)
    shot('CloseRim',(-37.,67.1,16.7),(21.,67.1,16.7),51.3,1.7)
    shot('Turn',(-104.,-378.,102.),(37.,-36.,-5.),42.,-6.65)
    shot('Plasma',(-123.,-378.,91.),(54.,-39.,-3.),41.4,-3.41)
    shot('Wide',(-79.,-357.,76.),(51.,-47.,-8.),44.,-2.22)
    shot('Drive',(-39.,-307.,46.),(54.,-28.,-.5),53.,-16.67)
    shot('Belts',(-106.,-92.,29.),(-6.,24.,0.),39.,11.)
    shot('ShearLook',(-34.,69.,13.),(15.,69.,13.),52.)
    shot('OrbitBurn',(-71.,-257.,-53.),(41.,-19.,-6.),48.,14.)
    shot('Transfer',(-86.,-351.,-89.),(39.,-18.,-4.),38.,17.)
    shot('Dive',(-257.,-151.,72.),(31.,-7.,4.),34.46,12.)
    shot('Bands',(-289.,-164.,89.),(5.,-15.,4.),28.14,14.)
    shot('Cloudbank',(-291.,-154.,88.),(9.,-17.,7.),23.47,14.)
    shot('Tumbling',(-271.,-142.,78.),(3.,-26.,6.),27.16,16.)
    shot('Gale',(-331.,-148.,69.),(21.,-22.,0.),27.93,11.)
    shot('Skim',(-253.,-141.,83.),(36.,-19.,-2.),30.,-5.)
    shot('Jovian',(-331.,-114.,82.),(33.,-19.,1.),21.6,14.)
    shot('Frontal',(-221.,-116.,34.),(12.,-4.,1.),30.14,16.)
    shot('InSight',(-39.,-123.,12.),(18.,-19.,6.),51.,-12.)
    shot('Belt',(-50.,-125.,31.),(-5.,-16.,13.),32.,18.)
    shot('Outboard',(-34.,63.,13.),(15.,63.,13.),52)
    shot('Inboard',(-34.,71.,10.),(15.,71.,10.),52)
    shot('Tangent',(-4.,65.,12.),(15.,65.,12.),52)
    shot('Caldera',(-212.,-34.,79.),(40.,-22.,-2.),72,-12.)
    shot('Station',(-313.,-95.,69.),(21.,-18.,0),49,-14.)
    shot('Wheels',(-228.,-13.,27.),(27.,-19.,-1.),66,8.)
    shot('Habitat',(-94.,75.,34.),(-6.,8.,6.),64,3.)
    shot('Engine',(-119.,-208.,-16.),(24.,-29.,1.),62,12.641)
    shot('Axial',axial(0,0,161.),axial(0,0,-90.),59,-7.7)
    shot('Parabola',axial(13.,10.,117.),axial(0.,0.,-5.),71,18.)
    shot('Pylon',axial(16.,-24.,116.),axial(-7.,13.,-22.),68,8.)
    shot('Bearing',axial(-18.,-21.,63.),axial(1.,-12.,0.),64,-27.)
    shot('Racing',axial(48.,-61.,11.),axial(84.,3.,-1.),79,10.)
    shot('Sunrise',(-53.,-106.,16.),(12.,-3.,11.),68,12.)
    shot('Shear',(-117.,-165.,25.),(12.,-3.,16.),46,15.)
    shot('Panels',(-4.,-144.,-39.),(21.,3.,5.),48,23.)
    shot('Spin',(-26.,-128.,-5.),(0.,0.,0.),68,13.)
    shot('Pedestal',axial(-2.,2.,64.),axial(0.,0.,-1.),85,-21.)

def typhoon(s):
    # Close-pass axis leans into the light. No propulsion on the coast segment.
    base=(24400.,38500.,0.)
    floating(s,'Typhoon',add(base,(421.,-29.1,-6.824)),'Arc_',1)
    keel=s.actors['Arc_SpinKeel']
    keel.set_actor_rotation(orient((.77703,.55746,-.29331,.0)),True)
    s.actors['Arc_Spin_Collector'].root_component.set_relative_location(vec((0,0,-51.71)),False,True)
    s.actors['Arc_Spin_Habitat'].root_component.set_relative_rotation(ROTS(yaw=-17.),False,True)
    lens(s,'Gale_',base,'Field',ZERO,4410.,'TwilightField')
    lens(s,'Gale_',base,'Jove',(2499.,3.,-83.),1400.,'CloudSea',IDENT)
    for key,p,t,rgb,flux,dist in [('Edge',(484.,-159.,122.),(408.,-13.,23.),(1.,.893,.834),149829.,367.),('Chine',(356.,-92.,-69.),(429.,-21.,-7.),(.682,.761,1.),20811.,216.)]:
        a=s.lamp('Arc_'+key,add(base,p),rgb,flux,dist,add(base,t),27.,1.517,True)
        a.get_component_by_class(u.PointLightComponent).set_editor_property('lighting_channels',light_group(1))
    for k,p,t,fov,roll in [('Cliff',ZERO,(100.,0.,0.),23.4,0.),('Devil',(-21.,9.,-3.),(127.,7.,-1.),21.4,-.7),('Fogbank',(-17.,-3.,1.),(171.,-.9,1.),25.4,-3.),('Squall',(-2.,38.,3.),(100.,24.,1.),23.6,4.),('Tempest',(-48.,-13.,.71),(88.,-9.,.873),22.7,-3.),('Wake',(1.,-23.,-4.),(112.,-18.,-2.),22.1,-.1),('Surface',(-12.,-11.,-7.),(108.,-8.,-5.5),19.3,1.27),('Basin',(-25.,18.,-7.),(100.,12.9,-5.5),19.3,-1.021),('Span',(-27.,-6.,-7.),(110.,-5.81,-4.7),20.7,-.5)]:
        a=s.camera(k,add(base,p),add(base,t),fov,roll)
        a.camera_component.set_editor_property('aspect_ratio',2.43)
        a.camera_component.set_editor_property('constrain_aspect_ratio',True)
        optical_stack(a,'Backscatter')

def approach(s):
    base=(11800.,26600.,0)
    lens(s,'Peri_',base,'Field',ZERO,4560.,'TwilightField')
    planet(s,'Peri_',base,(1947.,833.,372.),945.,'Peri',True)
    planet(s,'Peri_',base,(1651.,-629.,-202.),26.172,'Dusk')
    a=s.part('ORB-03','Torrent',p=base,move=True,label='Torrent',folder='15_Atmosphere/Peri',shade=False,collide=False)
    a.static_mesh_component.set_cull_distance(520000.)
    def shot(k,p,t,fov,roll=0,cinema=False):
        a=s.camera(k,add(base,p),add(base,t),fov,roll)
        if cinema:
            a.camera_component.set_editor_property('aspect_ratio',1268/555.)
            a.camera_component.set_editor_property('constrain_aspect_ratio',True)
        optical_stack(a,'Separation')
    shot('Perijove',ZERO,(100,0,0),55,0,True)
    shot('Distances',(-45.,23.,7.),(84.,23.,7.),56,0,True)
    shot('Cryo',(12.,5.,-12.),(116.,6.,-15.),54.,-1.1)
    shot('Trail',(-11.,.4,11.),(88.,4.1,6.7),63.,3.617)
    shot('Pearl',(-8.,-44.,31.),(130.,-38.,42.1),57.,-5.)
    shot('Vortex',(161.,67.,121.),(312.,84.,121.),26.,15.)
    shot('Tide',(231.,21.,-126.),(330.,-2.,-122.),37.,-16.)
    shot('Shadow',(73.,109.,108.),(183.,114.,108.),64.,13.)

def moon(s):
    base=(13200.,39100.,0.)
    lens(s,'Tides_',base,'Field',ZERO,4230.,'AshField')
    planet(s,'Tides_',base,(2260.,704.,-8.),207.291,'Tides')
    lens(s,'Lunar_',base,'LunarBody',(1438.,-1591.,150.),1454.01,'LavaRock')
    for x in s.data['ORB-03']['instances']:
        if x.get('zone')!='Ejecta':continue
        a=s.part('ORB-03',x['key'],p=add(base,x['p']),q=x['q'],scale=x['s'],move=True,label=x['label'],folder='46_Ejecta',shade=False,collide=False)
        a.static_mesh_component.set_cull_distance(260000.)
    def shot(k,p,t,fov,roll=0):
        a=s.camera(k,add(base,p),add(base,t),fov,roll)
        optical_stack(a,'Penumbral')
    shot('Ejecta',ZERO,(100.,0.,0.),57.)
    shot('Ashfall',(-6.652,2.291,3.491),(100.,3.421,.413),61.,-1.724)
    shot('Crater',(-19.295,-1.95,-3.),(101.,-7.,-8.),58.,2.144)
    shot('Landside',(21.,7.411,-2.671),(120.,22.3,-3.681),56.,-5.116)
    shot('Dust',(55.,.43,13.),(120.,-1.71,10.),79.,6.)
    shot('Fragments',(15.177,2.441,-5.18),(111.,-.743,-7.81),47.,4.12)
    shot('Atmospheric',(1.,3.7,13.71),(100.,29.64,12.6),31.,-6.558)
    shot('Mare',(-11.3,32.67,14.682),(100.,-6.67,5.91),43.,17.)

def rendezvous(s):
    # Travel configuration with the lightweight collector at the bow.
    base=(24900.,25700.,0.)
    floating(s,'Burn',add(base,(526.,-106.,-65.)),'Fly_',1,True)
    for key,p,rgb,flux in [('Cold', (257.,-77.,109.),(.628,.819,1.),59204.),('Amber',(540.,171.,-73.),(1.,.828,.673),32101.)]:
        a=s.lamp('Burn_'+key,add(base,p),rgb,flux,487.,add(base,(469.,-127.,-84.)),24.,.618,True)
        a.get_component_by_class(u.PointLightComponent).set_editor_property('lighting_channels',light_group(1))
    for key,p,t,rgb,flux in [('Rim',(403.,-117.,18.),(447.,-136.,-12.),(.927,.963,1.),38372.),('Drive',(414.,-184.,-199.),(469.,-135.,-144.),(1.,.847,.722),71591.)]:
        a=s.lamp('Fire_'+key,add(base,p),rgb,flux,144.,add(base,t),21.,.711,True)
        a.get_component_by_class(u.PointLightComponent).set_editor_property('lighting_channels',light_group(1))
    lens(s,'Fly_',base,'Field',ZERO,4570.,'TwilightField')
    planet(s,'Fly_',base,(1947.,833.,372.),945.,'Peri',True)
    planet(s,'Fly_',base,(1641.4,-665.4,-163.6),14.237,'Dusk')
    a=s.part('ORB-03','Fountain',p=base,move=True,label='Fly_Torrent',folder='15_Atmosphere/Fly',shade=False,collide=False)
    a.static_mesh_component.set_cull_distance(520000.)
    s.actors['Fly_Exhaust'].static_mesh_component.set_material(0,load(MAT+'/MI_BlueHot'))
    for k,p,fov,yaw,z,roll in [('Flight',ZERO,30.,-.289,-.151,9.),('Outbound',(-69.,12.,4.),29.,-.287,-.139,5.),('Thrusters',(-32.,-11.,12.),31.87,-.273,-.156,3.),('Broadside',(10.,-22.,38.),32.,-.264,-.206,1.),('Power',(-30.,9.,-12.),31.3,-.301,-.126,4.)]:
        a=s.camera(k,add(base,p),add(add(base,p),(100,100*yaw,100*z)),fov,roll)
        a.camera_component.set_editor_property('aspect_ratio',2.)
        a.camera_component.set_editor_property('constrain_aspect_ratio',True)
        optical_stack(a,'Separation')

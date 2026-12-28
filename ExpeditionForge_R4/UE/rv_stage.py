"""Aft mooring, evacuation deck and pressure ferry in the teammate's ORB world."""
from journeyset import *
from rv_plan import *
LIB=GAME+'/BP_PS_Mast'
WRECK=GAME+'/BP_PS_Rescue'
FLIGHT=GAME+'/BP_PS_Interchange'
COMET=GAME+'/BP_PS_Impact'
PROJECTOR=GAME+'/BP_PS_ReliefPass'
def place(key,name,src,dst,fat=1.,tall=1.):
    # Place an authored X-axis module from its near flange to its far flange.
    x0,x1={'Umbilical':(837.,6018.),'Wing':(-21.,1983.),'Rim':(1093.,7273.)}[key]
    a=vector3(src);z=vector3(dst);axis=(z-a)*(1./math.dist(src,dst))
    r=u.MathLibrary.find_look_at_rotation(a,z)
    ratio=math.dist(src,dst)/(x1-x0)
    return tpl('ORB',key,xyz(a-axis*(x0*ratio)),(0.,r.pitch,r.yaw),(ratio,fat,tall),False,name)
def structure(s):
    x,y,z=CABLE
    # Respect the local offsets in the LFT meshes. The authored cable has a
    # 377.86 m, -127 m pivot. Align it with a pressure ferry, not the world.
    r=-22.861014;sc=1.062
    tpl('LFT','TransferCable',(x-sc*37786.1816,y+sc*12700.,-6260.),0.,(sc,sc,.863),False,'Tether_A')
    tpl('LFT','PressureFerry',(x,y,263.),r,1.446,False,'Lift07_OrbitalCabin')
    tpl('LFT','PressureFerry',(x,y,-23886.),r,1.272,False,'Lift07_Counterweight')
    # A separate rear track remains readable against the Earth limb.
    tpl('LFT','Suspension',(x+842.,y-1286.,-3264.),0.,(.281,.281,.779),False,'Tether_Guys')
    for sign in (-1,1):
        tpl('LFT','Ribbon',(x+sign*583.,y+sign*1389.,0.),r,(1.23,1.38,2.77),False,'Ribbon')
    tpl('ORB','Bearing',(x,y,-3422.),0.,(1.527,1.556,.928),False,'Ferry_Bottom')
    tpl('ORB','Bearing',(x,y,4115.),0.,(1.485,1.516,.871),False,'Ferry_Crown')
    block('LiftHull',(x,y,241.),(1686.,2582.,7402.))
    for n in range(3):
        m0=1+.25*n
        for v0 in (-1,1):
            tpl('LFT','Coupling',(x+v0*502.,y-30.,v0*(7647.+9324.*n)),0.,(.8*m0,.8*m0,.827),False,'Clamp')
    # Two beams meet the pressurized shaft on one side of the ring. No
    # collision proxy spans the EVA approach lane.
    place('Umbilical','GantryA',(-3266.,-491.,-471.),(2041.,-3000.,-839.),.734,.983)
    place('Umbilical','GantryB',(2072.,-3008.,-839.),(5703.,-4694.,-572.),.794,.916)
    place('Rim','Underchord',(-3071.,-787.,-1072.),(5703.,-4694.,-1438.),.352,.458)
    for pos,clr in [((x-1216.,y+631.,2170.),(.413,.684,1.)),((x-1123.,y+822.,-1481.),(1.,.592,.211)),((x+1375.,y+443.,1613.),(.316,.571,1.))]:
        pin('CounterRail',pos,clr,485.,1981.,44.)
    light('LiftSun',(x-2616.,y+1612.,2037.),(x,y,916.),(.584,.758,1.),4752.,881.,2236.,5009.)
def wreck(s):
    x,y,z=BAY
    # Detached lab. The live rescue position is *outside*, on the open
    # lifeboat deck. No collision solid covers its outboard approach.
    tpl('ORB','Dock',(x+766.,y+56.,z),(-8.,90.,6.),(1.17,1.26,1.21),False,'Maintenance_C_Damper')
    tpl('ORB','Interlock',(x+47.,y,z+38.),180.,1.192,False,'Maintenance_C_AirSeal')
    tpl('ORB','Collar',(x+26.,y,z-177.),180.,1.01,False,'Maintenance_C_Throat')
    tpl('LFT','Apron',(x-107.,y,z-198.),(0.,0.,90.),(.942,.47,.69),False,'LifeDeck')
    for j in (-1,1):
        tpl('ORB','Manifold0',(x+28.,y+197.*j,z-1.),180.,1.,False,'Tethers')
        tpl('LFT','Handrail',(x-237.,y+j*292.,z-104.),0.,(.74,.73,.721),False,'SafeRail')
        pin('Approach',(x-227.,y+j*209.,z+161.),(.069,.69,1.)if j<0 else (1.,.574,.175),41.,476.)
    block('DisabledEnd',(x+714.,y+66.,z),(1248.,521.,541.))
    block('MaintenanceDeck',(x-173.,y,z-142.),(674.,436.,52.))
    place('Rim','BurntEnd',(x+713.,y+100.,z-190.),(x+2133.,y+2396.,z-815.),.25,.421)
    place('Wing','TurnedArray',(x+799.,y+781.,z+248.),(x+2306.,y+3441.,z+1122.),1.25,1.)
    place('Wing','Sundered',(x+786.,y+656.,z-85.),(x+1024.,y+2588.,z-1031.),1.19,.98)
    place('Umbilical','FailedBridge_Lab',(x+661.,y-70.,z-141.),(x-116.,y-1118.,z-1010.),.889,.608)
    place('Umbilical','FailedBridge_Station',(2276.,2010.,-1133.),(3687.,2688.,-1020.),.775,.724)
    for i,(pos,rot0) in enumerate([((5936.,2312.,-1571.),(21.,12.,83.)),((4371.,2913.,-1501.),(13.,-61.,61.)),((7127.,1681.,-1734.),(31.,17.,147.))]):
        tpl('ORB','Warren',pos,rot0,.692,False,'Shear_'+str(i))
    light('RescueFace',(x-688.,y+156.,z+356.),(x-177.,y,z+21.),(.729,.843,1.),439.,461.,228.,1482.)
    pin('Distress',(x-495.,y-254.,z+33.),(1.,.381,.112),25.,691.)
    if AS.does_asset_exist(WRECK):
        unit0('Survivor',WRECK,RESCUE,180.)
def perimeter():
    for i in range(3):
        for side in (-1,1):
            p=list(CENTRE);size=[27596.]*3
            p[i]+=side*RANGE[i];size[i]=92.
            obj=block('RecoveryLimit',p,size)
            c=comp(obj);c.set_collision_profile_name('InvisibleWall')
def sortie(s):
    assets=[]
    for j,w in enumerate(WINGS):
        a=unit0('Strike_'+str(w.wave)+'_'+str(w.slot),RAIDER,w.berth,180.,
            Design=w.model,Squadron=w.wave,WingSlot=w.slot,InitialBearing=vector3(w.approach),TravelSpan=vector3(w.travel),
            StartDelay=w.delay,PathOffset=w.shift,AngularRate=w.speed,FullStrength=w.strength,
            Force=w.hit,WarningTime=w.lock,Period=w.period)
        assets.append(a)
    return assets
def exterior(s):
    perimeter();structure(s)
    # Rebuilds of the derived ORB level use the verified B4 frame too.
    import b4_berth
    b4_berth.fit()
    wreck(s);sortie(s)
    # A low cool fill brings out forward-facing details on the approaching
    # vessels. Do not wash out the hatch interior or replace the sun.
    key=s['Earthshine']
    illum=key.get_component_by_class(u.DirectionalLightComponent)
    log('Earthshine old '+str(get(illum,'intensity')))
    illum.set_mobility(u.ComponentMobility.MOVABLE)
    scene(key,xyz(key.get_actor_location()),(0.,32.,28.))
    illum.set_intensity(2.71)
    illum.set_light_color(u.LinearColor(.375,.609,.971,1.),False)
    illum.set_cast_shadows(False)
    bounce=actor(u.DirectionalLight,'Albedo',(400.,110.,101.),(0.,-29.,-21.),'11 | Beacons')
    x=bounce.get_component_by_class(u.DirectionalLightComponent)
    x.set_mobility(u.ComponentMobility.MOVABLE);x.set_intensity(1.344);x.set_cast_shadows(False)
    x.set_light_color(u.LinearColor(.784,.816,1.,1.),False)
    if AS.does_asset_exist(PROJECTOR):unit0('Cutter',PROJECTOR,(0.,0.,0.))
    if AS.does_asset_exist(LIB):unit0('Elimination',LIB,FLAGSHIP)
    if AS.does_asset_exist(FLIGHT):
        import ps_wing
        ps_wing.group()
    if AS.does_asset_exist(GAME+'/BP_PS_Bastion'):
        import ps_bastionplace
        ps_bastionplace.place()


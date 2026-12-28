"""Lighting, exterior geometry and collision for both operational spaces."""
from ps_stage import *
from sites import *
from sector import *
WARM=(1.,.593,.324);COOL=(.34,.704,1.)
def lamp_set(exterior):
    sky=actor(u.SkyLight,'Skylight',(30.,100.,100.),0.,'10 | Light')
    c=sky.get_component_by_class(u.SkyLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    props(c,source_type=u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP,cubemap=load('/Engine/MapTemplates/Sky/DaylightAmbientCubemap'))
    c.set_intensity(.98 if exterior else .50)
    c.set_light_color(C(.534,.728,1.,1.)if exterior else C(.71,.81,.862,1.))
    v=actor(u.PostProcessVolume,'Lens',(100.,200.,200.),0.,'10 | Light')
    cfg=props(u.PostProcessSettings(),override_auto_exposure_method=True,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,
        override_ambient_cubemap_intensity=True,ambient_cubemap_intensity=.81 if exterior else .62,ambient_cubemap=load('/Engine/MapTemplates/Sky/DaylightAmbientCubemap'),
        override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,
        override_auto_exposure_bias=True,auto_exposure_bias=.12 if exterior else .04,override_bloom_intensity=True,bloom_intensity=.21 if exterior else .145,
        override_film_toe=True,film_toe=.513,
        override_motion_blur_amount=True,motion_blur_amount=0.,override_vignette_intensity=True,vignette_intensity=.217,
        override_ambient_occlusion_intensity=True,ambient_occlusion_intensity=1.22,override_ambient_occlusion_radius=True,ambient_occlusion_radius=113.)
    props(v,unbound=True,settings=cfg)
    if exterior:
        key=actor(u.DirectionalLight,'Day',(310.,-120.,800.),(0.,-30.,36.),'10 | Light')
        lamp=key.get_component_by_class(u.DirectionalLightComponent)
        lamp.set_mobility(u.ComponentMobility.MOVABLE);lamp.set_intensity(6.32)
        lamp.set_light_color(C(1.,.926,.832,1.),False)
        props(lamp,dynamic_shadow_distance_movable_light=16100.,dynamic_shadow_cascades=4,shadow_bias=.43,light_source_angle=.814)
        # Blue reflected light is broad and shadowless, as from the planet below.
        rim=actor(u.DirectionalLight,'Earthshine',(210.,2000.,-1300.),(0.,34.,-69.),'10 | Light')
        lamp=rim.get_component_by_class(u.DirectionalLightComponent)
        lamp.set_mobility(u.ComponentMobility.MOVABLE);lamp.set_intensity(2.45);lamp.set_cast_shadows(False)
        lamp.set_light_color(C(.196,.424,.764,1.),False)
        fill=actor(u.DirectionalLight,'Array bounce',(112.,196.,434.),(0.,-13.,-25.),'10 | Light')
        lamp=fill.get_component_by_class(u.DirectionalLightComponent)
        lamp.set_mobility(u.ComponentMobility.MOVABLE);lamp.set_intensity(1.335);lamp.set_cast_shadows(False)
        lamp.set_light_color(C(.59,.756,1.,1.),False)
        for i,(x,y,z)in enumerate(LINKS):
            light('BeaconLight'+str(i),(x-110,y,z+144),(x,y,z-18),(.3,.829,1.),235.,222.,97.,542.)
    else:
        fog=actor(u.ExponentialHeightFog,'Haze',(100.,0.,20.),group='10 | Light')
        fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
        props(fc,fog_density=.046,fog_height_falloff=.24,fog_inscattering_luminance=C(.244,.321,.396,1.),start_distance=366.,fog_max_opacity=.37)
        for i,x in enumerate([40.,827.,1580.,2376.,3170.,3980.]):
            s=1. if i%2 else -1.
            light('Main_'+str(i),(x,-343.,766.),(x+171.,67.,0.),(.84,.92,1.),1110.,380.,204.,1244.,True)
            light('Bay_'+str(i),(x+165.,861.,515.),(x+132.,547.,111.),WARM,664.,498.,188.,941.)
            light('Cool_'+str(i),(x,-1037.,487.),(x-62.,-684.,152.),COOL,691.,356.,171.,977.)
            light('Crown_'+str(i),(x-37.,s*125.,285.),(x+158.,61.,892.),(.387,.648,1.),199.,352.,212.,1150.)
            light('Hatch_'+str(i),(x-52.,s*628.,224.),(x,s*1220.,423.),WARM if s>0 else COOL,348.,387.,200.,995.)
        light('Exit_03',(3800.,0.,373.),(4460.,50.,311.),(.212,.842,1.),971.,944.,378.,1217.)
        light('Arrival_01',(-40.,-221.,301.),(-546.,-40.,221.),(.667,.822,1.),451.,734.,400.,1088.)
        light('Fill_02',(-336.,146.,308.),(166.,54.,114.),(1.,.723,.45),294.,279.,306.,954.)
def p(name,loc,turn=0.,scale=1.,area='30 | Systems',far=False):
    item=art(name,loc,turn,scale,name+'_%04d'%len(A),area)
    if far:props(item.static_mesh_component,cast_shadow=False,cast_dynamic_shadow=False)
    return item
def obstacle(name,loc,size,angle=0.):
    out=block(name,loc,size)
    if angle:out.set_actor_rotation(R(roll=angle[0],pitch=angle[1],yaw=angle[2])if isinstance(angle,tuple)else R(yaw=angle),True)
    return out
def transfer():
    # Clear central tracking lane. The platform itself is mobile cover.
    for i in range(13):
        x=-400.+400.*i
        for j in range(6):
            y=(j-2.5)*418.
            p('Deck',(x,y,0.),180.*((i+j)%2),(1.,1.045,1.),'31 | Cargo floor')
            p('Truss',(x,y,245.),0.,(1.,1.045,1.),'32 | Ceiling')
            if i in (0,3,6,9,12):p('Rib',(x,y,244.),0.,(1.,1.045,1.),'32 | Ceiling')
        if 0<i<12:p('Rail',(x,0.,.12),area='33 | Track')
        for side in [-1,1]:
            p('Bulkhead',(x,1272.*side,0.),side*90.,(1.,1.,1.334),'34 | Walls')
            p('Conduit',(x,1189.*side,624.),180. if side==1 else 0.,1.,'35 | Services')
            if i in (0,3,6,9,12):
                p('Frame',(x,1178.*side,0.),0.,(1.,1.,1.39),'32 | Support')
                obstacle('Support_'+str(i)+'_'+str(side),(x,1197.*side,390.),(117.,201.,795.))
            elif i%2==0:
                tag='CallBaseCamp'if side==1 else 'CallLab'
                p(tag,(x,1211.*side,354.),90.*side,1.06,'37 | Signage')
    for s in [-1,1]:
        x=2000.+s*2600.
        for j in range(6):
            p('Bulkhead',(x,(j-2.5)*418.,0.),0. if s==1 else 180.,(1.,1.045,1.334),'34 | Walls')
        p('Aperture',(x,0.,0.),0. if s>0 else 180.,1.22,'37 | Airlock')
        p('CallBaseCamp',(x-112.*s,0.,797.),0. if s>0 else 180.,1.61,'37 | Signage')
        obstacle('Dome_'+str(s),(x-53.*s,0.,374.),(162.,738.,749.))
    for x,y,z in PADS:p('Locker',(x,y,0.),0.,(1.,1.,z/150.),'38 | Cover')
    for j,x in enumerate([-196.,495.,1480.,2326.,3261.,4020.]):
        for side in [-1,1]:
            y=side*(962. if j%2 else 976.)
            if j==2 and side<0:continue
            for i in range(2 if j%3 else 1):
                p('Locker',(x,y,i*149.),0.,1.,'38 | Cargo')
            obstacle('Bay_'+str(j)+'_'+str(side),(x,y,149. if j%3 else 75.),(220.,244.,298. if j%3 else 150.))
    for j,x in enumerate([0.,HOLD,FINISH+200.]):
        for side in [-1,1]:
            p('Pier',(x,side*684.,686.),0.,.63,'39 | Lift')
            p('Span',(x,side*329.,690.),90.,(.98,.72,.72),'39 | Lift')
        p('CallBaseCamp'if j!=1 else'CallLab',(x-48.,0.,627.),0.,1.298,'37 | Signage')
    for y in [-346.,346.]:
        x=FINISH+380.
        p('Pier',(x,y,75.),0.,.61,'39 | Lift')
        p('Span',(x,y,401.),(0,90.,0.),(.963,.88,.88),'39 | Lift')
        obstacle('Rise'+str(y),(x,y,339.),(96.,96.,678.))
    # Inset depot equipment from the team's previous review.
    for i,(model,x,y,z,angle)in enumerate([('Arm',4362.,857.,0.,180.),('Drone',-416.,717.,294.,0.),('Relay',-412.,-689.,139.,0.)]):
        ob=actor(cl('/Game/TWE/Robots/'+model+'/BP_RBT_'+model.upper()+'_01'),'Service_'+str(i),(x,y,z),angle,'42 | Maintenance')
        props(ob,PreviewSeconds=.57*i,PlaybackRate=.59);ob.set_actor_enable_collision(False)
        obstacle('Work'+str(i),(x,y,max(99.,z)),(212.,211.,360. if i==0 else 193.))

def orbital():
    p('Earth',(130000.,93000.,-275000.),(0.,-22.,31.),2880.,'11 | Orbit',True)
    p('Stars',(0.,0.,0.),0.,7850.,'11 | Orbit',True)
    # Modules are visually aligned to gameplay volumes. Sleeve and hatch details remain snag-free.
    for j,(loc,dims) in enumerate(HULL):
        x,y,z=dims;rot0=90. if y>x else 0.
        p('Hub',loc,rot0,(max(x,y)/637.,min(x,y)/412.,z/412.),'21 | Pressure vessels')
    def part(k,xyz,rot=0.,s=1.,section='23 | Outriggers',solid=True):
        bounds={'Hub':(625.,386.,386.),'Pier':(241.,241.,241.),'Wing':(634.,998.,34.),'Span':(610.,110.,100.),'Locker':(218.,236.,148.)}
        if isinstance(s,(float,int)):s=(s,s,s)
        p(k,xyz,rot,s,section,not solid)
        if solid:
            d=[a*b for a,b in zip(bounds[k],s)]
            if k=='Hub':barrel(k+str(len(A)),xyz,d,rot)
            else:obstacle(k+str(len(A)),(xyz[0],xyz[1],xyz[2]+(d[2]*.5 if k=='Locker'else 0.)),d,rot)
    def truss(xyz,axis,length,width=1.,solid=True):
        k='XYZ'.index(axis);r=[0.,90.,(0.,90.,0.)][k]
        count=max(1,round(length/607.))
        for i in range(count):
            pos=list(xyz);pos[k]+=(i-.5*(count-1))*length/count
            part('Span',tuple(pos),r,(length/count/597.,width,width),'24 | Truss',solid)
    # Docking ring behind the entry point, low sill leaves the first forward sight line open.
    part('Hub',(-711.,0.,77.),0.,(1.24,1.43,1.43))
    for i in [-1.,1.]:
        part('Pier',(-663.,470.*i,75.),0.,1.46)
        truss((-663.,1380.*i,77.),'Y',1560.,1.24)
        part('Hub',(-663.,2248.*i,77.),0.,(1.55,1.24,1.24))
        truss((-663.,2260.*i,947.),'Z',1440.,1.14)
        part('Pier',(-663.,2260.*i,1734.),0.,1.12)
        for z in [-1.,1.]:
            part('Wing',(-663.+z*664.,2283.*i,1720.),(0.,7.,90.),(1.4,1.29,1.))
    p('CallBaseCamp',(-292.,0.,40.),180.,.76,'25 | Hatches')
    # Struts and maintenance arrays define an unambiguous local horizon.
    truss((1100.,-1668.,158.),'Y',882.,.88)
    part('Pier',(1100.,-2112.,158.),0.,1.22)
    truss((1998.,-2112.,158.),'X',1560.,1.29)
    part('Hub',(3080.,-2112.,158.),0.,(1.26,1.31,1.29))
    for x in (1082.,3064.):
        truss((x,-2112.,885.),'Z',1370.,1.12)
        part('Pier',(x,-2112.,1666.),0.,1.08)
        for d in [-1,1]:
            part('Wing',(x+d*601.,-2114.,1666.),(14.,0.,90.),(1.84,1.06,1.),'26 | Solar collection')
        truss((x,-2112.,-615.),'Z',1229.,1.0)
        part('Pier',(x,-2112.,-1280.),0.,1.2)
        for d in [-1,1]:
            part('Wing',(x+d*635.,-2114.,-1284.),(9.,0.,90.),(1.91,1.09,1.),'26 | Solar collection')
    truss((1970.,629.,-710.),'Y',1060.,.89)
    part('Pier',(1970.,1207.,-710.),0.,1.09)
    truss((1970.,1734.,-710.),'Y',866.,.89)
    part('Hub',(1970.,2401.,-710.),0.,(1.83,1.39,1.39))
    truss((3046.,2401.,-710.),'X',1190.,1.43)
    part('Pier',(3749.,2401.,-710.),0.,1.57)
    truss((3749.,2401.,-50.),'Z',937.,.74)
    part('Hub',(3749.,2401.,584.),0.,(1.2,1.,1.))
    for d in [-1.,1.]:
        truss((3749.+d*1134.,2401.,584.),'X',1572.,.77)
        for t in [-1.,1.]:
            part('Wing',(3749.+d*1140.,2401.,584.+t*447.),(90.,0.,0.),(2.26,.82,1.),'26 | Solar collection')
    truss((3210.,234.,1368.),'Z',1032.,.87)
    part('Pier',(3210.,234.,1960.),0.,1.51)
    truss((3210.,-991.,1960.),'Y',2159.,1.09)
    truss((3210.,-2112.,1836.),'Z',294.,1.06)
    truss((5002.,-804.,-81.),'X',828.,1.02)
    part('Hub',(5540.,-804.,-81.),90.,(1.58,1.38,1.38))
    truss((5540.,-804.,577.),'Z',1240.,1.23)
    part('Pier',(5540.,-804.,1272.),0.,1.47)
    truss((5540.,127.,1272.),'Y',1715.,1.13)
    part('Hub',(5540.,1170.,1272.),90.,(1.1,1.05,1.05))
    # Stand-off signs and a cable chase directly behind each interactive aperture.
    for i,(x,y,z) in enumerate(LINKS):
        p(['CallNorth','CallDark','CallBright'][i],(x+43.,y,z+141.),0.,.8,'25 | Hatches')
        truss((x+91.,y,z+22.),'Z',276.,.68)
        if i==0:
            truss((x+91.,y+243.,z),'Y',443.,.5)
            truss((x+91.,y+498.,z-707.),'Z',1442.,.56)
            truss((x+390.,y+498.,z-1220.),'X',665.,.62)
        elif i==1:
            truss((x+91.,y,z-160.),'Z',276.,.52)
            truss((x-255.,y,z-304.),'X',744.,.5)
        else:
            truss((x+779.,y,z),'X',1378.,.64)
            truss((x+1484.,y,z+313.),'Z',652.,.73)
    # Distant neighbour station beyond the volume. Interrupt only a small part of the limb.
    for offset in (0.,15280.):
        sx,sy,sz=(12300.+offset,-5160.+offset*1.33,930.+offset*.135)
        part('Hub',(sx,sy,sz),0.,(4.,2.4,2.4),'27 | Distant habitat',False)
        for dy in [-1.,1.]:
            truss((sx,sy+dy*1630.,sz),'Y',2820.,1.39,False)
            part('Hub',(sx,sy+dy*3190.,sz),90.,(1.4,1.5,1.5),'27 | Distant habitat',False)
            for n in [-1.,1.]:
                for j in [0,1]:
                    part('Wing',(sx+j*88.,sy+dy*(3020.+j*1149.),sz+n*1370.),(0.,75.,0.),(4.,1.,1.),'27 | Distant habitat',False)
def build(space):
    if space:orbital()
    else:transfer()
    lamp_set(space)



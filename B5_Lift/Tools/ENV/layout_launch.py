"""Inertial frames attached to the launch port and to the moving elevator."""
from ue_levels import *
from layout_wheel import light_group,area
def layout_launch(s):
    dock=s.actors['District']
    for x in s.data['LFT-02']['instances']:
        if x.get('zone')!='Launch':continue
        parent=s.actors[x['parent']] if x['parent'] else dock
        a=s.part('LFT-02',x['key'],p=x['p'],q=x['q'],scale=x['s'],move=True,label=x['label'],
                 folder='54_Valley/Boarding',parent=parent,shade=x.get('shade',True),collide=False)
        c=a.static_mesh_component
        c.set_cull_distance(97900.)
    # The heads carry the warm spill with them as they withdraw.
    for sign,side in ((1,'L'),(-1,'R')):
        a=s.actors['FeedHead_'+side]
        s.lamp('Watch_'+side,(-1.27,.58*sign,.521),(1.,.211,.057),76.,3.81,soft=.31,parent=a)
        s.lamp('Clutch_'+side,(5.674,3.731*sign,3.751),(.72,.849,1.),822.,8.374,
               (7.926,3.549*sign,.916),47.,.401,False,parent=dock)
    s.lamp('QuayFill',(7.871,-1.173,3.233),(1.,.626,.363),1329.,14.23,(11.74,-.43,.58),
           57.,.617,False,parent=dock)
    s.camera('Board',(4.141,.741,1.811),(11.946,.481,1.136),86.)
    s.camera('ReleaseL',(5.217,1.892,1.622),(7.649,2.54,1.351),67.)
    s.camera('Yard',(-18.253,-28.31,11.601),(5.341,1.076,6.83),62.)

def band(s):
    for j in (-5,0,5):
        leader=s.actors[f'Mag_1_{j}']
        for sign in (-1,1):
            for k in range(j-2,j+3):
                actor=s.actors[f'Mag_{sign}_{k}']
                if actor!=leader:set_parent(actor,leader,False)

def upper(s):
    for x in s.data['LFT-02']['instances']:
        zone=x.get('zone')
        if zone not in ('Track','Transit','Strand','Vehicle','Landing'):continue
        parent=s.actors[x['parent']] if x['parent'] else None
        a=s.part('LFT-02',x['key'],p=x['p'],q=x['q'],scale=x['s'],move=zone!='Strand',label=x['label'],
                 folder='55_Transfer/'+zone,parent=parent,shade=x.get('shade',True),collide=zone=='Landing')
        c=a.static_mesh_component
        if zone=='Landing':continue
        c.set_editor_property('lighting_channels',light_group(1))
        if zone in ('Transit','Vehicle'):c.set_cull_distance(351400.)
    for j,x in enumerate((-5.97,-8.27,-10.43,-11.859)):
        s.lamp('ReceivingBay_'+str(j),(x,.117,3.174),(.547,.796,1.),73.+j*12.,5.01,
               (x-.416,-.033,.634),58.,.337,j==1,parent=s.actors['Airlock'])
    for d in (-1,1):
        s.lamp('Relock_'+str(d),(-5.516,d*1.281,1.701),(.293,.903,.826),9.,2.91,soft=.237,parent=s.actors['Airlock'])
    for sign,side in ((1,'L'),(-1,'R')):
        for key,p,rgb,rad in (('Guide',(-1.86,-.91*sign,.611),(1.,.357,.141),4.571),('Ready',(-1.54,-.827*sign,.24),(.216,.891,1.),3.872)):
            lamp=s.lamp('Dock'+key+side,p,rgb,0.,rad,soft=.274,parent=s.actors['Capture_'+side])
            lamp.get_component_by_class(u.PointLightComponent).set_editor_property('lighting_channels',light_group(1))
    area('PlanetFill',ZERO,(-.317,.438,-.459),.184,(.31,.623,1.),1,False)
    s.camera('Fleet',(4.17,.261,2.313),(427.,69.,19.36),73.)
    s.camera('Shuttle',(31.71,-21.7,-12.417),(86.,-19.02,1.13),39.)
    s.camera('Hoist',(1.741,-3.941,2.339),(86.,-19.02,1.873),87.)

def orbital_shadow():
    # A distant reflector throws the edge of the upper terminal's shadow
    # across the collector. Project in the lamp's plane, in metres. The wheel
    # rotates underneath this shadow, which stays with the transfer frame.
    from ue_flight import param
    s=Shader('OrbitalOcclusion',unlit=True)
    s.a.set_editor_property('material_domain',u.MaterialDomain.MD_LIGHT_FUNCTION)
    p=s.node('WorldPosition')
    coverage=s.calc("""
float3 centre=float3(East,North,4318.-Up);
float3 p=Location.xyz*.01-centre;
float3 light=normalize(float3(-.361,.858,.361));
float3 normal=normalize(float3(.104,-.377,1.));
float3 a=normalize(normal-light*dot(normal,light));
float3 h=normalize(cross(light,a));
float x=dot(p,h);
float z=dot(p,a);
float cut=51.-119.*smoothstep(35.264,40.94,T);
float limb=z-cut+.000316*x*x;
float reflector=smoothstep(-24.,21.,limb);
float rib=1.-.80*(1.-smoothstep(5.,13.,abs(limb-53.)));
float mask=1.-.774*(1.-smoothstep(7.,16.,abs(.376*z+x+159.)));
float response=.022+.978*reflector*rib*mask;
return response.xxx;
""",dict(Location=p,East=param(s,'WheelX'),North=param(s,'WheelY'),Up=param(s,'Glide'),T=param(s,'Seconds')),
        3,(-531,31),'Upper terminal / collector shadow and penumbra')
    s.output(coverage,'EMISSIVE_COLOR')
    return s.finish()

def distant(s):
    # Geometric match to the ORB wheel with its actual two bearings. Compress
    # the orbital distance for a legible silhouette from the inside of B4.
    from lift_path import crossing
    # Use local instances for the underexposed side of the wheel. The
    # separate ORB level uses these same meshes in a different light.
    dressing={}
    for key,mesh in s.data['ORB-02']['meshes'].items():
        dressing[key]={i:'Lift'+m for i,m in enumerate(mesh['slots'])
            if m in ('Cells','SunGlass','Ivory','FrostWhite','BrightAlloy','ArcWindow','AirWindow')}
    for x in s.data['ORB-02']['instances']:
        if x.get('zone')!='Wheel':continue
        # Close approach exposes the outriggers, shield seams and both arrays.
        root=x['parent'] is None
        parent=s.actors['HighClamps'] if root else s.actors['Link_'+x['parent']]
        p=crossing(0.) if root else x['p']
        size=(6.423,)*3 if root else x['s']
        q=IDENT if root else x['q']
        a=s.part('ORB-02',x['key'],p=p,q=q,scale=size,move=True,label='Link_'+x['label'],
                 folder='55_Transfer/Station',parent=parent,shade=True,collide=False,material=dressing[x['key']])
        if root:a.root_component.set_relative_rotation(ROTS(pitch=58.47,yaw=-22.6,roll=-13.9),False,True)
        c=a.static_mesh_component
        c.set_editor_property('lighting_channels',light_group(2))
    # Unreal Y is opposite the modelling coordinates. The sun is the
    # bright disk seen past the ring, about 20 degrees off the tether.
    sun=area('HighSun',ZERO,(.951,-.344,.007),29.4,(1.,.839,.643),2,True,.529)
    key=sun.get_component_by_class(u.DirectionalLightComponent)
    key.set_editor_properties(dict(dynamic_shadow_distance_movable_light=364000.,
        shadow_bias=.196,shadow_slope_bias=.266,shadow_amount=1.))
    area('HighBounce',ZERO,(-.771,.418,-.47),2.385,(.317,.574,1.),2,True,2.73)
    reflector=area('HighGlint',ZERO,(-.361,-.858,.361),11.823,(1.,.837,.662),2,True,.649)
    lamp=reflector.get_component_by_class(u.DirectionalLightComponent)
    lamp.set_light_function_material(orbital_shadow())
    lamp.set_light_function_fade_distance(504000.)
    lamp.set_editor_properties(dict(dynamic_shadow_distance_movable_light=328000.,
        shadow_bias=.192,shadow_slope_bias=.25,shadow_amount=1.))
    s.camera('Sightline',(3.916,.214,1.916),(3914.,125.,52.),48.)

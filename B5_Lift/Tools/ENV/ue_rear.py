"""Cabin blind spot display. Uses a serialized SceneCapture2D, no gameplay tick."""
from ue_assets import *
RT_FOLDER=ASSETS+'/ICE'
RT_NAME='RT_ICE_Rear'
def target():
    rt=load(RT_FOLDER+'/'+RT_NAME)
    if rt:return rt
    rt=make(RT_NAME,RT_FOLDER,u.TextureRenderTarget2D,u.TextureRenderTargetFactoryNew)
    rt.set_editor_properties(dict(size_x=640,size_y=360,render_target_format=u.TextureRenderTargetFormat.RTF_RGBA16F,
                                  auto_generate_mips=False,clear_color=color((.004,.007,.011))))
    return save(rt)
def blindspot():
    s=Shader('Blindspot',unlit=True)
    coord=s.node('TextureCoordinate',(-1570,-211))
    mirrored=s.calc("return float2(1.-ST.x,ST.y);",dict(ST=coord),2,(-1310,-257),'Rear view')
    from ue_fx import sample
    signal=sample(s,target(),mirrored,'Camera','LINEAR_COLOR',(-1010,-219))
    gain=s.f('Gain',1.28)
    s.output(s.calc("""
float3 raw=max(.0,Feed*Gain);
float y=dot(raw,float3(.2126,.7152,.0722));
float3 c=lerp(y.xxx,raw,.637)*float3(.854,1.009,1.049);
float v=dot(st-.5,st-.5);
float f=1.-.62*v;
return (.0037+f*(c/(1.+c*.46)))*float3(.961,1.,1.029);
""",dict(Feed=signal,st=coord,Gain=gain),3,(-507,16),'Bonded industrial LCD'),'EMISSIVE_COLOR')
    return s.finish()
def mount(s,root):
    from ue_levels import spawn,aim,set_parent
    p=(-6.416,-3.322,2.887)
    t=(-8.633,-3.808,1.394)
    a=spawn(u.SceneCapture2D,'ICE_RearMonitor','30_Hauler/Monitor',p,aim(p,t),('ICE-02','ENV_Mirror','Axle_06_R'))
    c=a.get_component_by_class(u.SceneCaptureComponent2D)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    # Live even on standstill. At startup static streaming may not yet have resolved the road.
    c.set_editor_properties(dict(texture_target=target(),fov_angle=91.,capture_source=u.SceneCaptureSource.SCS_SCENE_COLOR_HDR,
                                 capture_every_frame=True,capture_on_movement=True,
                                 always_persist_rendering_state=True,lod_distance_factor=1.6,max_view_distance_override=4900.))
    flags=[]
    for key in ('DynamicShadows','MotionBlur','DepthOfField','ScreenSpaceReflections','VolumetricFog','AmbientOcclusion',
                'LumenGlobalIllumination','LumenReflections','Bloom','LensFlares','TemporalAA'):
        flag=u.EngineShowFlagsSetting()
        flag.set_editor_properties(dict(show_flag_name=key,enabled=False))
        flags.append(flag)
    c.set_editor_property('show_flag_settings',flags)
    a.set_actor_enable_collision(False)
    set_parent(a,root)
    s.camera('Reverse',(9.572,.601,4.718),(9.989,.311,4.679),61,parent=root)
    s.camera('Sensor',p,t,91,parent=root)

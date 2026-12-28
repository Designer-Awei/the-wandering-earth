"""Environment assembly in UE. Coordinates match Blender, distances in m.
Utility shots are composition references. Gameplay and the production camera remain separate.
"""
from ue_assets import *
from math import sin,cos,radians,degrees,pi
LEVEL='/Game/TWE/Maps/Levels/'
ZERO=(0.,0.,0.)
ONE=(1.,1.,1.)
IDENT=(1.,0.,0.,0.)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
S=u.EditorLoadingAndSavingUtils
ROTS=u.Rotator
def aim(p,t): return u.MathLibrary.find_look_at_rotation(vec(p),vec(t))
def group(a,name,folder,tags=()):
    a.set_actor_label(name)
    a.set_folder_path(folder)
    a.set_editor_property('tags',list(tags))
    return a
def spawn(cls,name,folder,p=ZERO,r=None,tags=()):
    a=A.spawn_actor_from_class(cls,vec(p),r or ROTS())
    if a is None: raise RuntimeError('Could not spawn '+name)
    return group(a,name,folder,tags)
def set_parent(a,parent,local=True):
    mode=u.AttachmentRule.KEEP_RELATIVE if local else u.AttachmentRule.KEEP_WORLD
    if not a.attach_to_actor(parent,'',mode,mode,mode,False):raise RuntimeError('Parent of '+a.get_actor_label())
# Only the environment handoff views are real level actors. Detailed
# inspection viewpoints are reconstructible from Data/L_<name>.views.json.
HANDOFF={
    'ICE':('Driver','Follow','Tail','High','Frontier','ServiceLane'),
    'LFT':('Palm','Window','Ready','Departure','Wedge'),
    'ORB':('Spawn','RailRight','Shoulder','Coreward','HUD'),
    'COR':('Brake','Watch','Cylinder','PolarRim','LowOrbit')
}
def view_actor(key,p,t,fov=75.,roll=0.,parent=None):
    r=aim(p,t);r.roll=roll
    c=spawn(u.CameraActor,'View_'+key,'90_RELIEF/Views',p,r,('ENV_View',key))
    c.camera_component.set_field_of_view(float(fov))
    c.camera_component.set_editor_property('constrain_aspect_ratio',False)
    if parent is not None:set_parent(c,parent)
    return c
class Scene:
    def __init__(self,name,records):
        self.name=name;self.data=records;self.actors={};self.meshes={}
        self.world=S.new_blank_map(False)
        self.views={};self.n=0
    def part(self,code,key,p=ZERO,yaw=0,scale=ONE,parent=None,move=False,label=None,folder=None,q=None,shade=True,collide=True,material=None):
        self.n+=1
        d=self.data[code]['meshes'][key]
        name=label or f'{code}_{key}_{self.n:03d}'
        if name in self.actors:raise ValueError('Duplicate actor '+name)
        if d['name'] not in self.meshes:
            self.meshes[d['name']]=load(mesh_path(self.data[code],d))
        mesh=self.meshes[d['name']]
        if not mesh:raise ValueError('Missing '+d['name'])
        r=orient(q) if q else ROTS(yaw=-yaw)
        a=spawn(u.StaticMeshActor,name,folder or '20_Environment/'+code,p,r,(code,key,name))
        self.actors[name]=a
        c=a.static_mesh_component
        c.set_mobility(u.ComponentMobility.MOVABLE if move else u.ComponentMobility.STATIC)
        c.set_static_mesh(mesh)
        if not shade: c.set_cast_shadow(False)
        if material:
            for idx,mat in material.items(): c.set_material(idx,load(MAT+'/MI_'+mat))
        if d['collision']=='none' or not collide:
            c.set_collision_profile_name('NoCollision')
            a.set_actor_enable_collision(False)
        else: c.set_collision_profile_name('BlockAll')
        a.set_actor_scale3d(u.Vector(*scale))
        if parent is not None: set_parent(a,parent)
        return a
    def asset(self,code,prefix='',parent=None,folder=None,**kw):
        out={}
        instances=self.data[code]['instances']
        for x in instances:
            if x.get('sample'):continue
            actor_parent=out[x['parent']] if x['parent'] else parent
            params=dict(p=x['p'],q=x['q'],scale=x['s'],move=x['movable'],shade=x.get('shade',True),collide=x.get('collide',True))
            if 'yaw' in kw:params.pop('q')
            if not x['parent']:params.update(kw)
            if parent is not None and parent.root_component.mobility==u.ComponentMobility.MOVABLE:params['move']=True
            a=self.part(code,x['key'],label=prefix+x['label'],folder=folder,parent=actor_parent,**params)
            out[x['label']]=a
        return out
    def camera(self,key,p,t,fov=75,roll=0,parent=None):
        if key in self.views:raise ValueError('Duplicate view '+key)
        self.views[key]=dict(p=p,t=t,fov=fov,roll=roll)
        if parent is not None:self.views[key]['parent']=parent.get_actor_label()
        if key in HANDOFF[self.name] or (self.name=='ORB' and os.getenv('TWE_STUDIES')=='1'):
            return view_actor(key,p,t,fov,roll,parent)
        return None
    def start(self,p,t,objective,reveal,eye=None,look=None):
        self.points=dict(Start=p,Objective=objective,Reveal=reveal,Reset=p)
        for key,pt in self.points.items():
            n=self.name+'_'+key
            spawn(u.TargetPoint,n,'00_Handoff',pt,aim(p,t),(n,'ENV_Anchor'))
        # The default pawn starts at eye height. Start/Reset retain the gameplay datum.
        self.spawn=spawn(u.PlayerStart,'PlayerStart_'+self.name,'00_Handoff',eye or p,aim(eye or p,look or t),(self.name,'ENV_Spawn'))
    def post(self,ev=0,bloom=.28,vignette=.3,sat=.96):
        a=spawn(u.PostProcessVolume,'PP_'+self.name,'10_Light')
        a.set_editor_property('unbound',True)
        opts=dict(auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,auto_exposure_apply_physical_camera_exposure=False,
                  auto_exposure_bias=ev,bloom_intensity=bloom,bloom_threshold=.82,vignette_intensity=vignette,
                  motion_blur_amount=.08,chromatic_aberration_start_offset=.78,color_saturation=u.Vector4(1,1,1,sat),sharpen=0.)
        pp=a.get_editor_property('settings')
        for k,v in opts.items():
            if not hasattr(pp,'override_'+k):continue
            pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,v)
        a.set_editor_property('settings',pp)
        return a
    def sun(self,rotation=(-33,131,0),strength=4.,rgb=(1,.91,.77),angle=1.5):
        pitch,yaw,roll=rotation
        a=spawn(u.DirectionalLight,'Key_'+self.name,'10_Light',(0,0,18),ROTS(pitch=pitch,yaw=yaw,roll=roll))
        c=a.get_component_by_class(u.DirectionalLightComponent)
        c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_intensity(strength);c.set_light_color(color(rgb))
        c.set_editor_property('light_source_angle',angle)
        return a
    def sky(self,value=.73,rgb=(1.,1.,1.),live=False):
        a=spawn(u.SkyLight,'Sky_'+self.name,'10_Light',(0,0,10))
        c=a.get_component_by_class(u.SkyLightComponent)
        c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_intensity(value);c.set_light_color(color(rgb))
        c.set_editor_property('real_time_capture',live)
        c.set_editor_property('lower_hemisphere_is_black',False)
        c.set_editor_property('sky_distance_threshold',48000.)
        return a
    def fog(self,density=.02,rgb=(.41,.55,.69),height=-3,falloff=.16,vol=.32,distance=150.,cutoff=0.):
        a=spawn(u.ExponentialHeightFog,'Air_'+self.name,'10_Light',(0,0,height))
        c=a.get_component_by_class(u.ExponentialHeightFogComponent)
        c.set_fog_density(density);c.set_fog_inscattering_color(color(rgb))
        c.set_fog_height_falloff(falloff)
        c.set_volumetric_fog(vol>0)
        c.set_volumetric_fog_extinction_scale(vol)
        c.set_volumetric_fog_distance(100*distance)
        if cutoff:c.set_fog_cutoff_distance(100*cutoff)
        return a
    def lamp(self,label,p,rgb,lumens,radius,aim_at=None,cone=32.,soft=.08,shadow=False,parent=None,scatter=.5):
        cls=u.SpotLight if aim_at else u.PointLight
        a=spawn(cls,label,'10_Light/Practical',p,aim(p,aim_at) if aim_at else ROTS())
        c=a.get_component_by_class(u.PointLightComponent)
        c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_editor_property('intensity_units',u.LightUnits.LUMENS)
        c.set_intensity(float(lumens));c.set_light_color(color(rgb))
        c.set_attenuation_radius(radius*100)
        c.set_source_radius(soft*100)
        c.set_cast_shadows(shadow)
        c.set_volumetric_scattering_intensity(scatter)
        if aim_at:
            c.set_outer_cone_angle(cone);c.set_inner_cone_angle(.52*cone)
        if parent: set_parent(a,parent)
        return a
    def ready(self):
        n='L_'+self.name
        A.set_selected_level_actors([])
        viewport=u.get_editor_subsystem(u.UnrealEditorSubsystem)
        viewport.set_level_viewport_camera_info(self.spawn.get_actor_location(),self.spawn.get_actor_rotation())
        if not S.save_map(self.world,LEVEL+n): raise RuntimeError('Map save failed '+n)
        if self.name=='LFT':
            from ue_flight import connect
            connect()
        stamp=dict(name=n,views=self.views,count=len(A.get_all_level_actors()))
        (CACHE/(n+'.json')).write_text(json.dumps(stamp,indent=1))
        (DATA/(n+'.views.json')).write_text(json.dumps(self.views,indent=1)+'\n',encoding='utf8')
        u.log('TWE_MAP_OK %s (%s actors)'%(n,stamp['count']))
def hauler(s):
    truck=s.asset('ICE-01',folder='30_Hauler/Drive')
    root=truck['Backbone']
    cab=s.asset('ICE-02',parent=root,folder='30_Hauler/Cabin')
    for i in (1,-1):
        s.lamp('Head_'+str(i),(11.12,i*2,2.312),(1,.846,.539),667,52,(26,i*2.42,0),23,.14,parent=root,scatter=.85)
    s.lamp('Dash',(9.076,1.04,4.612),(.978,.618,.318),6.1,1.47,soft=.17,parent=root)
    for i in (-1,1):
        s.lamp('Stop_'+str(i),(-11.29,i*2.116,1.88),(1.,.074,.009),32.,5.73,soft=.211,parent=root,scatter=2.75)
        for j,x in enumerate((6.19,-.28,-7.318)):
            s.lamp('Lo_'+str(i)+'_'+str(j),(x,i*3.275,3.089),(1,.527,.191),8.9,3.68,(x,i*3.119,0.),53,.146,parent=root,scatter=.25)
    s.lamp('MapLight',(9.217,.234,5.051),(.392,.713,1.),4.3,1.797,soft=.314,parent=root,scatter=.0)
    s.camera('Cockpit',(8.85,1.04,4.72),(10.8,.821,4.212),101,parent=root)
    s.camera('Axle',(12.6,5.37,1.236),(7.61,2.448,1.64),57)
    s.camera('Overview',(26.2,22.5,9.26),(1.12,0,3.196),50)
    return root
def build(level,data):
    if level not in ('ICE','COR','LFT','ORB'):raise ValueError(level)
    path=LEVEL+'L_'+level
    if E.does_asset_exist(path) and os.getenv('TWE_REPLACE')!='1':
        raise RuntimeError('Existing map. Back up edits, set TWE_REPLACE=1 on your own local build to replace '+path)
    s=Scene(level,data)
    if level=='ICE' and 'ICE-03' not in data:
        hauler(s)
        s.post(); s.sun();s.fog(.03)
        s.asset('SH-04',p=(-12,1,0),folder='40_SH')
        floor=spawn(u.StaticMeshActor,'ScaleStage','20_Environment',(0,0,-.51))
        floor.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube.Cube'))
        floor.static_mesh_component.set_material(0,load(MAT+'/MI_Polar'))
        floor.set_actor_scale3d(u.Vector(120,120,1))
        s.start((26,22,9),(1,0,3),(0,0,0),(0,0,1))
    else:
        __import__('layout_'+level.lower()).layout(s)
    s.ready()

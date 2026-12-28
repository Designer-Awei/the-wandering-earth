"""Sampled camera and prop transforms for review footage. Never saved into the levels."""
from ue_levels import *
from math import sqrt,exp
def mix(a,b,t):
    if isinstance(a,(list,tuple)):return tuple(mix(x,y,t) for x,y in zip(a,b))
    return a+(b-a)*t
def fade(a,b,t):
    s=max(0.,min(1.,(t-a)/(b-a)))
    return s*s*(3.-2.*s)
def plus(a,b):return tuple(x+y for x,y in zip(a,b))
def blender(p):return (p.x*.01,-p.y*.01,p.z*.01)
def asrot(rotation):return ROTS(pitch=rotation[0],yaw=rotation[1],roll=rotation[2])
def copy_rot(r):return (r.pitch,r.yaw,r.roll)
def camera_tuple(a,b,fov,roll=0.):return (a,b,fov,roll)
def line(a,b,t):return mix(a,b,t)
def curve(a,b,c,t):return mix(mix(a,b,t),mix(b,c,t),t)
def timing(t,weight=.51):return mix(t,fade(.0,1.,t),weight)
class Rig:
    def __init__(self,scene):
        self.scene=scene
        self.actors={a.get_actor_label():a for a in A.get_all_level_actors()}
        self.p={};self.r={};self.scale={};self.dyn={}
        self.camera=None
        path=DATA/('L_'+scene+'.views.json')
        cache=CACHE/('L_'+scene+'.json')
        self.views=json.loads(path.read_text(encoding='utf8')) if path.exists() else json.loads(cache.read_text())['views'] if cache.exists() else {}
        for name,a in self.actors.items():
            c=a.root_component
            if not c:continue
            self.p[name]=blender(c.get_editor_property('relative_location'))
            self.r[name]=copy_rot(c.get_editor_property('relative_rotation'))
            sc=c.get_editor_property('relative_scale3d')
            self.scale[name]=(sc.x,sc.y,sc.z)
    def view(self,key):
        if key not in self.views:raise KeyError('Missing generated camera '+key+'. Rebuild the local map or restore the view list.')
        x=self.views[key]
        return camera_tuple(x['p'],x['t'],x['fov'],x['roll'])
    def dynamic(self,names):
        names=set(names)
        for name,a in self.actors.items():
            if not isinstance(a,u.StaticMeshActor):continue
            c=a.static_mesh_component
            for i,mat in enumerate(c.get_materials()):
                if not mat:continue
                key=mat.get_name().removeprefix('MI_')
                if key not in names:continue
                inst=c.create_dynamic_material_instance(i,mat)
                if not inst:raise ValueError('Dynamic material '+key)
                self.dyn.setdefault(key,[]).append((name,inst))
    def scalar(self,material,key,value,name=None):
        matches=self.dyn.get(material,())
        if not matches:raise KeyError(material)
        count=0
        for label,mi in matches:
            if name is None or name==label:
                mi.set_scalar_parameter_value(key,float(value));count+=1
        if count==0:raise KeyError((material,name))
    def clock(self,seconds):
        for matches in self.dyn.values():
            for label,mi in matches:mi.set_scalar_parameter_value('CaptureTime',float(seconds))
    def cam(self,name,pt):
        eye,target,fov,roll=pt
        a=self.actors['View_'+name]
        r=aim(eye,target);r.roll=roll
        if not a.set_actor_location_and_rotation(vec(eye),r,False,True):
            diff=blender(a.get_actor_location())
            if max(abs(x-y) for x,y in zip(eye,diff))>.002:raise ValueError('Camera immovable '+name)
        a.camera_component.set_field_of_view(float(fov))
        a.camera_component.set_editor_property('constrain_aspect_ratio',False)
        a.camera_component.set_editor_property('aspect_ratio',16./9.)
        self.camera=a
    def adjust(self,name,position=ZERO,target=ZERO,dfov=0.,droll=0.):
        p,q,f,roll=self.view(name)
        self.cam(name,(plus(p,position),plus(q,target),f+dfov,roll+droll))
    def relative(self,name,p=None,r=None,scale=None):
        if name not in self.actors:raise ValueError('Missing actor '+name)
        c=self.actors[name].root_component
        if p is not None:c.set_relative_location(vec(p),False,True)
        if r is not None:c.set_relative_rotation(asrot(r),False,True)
        if scale is not None:c.set_relative_scale3d(u.Vector(*scale))
    def delta(self,name,dp=None,dr=None):
        self.relative(name,plus(self.p[name],dp) if dp else None,plus(self.r[name],dr) if dr else None)
    def light(self,name,intensity):
        c=self.actors[name].get_component_by_class(u.LightComponent)
        if not c:raise KeyError(name)
        c.set_intensity(float(intensity))
    def pose(self,take,t):
        driver=__import__('film_'+self.scene.lower())
        driver.pose(self,take,t)
        self.clock(2.19123+t*5.)
        if self.camera is None:raise RuntimeError('No camera in '+take)
    def materials(self,take):
        driver=__import__('film_'+self.scene.lower())
        self.dynamic(driver.materials(take))

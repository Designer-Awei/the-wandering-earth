"""Runtime sets built from the team deliveries. Never save the source worlds."""
from sector import *
from ps_helpers import WALK,HATCH,LOOK
from ps_survey import loadscene
from ps_stage import block,art,actor,light
from functools import lru_cache
@lru_cache(None)
def path(k,suffix):
    found=list((E/'Content/TWE/Environment'/k).rglob('SM_'+k+'_*_'+suffix+'.uasset'))
    assert len(found)==1,(k,suffix,found)
    return '/Game/'+found[0].relative_to(E/'Content').with_suffix('').as_posix()
def pose(a,p=None):
    r=a.get_actor_rotation()
    return xyz(a.get_actor_location()),(r.roll,r.pitch,r.yaw)
def comp(a):return a.static_mesh_component
def scale3(s):return (s,s,s)if isinstance(s,(float,int))else s
def unit0(name,x,p,r=0.,**kw):
    obj=actor(cl(x),name,p,r,'02 | Mission')
    for key,v in kw.items():obj.set_editor_property(key,v)
    return obj
def marker(k,p,angle=0.,**kw):
    x,y,z=p
    # Suspension across the team's ceiling ribs. The cart's underside locates the camera.
    roof=float(kw.pop('Roof',431.))
    art('Conduit',(x,y,z+17.12),angle+90.,(.688,.666,.317),k+'_Rail')
    h=roof-z-25.
    if h>5.:
        for s in (-1.,1.):art('Conduit',(x,y+s*102.,roof-.5*h),(0.,90.,0.),(h/398.,.431,.346),k+'_Post')
    return unit0(k,LOOK,p,angle,**kw)
def module(name,mesh,p,r=0.,s=1.,solid=False,group='20 | Structure'):
    a=actor(u.StaticMeshActor,name,p,r,group)
    if isinstance(mesh,str):mesh=load(mesh)
    c=comp(a);c.set_static_mesh(mesh)
    if solid:c.set_collision_profile_name('BlockAll')
    else:nocollide(c)
    a.set_actor_scale3d(vector3(scale3(s)))
    return a
def tpl(k,id0,p,r=0.,s=1.,solid=False,label=None):
    return module(label or k+'_'+id0,path(k,id0),p,r,s,solid,'24 | Transit hardware')
def stock(n,x,y,s=.815,z=0.,yaw=0.,solid=True):
    v=scale3(s);o=art('Locker',(x,y,z),yaw,v,n,'30 | Cargo')
    if solid:
        a=block(n+'_C',(x,y,z+74.*v[2]),(214*v[0],237*v[1],149.*v[2]))
        scene(a,(x,y,z+74.*v[2]),(0.,0.,yaw))
    return o
def pin(name,p,colour=(1.,.54,.18),power=9.,range0=380.,size=14.,shadow=False):
    a=actor(u.PointLight,name,p,group='11 | Beacons')
    c=a.get_component_by_class(u.PointLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_light_color(u.LinearColor(*colour,1.),False)
    props(c,intensity_units=u.LightUnits.CANDELAS,source_radius=size,attenuation_radius=range0)
    c.set_intensity(power);c.set_cast_shadows(shadow);return a
def offset(a,p):
    return [x+y for x,y in zip(xyz(a.get_actor_location()),p)]
def restore(a):
    a.set_actor_hidden_in_game(False);a.set_is_temporarily_hidden_in_editor(False)
def retire(a):
    # Only on an in-memory world that will be saved under Polar/Maps
    a.set_actor_hidden_in_game(True);a.set_actor_enable_collision(False)
    if isinstance(a,u.StaticMeshActor):a.static_mesh_component.set_visibility(False)
def guard(name,p,yaw,air=False,**options):
    return unit0(name,FOE,p,yaw,Prowler=air,**options)
class Set:
    def __init__(self,kind,no,start,pitch=0.):
        self.kind=kind;self.i=no;self.key=storyworld(no)
        self.w=loadscene(kind);self.actors=list(ACTORS.get_all_level_actors())
        self.lookup={a.get_actor_label():a for a in self.actors}
        self.spawn=next(a for a in self.actors if isinstance(a,u.PlayerStart))
        scene(self.spawn,start[:3],(0.,pitch,start[3]))
        self.spawn.set_actor_label('Pilot_'+MAIN[no])
        props(self.w.get_world_settings(),default_game_mode=cl(MODE),kill_z=-1000000.)
        self.node=unit0('Relay_'+MAIN[no],NODE,(0.,0.,-1950.),Chapter=no,IsVacuum=(no==4))
    def __getitem__(self,k):return self.lookup[k]
    def echo(self,k,tag,delta,s=None,solid=False):
        a=self[k];c=comp(a)
        obj=module(k+'_'+str(tag),c.static_mesh,offset(a,delta),pose(a)[1],s if s else xyz(a.get_actor_scale3d()),solid)
        mats=list(get(c,'override_materials'))
        if mats:props(comp(obj),override_materials=mats)
        return obj
    def save(self):
        name=self.key
        assert u.EditorLoadingAndSavingUtils.save_map(self.w,name)
        assert LEVEL.load_level(name)
        w=EDITOR.get_editor_world()
        current=list(ACTORS.get_all_level_actors())
        assert w.get_path_name().startswith(name+'.')
        assert w.get_world_settings().default_game_mode==cl(MODE)
        assert len([a for a in current if isinstance(a,u.PlayerStart)])==1
        route=next(a for a in current if a.get_class()==cl(NODE))
        assert get(route,'Chapter')==self.i
        record=dict(map=name,team=self.kind,source=len(self.actors),actors=len(current),units={})
        for a in current:
            if a.get_class().get_name().startswith('BP_PS_'):
                record['units'][a.get_actor_label()]=[a.get_class().get_name(),pose(a)[0]]
        return record
def fingerprint():
    table=read(B/'Data/Environment.json')
    for path,sha in table.items():assert hashlib.sha256((E/'Content'/path).read_bytes()).hexdigest()==sha,path
    return len(table)
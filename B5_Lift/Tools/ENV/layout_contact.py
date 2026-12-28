"""ICE-09. Physical contact locations are children of the steering knuckles.
The tire rotates independently. The history buffer uses world transforms and
has neither a physics tick nor a dependency on the editor once instantiated.
"""
from math import hypot,atan,pi,sqrt
from ue_levels import *
LENGTH=.76782
def contact_points(s):
    for item in s.data['ICE-09']['instances']:
        if item.get('zone')!='Steer':continue
        captain=s.actors[item['steer']]
        a=s.part('ICE-09','Contact',p=(0.,0.,-1.344),parent=captain,move=True,shade=False,collide=False,
                 label=item['label'],folder='32_Contact/Wheels')
        a.static_mesh_component.set_editor_property('bounds_scale',9.06)
        a.static_mesh_component.set_editor_property('translucency_sort_priority',2)
    # SubobjectDataSubsystem adds an instance component with the map as owner.
    # GAME can update it through Add Instance (World Space) or Clear Instances.
    actor=spawn(u.Actor,'ICE_TrackHistory','32_Contact/Ground',ZERO,ROTS(),('ENV_TrackHistory','ICE-09'))
    sys=u.get_engine_subsystem(u.SubobjectDataSubsystem)
    handles=sys.k2_gather_subobject_data_for_instance(actor)
    params=u.AddNewSubobjectParams()
    params.set_editor_properties(dict(parent_handle=handles[0],new_class=u.InstancedStaticMeshComponent))
    _,reason=sys.add_new_subobject(params)
    c=actor.get_component_by_class(u.InstancedStaticMeshComponent)
    if c is None:raise RuntimeError('Could not create tire ground buffer '+str(reason))
    c.set_mobility(u.ComponentMobility.MOVABLE)
    d=s.data['ICE-09']
    c.set_static_mesh(load(mesh_path(d,d['meshes']['Stamp'])))
    c.set_collision_profile_name('NoCollision')
    c.set_cast_shadow(False)
    c.set_editor_property('component_tags',['ICE_Tracks'])
    c.set_cull_distances(6200,8300)
    actor.set_actor_enable_collision(False)
    prints(actor,0.)
    u.log('TWE_TRACK_HISTORY '+str(c.get_instance_count()))
def course(x):
    t=min(1.,max(0.,(x-4.)/37.))
    return -6.6*t*t*(3.-2.*t),atan(-6.6*6.*t*(1.-t)/37.)
def distance(x):
    n=max(1,int(abs(x)*4.))
    return sum(1./cos(course(x*(k+.5)/n)[1]) for k in range(n))*x/n
def stamp(x,y,z,yaw,stretch):
    p=u.Transform()
    p.set_editor_properties(dict(translation=vec((x,y,z)),rotation=ROTS(yaw=-degrees(yaw)).quaternion(),scale3d=u.Vector(stretch,1.,1.)))
    return p
def prints(actor,x):
    # Single sample route for the editor only. Resample at the mesh pitch
    # as measured on the curved path, leaving one impression on straights.
    c=actor.get_component_by_class(u.InstancedStaticMeshComponent)
    c.clear_instances()
    poses=[]
    for k,axle in enumerate([8.45,5.10,1.75,-1.75,-5.10,-8.45]):
        t=-27.824 if k==5 else 4.
        if k!=5 and x<=t:continue
        while t<x-.091:
            _,yaw=course(t)
            s=min(t+LENGTH*cos(yaw),x)
            u1,_=course(t)
            u2,_=course(s)
            m=.5*(t+s)
            if k==5 or 4.<m<41.:
                for sign in (-1.,1.):
                    p=stamp(m+axle,(u1+u2)*.5+2.46*sign,-.004+k*.00035,atan((u2-u1)/(s-t)),1.027*hypot(s-t,u2-u1)/LENGTH)
                    poses.append(p)
            t=s
    if poses:
        c.add_instances(poses,False,True,False)
    if c.get_instance_count()!=len(poses):raise RuntimeError('Tread buffer lost a sample')

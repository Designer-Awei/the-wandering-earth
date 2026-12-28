"""Blueprint generation helpers. The resulting project contains only cooked-compatible K2 nodes."""
from dsl import *
from ps_models import geo
from ps_audio import tone
REAL='float';FLAG='bool';INT='int'
def vars0(p,names,cat,kind=REAL,value=0.,edit=False):
    for k in names.split():
        assert k not in p,k
        p[k]=(kind,value,cat,k,edit)
def ab(x):return m('Abs',x)
def peak(a,b):return m('FMax',a,b)
def least(a,b):return m('FMin',a,b)
def roll(x):return m('Percent_FloatFloat',x,1.)
def vsize(v):return m('VSize',v)
def linear(x,rate,dt=None):return mul(x,rate,dt or me('StepSeconds'))
def store(k,x):return put(k,x)
def increment(k,val=1):return put(k,plus(me(k),val))
def sm(k,dest,speed=12.,constant=False):
    return put(k,m('FInterpTo_Constant'if constant else 'FInterpTo',me(k),dest,me('StepSeconds'),speed))
def select(flag):return choose(flag,1.,0.)
def eventkey(k):return call('PlayerController.WasInputKeyJustPressed',pc(),key(k))
def tap(*keys):return eventkey(keys[0])if len(keys)==1 else either(*(eventkey(k)for k in keys))
def down(*keys):return pressed(keys[0])if len(keys)==1 else either(*(pressed(k)for k in keys))
def animate(n):return call('SkeletalMeshComponent.GetAnimInstance',me(n))
def component(n,name,*a):return call('SceneComponent.'+name,me(n),*a)
def mat(n,param,value):return call('MeshComponent.SetScalarParameterValueOnMaterials',me(n),q(param),value)
def tint(n,value):return call('MeshComponent.SetVectorParameterValueOnMaterials',me(n),q('FluxTint'),value)
def visible(n,flag):return component(n,'SetHiddenInGame',inv(flag),False)
def mesh(n,name):return call('StaticMeshComponent.SetStaticMesh',me(n),ref(geo(name)))
def play(k,v=.5,p=1.):return g('PlaySound2D',ref(tone(k)),v,p)
# Continuous transforms must retain last-frame velocity in UE 5.9. Keep teleport for true resets only.
def at(c,pos,rotation=None,world=False):return component(c,'K2_Set'+('World'if world else 'Relative')+'LocationAndRotation',pos,rotation or rot(),False,False)
def move(c,pos):return component(c,'K2_SetRelativeLocation',pos,False,False)
def attach(n,parent,socket):return component(n,'K2_AttachToComponent',me(parent),q(socket),*[q('SnapToTarget')]*3,False)
def alpha(frame,fadein=.12,fadeout=.16):
    return clamp(least(div(frame,fadein),div(minus(1.,frame),fadeout)))
def attach_tools():
    offset=read(B/'Data/Hands.json')
    statements=[]
    for hand,a,b in [('hand_r','Emitter','Pack'),('hand_l','Cartridge','Core')]:
        d=offset[hand];r,p,y=d['rotation']
        for k,parent in [(a,'Sleeves'),(b,'Mesh')]:
            statements.extend([attach(k,parent,hand),at(k,vector(*d['translate']),rot(p,y,r))])
    return statements
def form(items):return '\n\n'.join(items)+'\n'
def nocollide(c):
    c.set_collision_profile_name('NoCollision')
    c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    return props(c,generate_overlap_events=False,can_ever_affect_navigation=False)
def first(c):
    return props(c,first_person_primitive_type=u.FirstPersonPrimitiveType.FIRST_PERSON,cast_shadow=False,cast_dynamic_shadow=False,receives_decals=False)
def skeletal(c,fp):
    nocollide(c)
    c.set_skeletal_mesh_asset(load(BASE+'/Character/SK_PS_Arctic'+('_FP'if fp else'')))
    props(c,override_materials=[])
    c.set_anim_instance_class(cl(GLOVE if fp else ABP))
    props(c,visibility_based_anim_tick_option=u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES,use_attach_parent_bound=False,enable_update_rate_optimizations=False)
    if fp:first(c)
    else:props(c,cast_dynamic_shadow=True,cast_hidden_shadow=True)
    return c
def prop(bp,key,asset,fp=False,fx=False):
    c=sub(bp,key,u.StaticMeshComponent)
    c.set_static_mesh(load(geo(asset),u.StaticMesh))
    nocollide(c)
    if fp:first(c)
    elif fx:props(c,cast_shadow=False,hidden_in_game=True)
    else:props(c,cast_hidden_shadow=True)
    return c


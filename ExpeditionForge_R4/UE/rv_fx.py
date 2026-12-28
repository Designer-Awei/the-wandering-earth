"""Shared low-overdraw streaks, engine glows, flashes and cue locations."""
from sector import *
from ps_models import MAT
def quiet(base,alt,level,pitch=1.):
    return play(base if AS.does_asset_exist(tone(base)) else alt,level,pitch)
def flare(bp,k,m0='Flash',mesh0=''):
    o=sub(bp,k,u.StaticMeshComponent);nocollide(o)
    if mesh0:o.set_static_mesh(load(geo(mesh0),u.StaticMesh))
    else:
        o.set_static_mesh(load('/Engine/BasicShapes/Plane',u.StaticMesh))
        o.set_material(0,load(MAT+'/M_PS_'+m0))
    o.set_mobility(u.ComponentMobility.MOVABLE)
    return props(o,receives_decals=False,visible_in_ray_tracing=False,affect_distance_field_lighting=False,
        hidden_in_game=True,cast_hidden_shadow=False,cast_shadow=False,can_ever_affect_navigation=False)
def mot(k,size):
    return component(k,'SetWorldScale3D',size)
def cam():
    return call('PlayerCameraManager.GetCameraLocation',g('GetPlayerCameraManager',0))
def halo(k,pos,width,age,energy,test,aspect=1.,turn=0.):
    pose=m('MakeRotFromZ',minus(cam(),pos))
    if turn:pose=compose(pose,rot(0.,turn,0.))
    return [visible(k,test),iff(test,[
        at(k,pos,pose,True),
        mot(k,vector(width,mul(width,aspect),1.)),
        mat(k,'Phase',age),mat(k,'Power',energy)])]
def beam(k,a,b,thick,power,where):
    return [visible(k,where),iff(where,[at(k,a,m('FindLookAtRotation',a,b),True),
        mot(k,vector(peak(1.,vsize(minus(b,a))),thick,thick)),mat(k,'Power',power)])]
def gleam(b,n,col,size=849.):
    a=sub(b,n,u.PointLightComponent)
    a.set_mobility(u.ComponentMobility.MOVABLE)
    props(a,intensity_units=u.LightUnits.CANDELAS,attenuation_radius=size,source_radius=15.,cast_shadows=False,
        affect_translucent_lighting=False)
    a.set_light_color(u.LinearColor(*col,1.),False);a.set_intensity(0.)
    return a
def intensity(k,w):
    return call('LightComponent.SetIntensity',me(k),w)


"""Portable assembly and fixed camera proof. Blender CPU background only."""
from pathlib import Path
import sys,bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from export import *
import preview_surface as finish
import math
def cm(v):return Vector((v[0],-v[1],v[2]))
def sight(obj,loc,target,parent=None):
    obj.parent=parent;obj.location=cm(loc);obj.rotation_euler=(cm(target)-cm(loc)).to_track_quat('-Z','Y').to_euler()
    return obj
def camera(n,src,dst,lens,r=None):
    data=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,data);sc.collection.objects.link(o)
    data.sensor_fit='HORIZONTAL';data.sensor_width=36.;data.lens=lens;data.clip_start=1.32;data.clip_end=18000.
    return sight(o,src,dst,r)
def light(name,p,c,k,w):
    lamp=bpy.data.lights.new(name,'SUN');lamp.energy=k;lamp.color=c;lamp.angle=math.radians(w)
    ob=bpy.data.objects.new(name,lamp);sc.collection.objects.link(ob)
    return sight(ob,p,(0.,0.,0.))
def pack():
    for im in bpy.data.images:
        if im.source=='FILE' and im.users>0 and not im.packed_file:
            assert Path(bpy.path.abspath(im.filepath)).exists(), im.name
            im.pack();im.filepath='//'+Path(im.filepath).name
            for f in im.packed_files:f.filepath=im.filepath
    assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.users)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Bastion.blend'),compress=True)
def limits(o,a,l,u):
    ct=o.constraints.new('LIMIT_ROTATION')
    ct.owner_space='LOCAL'
    for axis in 'xyz':
        setattr(ct,'use_limit_'+axis,True)
        setattr(ct,'min_'+axis,math.radians(l)if axis==a else 0.)
        setattr(ct,'max_'+axis,math.radians(u)if axis==a else 0.)
    ct.use_transform_limit=True
def setup_study():
    global sc
    sc=setup()
    sc.name='07   /   Bastion'
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=8
    sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
    sc.cycles.use_adaptive_sampling=True;sc.cycles.use_denoising=True
    sc.render.threads_mode='FIXED';sc.render.threads=2
    sc.render.resolution_percentage=100;sc.render.resolution_x=1024;sc.render.resolution_y=576
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=-.15
    world=bpy.data.worlds.new('Orbital cold fill');world.use_nodes=True
    world.node_tree.nodes.get('Background').inputs[0].default_value=(.019,.034,.053,1.)
    world.node_tree.nodes.get('Background').inputs[1].default_value=.91;sc.world=world
    light('Key',(-1.75,-3.,4.9),(1.,.889,.744),6.57,7.)
    light('Field',(4.36,1.4,3.91),(.572,.773,1.),3.61,11.)
    light('Earthshine',(-1.,1.3,-4.),(.388,.634,1.),1.78,31.)
    light('Window',(-2.43,3.18,.79),(.749,.859,1.),1.75,13.)
    meshes={};obs={}
    for name,parent,key,location in ref.PARTS:
        if key not in meshes:ob=meshes[key]=one(key,False)
        else:
            ob=meshes[key].copy();sc.collection.objects.link(ob)
        obs[name]=ob;ob.name=name;ob.parent=obs.get(parent)
        ob['UE']=ref.MESHES[key];ob['UE centimeters']=location;ob.location=cm(location)
        ob['Mount']=parent or 'station deck'
    # Keeping the three cassettes and their witness bars separate makes
    # consumption independently inspectable without a forced firing pose.
    for mat in bpy.data.materials:finish.surface(mat)
    for name,a,tint in [('Flux',33.7,(.112,.781,.784,1.)),('Therm',-43.61,(1.,.336,.067,1.))]:
        o=obs[name]
        o.rotation_euler=(math.radians(a),math.radians(-ref.NEEDLE_PITCH),0.)
        limits(o,'x',*ref.NEEDLE_RANGE)
        clamp=o.constraints[-1]
        clamp.min_y=clamp.max_y=math.radians(-ref.NEEDLE_PITCH)
        # Instance override reflects the optional UE tint. Keep one mesh.
        slot=o.material_slots['BG_Charge'];m=slot.material.copy()
        slot.link='OBJECT';slot.material=m;m.name='BG_Charge · '+name
        shader=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        shader.inputs['Emission Color'].default_value=tint
        shader.inputs['Emission Strength'].default_value=1.92
    for k,parent,loc in [('Eye','Pitch',ref.EYE),('Axis','Slide',ref.MUZZLE),('Flare','Slide',ref.FLASH),('Boarding target','Yaw',ref.BOARD),
            ('Grip L','Handles',ref.GRIPS[0]),('Grip R','Handles',ref.GRIPS[1])]:
        e=bpy.data.objects.new(k,None);sc.collection.objects.link(e);e.parent=obs[parent]
        e.empty_display_size=2.8;e.empty_display_type='ARROWS';e.location=cm(loc)
    limits(obs['Yaw'],'z',-55.,55.);limits(obs['Pitch'],'y',-24.,24.)
    for k,d0 in [('Slide',ref.RECOIL),('Handles',ref.HANDLE_TRAVEL)]+[(f'Cell{j}',abs(ref.CELL_TRAVEL[0]))for j in (1,2,3)]:
        o=obs[k];ct=o.constraints.new('LIMIT_LOCATION');ct.owner_space='LOCAL'
        for a in 'xyz':
            setattr(ct,'use_min_'+a,True);setattr(ct,'use_max_'+a,True)
            setattr(ct,'min_'+a,getattr(o.location,a)-(d0 if a=='x' else 0.))
            setattr(ct,'max_'+a,getattr(o.location,a))
        ct.use_transform_limit=True
    cams={
        'Bridge':camera('Bridge',ref.EYE,(-16.,0.,224.),18.,obs['Pitch']),
        'Guide':camera('Guide',(-128.,83.,201.),(-120.,31.,197.),21.,obs['Pitch']),
        'Wide':camera('Wide',(1837.,-2210.,1369.),(343.,0.,322.),54.),
        'Side':camera('Side',(490.,-2630.,760.),(394.,0.,296.),52.),
        'Access':camera('Access',(-1171.,-933.,611.),(44.,-67.,277.),41.),
        'Aft':camera('Aft',(-802.,-579.,464.),(-239.,-81.,354.),38.),
        'Tip':camera('Tip',(1692.,-641.,528.),(912.,0.,346.),52.),
        'Clamps':camera('Clamps',(-467.,480.,760.),(-150.,0.,479.),56.)}
    # A single working curve drives both handles and the unmodified V2.1
    # gloves. Horizontal tangents at 1/3 interval give the exact smoothstep.
    o=obs['Handles']
    sc.render.fps=60;sc.render.fps_base=1.
    sc.frame_start=1;sc.frame_end=49
    times=[1.,1.+ref.HANDLE_RISE*60.,1.+ref.HANDLE_RELEASE*60.]
    for t,x in zip(times,[0.,-ref.HANDLE_TRAVEL,0.]):
        o.location.x=x
        o.keyframe_insert(data_path='location',index=0,frame=t)
    animation=o.animation_data.action
    animation.name='V3 · Coupled hand damper · 85 to 550 ms'
    fc=next(f for layer in animation.layers for st in layer.strips for bag in st.channelbags for f in bag.fcurves)
    assert len(fc.keyframe_points)==3
    for j,key in enumerate(fc.keyframe_points):
        x,y=key.co[:]
        difl=(x-times[max(0,j-1)])/3. if j>0 else 1.
        difr=(times[min(2,j+1)]-x)/3. if j<2 else 1.
        key.interpolation='BEZIER';key.handle_left_type='FREE';key.handle_right_type='FREE'
        key.handle_left=(x-difl,y);key.handle_right=(x+difr,y)
    fc.update()
    for t,n in zip(times,['Release   0 ms','Stop   85 ms','Back   550 ms']):sc.timeline_markers.new(n,frame=round(t))
    sc.frame_set(1)
    sc.camera=cams['Bridge'];obs['Gloves'].hide_render=False;obs['Gloves'].hide_set(False)
    sc['Instructions']='Frame 1 rest · 6.1 fully retracted · 34 home · handles only, gun and camera fixed for comparison'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.clip_end=18000.;sp.overlay.show_extras=False;sp.shading.color_type='MATERIAL'
    bpy.context.view_layer.update()
    return obs,cams
def draw(keys):
    objs,cams=setup_study()
    if 'pack'in keys:pack()
    for key in keys:
        if key=='pack':continue
        sc.camera=cams.get('Guide' if key.startswith('Guide') else key,cams['Bridge'])
        sc.frame_set(6,subframe=.1) if key in ('Press','GuidePress')else sc.frame_set(1)
        cabin=key in ('Bridge','Pulse','Iron','Press','Rest','Guide','GuidePress')
        objs['Gloves'].hide_render=not cabin;objs['Gloves'].hide_set(not cabin)
        pulse=key in ('Recoil','Pulse')
        objs['Slide'].location.x=-ref.RECOIL if pulse else 0.
        objs['Flux'].rotation_euler.x=math.radians(-116. if pulse else 33.7)
        objs['Therm'].rotation_euler.x=math.radians(104. if pulse else -43.61)
        objs['Pitch'].rotation_euler.y=math.radians(-8.)if key=='Wide' else 0.
        if key=='Iron':sc.camera.data.lens=24.
        elif cabin and not key.startswith('Guide'):sc.camera.data.lens=18.
        sc.cycles.samples=int(os.environ.get('BGSAMPLES','8'))
        sc.render.resolution_x=int(os.environ.get('BGWIDTH','960'));sc.render.resolution_y=sc.render.resolution_x*9//16
        sc.render.filepath=str(IMG/(os.environ.get('BGTAG','Test')+'_'+key+'.png'))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    pin()
    draw(sys.argv[sys.argv.index('--')+1:]or ['pack'])

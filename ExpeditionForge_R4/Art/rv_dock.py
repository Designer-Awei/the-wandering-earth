"""Portable Blender study scene for the game assets, using the same baked occlusion and enamel channels."""
from pathlib import Path
import bpy,sys,math
from mathutils import Vector
B=Path(__file__).resolve().parents[1];H=B/'Art/Hardware'
bpy.ops.wm.open_mainfile(filepath=str(H/'OrbitalRescue.blend'))
sc=bpy.context.scene;out=B/'QA'/'Orbit'/'Models';out.mkdir(parents=True,exist_ok=True)
sc.unit_settings.scale_length=1.
sc.render.engine='CYCLES'
sc.cycles.device='CPU';sc.cycles.samples=17;sc.cycles.use_adaptive_sampling=True;sc.cycles.use_denoising=True
sc.cycles.max_bounces=5
sc.render.resolution_percentage=100;sc.render.resolution_x=1376;sc.render.resolution_y=860
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-.26
world=bpy.data.worlds.new('Horizon 07')
world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.048,.071,.108,1.)
sc.world=world
def mat(name):
    if name in bpy.data.materials:return bpy.data.materials[name]
    return bpy.data.materials.new(name)
def surface(name,flash=None):
    m=mat(name);m.use_nodes=True
    nd=m.node_tree.nodes;ln=m.node_tree.links;nd.clear()
    def n(k,x,y):
        o=nd.new('ShaderNode'+k);o.location=x,y;return o
    def connect(source,prop):ln.new(source,prop)
    shader=n('BsdfPrincipled',0,0)
    connect(shader.outputs[0],n('OutputMaterial',401,21).inputs['Surface'])
    if flash:
        shader.inputs['Emission Color'].default_value=(*flash,1.);shader.inputs['Emission Strength'].default_value=7.62
        shader.inputs['Base Color'].default_value=(.034,.046,.071,1.)
        return m
    uv=n('UVMap',-1280,0);uv.uv_map='Swatch'
    def tex(x,y,img,s):
        o=n('TexImage',x,y);im=bpy.data.images.load(str(H/('T_PS_'+img+'.png')),check_existing=True);o.image=im
        if s=='linear':im.colorspace_settings.name='Non-Color'
        if s not in ('plaque','data'): connect(uv.outputs[0],o.inputs[0])
        return o
    if name=='PS_Stencil':
        connect(tex(-537,0,'Marks','plaque').outputs[0],shader.inputs['Base Color']);return m
    c=tex(-970,427,'Alloy_BC','color');light=tex(-970,-310,'Alloy_E','color');t=tex(-970,41,'Alloy_ORM','linear')
    split=n('SeparateColor',-622,8);connect(t.outputs[0],split.inputs[0])
    am=n('MixRGB',-323,225);am.blend_type='MULTIPLY';am.inputs[0].default_value=.63;connect(c.outputs[0],am.inputs[1]);connect(split.outputs[0],am.inputs[2])
    details=n('UVMap',-1781,-762);details.uv_map='Details'
    sizes=n('VectorMath',-1597,-787);sizes.operation='SCALE';sizes.inputs['Scale'].default_value=.1445
    connect(details.outputs[0],sizes.inputs[0])
    mask=tex(-1311,-672,'RVPlates_ABC','data');bump=tex(-1267,-1055,'RVPlates_N','data')
    for tex0 in (mask,bump):
        tex0.image.colorspace_settings.name='Non-Color';connect(sizes.outputs[0],tex0.inputs[0])
    layers=n('SeparateColor',-946,-631);connect(mask.outputs[0],layers.inputs[0])
    ax=n('Math',-683,-459);ax.operation='MULTIPLY';ax.inputs[1].default_value=1.225
    connect(layers.outputs[0],ax.inputs[0])
    color0=n('MixRGB',-507,508);color0.blend_type='MULTIPLY';color0.inputs[0].default_value=1.
    connect(am.outputs[0],color0.inputs[1]);connect(ax.outputs[0],color0.inputs[2])
    shield=n('MixRGB',-211,521);shield.inputs[2].default_value=(.319,.331,.348,1.)
    connect(color0.outputs[0],shield.inputs[1]);connect(layers.outputs[2],shield.inputs[0])
    connect(shield.outputs[0],shader.inputs['Base Color'])
    metal=n('MixRGB',-217,-371);metal.inputs[0].default_value=.31
    connect(split.outputs[1],metal.inputs[1]);connect(layers.outputs[1],metal.inputs[2])
    chip=n('Math',-237,-547);chip.operation='MAXIMUM'
    connect(split.outputs[2],chip.inputs[0]);connect(layers.outputs[2],chip.inputs[1])
    connect(metal.outputs[0],shader.inputs['Roughness']);connect(chip.outputs[0],shader.inputs['Metallic'])
    inv=n('RGBCurve',-893,-1111);inv.mapping.curves[1].points[0].location=(0.,1.);inv.mapping.curves[1].points[1].location=(1.,0.);inv.mapping.update()
    connect(bump.outputs[0],inv.inputs['Color'])
    nm=n('NormalMap',-407,-891);nm.inputs['Strength'].default_value=.594
    connect(inv.outputs['Color'],nm.inputs['Color']);connect(nm.outputs['Normal'],shader.inputs['Normal'])
    connect(light.outputs[0],shader.inputs['Emission Color']);shader.inputs['Emission Strength'].default_value=6.4
    return m
surface('PS_Enamel');surface('PS_Stencil');red=surface('PS_Flux',(1.,.058,.018));blue=surface('PS_friendly',(.038,.523,1.))
hulls=[ob for ob in sc.objects if ob.type=='MESH']
for o in hulls:
    o.scale=(.01,)*3
    if o.name.endswith(('PilotWing','Spear','Ring','Port','Tug','Cradle','Passenger','Beacon','Truss')):
        for i,k in enumerate(o.data.materials):
            if k==red:o.data.materials[i]=blue
def look(obj,loc,target):
    obj.location=loc;obj.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
camera=bpy.data.cameras.new('Objective');cam=bpy.data.objects.new('View',camera);sc.collection.objects.link(cam);sc.camera=cam
camera.lens=65.;camera.clip_end=4100.;camera.clip_start=.005
def sun(name,source,color,energy,size):
    l=bpy.data.lights.new(name,'SUN');l.energy=energy;l.color=color;l.angle=math.radians(size)
    a=bpy.data.objects.new(name,l);sc.collection.objects.link(a);look(a,source,(0.,0.,0.))
sun('Primary',(-3.,2.,5.),(1.,.934,.801),6.95,9.2)
sun('Orbit',(5.,-2.,2.),(.511,.767,1.),6.4,7.3)
sun('Earth',(1.,2.,-4.),(.463,.714,1.),1.754,41.)
sun('Terminator',(-1.,-3.,-1.),(1.,.716,.452),2.63,25.)
def package():
    sys.path.insert(0,str(B/'UE'))
    from rv_plan import FLAGSHIP,WINGS
    objects={obj.name[6:]:obj for obj in hulls}
    for ob in hulls:
        ob.location=(0.,0.,0.);ob.rotation_euler=(0.,0.,0.)
        ob['UE mesh']=ob.name
    groups={}
    def group(k,title,world=(0.,0.,0.)):
        collection=bpy.data.collections.new(title);sc.collection.children.link(collection)
        h=bpy.data.objects.new(k,None);collection.objects.link(h)
        h.location=world;h.empty_display_type='CIRCLE';h.empty_display_size=.82
        groups[k]=h
        return h
    def child(k,h):
        obj=objects[k]
        for col in list(obj.users_collection):col.objects.unlink(obj)
        h.users_collection[0].objects.link(obj)
        obj.parent=h
        return obj
    def animate(o,t,loc,rot0):
        o.location=loc;o.rotation_euler=tuple(math.radians(x)for x in rot0)
        o.keyframe_insert('location',frame=t);o.keyframe_insert('rotation_euler',frame=t)
    def motor(o):
        if o.animation_data and o.animation_data.action:
            act=o.animation_data.action
            for layer in act.layers:
                for strip in layer.strips:
                    for b in strip.channelbags:
                        for c in b.fcurves:
                            for k in c.keyframe_points:k.interpolation='LINEAR'
    flag=group('Mast','01   |   Command ship')
    flags=[
        ('Bridge',(-247.,182.,-128.),(.56,-1.12,.75)),
        ('Port',(367.,-495.,268.),(2.36,-3.11,8.17)),
        ('Star',(647.,784.,-351.),(-3.13,4.84,-6.45)),
        ('Crown',(771.,219.,689.),(5.62,-2.68,-8.25)),
        ('Base',(472.,-234.,-617.),(-7.24,4.62,-2.94))]
    for i,(j,vec0,r)in enumerate(flags):
        o=child('RVFlag'+j,flag)
        for frm in [1,96+i*3,112+i*3,120+i*3,192,240]:
            t=max(0.,(frm-(96+i*3))/24.);a=min(1.,t/.984);u=a*a*(3.-2*a)
            animate(o,frm,(vec0[0]*.01*t*u,-vec0[1]*.01*t*u,vec0[2]*.01*t*u),(r[2]*t,-r[0]*t,-r[1]*t))
        motor(o)
    for i,part in enumerate(WINGS[-4:]):
        k='RVHeart'if part.model==5 else 'RVCoil'
        if i in (0,3):o=child(k,flag)
        else:
            src=objects[k];o=src.copy();o.data=src.data;flag.users_collection[0].objects.link(o);o.parent=flag
            o.name='PS_Feed_'+str(i+1)
        diff=tuple((b-a)*s for a,b,s in zip(FLAGSHIP,part.berth,(.01,-.01,.01)))
        start=42+17*i
        for frm in [1,start,start+5,144]:
            rotspin=(min(frm,start)-1)*(1.625 if i<3 else -.876)
            animate(o,frm,diff,(rotspin,0.,180.))
            o.scale=(.01 if frm<=start else .000001,)*3;o.keyframe_insert('scale',frame=frm)
        motor(o)
    cutter=group('Cutter','02   |   Interdiction cruiser',(0.,198.,0.))
    for k,v,r in [('Cutter',(18.,-17.,-164.),(-3.2,2.1,6.3)),('DrivePort',(481.,289.,542.),(-18.,13.,28.)),('DriveStar',(-557.,-297.,-184.),(9.,-19.,-32.)),('Conning',(-46.,-245.,866.),(31.,18.,-17.))]:
        o=child('RV'+k,cutter)
        for frm in (1,96,240):
            t=max(0.,(frm-96)/24.)
            animate(o,frm,(t*v[0]*.01,-t*v[1]*.01,t*v[2]*.01),(r[2]*t,-r[0]*t,-r[1]*t))
        motor(o)
    count=0
    for k,obj in objects.items():
        if obj.parent:continue
        count+=1
        child(k,group(k,'03   |   '+k,(0.,225.+count*83.,0.)))
    sc.frame_start=1;sc.frame_end=240;sc.render.fps=24;sc.frame_set(1)
    for j,text in [(1,'Intact'),(42,'Port feed'),(59,'Starboard feed'),(76,'Crown feed'),(92,'Core breach'),(96,'Structural failure'),(152,'Drift')]:
        sc.timeline_markers.new(text,frame=j)
    notes=bpy.data.texts.new('Readme')
    notes.write('Orbital exterior kit • Blender 5.3 • metres\\nMast and Cutter are complete multipart assemblies. Timeline 1–240 at 24 fps shows their breakup. Each other collection is a reusable game mesh. Technical flame and spark effects are generated by the material and the game.\\n')
    sc['Blueprint project']='PolarShift_R4'
    return groups
groups=package()
def point(h,direction,zoom=1.,focus=None):
    sc.frame_set(1);bpy.context.view_layer.update()
    coords=[o.matrix_world@Vector(v) for o in h.children for v in o.bound_box if o.type=='MESH']
    middle=Vector([.5*(max(p[i]for p in coords)+min(p[i]for p in coords))for i in range(3)])
    front=Vector(direction).normalized()
    target=h.location+Vector(focus) if focus else middle
    look(cam,target+front,target)
    inv=cam.rotation_euler.to_matrix().transposed()
    def z(v):
        x,y,q=inv@(v-target)
        return max(abs(x)*1.172,abs(y)*1.986)/math.tan(camera.angle*.5)+q
    reach=max(z(v)for v in coords)*zoom
    cam.location=target+front*reach
    for obj in hulls:
        obj.hide_render=obj.parent!=h
    for o in sc.objects:
        if o.type=='MESH'and o.parent:o.hide_render=o.parent!=h
    bpy.context.view_layer.update()
def show(name,view,f=1):
    sc.frame_set(f)
    sc.render.filepath=str(out/(name+view+'.png'))
    bpy.ops.render.render(write_still=True)
args=sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else []
if 'quality'in args:
    sc.cycles.samples=36;sc.render.resolution_x=2048;sc.render.resolution_y=1152
if 'small'in args:
    sc.cycles.samples=7;sc.render.resolution_x=824;sc.render.resolution_y=516
if 'preview'in args:
    sc.cycles.samples=12;sc.render.resolution_x=1152;sc.render.resolution_y=720
for key,h in groups.items():
    if key not in args and 'all'not in args:continue
    axes=[(1.41,1.,.62),(2.89,-.23,.467),(-1.34,.965,.52)]
    if key=='Mast':axes=[(-1.86,1.16,.539),(-2.71,-.256,.424),(1.41,-1.36,.59)]
    for j,v in enumerate(axes[:3 if 'turn'in args else 1]):
        point(h,v)
        show(key,chr(65+j))
    if 'fall'in args and key in ('Mast','Cutter'):
        point(h,axes[0],1.21)
        show(key,'D',144)
    if 'detail'in args and key=='Mast':
        point(h,axes[1],.279,(-27.,.2,.24))
        show(key,'Horn')
point(groups['Mast'],(-1.86,1.16,.539))
sc.render.resolution_x=1920;sc.render.resolution_y=1080
sc.cycles.samples=36;sc.render.filepath='//Render/Mast_'
for obj in sc.objects:obj.select_set(False)
bpy.context.view_layer.objects.active=groups['Mast']
groups['Mast'].select_set(True)
for s in bpy.data.screens:
    for a in s.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.region_3d.view_perspective='CAMERA'
            a.spaces.active.region_3d.view_camera_zoom=4.
            a.spaces.active.overlay.show_overlays=False
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(H/'OrbitalAtlas.blend'),compress=True)


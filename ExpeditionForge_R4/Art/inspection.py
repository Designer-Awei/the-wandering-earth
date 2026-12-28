"""Neutral orbiting photography table. Render source meshes and their real textures, no compositing."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector,Matrix,Euler
B=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(B/'Art'))
import assembly as A
D=B/'Review/Kit';D.mkdir(parents=True,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU'
sc.render.use_persistent_data=True;sc.cycles.max_bounces=6;sc.cycles.glossy_bounces=4;sc.cycles.diffuse_bounces=3
draft='fast'in args
sc.cycles.use_denoising=True;sc.cycles.samples=11 if draft else 47;sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.036 if draft else .014;sc.render.threads_mode='FIXED';sc.render.threads=3
sc.render.resolution_percentage=47 if draft else 100
sc.view_settings.view_transform='AgX'
try:sc.view_settings.look='AgX - Medium High Contrast'
except:pass
sc.view_settings.exposure=-.44
A.addworld(sc)
for node in sc.world.node_tree.nodes:
    if node.type=='BACKGROUND'and node.inputs[0].is_linked:node.inputs['Strength'].default_value=.34
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
def add(n,d):
    v=bpy.data.objects.new(n,d);sc.collection.objects.link(v);return v
def lamp(k,p,t,power,s,z,col):
    data=bpy.data.lights.new(k,'AREA');data.shape='RECTANGLE';data.energy=power;data.color=col;data.size=s;data.size_y=z
    light=add(k,data);A.aimed(light,p,t);return light
def floor():
    bpy.ops.mesh.primitive_plane_add(size=4.3,location=(0.,0.,0.))
    ob=bpy.context.object;ob.name='Workbench / steel 02'
    m=bpy.data.materials.new('Oiled iron / worn');m.use_nodes=True;ob.data.materials.append(m)
    db=m.node_tree;N=db.nodes;link=db.links.new
    p=N.get('Principled BSDF')
    def node(k):return N.new('ShaderNode'+k)
    uv=node('TexCoord');scale=node('VectorMath');scale.operation='SCALE';scale.inputs[3].default_value=4.46
    link(uv.outputs['UV'],scale.inputs[0])
    def tx(f,raw=False):
        n=node('TexImage');n.image=bpy.data.images.load(str(A.SURFACE/('metal_plate_02_'+f+'.jpg')),check_existing=True)
        if raw:n.image.colorspace_settings.name='Non-Color'
        link(scale.outputs[0],n.inputs[0]);return n.outputs[0]
    mult=node('MixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1.;mult.inputs[2].default_value=(.443,.399,.364,1.)
    link(tx('Diffuse'),mult.inputs[1]);link(mult.outputs[0],p.inputs['Base Color'])
    q=node('SeparateColor');link(tx('arm',True),q.inputs[0])
    vm=node('MapRange');vm.inputs[3].default_value=.336;vm.inputs[4].default_value=.783
    link(q.outputs[1],vm.inputs[0]);link(vm.outputs[0],p.inputs['Roughness'])
    p.inputs['Metallic'].default_value=.42
    rgb=node('SeparateColor');link(tx('nor_dx',True),rgb.inputs[0])
    comb=node('CombineColor');inv=node('Math');inv.operation='SUBTRACT';inv.inputs[0].default_value=1.
    link(rgb.outputs[1],inv.inputs[1]);link(inv.outputs[0],comb.inputs[1])
    link(rgb.outputs[0],comb.inputs[0]);link(rgb.outputs[2],comb.inputs[2])
    nm=node('NormalMap');nm.inputs[0].default_value=.676;link(comb.outputs[0],nm.inputs[1]);link(nm.outputs[0],p.inputs['Normal'])
    return ob
lamp('Overhead',(-.16,-.61,1.672),(.11,.0,.0),49.,.743,.47,(1.,.966,.951))
lamp('Port',(-.04,1.19,.84),(-.02,.06,.0),57.,1.44,.429,(1.,.891,.758))
lamp('Inspection',(.814,.28,.35),(.032,-.043,.03),19.43,.188,.69,(.677,.793,1.))
lamp('Fill',(-.97,-.07,.59),(.031,.09,.06),17.,.974,.254,(.741,.836,1.))
floor()
camera=add('75mm Macro',bpy.data.cameras.new('Studio'));sc.camera=camera;camera.data.clip_start=.01
with bpy.data.libraries.load(str(A.HW/'Hardware.blend'),link=False)as (src,dst):dst.objects=['SM_PS_'+k for k in ('Lux','Ion','Cell')]
objects={}
for ob in dst.objects:
    sc.collection.objects.link(ob);ob.hide_render=True
    name=ob.name[6:];objects[name]=ob
    for slot in ob.material_slots:
        if slot.material.get('Ready'):continue
        slot.material['Ready']=True
        A.shade(slot.material,slot.material.name)
T=A.CLIPS['Ready']['data'][0]
def pose(d):
    f=Matrix.Diagonal((1.,-1.,1.));p=(f@Matrix(d['M'])@f).to_4x4();p.translation=f@Vector(d['p']);return p
local=pose(T['tool']).inverted()@pose(T['pod'])
def shoot(name,device,spin,view,lens,width,height,centre=None,diag=.0):
    if args and 'all'not in args and name not in args:return
    print('Setup',name,flush=True)
    chosen=[objects[device]]+([objects['Cell']] if device=='Lux'else[])
    for ob in objects.values():ob.hide_render=ob not in chosen
    sc.render.resolution_x=width;sc.render.resolution_y=height
    model=Euler(tuple(math.radians(f)for f in spin),'XYZ').to_matrix().to_4x4()@Matrix.Diagonal((.01,.01,.01,1.))
    root=chosen[0];root.matrix_world=model;objects['Cell'].matrix_world=model@local;bpy.context.view_layer.update()
    pts=[q.matrix_world@v.co for q in chosen for v in q.data.vertices]
    lo=Vector(min(k[i]for k in pts)for i in range(3))
    hi=Vector(max(k[i]for k in pts)for i in range(3))
    ctr=(lo+hi)*.5;ctr.z=lo.z-.0005
    loc=Matrix.Translation(-ctr);model=loc@model
    root.matrix_world=model;objects['Cell'].matrix_world=model@local
    camera.data.lens=lens;camera.data.sensor_fit='HORIZONTAL'
    look=model@Vector(centre) if centre else Vector((.0,.0,(hi.z-lo.z)*.346))
    A.aimed(camera,look+Vector(view),look)
    camera.rotation_euler=(camera.rotation_euler.to_matrix()@Matrix.Rotation(math.radians(diag),3,'Z')).to_euler()
    camera.data.dof.use_dof=False
    sc.render.filepath=str(D/(name+'.png'))
    bpy.ops.render.render(write_still=True)
shoot('Long','Lux',(89.,-4.,12.),(.165,.928,1.659),68.,2080,1312,(10.,0.,8.),-4.)
shoot('Rear','Lux',(-86.,3.,-19.),(-.699,-1.15,1.389),65.,2080,1278,(10.,0.,8.),6.)
shoot('Pilot','Lux',(9.,5.,-19.),(-.658,.125,.329),63.,1760,1156,(5.,.0,19.),-3.)
shoot('Front','Lux',(89.,-2.,12.),(.481,.319,.787),78.,1916,1192,(28.,0.,14.),-3.)
shoot('Side','Ion',(87.,6.,23.),(-.163,.463,.956),59.,1840,1236,(8.,0.,4.),.0)
shoot('Knurl','Ion',(-83.,4.,-19.),(-.647,-.651,.446),84.,1808,1196,(8.,0.,9.),6.)

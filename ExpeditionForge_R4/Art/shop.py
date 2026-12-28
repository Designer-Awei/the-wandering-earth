"""Shared fabrication details for machined theatre props. Look down +X in UE."""
import bpy,math
from mathutils import Matrix,Vector
from pathlib import Path
B=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC'
font=bpy.data.fonts.load('C:/Windows/Fonts/msyhbd.ttc')
plane=Matrix(((0.,0.,-1.),(-1.,0.,0.),(0.,1.,0.))).to_quaternion()
parts=[]
def coating(o,k):
    mat=bpy.data.materials.get('MAT_'+k) or bpy.data.materials.new('MAT_'+k)
    mat.diffuse_color={'Jet':(.043,.047,.055,1.),'IceLine':(.78,.917,1.,1.),'Honey':(.97,.32,.06,1.),'Lead':(.14,.159,.168,1.),'Signal':(.79,.26,.081,1.)}.get(k,(.47,.49,.55,1.))
    o.data.materials.append(mat);parts.append(o)
def steel(p,d,k='Jet',b=.021,yaw=0.):
    bpy.ops.mesh.primitive_cube_add(size=1.,location=(p[0],-p[1],p[2]),rotation=(yaw,0.,0.))
    o=bpy.context.object;o.scale=d
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if b>0.:
        v=o.modifiers.new('Soft edge','BEVEL');v.width=min(b,min(d)*.34);v.segments=2;v.harden_normals=True
        bpy.ops.object.modifier_apply(modifier=v.name)
    coating(o,k);return o
def text(t,y,z,h,w,m='IceLine',x=-.069):
    d=bpy.data.curves.new('Stencil','FONT');d.body=t;d.font=font
    d.align_x='CENTER';d.align_y='CENTER';d.resolution_u=2;d.extrude=.00091
    o=bpy.data.objects.new('Text',d);sc.collection.objects.link(o)
    bpy.context.view_layer.update()
    scale=min(h/max(.0001,o.dimensions.y),w/max(.0001,o.dimensions.x))
    o.scale=(scale,scale,1.)
    o.rotation_mode='QUATERNION';o.rotation_quaternion=plane;o.location=(x,-y,z)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
    coating(o,m)
def finish(n):
    name='SM_PS_'+n
    bpy.context.scene.cursor.location=(0.,0.,0.)
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    o=bpy.context.object;o.name=o.data.name=name
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    for mat in list(o.material_slots):
        if not mat.material:raise ValueError('Slot '+mat.name)
    uv=o.data.uv_layers.active or o.data.uv_layers.new(name='UVMap')
    for p in o.data.polygons:
        for i in p.loop_indices:
            x,y,z=o.data.vertices[o.data.loops[i].vertex_index].co
            uv.data[i].uv=(x*.519+y*.487,z*.625+x*.219)
    for v in o.data.vertices:v.co.x*=-1.;v.co.y*=-1.
    o.data.update()
    bpy.ops.export_scene.fbx(filepath=str(B/'Art/Hardware'/(name+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1.,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',axis_forward='-Y',axis_up='Z',use_space_transform=False,use_mesh_modifiers=True,mesh_smooth_type='FACE',use_tspace=False,use_triangles=True,add_leaf_bones=False,bake_anim=False,path_mode='RELATIVE')
    for v in o.data.vertices:v.co.x*=-1.;v.co.y*=-1.
    o.data.update()
    print(n,len(o.data.vertices),len(o.data.polygons))
    parts.clear()
    return o

import math
from math import pi,sin,cos
def tube(p,r,h,k='Steel',axis='Z',count=20,edge=.0015):
    rotation={'Z':(0.,0.,0.),'Y':(pi/2.,0.,0.),'X':(0.,pi/2.,0.)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(vertices=count,radius=r,depth=h,location=(p[0],-p[1],p[2]),rotation=rotation)
    o=bpy.context.object
    if edge>0:
        v=o.modifiers.new('Chamfer','BEVEL');v.width=min(edge,h*.24,r*.13);v.segments=2;v.harden_normals=True
        bpy.ops.object.modifier_apply(modifier=v.name)
    for p0 in o.data.polygons:
        p0.use_smooth=count>11 and len(p0.vertices)==4 and abs(p0.normal.z)<.96
    coating(o,k);return o
def trace(points,r,k='Rubber',bezier=False):
    a=bpy.data.curves.new('Loom','CURVE');a.dimensions='3D';a.bevel_depth=r;a.bevel_resolution=1;a.resolution_u=4
    s=a.splines.new('BEZIER'if bezier else'POLY')
    t=s.bezier_points if bezier else s.points
    t.add(len(points)-1)
    for b,p in zip(t,points):
        b.co=(p[0],-p[1],p[2])if bezier else(p[0],-p[1],p[2],1.)
        if bezier:b.handle_right_type=b.handle_left_type='AUTO'
    o=bpy.data.objects.new('Loom',a);sc.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
    coating(o,k)
def seal(prefix):
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(B/'Source'/(prefix+'.blend')),compress=True)


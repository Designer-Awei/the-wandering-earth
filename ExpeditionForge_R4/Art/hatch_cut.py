"""Adapt a duplicate of the team-supplied TWE tunnel for a walk-through rear hatch."""
from pathlib import Path
import bpy, bmesh, sys, json
from mathutils import Vector
B=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
src=B/'ENV/TWE_Scenes/Exports/Environments/ORB/SM_ORB_01_Tunnel.fbx'
bpy.ops.wm.fbx_import(filepath=str(src))
obj=next(o for o in bpy.context.scene.objects if o.type=='MESH')
vv=[obj.matrix_world@Vector(p) for p in obj.bound_box]
print(obj.name,[o.name for o in obj.data.materials],len(obj.data.vertices))
print('bounds',[(min(i),max(i))for i in zip(*vv)])
print(obj.matrix_world)

fbx_transform=obj.matrix_world.copy()
obj.matrix_world.identity()
me=obj.data
print('local bounds',[(min(i),max(i))for i in zip(*obj.bound_box)])
verts=bmesh.new();verts.from_mesh(me)
cl=[]
seen=set()
for v in verts.verts:
    if v in seen:continue
    todo=[v];seen.add(v);island=[]
    while todo:
        p=todo.pop()
        island.append(p)
        for e in p.link_edges:
            u=e.other_vert(p)
            if u not in seen:seen.add(u);todo.append(u)
    if max(u.co.x for u in island)>-8.40:continue
    w=[(round(min(a),3),round(max(a),3)) for a in zip(*(u.co for u in island))]
    if w[1][1]-w[1][0]>2.:print('end',len(island),w)
    if w[1][1]-w[1][0]>3.3 and w[0][0]<=-8.74 and w[0][1]>=-8.751:cl+=island
print('cap count',len(cl))

assert len(cl)==256
bmesh.ops.delete(verts,geom=cl,context='VERTS')
verts.to_mesh(me);verts.free();me.update()
obj.matrix_world=fbx_transform
obj.name='SM_PS_Throughway';me.name=obj.name
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.view_layer.objects.active=obj;obj.select_set(True)
bpy.context.view_layer.update()
dest=B/'Art/Hardware/SM_PS_Throughway.fbx'
bpy.ops.export_scene.fbx(filepath=str(dest),use_selection=True,object_types={'MESH'},global_scale=1.,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',axis_forward='-Y',axis_up='Z',use_space_transform=False,use_mesh_modifiers=True,mesh_smooth_type='FACE',use_tspace=True,use_triangles=False,add_leaf_bones=False,bake_anim=False,path_mode='RELATIVE')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(B/'Source/OrbitalPassage.blend'))
print(dest, len(me.vertices),len(me.polygons))
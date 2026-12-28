"""Adapt only the rear maintenance cover on a duplicate of the supplied car."""
from pathlib import Path
import bpy,bmesh,sys
from mathutils import Vector
B=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
src=B/'ENV/TWE_Scenes/Exports/Machinery/LFT/SM_LFT_02_Sled.fbx'
bpy.ops.wm.fbx_import(filepath=str(src))
o=next(x for x in bpy.context.scene.objects if x.type=='MESH')
me=o.data;bm=bmesh.new();bm.from_mesh(me)
print('bounds',[(round(min(a),3),round(max(a),3))for a in zip(*o.bound_box)],o.matrix_world)
targets=[];seen=set()
for v in bm.verts:
    if v in seen:continue
    q=[v];seen.add(v);isle=[]
    while q:
        t=q.pop();isle.append(t)
        for e in t.link_edges:
            other=e.other_vert(t)
            if other not in seen:seen.add(other);q.append(other)
    l=[(min(a),max(a))for a in zip(*(k.co for k in isle))]
    if l[0][0]>-4.62 or l[1][0]>1.389 or l[1][1]<-1.389 or l[2][0]>3.623 or l[2][1]<-.07:continue
    targets.extend(isle)
    if len(isle)>55:print('door',len(isle),[(round(a,3),round(b,3))for a,b in l])
print('total',len(targets),len(bm.verts))
assert len(targets)==868
bottom=-.073;top=3.389
original=len(bm.faces)
active=set(targets)
for y,z,y0 in [(-1.386,0.,True),(1.386,0.,True),(0.,bottom,False),(0.,top,False)]:
    edges={e for v in active if v.is_valid for e in v.link_edges};faces={f for e in edges for f in e.link_faces}
    res=bmesh.ops.bisect_plane(bm,geom=list(active|edges|faces),dist=.000001,plane_co=(0.,y,z),plane_no=(0.,1.,0.)if y0 else (0.,0.,1.))
    active.update(k for k in res['geom'] if isinstance(k,bmesh.types.BMVert))
toss=[]
for f in bm.faces:
    c=f.calc_center_median()
    if c.x<-4.604 and abs(c.y)<1.385997 and bottom+.00001<c.z<top-.00001:toss.append(f)
assert toss
bmesh.ops.delete(bm,geom=toss,context='FACES')
print('rear opening',original,len(toss),len(bm.faces))
bm.to_mesh(me);bm.free();me.update()
o.name=me.name='SM_PS_Terminus'
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.context.view_layer.update()
dest=B/'Art/Hardware/SM_PS_Terminus.fbx'
bpy.ops.export_scene.fbx(filepath=str(dest),use_selection=True,object_types={'MESH'},global_scale=1.,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',axis_forward='-Y',axis_up='Z',use_space_transform=False,use_mesh_modifiers=True,mesh_smooth_type='FACE',use_tspace=True,use_triangles=False,add_leaf_bones=False,bake_anim=False,path_mode='RELATIVE')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(B/'Source/LiftVestibule.blend'))

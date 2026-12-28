"""Removable steel wayfinding signs for the four team environments. Look down +X in UE."""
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
def panel(n,prefix,zh,en,sz=2.76,lit=False):
    steel((.0,.0,.0),(.119,sz,.714),'Lead',.03)
    steel((-.037,.0,.0),(.053,sz-.061,.64),'Jet')
    steel((-.063,-.365*sz,0.),(.004,.004,.504),'Ash')
    steel((-.039,0.,.334),(.092,sz-.161,.022),'Signal')
    for s in [-1.,1.]:
        y=s*(sz*.5-.122)
        for j in [-1,1]:steel((-.047,y,j*.263),(.058,.037,.037),'Nickel',.012)
        for j in [-1,1]:steel((.081,s*sz*.286,j*.198),(.104,.195,.141),'Alloy')
    text(prefix,-.429*sz,-.001,.22,sz*.092,'Honey')
    text(zh,.03*sz,.063,.302,sz*.678)
    text(en,.03*sz,-.19,.073,sz*.67,'Honey' if lit else 'Ash')
    if lit:
        steel((-.065,.432*sz,.0),(.018,.059,.442),'Honey')
    finish(n)
for i,item in enumerate([
    ('PassRidge','A','风口   ／   暗冰','NORTH PASS    /    CROSSWIND',3.25,True),
    ('PassSluice','B','旧运料渠','CONVEYOR TRENCH',3.25,True),
    ('PassStop','P','检修湾','INSPECTION    /    06',3.08,True),
    ('PassGate','02','卸货闸','FREIGHT LOCK    /    9.40 m',3.16,True),
    ('PassPark','07','重载泊位','HEAVY HAUL    /    STOP',3.25,True),
    ('PassBase','01','基站前厅','ELEVATOR BASE    /    GROUND',2.86),
    ('PassCore','04','发动机检修廊','REACTOR ACCESS    /    04',3.16,True),
    ('PassUp','03','太空电梯','ASCENT    /    03'),
    ('PassDown','03','返回地面','DESCENT    /    03'),
    ('PassDock','01','轨道对接廊','TRANSFER    /    ORBIT'),
    ('PassHelm','02','航向控制','COURSE CONTROL'),
    ('PassWalk','03','舱外作业','AIRLOCK    /    EVA'),
    ('PassBaseExit','07','货运泊位','LOADING DOCK    /    07'),
    ('PassLever','01','主启动台','PRIMARY DRIVE    /    01',2.9,True),
    ('PassSky','02','航程调度','GUIDANCE    /    02'),
    ('PassWatch','03','观测平台','OBSERVATION    /    03'),
    ('PassSit','01','乘员席','CREW    /    01'),
    ('PassLift','03','电梯基站','LIFT    /    03')]):
    panel(*item)
    bpy.context.object.location=(0.,-(i%4)*3.56,1.+(i//4)*.924)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(B/'Source/Wayfinding.blend'))


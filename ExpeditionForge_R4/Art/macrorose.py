"""A macro double-sided rose petal (organ length 35.1 mm). Local X from claw to lip."""
import bpy,sys,math
from math import pi,sin,cos,exp,sqrt
from mathutils import Vector
from pathlib import Path
B=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
def s(t):return min(1.,max(0.,t))
def gate(x,l,h):
    k=s((x-l)/(h-l));return k*k*(3.-2.*k)
def bump(a,v,sigma):return exp(-.5*((a-v)/sigma)**2)
def point(t,v):
    # A short triangular claw opens into two differently sized lobes.
    a=abs(t);k=t*t
    radius=.134+1.861*sin(2.639*v)**.817+.021*v
    lip=gate(v,.667,1.)
    top=gate(v,.311,1.)
    side=gate(a,.763,1.)
    body=.02*sin(8.*t-1.79)+.014*cos(12.*t+1.44)+.024*cos(4.577*t+.129)
    rim=curl=.013*sin(27*t+1.873)+.0121*sin(19.*t+2.973)+.007*cos(34.33*t+.12)
    x=-1.743+3.479*v-.447*k*top-.186*k*k*lip-.114*bump(t,-.094,.124)*lip+.065*t*v
    x+=.046*k*(1.-v)**7+(body+rim+.027*sin(6.*t+1.))*(lip*.91+.077*v)
    x+=.109*gate(t,.12,.671)*lip-.05*bump(t,.83,.067)*lip
    y=t*radius*(1.+.022*sin(v*12.7+t)+.009*cos(v*21.4+2.43)*side)+.139*v-.089*sin(3.15*v)
    # One shoulder curls backward. Four low, irregular lobes guide the fold
    # and the skived margin curls towards the lamp.
    z=-.386+.513*k*(.127+.873*gate(v,-.062,.574))+.265*sin(3.278*v)+.088*t*v-.034*k*(1.-v)
    z+=.238*bump(t,-.721+.066*cos(v*6.),.271)*bump(v,.577,.413)
    z-=.101*bump(t,-.31-.12*sin(v*3.),.227)*bump(v,.517,.416)
    z+=.198*bump(t,.423+.134*sin(v*3.38),.251)*bump(v,.31,.316)
    z-=.117*v*t+.151*lip*bump(t,.167,.612)
    z+=.159*gate(v,.909,1.)*(.58+.294*sin(t*4.59-.47))+.101*side*(.718+.63*sin(v*9.72-.687))
    z+=.483*lip*body+.313*lip*rim-.096*bump(t,.831,.184)*bump(v,.742,.21)
    z+=.016*bump(t-.23*v,-.137,.124)*bump(v,.233,.165)-.017*bump(t-.131*v,.04,.061)*bump(v,.165,.24)
    z-=.133*(1.-v)**4
    z+=.063*sin(3.62*t+7.11*v-.936)*lip+.0121*sin(19.*t+4.9*v)*bump(v,.486,.339)*gate(v,.0,.194)
    x-=.147*bump(t,-.605,.277)*lip-.032*sin(t*7.18)*v
    y-=t*.183*gate(v,.784,1.)*gate(a,.796,1.)
    return Vector((x*.01,-y*.01,z*.01))
nx,ny=144,128
points=[point(x/nx*2.-1.,y/ny)for y in range(ny+1)for x in range(nx+1)]
polys=[]
for y in range(ny):
    for x in range(nx):
        a=y*(nx+1)+x
        polys.append((a,a+1,a+nx+2,a+nx+1))
name='SM_PS_MacroPetal'
me=bpy.data.meshes.new(name);me.from_pydata(points,[],polys);me.update()
ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
for z in me.polygons:z.use_smooth=True
uv=me.uv_layers.new(name='Oxblood')
for loop in me.loops:
    idx=loop.vertex_index
    uv.data[loop.index].uv=(idx%(nx+1)/nx,1.-(idx//(nx+1))/ny)
assert not me.validate()
assert min(poly.area for poly in me.polygons)>1e-14
mat=bpy.data.materials.new('MAT_MacroCorolla');mat.use_nodes=True
nodes=mat.node_tree.nodes
bs=nodes.get('Principled BSDF')
def tex(k,y,normal=False):
    m=nodes.new('ShaderNodeTexImage');m.location=(-976.,y)
    m.image=bpy.data.images.load(str(B/'Art/Hardware'/('T_PS_Macro'+k+'.png')))
    m.extension='EXTEND'
    if normal:m.image.colorspace_settings.name='Non-Color'
    return m
def conn(a,out,b,k):mat.node_tree.links.new(a.outputs[out],b.inputs[k])
rgb=tex('Pigment',526);conn(rgb,'Color',bs,'Base Color')
mask=tex('Dermis',51,True)
split=nodes.new('ShaderNodeSeparateColor');split.location=(-567,123);conn(mask,'Color',split,'Color');conn(split,'Green',bs,'Roughness')
normal=tex('Relief',-391,True)
inv=nodes.new('ShaderNodeRGBCurve');inv.location=(-634,-331)
curve=inv.mapping.curves[1]
curve.points[0].location[1]=1.;curve.points[1].location[1]=0.
inv.mapping.update()
conn(normal,'Color',inv,'Color')
norm=nodes.new('ShaderNodeNormalMap');norm.location=(-341,-313)
conn(inv,'Color',norm,'Color');conn(norm,'Normal',bs,'Normal')
bs.inputs['Subsurface Weight'].default_value=.141
bs.inputs['Subsurface Scale'].default_value=.000276
bs.inputs['Sheen Weight'].default_value=.148
bs.inputs['Sheen Roughness'].default_value=.584
bs.inputs['Sheen Tint'].default_value=(.826,.163,.12,1.)
bs.inputs['Specular IOR Level'].default_value=.29
# Controlled translucency across the thin margin, with warm light in transmission.
o=nodes.get('Material Output');o.location=(721.,111.)
foil=nodes.new('ShaderNodeBsdfTranslucent');foil.location=(-52.,523)
conn(rgb,'Color',foil,'Color')
amt=nodes.new('ShaderNodeMath');amt.operation='MULTIPLY';amt.location=(-289.,713)
conn(split,'Red',amt,0);amt.inputs[1].default_value=.546
mix=nodes.new('ShaderNodeMixShader');mix.location=(451.,121.)
conn(amt,0,mix,0);conn(bs,0,mix,1);conn(foil,0,mix,2);conn(mix,0,o,'Surface')
me.materials.append(mat)
ob.select_set(True);bpy.context.view_layer.objects.active=ob
ob.rotation_euler.z=pi
bpy.ops.export_scene.fbx(filepath=str(B/'Art/Hardware'/(name+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1.,apply_unit_scale=True,
    apply_scale_options='FBX_SCALE_NONE',axis_forward='-Y',axis_up='Z',use_space_transform=False,use_mesh_modifiers=True,mesh_smooth_type='FACE',use_tspace=False,use_triangles=True,add_leaf_bones=False,bake_anim=False,path_mode='RELATIVE')
ob.rotation_euler.z=0.
print('DIMS MM',tuple(x*1000 for x in ob.dimensions),'polys',len(polys),'min',min(p.area for p in me.polygons))
sc.render.engine='CYCLES';sc.world=bpy.data.worlds.new('Skylight')
sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.036,.041,.06,1.)
def aim(o,to=(0.,0.,-.0006)):
    o.rotation_euler=(Vector(to)-o.location).to_track_quat('-Z','Y').to_euler()
def area(p,watts,sz,c):
    d=bpy.data.lights.new('Softbox',type='AREA');d.shape='DISK';d.energy=watts;d.size=sz;d.color=c
    o=bpy.data.objects.new('Softbox',d);sc.collection.objects.link(o);o.location=p;aim(o)
area((.032,.041,.071),.129,.031,(.982,.836,.698))
area((-.028,-.074,.037),.091,.077,(.532,.757,1.))
area((.019,.003,-.052),.176,.035,(1.,.732,.571))
camera=bpy.data.objects.new('100mm',bpy.data.cameras.new('100mm'))
sc.collection.objects.link(camera);sc.camera=camera
camera.data.lens=97;camera.data.clip_start=.0001
def eye(p):camera.location=p;aim(camera)
eye((-.057,.064,.111))
sc.render.resolution_x=864;sc.render.resolution_y=752;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.cycles.use_denoising=True;sc.cycles.samples=56
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(B/'Source/Rose_Closeup.blend'))
if 'still'in sys.argv:
    for idx,p in enumerate([(-.057,.064,.111),(.042,.109,-.078)]):
        eye(p);sc.render.filepath=str(B/'Review'/('Lamina%d.png'%idx))
        bpy.ops.render.render(write_still=True)


"""Game-scale astronomical background meshes for real-time UE5 materials. Uses ordinary FBX units."""
import bpy,math,json,random,sys,hashlib
from pathlib import Path
from mathutils import Vector
from math import pi,tau,sin,cos
B=Path(__file__).resolve().parents[1];F=B/'Art/Hardware';G=B/'Data/Geo'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=.01
def build(name,vs,ts,uv,slot,shading=True):
    name='SM_PS_'+name
    v=[(x,-y,z) for x,y,z in vs];t=[f[::-1]for f in ts]
    me=bpy.data.meshes.new(name)
    me.from_pydata(v,[],t);me.update()
    tex=me.uv_layers.new(name='Map')
    for i,poly in enumerate(me.polygons):
        poly.use_smooth=shading
        for vid,st in zip(poly.loop_indices,uv[i][::-1]):tex.data[vid].uv=(st[0],1.-st[1])
    mat=bpy.data.materials.new(slot);me.materials.append(mat)
    ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    dest=F/(name+'.fbx')
    bpy.ops.export_scene.fbx(filepath=str(dest),use_selection=True,global_scale=1.,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',axis_forward='-Z',axis_up='Y',use_space_transform=True,bake_space_transform=False,object_types={'MESH'},use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,use_triangles=True,bake_anim=False,path_mode='STRIP')
    d=json.loads((G/'Models.json').read_text(encoding='utf8'))
    d[name]=dict(file=dest.name,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),bounds_cm=[[fn(u[j]for u in vs)for j in range(3)]for fn in [min,max]],triangles=len(ts),slots=[slot])
    (G/'Models.json').write_text(json.dumps(d,indent=2),encoding='utf8')
    print(name,len(v),len(ts))
def sphere():
    v=[];t=[];uv=[];nx=336;ny=168
    for j in range(ny+1):
        lat=pi*(.5-j/ny)
        for i in range(nx):
            angle=tau*(i/nx-.5);v.append([100.*cos(lat)*cos(angle),100.*cos(lat)*sin(angle),100.*sin(lat)])
    for j in range(ny):
        for i in range(nx):
            a=j*nx+i;b=j*nx+((i+1)%nx)
            u=i/nx;x=(i+1)/nx;q=j/ny;y=(j+1)/ny
            if j!=0:
                t.append([a,a+nx,b]);uv.append([(u,q),(u,y),(x,q)])
            if j!=ny-1:
                t.append([b,a+nx,b+nx]);uv.append([(x,q),(u,y),(x,y)])
    build('Earth',v,t,uv,'PS_Globe')
def starcat():
    r=random.Random(867283)
    vs=[];ts=[];uv=[]
    for i in range(4380):
        k=Vector((r.gauss(0.,1.),r.gauss(0.,1.),r.gauss(0.,1.))).normalized()
        x=k.orthogonal().normalized();y=k.cross(x).normalized()
        size=.065+.058*r.random()+.206*r.random()**18
        start=len(vs)
        vs.extend([tuple(k*100+size*(a*x+b*y))for a,b in [(1,1),(-1,1),(-1,-1),(1,-1)]])
        ts.extend([[start,start+2,start+1],[start,start+3,start+2]])
        uv.extend([[(1.,1.),(0.,0.),(0.,1.)],[(1.,1.),(1.,0.),(0.,0.)]])
    build('Stars',vs,ts,uv,'PS_Eventide',False)
sphere();starcat()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(F/'OrbitalSky.blend'),compress=True)

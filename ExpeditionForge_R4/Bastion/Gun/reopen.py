"""Re-open the portable assembly under factory settings. No writes to the source .blend."""
from pathlib import Path
import sys,bpy,math
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from palette import *
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
pin()
assert bpy.app.background
file=OUT/'Bastion.blend'
bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
bpy.context.view_layer.update()
objects=bpy.context.scene.objects
report={'assembly_sha256':sha(file),'images':[],'parts':{},'geometry':{},'contacts':{},'sight':{}}
images=report['images'];parts=report['parts']
for i in bpy.data.images:
    if i.source=='FILE' and i.users:
        assert i.packed_file and i.filepath.startswith('//') and i.size[0]>1,(i.name,i.filepath)
        assert not any(':'in p.filepath for p in i.packed_files)
        images.append(dict(name=i.name,file=i.filepath,size=list(i.size),bytes=i.packed_file.size))
assert images and not bpy.data.libraries
manifest=read(OUT/'Manifest.json')
for name,parent,key,pos in ref.PARTS:
    o=objects[name]
    assert (o.parent.name if o.parent else None)==parent
    assert o['UE']==ref.MESHES[key]
    loc=np.asarray(o.location)*[1,-1,1]; assert np.max(abs(loc-pos))<3e-5
    row=manifest[key];mesh=o.data
    assert len(mesh.vertices)==row['vertices'] and len(mesh.polygons)==row['triangles']
    assert [m.name for m in mesh.materials]==row['slots']
    assert [u.name for u in mesh.uv_layers]==row['uv']
    parts[name]={'parent':parent,'source':row['file'],'triangles':len(mesh.polygons)}
    if key not in report['geometry']:
        x=np.empty((len(mesh.vertices),3),'f')
        mesh.vertices.foreach_get('co',x.ravel());x=x*[1.,-1.,1.]
        err=float(np.max(abs(np.array([x.min(0),x.max(0)])-np.asarray(row['bounds_cm'])))*10)
        assert err<.001,(key,err)
        report['geometry'][key]={'bounds_max_error_mm':err}
assert len(parts)==15 and len(report['geometry'])==10
def tree(obj):
    return BVHTree.FromPolygons([v.co for v in obj.data.vertices], [p.vertices[:] for p in obj.data.polygons],all_triangles=True)
glove=objects['Gloves'];case=objects['Handles'];c=tree(case);g=tree(glove)
hits=len(c.overlap(g));assert hits==0,hits
for hand,p in zip(('left','right'),ref.GRIPS):
    q=Vector((p[0],-p[1],p[2]))
    distances=[]
    for ob,other in [(glove,c),(case,g)]:
        for v in ob.data.vertices:
            a=v.co-q
            if abs(a.z)<8.5 and math.hypot(a.x,a.y)<2.7:
                distances.append(other.find_nearest(v.co)[3]*10.)
    assert len(distances)>50
    report['contacts'][hand]=dict(intersecting_triangle_pairs=hits,near_grip_samples=len(distances),
       closest_vertex_to_surface_mm=min(distances),samples_closer_than_1mm=sum(d<1. for d in distances))
    print(hand,report['contacts'][hand])
eye=objects['Eye'].matrix_world.translation
cam=objects['Bridge'];direction=cam.matrix_world.to_3x3()@Vector((0,0,-1))
assert (eye-cam.matrix_world.translation).length<.0001 and (direction-Vector((1,0,0))).length<.0001
report['sight']={'distance_to_camera_cm':(eye-cam.matrix_world.translation).length,'horizontal_FOV':math.degrees(cam.data.angle_x)}
def capsule(t):
    def s(p):v=max(0.,min(1.,p));return v*v*(3.-2.*v)
    return -ref.HANDLE_TRAVEL*s(t/ref.HANDLE_RISE)*(1.-s((t-ref.HANDLE_RISE)/(ref.HANDLE_RELEASE-ref.HANDLE_RISE)))
sc=bpy.context.scene
v=[];shift=[]
for t in sorted(set(np.linspace(0.,.65,157).tolist()+[ref.HANDLE_RISE,ref.HANDLE_RELEASE])):
    f=1.+60.*t;sc.frame_set(int(f),subframe=f-int(f))
    for node in ('Gloves','Handles'):
        p=objects[node].matrix_world.translation
        v.append(float((p-Vector((capsule(t),0.,ref.PIVOT[2]))).length))
    shift.append(float((objects['Gloves'].matrix_world.translation-objects['Handles'].matrix_world.translation).length))
assert max(v)<.0001 and max(shift)<.0001,(max(v),max(shift))
report['animation']={'verification_samples':len(shift),'max_analytic_error_mm':10.*max(v),'hand_grip_offset_error_mm':10.*max(shift),'peak_cm':ref.HANDLE_TRAVEL,'rise_s':ref.HANDLE_RISE,'end_s':ref.HANDLE_RELEASE}
print(report['animation'])
print('packed',len(images),'parts',len(parts),'sight',report['sight'])
save(LOG/'Assembly.json',report)

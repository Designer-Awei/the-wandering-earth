import bpy,sys,math,json,numpy as np
from pathlib import Path
from mathutils import Vector as V,Matrix
H=Path(__file__).parent.resolve()
P=H.parent
bpy.ops.wm.open_mainfile(filepath=str(P/'Tests'/'ORB_pose.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
fp=sc.objects['FP_Object_106']
assert len(fp.data.vertices)==4830
for o in sc.objects:
 if o.type=='MESH':o.hide_render=o!=fp
fp.hide_set(False)
sc.world=bpy.data.worlds.new('check')
sc.world.color=(.3,.33,.36)
sc.render.engine='CYCLES'
sc.render.threads_mode='FIXED'
sc.render.threads=4
sc.cycles.device='CPU'
sc.cycles.samples=2
sc.cycles.max_bounces=1
sc.cycles.use_denoising=True
sc.render.resolution_percentage=100
sc.render.resolution_x=480
sc.render.resolution_y=270
sc.render.image_settings.file_format='PNG'
cam=bpy.data.objects.new('glance',bpy.data.cameras.new('glance'))
sc.collection.objects.link(cam)
sc.camera=cam
cam.data.lens=17.
cam.data.sensor_width=36.
cam.data.sensor_fit='HORIZONTAL'
cam.data.clip_start=.01
cam.rotation_mode='QUATERNION'
for name,location,energy,size in [('key',(-3,-3,5),370,4),('rim',(3,2,3),450,3),('fill',(3,-3,2),130,1)]:
 l=bpy.data.lights.new(name,'AREA')
 l.energy=energy
 l.shape='DISK'
 l.size=size
 o=bpy.data.objects.new(name,l)
 sc.collection.objects.link(o)
 o.location=location
 o.rotation_euler=(V((0,-.6,1.35))-o.location).to_track_quat('-Z','Y').to_euler()
src=json.loads((H/'ORB_glance.json').read_text())
for t in [1,17,22,31,53,81,110,144]:
 sc.frame_set(t)
 plan=src[t-1]['pose']
 cam.location=plan['eye']
 forward=(V(plan['target'])-cam.location).normalized()
 right=forward.cross(V(plan['up'])).normalized()
 up=right.cross(forward)
 cam.rotation_quaternion=Matrix((right,up,-forward)).transposed().to_quaternion()
 sc.render.filepath=str(H/('glance_'+str(t)+'.png'))
 bpy.ops.render.render(write_still=True)


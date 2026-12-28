exec(open('check.py',encoding='utf8').read().split('qa={}')[0])
sc.render.engine='CYCLES'
sc.render.threads_mode='FIXED'
sc.render.threads=3
sc.cycles.device='CPU'
sc.cycles.samples=2
sc.cycles.use_denoising=True
sc.cycles.max_bounces=2
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.world=bpy.data.worlds.new('neutral')
sc.world.color=(.25,.26,.29)
camd=bpy.data.cameras.new('check')
cam=bpy.data.objects.new('check',camd)
sc.collection.objects.link(cam)
sc.camera=cam
cam.data.clip_start=.014
for name,location,energy,size in [('key',(-3,-3,5),370,4),('rim',(3,2,3),450,3),('fill',(3,-3,2),130,1)]:
 l=bpy.data.lights.new(name,'AREA')
 l.energy=energy
 l.shape='DISK'
 l.size=size
 o=bpy.data.objects.new(name,l)
 sc.collection.objects.link(o)
 o.location=location
 o.rotation_euler=(V((0,-.6,1.35))-o.location).to_track_quat('-Z','Y').to_euler()
for item in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['v1','v38','v68','v112','h1','h68','h112','s112']):
 t=int(item[1:])
 sc.frame_set(t)
 info=pose_info(rig)
 for o in m:o.hide_render=item[0] in 'hg'
 for o in fp:o.hide_render=item[0] not in 'hg'
 sc.render.resolution_x=384
 sc.render.resolution_y=366
 camd.lens=44.
 if item[0] in 'hg':
  cam.location=info['eye']
  target=info['glance' if item[0]=='g' else 'target']
  sc.render.resolution_x=696
  sc.render.resolution_y=392
  camd.lens=17
 elif item[0]=='s':
  cam.location=info['root']+V((2.15,-.4,1.62))
  target=info['root']+V((0,-.12,1.07))
  camd.lens=32
 elif item[0]=='p':
  cam.location=info['root']+V((1.14,-.62,1.69))
  target=info['root']+V((.42,-.18,1.44))
  camd.lens=52
 else:
  cam.location=info['root']+V((1.52,-2.9,1.74))
  target=info['root']+V((0,-.09,1.007))
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 sc.render.filepath=str(here/(item+'.png'))
 bpy.ops.render.render(write_still=True)


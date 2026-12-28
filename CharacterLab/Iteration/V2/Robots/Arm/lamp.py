"""Transitory CPU-only studio for modelling verification."""
import bpy, sys,math
from motion import ROOT, world, WORLD, V, T
from pathlib import Path
def setup(shading='matte',samples=7,ground=False,camera_type='ORTHO'):
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.samples=samples;s.cycles.use_denoising=True;s.cycles.max_bounces=4
    s.cycles.seed=43;s.cycles.sample_clamp_indirect=4.;s.cycles.use_animated_seed=False
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_min_samples=4;s.cycles.adaptive_threshold=.042
    if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=False
    s.render.threads_mode='FIXED';s.render.threads=4
    s.cycles.device='CPU';s.render.film_transparent=False
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.resolution_percentage=100
    s.world=bpy.data.worlds.new('Lookdev');s.world.use_nodes=True
    nt=s.world.node_tree;node=nt.nodes.new;link=nt.links.new
    t=node('ShaderNodeTexEnvironment')
    t.image=bpy.data.images.load(str(Path(bpy.utils.system_resource('DATAFILES'))/'studiolights'/'world'/'studio.exr'))
    sur=nt.nodes.get('Background');sur.inputs['Strength'].default_value=.56;link(t.outputs[0],sur.inputs[0])
    centre=V((0,-.3,1.26));size=2.4
    def softbox(name,offset,x,y,colour,power):
        td=bpy.data.lights.new(name,'AREA');td.energy=power*size*size
        td.color=colour;td.shape='RECTANGLE';td.size=x*size;td.size_y=y*size
        ob=bpy.data.objects.new(name,td);s.collection.objects.link(ob)
        ob.location=centre+V(offset)*size;ob.rotation_euler=(centre-ob.location).to_track_quat('-Z','Y').to_euler()
    softbox('Desk',(-1.85,-1.25,1.43),1.42,.61,(1.,.872,.76),143)
    softbox('Ribbon',(.93,-1.43,1.92),1.21,.27,(.77,.89,1.),75)
    softbox('Lower bounce',(.26,-1.9,-.52),.96,.70,(.79,.86,1.),25)
    softbox('Rim',(.66,1.06,1.37),1.78,.46,(.64,.77,1.),151)
    mix=node('ShaderNodeMixShader');bg=node('ShaderNodeBackground');bg.inputs[0].default_value=(.074,.086,.105,1)
    rays=node('ShaderNodeLightPath');link(rays.outputs['Is Camera Ray'],mix.inputs[0]);link(sur.outputs[0],mix.inputs[1]);link(bg.outputs[0],mix.inputs[2]);link(mix.outputs[0],nt.nodes.get('World Output').inputs[0])
    cd=bpy.data.cameras.new('test');cam=bpy.data.objects.new('test',cd);s.collection.objects.link(cam);s.camera=cam;cd.type=camera_type
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    if ground:
        bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.0008))
        m=bpy.data.materials.new('TEMP_Floor');m.diffuse_color=(.083,.094,.108,1.)
        bpy.context.object.data.materials.append(m)
    def take(label,center,span,offset,w,h):
        ray=(WORLD.to_3x3()@V(offset)).normalized()
        dist=9. if camera_type=='ORTHO' else span*.001*cd.lens/cd.sensor_width
        cam.location=world(T(center)).translation+ray*dist;cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
        cd.ortho_scale=span*.001;s.render.resolution_x=w;s.render.resolution_y=h
        s.render.filepath=str(ROOT/'QA'/f'{label}.png');bpy.ops.render.render(write_still=True)
    return take

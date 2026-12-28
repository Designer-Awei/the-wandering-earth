"""Assemble the source and export an engine snapshot. Launch under Blender 5.3 in background."""
import sys, json, hashlib, struct
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from action import *
import unwrap
def slots():
    out={}
    for key in unwrap.SIZES:
        spec={tag:f'Textures/{key}_{kind}.png' for tag,kind in [('basecolor','BC'),('normal','N'),('orm','ORM')]}
        spec.update(uv=0,two_sided=False)
        if key=='ArmData':spec.update(emissive='Textures/ArmData_E.png',emissive_strength=1.95)
        out[key]=spec
    return out
def bind_materials():
    out={}
    for key,spec in slots().items():
        m=bpy.data.materials.new(key)
        m['atlas']=key
        m.diffuse_color=linear({'ArmShell':'#bbbbae','ArmWorks':'#746e61','ArmParts':'#858687','ArmData':'#35383a'}[key])
        m.use_nodes=True
        n=m.node_tree.nodes;l=m.node_tree.links
        n.clear()
        def node(kind,label,x,y,w=195):
            a=n.new(kind);a.name=label;a.label=label;a.location=(x,y);a.width=w
            return a
        dest=node('ShaderNodeOutputMaterial','Material',810,80)
        bs=node('ShaderNodeBsdfPrincipled','Factory finish',477,100,262)
        l.new(bs.outputs[0],dest.inputs['Surface'])
        col=node('ShaderNodeUVMap','Primary UV',-1140,75);col.uv_map='UV0'
        def image(semantic,y,linear_data):
            path=ROOT/spec[semantic]
            a=node('ShaderNodeTexImage',semantic,-867,y,236)
            im=bpy.data.images.load(str(path),check_existing=True)
            im.colorspace_settings.name='Non-Color' if linear_data else 'sRGB'
            im.pack()
            im['R01_texture']=spec[semantic]
            a.image=im;a.extension='EXTEND'
            l.new(col.outputs[0],a.inputs['Vector'])
            return a.outputs['Color']
        albedo=image('basecolor',578,False)
        orm=image('orm',255,True)
        nm=image('normal',-135,True)
        # Do not multiply occlusion into base colour; Cycles traces the assembled parts.
        split=node('ShaderNodeSeparateColor','AO   /   Roughness   /   Metallic',-518,256,216)
        l.new(orm,split.inputs[0]);l.new(split.outputs[1],bs.inputs['Roughness']);l.new(split.outputs[2],bs.inputs['Metallic'])
        ao=node('NodeReroute','AO - UE only',-148,320)
        l.new(split.outputs[0],ao.inputs[0])
        l.new(albedo,bs.inputs['Base Color'])
        channels=node('ShaderNodeSeparateColor','DirectX tangent',-528,-132,164)
        flip=node('ShaderNodeMath','OpenGL green',-306,-263,154);flip.operation='SUBTRACT';flip.inputs[0].default_value=1.
        combine_n=node('ShaderNodeCombineColor','Blender tangent',-111,-116,172)
        normal=node('ShaderNodeNormalMap','Mapped finish',137,-104,183)
        normal.uv_map='UV0';normal.space='TANGENT'
        l.new(nm,channels.inputs[0])
        l.new(channels.outputs[1],flip.inputs[1])
        l.new(channels.outputs[0],combine_n.inputs[0]);l.new(flip.outputs[0],combine_n.inputs[1]);l.new(channels.outputs[2],combine_n.inputs[2])
        l.new(combine_n.outputs[0],normal.inputs['Color']);l.new(normal.outputs[0],bs.inputs['Normal'])
        if 'emissive' in spec:
            glow=image('emissive',-573,False)
            l.new(glow,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=spec['emissive_strength']
        # Solid mode in the author file must display pigment, never the packed ORM.
        for a in n:a.select=False
        n.active=n.get('basecolor')
        n.active.select=True
        out[key]=m
    return out
def uv_data():
    snapshot=unwrap.CACHE/'surface_coordinates.npz'
    if not snapshot.exists():return unwrap.layout()[0]
    with np.load(snapshot) as f:
        assert list(f['labels'])==[r['group'] for r in records],'Part order changed. Re-project the material atlases.'
        return list(np.split(f['uv'],np.cumsum(f['n'])[:-1]))
def thumb():
    s=bpy.context.scene
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=48
    s.cycles.use_denoising=True;s.cycles.max_bounces=5
    s.render.threads_mode='FIXED';s.render.threads=4
    if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=False
    s.render.resolution_x=1496;s.render.resolution_y=1600;s.render.resolution_percentage=100
    s.render.film_transparent=True
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.world=bpy.data.worlds.new('Diffuse surround')
    s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.4,.447,.5,1)
    s.world.node_tree.nodes.get('Background').inputs[1].default_value=.7
    setup=bpy.data.collections.new('Preview lighting • optional')
    s.collection.children.link(setup)
    def place(data,p,look):
        o=bpy.data.objects.new(data.name,data);setup.objects.link(o)
        o.location=p;o.rotation_euler=(V(look)-V(p)).to_track_quat('-Z','Y').to_euler()
        o.hide_set(True)
        return o
    c=bpy.data.cameras.new('R01 • Camera');c.lens=67
    s.camera=place(c,(-5.3,-3.05,2.91),(0,-.23,1.27))
    for name,p,w,h,e,col in [('Main',(-4,-1.8,4.31),2.54,2.05,645,(1.,.896,.79)),('Dorsal',(2.,.98,3.93),2.13,.53,590,(.73,.862,1.)),('Streak',(-1,1.79,1.72),.43,2.75,138,(.78,.9,1.)),('Fill',(0,-3.32,1.78),1.88,.64,146,(.951,.928,.9))]:
        light=bpy.data.lights.new(name,'AREA');light.energy=e;light.color=col;light.shape='RECTANGLE';light.size=w;light.size_y=h
        place(light,p,(0,-.13,1.18))
    # Camera and lights stay out of the modelling viewport and are never selected for FBX.
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_distance=4.41
            space.region_3d.view_location=(0,-.22,1.22)
            space.region_3d.view_rotation=(V((0,-.22,1.22))-V((-5.28,-3.,3.21))).to_track_quat('-Z','Y')
            space.clip_start=.01;space.clip_end=200.
            space.shading.color_type='TEXTURE'
            space.overlay.show_floor=False
            space.overlay.show_overlays=False
def info():
    for label,path in [('00 • Operator notes',ROOT/'README.md'),('01 • Attribution',ROOT/'THIRD_PARTY.md'),('02 • Apache 2.0',EVIDENCE/'LICENSE')]:
        if path.exists():
            t=bpy.data.texts.new(label);t.write(path.read_text(encoding='utf-8'))
def snapshot(final=True):
    scene=riglib.setup();scene.frame_end=151;scene.render.fps=30
    prep();groups=combine()
    rig=armature();mats=bind_materials()
    uv=uv_data()
    meshes=instantiate(groups,mats,uv,rig)
    anim=bake(rig)
    low,high,size=bounds(meshes)
    print('content bounds / m',low,high,size,flush=True)
    target=ROOT if final else ROOT/'QA'
    # The production file only contains bring-your-own lighting, no support props.
    if 'nofbx' not in ARGS:
        riglib.fbx(rig,meshes,target/(SK+'.fbx'))
        riglib.fbx(rig,[],target/(AN+'.fbx'),anim,1,151)
    riglib.switch(rig,anim);scene.frame_set(1);bpy.context.view_layer.update()
    thumb();info();riglib.select([rig]);rig.select_set(False)
    target.mkdir(exist_ok=True)
    source=target/(SK+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(source),relative_remap=False,compress=True)
    manifest=dict(code='ARM',asset_id='RBT_ARM_01',label='Six-axis service manipulator',size_m=size,min_m=low,max_m=high,unit='m',up='+Z',forward='-Y',
        slots=slots(),loop=True,mesh=SK+'.fbx',animation=AN+'.fbx',source=source.name,fps=30,frame_start=1,frame_end=151,duration_s=5.0,
        triangles=int(sum(len(f)-2 for r in records for f in r['faces'])),bones=len(PARENTS),subassemblies=len(meshes),
        source_notice='Modified ROS-Industrial abb_irb6700_support models; Apache-2.0; see THIRD_PARTY.md and Sources/abb_irb6700_support/LICENSE')
    if final:riglib.writejson(target/'manifest.json',manifest)
    if 'stage' in ARGS:stage(meshes,'surface')
    print('DONE',source,flush=True)
if __name__=='__main__':snapshot('trial' not in ARGS)


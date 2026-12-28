"""Make the D17 enemy rig, source actions, physically lit review scene and neutral inspection cameras."""
from pathlib import Path
import sys,math,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import assembly as A,cutdye as D,bpy,dress
from mathutils import Vector,Matrix
B=A.B;render_dir=B/'Review/D17';render_dir.mkdir(exist_ok=True,parents=True)
source=B/'Source/D17_Interdictor.blend'
def load_actions(path,names):
    with bpy.data.libraries.load(str(path),link=False)as(src,dst):dst.actions=[n for n in src.actions if n in names]
    d={a.name[6:]:a for a in dst.actions}
    for x in d.values():x.use_fake_user=True
    return d
def wardrobe():
    bpy.ops.wm.open_mainfile(filepath=str(A.SUIT),load_ui=False)
    sc=bpy.context.scene;r=next(o for o in sc.objects if o.type=='ARMATURE')
    for o in list(sc.objects):
        if o.type not in ('MESH','ARMATURE') or o.name in ('A_Glass','A_Helmet'):bpy.data.objects.remove(o,do_unlink=True)
    body,suit=D.unit(sc,r)
    r.show_in_front=False;r.data.display_type='OCTAHEDRAL';r.data.show_names=False
    r.hide_set(False);r.hide_viewport=False
    for bone in r.pose.bones:bone.rotation_mode='QUATERNION'
    actions=load_actions(A.ART/'Polar_Motion.blend',['AN_PS_'+k for k in 'Ready SoloReady ShortFocus ShortBurst SoloPulse WalkLeft WalkRight WalkFront LowLeft LowRight Fold Check Suspend ArcLeft ArcRight'.split()])
    if (A.ART/'Cut_Motion.blend').is_file():
        actions.update(load_actions(A.ART/'Cut_Motion.blend',['AN_PS_'+k for k in A.read(B/'Data/Interception.json')]))
    A.set_action(r,actions['Ready']);sc.frame_set(1);bpy.context.view_layer.update()
    c=bpy.data.collections.new('02   /   Equipment  •  D17');sc.collection.children.link(c)
    models={};book={x.name:x for x in body.data.materials}
    with bpy.data.libraries.load(str(A.HW/'Hardware.blend'),link=False)as(src,dst):dst.objects=['SM_PS_Ion']
    ob=dst.objects[0];c.objects.link(ob)
    A.attach(ob,r,'hand_r',A.CLIPS['Ready']['data'][0]['tool']);models['Ion']=ob
    sockets=A.read(B/'Data/FlightSockets.json')
    with bpy.data.libraries.load(str(A.HW/'Intervention.blend'),link=False)as(src,dst):dst.objects=['SM_PS_'+k for k in D.SOURCES.values()]
    sc.frame_set(47);bpy.context.view_layer.update()
    for ob in dst.objects:
        key=ob.name[6:];name=next(n for n,v in D.SOURCES.items()if v==key)
        c.objects.link(ob);models[name]=ob
        socket=sockets[name];A.attach(ob,r,socket['socket'],dict(M=Matrix.Identity(3),p=socket['world']))
    for code,o in models.items():
        for slot in o.material_slots:
            original=slot.material.name.split('.')[0]
            if original not in book:
                mat=slot.material;book[original]=mat;D.finish(mat,original)
            else:slot.material=book[original]
        o.hide_render=False;o.hide_viewport=False;o.hide_set(False)
        o['D17_hook']=o.parent_bone
    A.set_action(r,actions['SoloReady']);sc.frame_set(1)
    sc.render.fps=30;sc.render.fps_base=1.
    sc.frame_start=1;sc.frame_end=97
    return sc,r,models,actions
def lights(sc,r):
    A.addworld(sc)
    cfg=sc.world.node_tree
    for n in cfg.nodes:
        if n.type=='BACKGROUND':
            if n.inputs[0].is_linked:n.inputs[1].default_value=.194
            else:n.inputs[0].default_value=(.028,.04,.049,1.)
    c=bpy.data.collections.new('03   /   Inspection bay');sc.collection.children.link(c)
    def obj(k,d):
        x=bpy.data.objects.new(k,d);c.objects.link(x);return x
    def camera(k,p,t,lens):
        cam=bpy.data.cameras.new(k);cam.lens=lens;cam.clip_start=.01
        ob=obj(k,cam);A.aimed(ob,p,t);return ob
    sc.camera=camera('01  Full',(-1.85,-3.21,1.47),(.0,-.04,.929),61.)
    camera('02  Back',(2.419,3.12,1.58),(.0,.10,.94),65.)
    camera('03  Shell',(1.021,-1.68,1.89),(.0,-.056,1.57),78.)
    camera('04  Side',(4.12,.0,1.52),(.0,-.04,.929),68.)
    camera('05  Front',(-.09,-4.,1.48),(.0,-.04,.936),65.)
    camera('06  Circuit',(-1.182,-1.63,1.62),(.0,-.089,1.47),66.)
    camera('07  Lining',(-1.05,1.66,1.591),(.016,.153,1.37),62.)
    camera('08  Gait',(-2.81,-4.66,1.18),(.0,-.014,.91),46.)
    def area(k,p,t,power,w,h,c):
        l=bpy.data.lights.new(k,'AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=power;l.color=c
        x=obj(k,l);A.aimed(x,p,t)
    area('A / soft bank',(-1.92,-2.53,3.63),(0.,0.,1.35),245.,1.77,2.07,(1.,.894,.747))
    area('B / cool rim',(1.375,.94,2.47),(0.,0.,1.17),298.,.884,2.37,(.57,.78,1.))
    area('C / diffusion card',(.1,.04,4.33),(0.,-.15,.73),97.,2.2,1.88,(.764,.917,1.))
    area('D / detail strip',(1.83,-1.78,1.49),(.15,-.35,1.39),62.,.43,1.81,(.671,.829,.912))
    area('E / reflected warmth',(-1.45,1.67,1.64),(0.,.15,1.32),96.,.87,2.43,(1.,.555,.298))
    area('F / overhead glow',(.21,1.61,2.82),(0.,1.28,0.),68.,2.3,1.08,(.521,.787,.981))
    # Continuous floor sweep in a circle so all inspection views retain contact shadows.
    v=[];f=[];N=96
    for i in range(N):
        t=i/N*math.tau
        for radius,z in [(2.17,0.),(2.64,.017),(2.95,.144),(3.32,.41),(3.59,.97),(3.73,1.74),(4.17,6.94)]:
            v.append((radius*math.cos(t),radius*math.sin(t),z-.001))
    f.append(tuple(range(0,N*7,7)))
    for i in range(N):
        p=i*7;q=(i+1)%N*7
        for j in range(6):f.append((p+j,p+j+1,q+j+1,q+j))
    plane=bpy.data.meshes.new('Sweep')
    plane.from_pydata(v,[],f);plane.update()
    for poly in plane.polygons:poly.use_smooth=True
    ground=obj('Floor',plane);material=bpy.data.materials.new('D17   /   booth');material.use_nodes=True
    p=material.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(.038,.054,.065,1.);p.inputs['Roughness'].default_value=.73
    plane.materials.append(material)
    # All cameras outside the cove still see its far wall.
    material.use_backface_culling=True
    t=material.node_tree;geo=t.nodes.new('ShaderNodeNewGeometry');m=t.nodes.new('ShaderNodeMixShader');clear=t.nodes.new('ShaderNodeBsdfTransparent')
    t.links.new(geo.outputs['Backfacing'],m.inputs[0]);t.links.new(p.outputs[0],m.inputs[1]);t.links.new(clear.outputs[0],m.inputs[2]);t.links.new(m.outputs[0],t.nodes.get('Material Output').inputs[0])
    for ob in bpy.context.view_layer.objects:ob.select_set(False)
    r.select_set(True);bpy.context.view_layer.objects.active=r
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                a.spaces.active.overlay.show_overlays=False;a.spaces.active.region_3d.view_perspective='CAMERA'
    sc.render.engine='CYCLES';sc.cycles.samples=40;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5
    sc.render.resolution_x=1440;sc.render.resolution_y=1920;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
    sc.render.filepath='//D17/D17_';sc.view_settings.view_transform='AgX'
def build(save=False):
    sc,r,models,a=wardrobe();lights(sc,r)
    report={'bones':len(r.data.bones),'objects':{},'actions':{n:[round(v)for v in act.frame_range]for n,act in a.items()}}
    for o in sc.objects:
        if o.type=='MESH'and o.name!='Floor':
            o.data.calc_loop_triangles()
            report['objects'][o.name]={'vertices':len(o.data.vertices),'triangles':len(o.data.loop_triangles),'parent':o.parent_bone,'materials':list(o.data.materials.keys())}
    assert report['bones']==70 and len(report['objects'])==6
    if save:
        if 'D17Fall'in a:
            from cutreel import sequence
            sequence(sc,r,models,a,report)
        for mat in bpy.data.images:
            if mat.source=='FILE'and mat.users and not mat.packed_file:mat.pack()
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True)
    A.dump('D17_Model.json',report)
    print('D17 READY',report['bones'],sum(i['triangles']for i in report['objects'].values()))
    return sc,r,a
def openit():
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
    sc=bpy.context.scene;r=next(o for o in sc.objects if o.type=='ARMATURE')
    a={o.name[6:]:o for o in bpy.data.actions if o.name.startswith('AN_PS_')}
    assert not [i.name for i in bpy.data.images if i.source=='FILE' and i.users and not i.packed_file]
    assert len(r.data.bones)==70 and len(a)>=24
    print('REOPEN',len(r.data.bones),len(a),sc.frame_end,flush=True)
    return sc,r,a
def render(sc,r,a,names):
    quick='fine'not in names
    for param in names:
        if not param[0].isdigit():continue
        value=param.split(':');i=int(value[0])
        label=(value[1]if len(value)>1 else 'SoloReady');t=int(value[2])if len(value)>2 else 1
        camera=next(o for o in sc.objects if o.type=='CAMERA'and o.name.startswith('%02d '%i))
        A.set_action(r,a[label]);sc.frame_set(t);sc.camera=camera
        if label.startswith('D17'):
            spec=A.read(B/'Checks/D17_Model.json')
            where=next((mark['first']+t-1 for mark in spec.get('montage',[])if mark['action']==label),1)
            for mat in bpy.data.materials:
                if not mat.name.startswith('PS_Flux')or not mat.use_nodes:continue
                nt=mat.node_tree
                if not nt.animation_data or not nt.animation_data.action:continue
                act=nt.animation_data.action
                for layer in act.layers:
                    for strip in layer.strips:
                        for bag in strip.channelbags:
                            for fc in bag.fcurves:
                                nm=fc.data_path.rsplit('.',1)[0]
                                socket=nt.path_resolve(nm)
                                if socket.type=='RGBA':socket.default_value[fc.array_index]=fc.evaluate(where)
                                else:socket.default_value=fc.evaluate(where)
                for layer in act.layers:
                    for strip in layer.strips:
                        for bag in strip.channelbags:
                            for fc in bag.fcurves:fc.mute=True
        if label=='D17Fall' and t>41:
            A.aimed(camera,(-1.85,-3.21,1.38),(.0,.12,.5));camera.data.lens=77.
        sc.render.resolution_x,sc.render.resolution_y=(1872,1320)if i in (3,6,7)else(1320,1800)if i<8 else(1920,1080)
        sc.render.resolution_percentage=36 if quick else 100
        sc.cycles.samples=6 if quick else 26;sc.cycles.max_bounces=4 if quick else 7
        path=render_dir/(f'K{i}_{label}_{t}'+('_s'if quick else'')+'.png')
        sc.render.filepath=str(path);bpy.ops.render.render(write_still=True)
        print('FRAME',str(path),flush=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    sc,r,a=openit()if 'open'in args else build('save'in args)
    render(sc,r,a,args)

"""Editable first-person and full-body source scene with the original skinned suit and imported UE actions."""
from pathlib import Path
import bpy,math,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import dress
from mathutils import Vector,Matrix,Quaternion
B=Path(__file__).resolve().parents[1];V2=B.parent/'CharacterLab/Iteration/V2'
HW=B/'Art/Hardware';ART=B/'Art'
SURFACE=V2/'Robots/Relay/Source'
SUIT=V2/'Blender/Characters/SH/SH_01_Cabin.blend'
DEST=B/'Source/PolarShift_Pilot.blend'
DEST.parent.mkdir(exist_ok=True)
def read(f):return json.loads(f.read_text(encoding='utf8'))
CLIPS=read(B/'Data/Actions.json')
def dump(n,data):(B/'Checks'/n).write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
def addworld(sc):
    world=bpy.data.worlds.new('07  |  Broad light');sc.world=world;world.use_nodes=True
    d=world.node_tree;nodes=d.nodes;link=d.links.new
    light=nodes.get('Background');light.inputs['Strength'].default_value=.22
    tex=nodes.new('ShaderNodeTexEnvironment');tex.location=(-765,23)
    image=bpy.data.images.load(str(SURFACE/'empty_warehouse_01_hdri.hdr'),check_existing=True);tex.image=image
    link(tex.outputs[0],light.inputs[0])
    path=nodes.new('ShaderNodeLightPath');path.location=(-756,378)
    mix=nodes.new('ShaderNodeMixShader');mix.location=(243,221)
    sky=nodes.new('ShaderNodeBackground');sky.location=(-21,483)
    sky.inputs[0].default_value=(.029,.047,.067,1.)
    link(path.outputs['Is Camera Ray'],mix.inputs[0]);link(light.outputs[0],mix.inputs[1]);link(sky.outputs[0],mix.inputs[2])
    target=nodes.get('World Output');target.location=(523,232)
    link(mix.outputs[0],target.inputs[0])
def shade(mat,code,amber=False,transit=False):
    ref=transit=='ref'
    mat.use_nodes=True;db=mat.node_tree;db.nodes.clear();link=db.links.new
    def node(k,x,y):
        n=db.nodes.new('ShaderNode'+k);n.location=(x,y);return n
    out=node('OutputMaterial',804,61)
    p=node('BsdfPrincipled',431,102);link(p.outputs[0],out.inputs[0])
    p.inputs['Base Color'].default_value=(.124,.136,.157,1.);p.inputs['Roughness'].default_value=.49
    def uv(k,x,y):
        n=node('UVMap',x,y);n.uv_map=k;return n.outputs[0]
    def tex(path,x,y,coords,raw=False):
        img=bpy.data.images.load(str(path),check_existing=True)
        if raw:img.colorspace_settings.name='Non-Color'
        n=node('TexImage',x,y);n.image=img;link(coords,n.inputs[0]);return n.outputs[0]
    def separate(a,x,y):
        n=node('SeparateColor',x,y);link(a,n.inputs[0]);return n.outputs
    def mix(a,b,w,x,y,op='MULTIPLY'):
        n=node('MixRGB',x,y);n.blend_type=op;n.inputs[0].default_value=w
        link(a,n.inputs[1]);link(b,n.inputs[2]);return n.outputs[0]
    def func(op,x,y,a,b=None):
        n=node('Math',x,y);n.operation=op
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:link(v,n.inputs[i])
        return n.outputs[0]
    if code in (*dress.TILES,'PS_Patch','PS_Under'):
        dress.shade(mat,code);return
    if code=='PS_Lens':
        p.inputs['Transmission Weight'].default_value=.97;p.inputs['IOR'].default_value=1.482
        p.inputs['Roughness'].default_value=.092;p.inputs['Base Color'].default_value=(.675,.755,.795,1.)
        return
    if code in ('PS_Alloy','PS_Enamel'):
        a=uv('Swatch',-1711,613);b=uv('Details',-1711,-327)
        color=tex(HW/'T_PS_Alloy_BC.png',-1308,775,a)
        occ=separate(tex(HW/'T_PS_Alloy_ORM.png',-1310,403,a,True),-842,332)
        emission=tex(HW/'T_PS_Alloy_E.png',-1301,107,a)
        grain=tex(SURFACE/'metal_plate_02_Diffuse.jpg',-1307,-253,b)
        detail=separate(tex(SURFACE/'metal_plate_02_arm.jpg',-1289,-575,b,True),-843,-554)
        norm=separate(tex((dress.D/'T_PS_Transit_N.png' if transit else SURFACE/'metal_plate_02_nor_dx.jpg'),-1301,-922,b,True),-824,-890)
        fix=node('CombineColor',-288,-887)
        link(norm[0],fix.inputs[0]);link(func('SUBTRACT',-563,-991,1.,norm[1]),fix.inputs[1]);link(norm[2],fix.inputs[2])
        bump=node('NormalMap',35,-653);bump.uv_map='Details';bump.inputs[0].default_value=.32 if ref else .65;link(fix.outputs[0],bump.inputs[1]);link(bump.outputs[0],p.inputs['Normal'])
        if code=='PS_Enamel':
            f=dress.D
            detail=separate(tex(f/('T_PS_Transit_ORM.png' if transit else 'T_PS_Film_ORM.png'),-1451,-1331,b,True),-811,-1273)
            grain=tex(f/('T_PS_Transit_BC.png'if transit else 'T_PS_Film_BC.png'),-1437,-1675,b)
            wear=separate(uv('Wear',-1902,1392),-1482,1337)
            # Lighter polished corners, graphite subsurface on worn porcelain, dark contact grime in recesses.
            rough=func('MULTIPLY',-545,148,occ[1],.786)
            rough=func('ADD',-209,109,rough,func('MULTIPLY',-570,-218,func('SUBTRACT',-813,-281,detail[1],.47),.379 if ref else .64))
            rough=func('ADD',-225,-175,rough,.081 if ref else .103 if transit else .045)
            ink=func('ADD',-847,1084,func('MULTIPLY',-1201,1206,wear[0],.571 if ref else .666 if transit else .67),detail[2])
            scuff=func('MULTIPLY',-345,1104,func('MAXIMUM',-608,1125,func('SUBTRACT',-837,941,ink,1.032 if ref else .848 if transit else .823),0.),1.21 if ref else 1.318 if transit else 1.722)
            surface=mix(color,grain,.241 if ref else .917,-631,732)
            surface=mix(surface,occ[0],.676 if ref else .584 if transit else .337,-403,688)
            c=node('RGB',-436,458);c.outputs[0].default_value=(.208,.211,.21,1.)if transit else(.298,.303,.301,1.)
            sel=node('MixRGB',-88,647);link(scuff,sel.inputs[0]);link(surface,sel.inputs[1]);link(c.outputs[0],sel.inputs[2]);surface=sel.outputs[0]
            link(rough,p.inputs['Roughness'])
            metal=func('MAXIMUM',79,415,occ[2],scuff)
            link(metal,p.inputs['Metallic'])
        else:
            link(occ[2],p.inputs['Metallic']);link(mix(occ[1],detail[1],.27,-251,13,'MIX'),p.inputs['Roughness'])
            surface=mix(color,grain,.538,-587,719);surface=mix(surface,occ[0],.65,-307,688)
        link(surface,p.inputs['Base Color'])
        link(emission,p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=4.5
    elif code=='PS_Ink':
        art=tex(HW/'T_PS_Ink.png',-315,429,uv('Details',-705,50))
        link(art,p.inputs['Base Color'])
        p.inputs['Metallic'].default_value=.128;p.inputs['Roughness'].default_value=.516
    elif code=='PS_Scrim':
        a=uv('Swatch',-1774,430);b=uv('Details',-1745,-107)
        cloth=tex(HW/'T_PS_Fabric.png',-1394,831,b)
        occ=separate(tex(HW/'T_PS_Alloy_ORM.png',-1321,377,a,True),-844,341)
        norm=separate(tex(HW/'T_PS_Stitch.png',-1301,-283,b,True),-824,-191)
        fix=node('CombineColor',-289,-267)
        link(norm[0],fix.inputs[0]);link(func('SUBTRACT',-546,-207,1.,norm[1]),fix.inputs[1]);link(norm[2],fix.inputs[2])
        bump=node('NormalMap',35,-292);bump.uv_map='Details';bump.inputs[0].default_value=.75;link(fix.outputs[0],bump.inputs[1]);link(bump.outputs[0],p.inputs['Normal'])
        link(mix(cloth,occ[0],1.,-658,722),p.inputs['Base Color'])
        p.inputs['Roughness'].default_value=.415
        if 'Sheen Weight' in p.inputs:p.inputs['Sheen Weight'].default_value=.087
    elif code=='PS_Stencil':
        d=tex(HW/'T_PS_Marks.png',-291,283,uv('Details',-630,65))
        link(d,p.inputs['Base Color']);link(d,p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.14
    else:
        tint=(1.,.305,.051,1.)if amber else(.017,.683,1.,1.)
        p.inputs['Base Color'].default_value=tint;p.inputs['Emission Color'].default_value=tint
        p.inputs['Emission Strength'].default_value=2.71
        if code=='PS_Meter':
            x=separate(uv('Details',-1328,-76),-1089,-116)[0]
            bands=func('LESS_THAN',-316,-228,func('FRACT',-576,-221,func('MULTIPLY',-838,-243,x,16.)),.77)
            link(func('MULTIPLY',-56,-212,bands,2.98),p.inputs['Emission Strength'])
def aimed(ob,xyz,target):
    ob.location=Vector(xyz);ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
def set_action(rig,a):
    rig.animation_data_create();rig.animation_data.action=a
    if a and a.slots:rig.animation_data.action_slot=a.slots[0]
coord=Matrix(((0.,-1.,0.),(-1.,0.,0.),(0.,0.,1.)))
flip=Matrix.Diagonal((1.,-1.,1.))
def placement(data):
    t=(coord@Matrix(data['M'])@flip).to_4x4()
    t.translation=coord@Vector(data['p'])*.01
    return t@Matrix.Diagonal((.01,.01,.01,1.))
def attach(mesh,rig,bone,at):
    mesh.parent=rig;mesh.parent_type='BONE';mesh.parent_bone=bone
    bpy.context.view_layer.update();mesh.matrix_world=placement(at)
    bpy.context.view_layer.update()
def setdisplay(rig,objects):
    sc=bpy.context.scene
    out={}
    for code,ob in objects.items():
        out[code]=dict(bone=ob.parent_bone,parent=ob.parent.name if ob.parent else '',materials=[s.name for s in ob.material_slots])
    return out
def buildbase():
    bpy.ops.wm.open_mainfile(filepath=str(SUIT),load_ui=False)
    sc=bpy.context.scene
    for m in list(sc.objects):
        if m.type not in ('MESH','ARMATURE'):bpy.data.objects.remove(m,do_unlink=True)
    r=next(ob for ob in sc.objects if ob.type=='ARMATURE')
    dress.fit(sc,r)
    for k in ['A_Glass','A_Helmet']:bpy.data.objects.remove(sc.objects[k],do_unlink=True)
    r.show_in_front=False;r.data.display_type='OCTAHEDRAL';r.data.show_names=False
    r.hide_set(False);r.hide_viewport=False
    for bone in r.pose.bones:bone.rotation_mode='QUATERNION'
    with bpy.data.libraries.load(str(ART/'Polar_Motion.blend'),link=False) as (src,dst):dst.actions=[n for n in src.actions if n.startswith('AN_PS_')]
    acts={a.name[6:]:a for a in dst.actions};assert set(acts)==set(CLIPS)
    for a in acts.values():a.use_fake_user=True
    set_action(r,acts['Ready']);sc.frame_set(1);bpy.context.view_layer.update()
    c=bpy.data.collections.new('02   /   Interchangeable equipment');sc.collection.children.link(c)
    with bpy.data.libraries.load(str(HW/'Hardware.blend'),link=False)as (src,dst):dst.objects=['SM_PS_Lux','SM_PS_Ion','SM_PS_Cell']
    models={}
    for ob in dst.objects:
        c.objects.link(ob);code=ob.name[6:];models[code]=ob
        aux=code=='Cell'
        attach(ob,r,'hand_l'if aux else'hand_r',CLIPS['Ready']['data'][0]['pod'if aux else 'tool'])
    sockets=read(B/'Data/FlightSockets.json')
    with bpy.data.libraries.load(str(HW/'SuitKit.blend'),link=False)as (src,dst):dst.objects=['SM_PS_'+k for k in sockets]
    sc.frame_set(47);bpy.context.view_layer.update()
    for ob in dst.objects:
        c.objects.link(ob);code=ob.name[6:];models[code]=ob
        socket=sockets[code]
        attach(ob,r,socket['socket'],dict(M=Matrix.Identity(3),p=socket['world']))
    sc.frame_set(1)
    material={}
    for code,ob in models.items():
        for s in ob.material_slots:
            k=s.name.split('.')[0]
            if k in material:s.material=material[k] if code in sockets else s.material
            flag=code=='Ion'and k in ('PS_Flux','PS_Meter')
            name=k+('_Amber'if flag else'')
            if name not in material:
                mat=s.material.copy()if flag else s.material
                if flag:mat.name=name
                shade(mat,k,flag);material[name]=mat
            s.material=material[name]
    return sc,r,models,acts

def verify(sc,r,models,acts,full=True):
    assert len(r.data.bones)==70 and len(acts)==len(CLIPS)
    posmax=0.;rotmax=0.;n=0;clip={}
    for k,a in acts.items():
        set_action(r,a);peak=0.
        dat=CLIPS[k]['data']
        for j in range(len(dat)) if full else [0,len(dat)//2,len(dat)-1]:
            sc.frame_set(j+1);bpy.context.view_layer.update()
            for name,ob in models.items():
                if name not in ('Ion','Lux','Cell'):continue
                ref=placement(dat[j]['pod'if name=='Cell'else'tool'])
                loc=(ref.translation-ob.matrix_world.translation).length*1000
                rr=(ob.matrix_world.to_quaternion().rotation_difference(ref.to_quaternion()))
                # Use only the vector part for a stable comparison around zero angle.
                ang=math.degrees(2*math.asin(min(1.,math.sqrt(rr.x**2+rr.y**2+rr.z**2))))
                peak=max(peak,loc);rotmax=max(rotmax,ang);n+=1
        clip[k]=peak;posmax=max(peak,posmax)
    report=dict(checks=n,position_mm=posmax,angle_deg=rotmax,clips=clip)
    dump('BlenderAttach.json',report)
    print('BLENDER MOUNTS',n,posmax,rotmax,flush=True)
    assert posmax<.052 and rotmax<.014
    return report
def montage(sc,r,models,acts):
    def pose():return [(b.rotation_quaternion.copy(),b.location.copy())for b in r.pose.bones]
    root=list(r.pose.bones.keys()).index('root')
    vec=r.data.bones['root'].matrix_local.to_3x3().transposed()@Vector((0,0,1))
    def sample(k):
        set_action(r,acts[k]);p=[]
        for t in range(CLIPS[k]['frames']):
            sc.frame_set(t+1);row=pose()
            if k in ('Suspend','Push','Coast','ArcLeft','ArcRight','Ascend','Descend','Check'):
                row[root]=(row[root][0],row[root][1]+vec*(.184+.036*math.sin(t*.071)))
            if k=='Lift':
                u=t/(CLIPS[k]['frames']-1)
                row[root]=(row[root][0],row[root][1]+vec*(.844*4.*u*(1.-u)))
            p.append(row)
        if CLIPS[k].get('stride_cm'):
            speed=112. if k.startswith('Low')else 181. if k.startswith('Walk')else 424. if k=='RunFront'else 402.8 if k.startswith('RunFront')else 360.4
            frames=max(4,round(CLIPS[k]['stride_cm']*30./speed))
            loop=[p[0]]
            for j in range(1,frames):
                x=j*(len(p)-1)/frames
                lo=int(x);f=x-lo
                loop.append([(a.slerp(c,f),b.lerp(d,f))for (a,b),(c,d)in zip(p[lo],p[lo+1])])
            p=loop+[p[-1]]
        return p
    sequence=[];markers=[];switches=[]
    sc.timeline_markers.clear()
    def add(k,first=0,count=0,reps=1,transition=0,title=''):
        p=sample(k)
        if k=='Switch' and 'SoloSwitch'in acts:
            swing=sample('SoloSwitch')
            p=swing[:12]+p[12:]if switches else p[:12]+swing[12:]
        clip=p[first:first+count]if count else p[first:]
        if transition and sequence:
            end=sequence[-1]
            for i in range(transition):
                f=(i+1)/(transition+1);f=f*f*(3.-2.*f)
                sequence.append([(a.slerp(c,f),b.lerp(d,f))for (a,b),(c,d) in zip(end,clip[0])])
        if title:
            markers.append([len(sequence)+1,title]);sc.timeline_markers.new(title,frame=len(sequence)+1)
        if k=='Switch':switches.append(len(sequence)+1+12)
        for i in range(reps):sequence.extend(clip if i==0 else clip[1:])
    add('Ready',0,37,title='01   待机')
    add('Focus',0,26,transition=7,title='02   瞄准')
    add('AimedPulse',reps=2)
    add('Ready',0,12,transition=6)
    add('Exchange',title='03   换芯')
    add('Switch',title='04   切换')
    add('ShortFocus',0,18,transition=6,title='05   短款聚焦')
    add('ShortBurst',reps=2)
    add('SoloReady',0,12,transition=6)
    add('SoloExchange',title='05B   ION 侧向补能')
    add('Switch',transition=4,title='06   返回长款')
    add('Fold',0,26,transition=7,title='07   下蹲')
    add('LowFront',reps=2,transition=6)
    add('WalkFront',reps=2,transition=7,title='08   行走')
    add('WalkLeft',reps=2,transition=5,title='09   左移')
    add('RunFrontL',reps=3,transition=5,title='10   斜向冲刺')
    add('RunFront',reps=3,transition=5,title='11   冲刺')
    add('Lift',transition=4,title='12   跳跃')
    add('Land',transition=1,title='13   缓冲落地')
    add('Ready',transition=5,first=0,count=29)
    add('SwivelRight',transition=6,title='14   右转踏步')
    add('SwivelLeft',transition=5,title='15   左转踏步')
    # Keep the original local limb animations on their own tracks. In the review
    # action, lift the root as one piece to leave room for the trailing boot.
    for j,(k,name) in enumerate(zip(('Suspend','Push','Coast','ArcLeft','ArcRight','Ascend','Descend','Check'),('悬浮','推进','滑行','左倾','右倾','上升','下降','制动')),16):
        add(k,transition=12 if j>16 else 21,title=f'{j}   {name}',count=52)
    add('Ready',transition=22,first=0,count=29,title='24   回到地面')
    a=bpy.data.actions.new('STUDIO   |   动作串联预览');a.use_fake_user=True;set_action(r,a)
    previous={};special={'root','pelvis','foot_ik_r','foot_ik_l','knee_pt_l','knee_pt_r'}
    for k,row in enumerate(sequence):
        for bone,(q,p)in zip(r.pose.bones,row):
            if bone.name in previous and q.dot(previous[bone.name])<0:q=-q
            bone.rotation_quaternion=q;previous[bone.name]=q.copy()
            bone.keyframe_insert('rotation_quaternion',frame=k+1,group=bone.name)
            if bone.name in special:
                bone.location=p;bone.keyframe_insert('location',frame=k+1,group=bone.name)
    models['Cell'].hide_viewport=models['Cell'].hide_render=False
    for n in ['Ion','Lux']:
        ob=models[n];default=(n=='Ion')
        for frame,hidden in [(1,default),(switches[0],not default),(switches[1],default)]:
            ob.hide_viewport=ob.hide_render=hidden
            ob.keyframe_insert('hide_viewport',frame=frame);ob.keyframe_insert('hide_render',frame=frame)
    sc.frame_start=1;sc.frame_end=len(sequence);sc.render.fps=30;sc.render.fps_base=1.
    sc.frame_set(1);bpy.context.view_layer.update()
    return dict(clips=len(CLIPS),markers=markers,equipment=switches,frames=len(sequence))
def studio(sc,r):
    addworld(sc)
    wide=bpy.context.view_layer
    wide.name='01   /   Full body'
    body=bpy.data.collections.new('01a   /   Character')
    hands=bpy.data.collections.new('01b   /   Sleeves')
    for item in [body,hands]:sc.collection.children.link(item)
    for k in ['A_Sleeves','A_Spacesuit','SH_Front','SH_Cover','SM_PS_Crown','SM_PS_Yoke','SM_PS_Jet']:
        ob=sc.objects[k]
        ob.hide_viewport=ob.hide_render=False
        for coll in list(ob.users_collection):coll.objects.unlink(ob)
        (hands if k in ('A_Sleeves','SH_Front')else body).objects.link(ob)
        ob.hide_set(False,view_layer=wide)
    wide.layer_collection.children[hands.name].exclude=True
    near=sc.view_layers.new('02   /   Hands')
    near.layer_collection.children[body.name].exclude=True
    near.layer_collection.children[hands.name].exclude=False
    near.use=False
    sc.objects['A_Sleeves'].hide_set(False,view_layer=near)
    bpy.context.view_layer.update()
    c=bpy.data.collections.new('03   /   Studio');sc.collection.children.link(c)
    def obj(k,d):
        ob=bpy.data.objects.new(k,d);c.objects.link(ob);return ob
    def camera(k,p,t,lens):
        cam=bpy.data.cameras.new(k);cam.lens=lens;cam.clip_start=.01
        ob=obj(k,cam);aimed(ob,p,t);return ob
    sc.camera=camera('CAM 01   |   Fabric and motion',(2.77,-3.64,1.61),(0.,-.10,1.),36.5)
    jump=next(m.frame for m in sc.timeline_markers if m.name.startswith('12 '))
    for f,z,lens in [(1,1.,36.5),(jump-9,1.,36.5),(jump+14,1.586,34.5),(jump+38,1.,36.5),(sc.frame_end,1.,36.5)]:
        aimed(sc.camera,(2.77,-3.64,1.61),(0.,-.10,z));sc.camera.data.lens=lens
        sc.camera.keyframe_insert('rotation_euler',frame=f)
        sc.camera.data.keyframe_insert('lens',frame=f)
    sc.frame_set(1)
    camera('CAM 02   |   Thumb and energy cell',(-1.32,-1.87,1.625),(0.,-.352,1.394),68.)
    camera('CAM 03   |   Near eye',(0.,-.030,1.624),(0.,-1.,1.624),18.)
    camera('CAM 04   |   ION close',(1.122,-.224,1.834),(.0,-.409,1.425),59.)
    def area(k,p,t,n,s,z,col):
        light=bpy.data.lights.new(k,'AREA');light.shape='RECTANGLE';light.size=s;light.size_y=z;light.energy=n;light.color=col
        ob=obj(k,light);aimed(ob,p,t)
    area('A  White bank',(1.76,-2.29,3.32),(0.,0.,1.2),188.,2.1,1.45,(1.,.902,.803))
    area('B  Edge',(-1.4,.89,2.754),(0.,0.,1.27),231.,1.21,2.64,(.572,.761,1.))
    area('C  Top',(.03,.24,4.12),(0.,-.11,.77),105.,1.94,2.27,(.887,.956,1.))
    area('D  Card',(-1.36,-1.63,1.5),(.15,-.5,1.43),40.,1.72,.93,(.629,.848,.962))
    v=Vector((2.77,-3.64,0.)).normalized();side=Vector((-v.y,v.x,0.))
    profile=[(16.,0.),(-2.7,0.)]+[(-2.7-2.4*math.sin(i*math.pi/64.),2.4*(1.-math.cos(i*math.pi/64.)))for i in range(1,33)]+[(-5.1,20.)]
    vs=[tuple(v*depth+side*u+Vector((0.,0.,z)))for depth,z in profile for u in [-25.,25.]]
    plane=bpy.data.meshes.new('Studio sweep')
    plane.from_pydata(vs,[],[(n,n+1,n+3,n+2)for n in range(0,len(vs)-2,2)])
    for poly in plane.polygons:poly.use_smooth=True
    plane.update()
    ground=obj('Floor',plane);material=bpy.data.materials.new('Studio   /   graphite');material.use_nodes=True
    p=material.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(.019,.031,.043,1.);p.inputs['Roughness'].default_value=.531
    plane.materials.append(material)
    sc.render.engine='CYCLES';sc.cycles.samples=40;sc.cycles.use_denoising=True
    sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.filepath='//Review/PS_'
    sc.view_settings.view_transform='AgX'
    for ob in bpy.context.view_layer.objects:ob.select_set(False)
    r.select_set(True);bpy.context.view_layer.objects.active=r
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active;sp.overlay.show_overlays=False
                sp.region_3d.view_location=Vector((0.,-.112,1.088));sp.region_3d.view_distance=3.03;sp.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion()
                sp.shading.type='SOLID';sp.shading.color_type='TEXTURE';sp.shading.show_cavity=True
                sp.clip_start=.01;sp.clip_end=100.
    for ob in sc.objects:
        if ob.type=='MESH':
            for mat in ob.data.materials:
                if not mat or not mat.node_tree:continue
                for n in mat.node_tree.nodes:
                    if n.bl_idname=='ShaderNodeTexImage' and n.image and (n.image.name.endswith('_BC.png')or 'Marks'in n.image.name or 'Ink'in n.image.name or 'Fabric'in n.image.name):
                        mat.node_tree.nodes.active=n;break
    s=bpy.data.texts.new('00  预览说明')
    s.write(f'Polar Shift | 07  动作台\n空格播放串联动作，时间轴上有章节标记。\n选中 Armature，在动作编辑器中切换 AN_PS_ 开头的 {len(CLIPS)} 段源动作。时间轴从 LUX 开始，切换段自动更换道具。需要时可在大纲视图切换装备的可见性。\n默认带舱外背包。隐藏 SM_PS_Jet 可预览地面造型。第三人称与手部相机都在 Studio 集合。切换到右上角 02 / Hands 视图层后可以单独观察手臂，再切到 CAM 03 检查近眼构图。渲染默认只启用 01 / Full body。\n第 246 至 297 帧展示 ION 独立补能。左手携带同一枚可复用能量芯，第 274 至 280 帧可以用 CAM 04 检查接触。第 14、15 段是转向时的双脚动作，接下来是 8 种失重姿态。这里展示局部骨架运动，转向、跳跃和飞行轨迹由 UE 在实际运行时计算。\n如需再分发，请保留同目录随附的来源和许可文档。\n')
def main():
    sc,r,models,acts=buildbase()
    report=verify(sc,r,models,acts,False)
    summary=montage(sc,r,models,acts);studio(sc,r)
    for image in list(bpy.data.images):
        if image.source=='FILE' and image.users and not image.packed_file:image.pack()
    for a in bpy.data.actions:
        if a.name.startswith('AN_PS_'):assert a.use_fake_user
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True)
    dump('Assembly.json',dict(summary=summary,parts=setdisplay(r,models),sample=report))
    print('ASSEMBLY',summary,DEST.stat().st_size)
def check(render=False):
    bpy.ops.wm.open_mainfile(filepath=str(DEST),load_ui=False)
    sc=bpy.context.scene;r=next(x for x in sc.objects if x.type=='ARMATURE')
    acts={a.name[6:]:a for a in bpy.data.actions if a.name.startswith('AN_PS_')}
    models={i:bpy.data.objects['SM_PS_'+i]for i in ['Lux','Ion','Cell']}
    assert 'A_Sleeves'not in sc.view_layers[0].objects and 'SH_Cover'in sc.view_layers[0].objects
    assert 'A_Sleeves'in sc.view_layers[1].objects and 'SH_Cover'not in sc.view_layers[1].objects and 'SH_Front'in sc.view_layers[1].objects
    demo=r.animation_data.action
    # Hidden objects skip depsgraph evaluation. Verify both placements with both meshes temporarily evaluated.
    toggles={n:ob.animation_data.action for n,ob in models.items() if ob.animation_data}
    for n in toggles:
        set_action(models[n],None);models[n].hide_viewport=False
    bpy.context.view_layer.update()
    report=verify(sc,r,models,acts)
    for n,a in toggles.items():set_action(models[n],a)
    set_action(r,demo)
    for j,ion in [(1,False),(196,True),(sc.frame_end,False)]:
        sc.frame_set(j);assert models['Lux'].hide_render==ion and models['Ion'].hide_render!=ion and not models['Cell'].hide_render
    missing=[im.name for im in bpy.data.images if im.source=='FILE' and im.users and not im.packed_file]
    assert not missing,missing
    if render:
        sc.render.resolution_percentage=65;sc.cycles.samples=9;sc.cycles.max_bounces=4
        sc.frame_set(20 if 'jump'not in sys.argv else next(m.frame for m in sc.timeline_markers if m.name.startswith('12 '))+14)
        sc.render.filepath=str(B/('Review/Studio.png'if 'jump'not in sys.argv else 'Review/Flight.png'))
        bpy.ops.render.render(write_still=True)
        if 'show' in sys.argv:
            sc.frame_set(134);sc.camera=sc.objects['CAM 02   |   Thumb and energy cell']
            sc.render.filepath=str(B/'Review/Crown.png')
            bpy.ops.render.render(write_still=True)
            sc.frame_set(15);camera=sc.camera
            aimed(camera,(-1.851,2.31,1.828),(0.,-.04,1.40))
            camera.data.lens=45.
            sc.render.filepath=str(B/'Review/Jet.png')
            bpy.ops.render.render(write_still=True)
    print('REOPENED',len(acts),report['checks'],len(bpy.data.images))
if __name__=='__main__':
    if 'check'in sys.argv:check('render'in sys.argv)
    else:main()

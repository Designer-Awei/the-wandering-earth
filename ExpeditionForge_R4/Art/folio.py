"""Render the actual skinned asset using a separate CPU-only inspection studio. Never write the working blend."""
from pathlib import Path
import math,sys,json,bpy,time
from mathutils import Matrix,Vector
B=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
rough='proof'in args
book=B/'Review'/('Proofs'if rough else 'Plates')
book.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(B/'Source/PolarShift_Pilot.blend'),load_ui=False)
sc=bpy.context.scene
if 'tailor'in args:
    sys.path.insert(0,str(B/'Art'))
    import dress
    book=B/'Review/Wear';book.mkdir(exist_ok=True)
    body,first=dress.fit(sc,sc.objects['Armature'])
    for ob in first:ob.hide_render=True
    for ob in sc.objects:
        if ob.name.startswith('SM_PS_Jet'):ob.hide_render=True
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.render.threads_mode='FIXED';sc.render.threads=2
sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=True;sc.cycles.samples=5 if rough else 21
sc.cycles.adaptive_threshold=.066 if rough else .022
sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=3
sc.cycles.transparent_max_bounces=5;sc.cycles.use_light_tree=True
sc.render.use_persistent_data=True
sc.render.image_settings.file_format='PNG'
sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.color_depth='8'
sc.render.resolution_percentage=46 if rough else 100
sc.view_settings.view_transform='AgX'
try:sc.view_settings.look='AgX - Medium High Contrast'
except:pass
sc.view_settings.exposure=-.21
def aimed(ob,p,t):
    ob.location=Vector(p);ob.rotation_euler=(Vector(t)-ob.location).to_track_quat('-Z','Y').to_euler()
def obj(k,d):
    v=bpy.data.objects.new(k,d);sc.collection.objects.link(v);return v
def lamp(k,p,t,power,s,z,col):
    data=bpy.data.lights.new(k,'AREA');data.shape='RECTANGLE';data.energy=power;data.color=col;data.size=s;data.size_y=z
    light=obj(k,data);aimed(light,p,t);return light
def cam(p,t,f,w,h):
    sc.render.resolution_x=w;sc.render.resolution_y=h
    camera.data.lens=f;camera.data.sensor_fit='HORIZONTAL';camera.data.sensor_width=36.;camera.data.clip_start=.022
    camera.data.dof.use_dof=False
    aimed(camera,p,t);sc.camera=camera
def ship(name):
    sc.render.filepath=str(book/(name+'.png'))
    tm=time.time()
    bpy.ops.render.render(write_still=True)
    print('FINISHED',name,round(time.time()-tm,2),flush=True)
def include(k):return k in args or 'all'in args
rt=sc.objects['Armature']
def frame(f):
    sc.frame_set(f);bpy.context.view_layer.update()
def bounds(k):
    a=sc.objects[k]
    pts=[a.matrix_world@Vector(x)for x in a.bound_box]
    return [[min(x[i]for x in pts),max(x[i]for x in pts)]for i in range(3)]
sc.objects['Floor'].hide_render=True
for ob in sc.objects:
    if ob.type=='LIGHT':ob.hide_render=True
camera=obj('Editorial',bpy.data.cameras.new('Press'))
for node in sc.world.node_tree.nodes:
    if node.type=='BACKGROUND' and node.inputs[0].is_linked:node.inputs['Strength'].default_value=.139
key=lamp('Softbox',(2.05,-2.13,3.17),(.0,-.15,1.47),223.,1.81,1.12,(1.,.889,.765))
rim=lamp('Rim',(-1.37,.895,2.61),(.0,.0,1.42),252.,1.18,2.31,(.525,.752,1.))
top=lamp('Rails',(-.32,-.62,3.57),(.0,-.43,1.55),91.,.67,1.67,(.945,.979,1.))
warm=lamp('Amber',(1.11,1.02,1.058),(.0,.13,1.21),63.,.39,1.84,(1.,.487,.213))
fill=lamp('Bounce',(-1.21,-1.62,1.24),(.0,-.14,1.36),34.,1.65,1.175,(.638,.861,1.))
if 'lab'in args:
    sc.render.use_persistent_data=True
    sc.cycles.samples=10 if rough else 39
    sc.render.resolution_percentage=53 if rough else 100
    sc.view_settings.exposure=-.65
    sc.render.film_transparent=False
    sc.render.image_settings.color_mode='RGB'
    sc.cycles.adaptive_threshold=.039 if rough else .018
    for node in sc.world.node_tree.nodes:
        if node.type=='BACKGROUND':
            if node.inputs['Color'].is_linked:node.inputs['Strength'].default_value=.152
            else:node.inputs[0].default_value=(.065,.079,.094,1.)
    aimed(key,(.23,-2.4,2.744),(.0,-.15,1.23));key.data.energy=176.;key.data.size=1.09;key.data.size_y=.599;key.data.color=(1.,.944,.885)
    aimed(top,(1.131,.577,3.14),(.0,-.15,1.23));top.data.energy=137.;top.data.size=1.53;top.data.size_y=.297
    rim.data.energy=169.;rim.data.size=.577;rim.data.size_y=1.77
    warm.data.energy=6.5;fill.data.energy=8.14
if 'drydock' in args:
    sc.cycles.samples=15 if rough else 57
    sc.render.resolution_percentage=63 if rough else 118
    sc.cycles.adaptive_threshold=.034 if rough else .016
    sc.cycles.max_bounces=6
    sc.view_settings.exposure=-.71
    for node in sc.world.node_tree.nodes:
        if node.type=='BACKGROUND':
            if node.inputs['Color'].is_linked:node.inputs['Strength'].default_value=.106
            else:node.inputs[0].default_value=(.028,.036,.047,1.)
    aimed(key,(.923,-2.97,3.044),(.0,-.31,1.225));key.data.energy=247.;key.data.size=.82;key.data.size_y=.665;key.data.color=(.972,.971,1.)
    aimed(top,(.749,1.437,3.314),(.0,.02,1.65));top.data.energy=189.;top.data.size=1.567;top.data.size_y=.169;top.data.color=(.823,.914,1.)
    aimed(rim,(-1.388,-.826,1.063),(.3,-.16,1.422));rim.data.energy=83.;rim.data.color=(.513,.634,1.);rim.data.size=.244;rim.data.size_y=2.263
    aimed(warm,(.817,1.201,.893),(.0,-.12,1.189));warm.data.energy=18.7;warm.data.color=(1.,.714,.421)
    aimed(fill,(1.871,-.228,1.396),(.0,.0,1.021));fill.data.energy=43.;fill.data.size=1.459;fill.data.size_y=1.261;fill.data.color=(.692,.797,.951)
markers={m.name.split()[0]:m.frame for m in sc.timeline_markers}
if 'publication'in args:
    sc.cycles.samples=32
    sc.render.resolution_percentage=96
    sc.cycles.adaptive_threshold=.023
report={}
for f in (10,66,129,197,270,394,435):
    frame(f);report[f]={k:bounds(k)for k in ['A_Spacesuit','SM_PS_Crown','SM_PS_Lux'if f<172 else'SM_PS_Ion','SM_PS_Jet','SM_PS_Cell']}
    report[f]['right']=list(rt.matrix_world@rt.pose.bones['hand_r'].head)
    report[f]['left']=list(rt.matrix_world@rt.pose.bones['hand_l'].head)
(B/'Checks/Plates.json').write_text(json.dumps(report,indent=1),encoding='utf8')
shots=[
('dock',markers['05B']+30,(1.122,-.224,1.834),(.0,-.409,1.425),59.,1914,1332),
('contact',markers['05B']+29,(1.015,-1.31,1.715),(.028,-.339,1.415),59.,1914,1332),
('studio',11,(2.193,-1.56,1.596),(-.02,-.24,1.438),74.,1960,1216),
('handwrap',66,(.973,-1.16,1.514),(.013,-.413,1.44),51.,1816,1320),
('cloak',12,(-1.452,-1.888,1.826),(.01,-.177,1.431),56.,1808,1392),
('heel',8,(.661,1.245,.229),(.003,.039,.263),54.,1628,1056),
('solo',markers['05']+9,(2.161,-1.185,1.708),(.012,-.276,1.423),77.,1960,1216),
('palm',markers['05']+3,(.491,-1.665,1.596),(.061,-.357,1.341),64.,1644,1168),
('close',10,(.754,-.841,1.807),(.055,-.186,1.44),60.,1836,1632),
('jacket',8,(1.715,-.93,1.504),(.026,-.263,1.37),88.,1600,1272),
('forearm',15,(.915,-.94,1.492),(.151,-.301,1.32),79.,1636,1184),
('seat',9,(2.346,-1.11,.927),(.032,-.03,.711),84.,1640,1572),
('ready',15,(2.42,-1.82,1.429),(-.06,-.224,1.448),80.,1872,1220),
('cuff',117,(.472,-1.292,1.473),(.027,-.416,1.271),73.,1560,1160),
('low',markers['07']+18,(4.005,-2.189,1.07),(.0,-.144,.883),79.,1370,1620),
('cover',11,(1.775,-1.68,1.766),(0.,-.193,1.334),54.,1800,1590),
('headgear',26,(.636,-1.066,1.79),(.0,-.013,1.656),84.,1536,1190),
('carrier',21,(-1.005,1.922,1.826),(.013,.173,1.442),68.,1580,1300),
('exchange',135,(-1.152,-1.607,1.498),(-.025,-.395,1.266),52.,1860,1120),
('boots',markers['08']+8,(1.042,-1.07,.303),(.0,-.05,.241),47.,1420,950),
('sprint',markers['11']+10,(3.909,-2.389,1.07),(.0,-.1,.926),82.,1680,1936),
('profile',8,(5.379,.0,1.076),(.0,-.18,.924),106.,1320,1824),
('front',8,(.0,-5.568,1.133),(.0,.0,.926),118.,1320,1824),
('rear',8,(.0,5.461,1.08),(.0,.0,.93),117.,1320,1824),
('drift',markers['12']+13,(2.995,-3.2,2.650),(.0,-.16,1.819),72.,1660,1690)]
for name,f,p,t,z,w,h in shots:
    if not include(name):continue
    frame(f)
    sc.objects['SM_PS_Jet'].hide_render=name in ('sprint','low','boots','front','profile')
    cam(p,t,z,w,h);ship(name)
if any(include(k)for k in ['lux','ion','pod','grip']):
    frame(5)
    for ob in sc.objects:
        if ob.type=='MESH':ob.hide_render=True
    for k in ['lux','ion','pod']:
        if not include(k):continue
        item=sc.objects['SM_PS_'+dict(lux='Lux',ion='Ion',pod='Cell')[k]]
        item.animation_data_clear();item.parent=None;item.hide_render=False;item.hide_viewport=False
        item.matrix_world=Matrix.Diagonal((.01,.01,.01,1.));bpy.context.view_layer.update()
        b=bounds(item.name);centre=Vector([sum(v)*.5 for v in b]);width=max(hi-lo for lo,hi in b)
        item.location=Vector((.0,-.19,1.26))-centre;bpy.context.view_layer.update()
        extra=sc.objects['SM_PS_Cell']
        if k!='pod':
            extra.animation_data_clear();extra.parent=None;extra.hide_render=k=='ion';extra.hide_viewport=k=='ion'
            extra.matrix_world=Matrix.Diagonal((.01,.01,.01,1.))
            template=json.loads((B/'Data/Actions.json').read_text(encoding='utf8'))['Ready']['data'][0]
            def pose(d):
                f=Matrix.Diagonal((1.,-1.,1.));p=(f@Matrix(d['M'])@f).to_4x4()
                p.translation=f@Vector(d['p'])
                return p
            extra.matrix_world=item.matrix_world@pose(template['tool']).inverted()@pose(template['pod'])
        target=Vector((.0,-.19,1.26));direction=Vector((.405,1.,.362)).normalized()
        cam(target+direction*(width*(2.81 if k!='pod'else 2.65)),target,66.,1680,1478 if k!='pod'else 1592)
        ship(k);item.hide_render=True;extra.hide_render=True
print('FOLIO DONE',flush=True)


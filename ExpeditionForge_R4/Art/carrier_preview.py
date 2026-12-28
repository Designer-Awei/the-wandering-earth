"""CPU-only look-development sandbox. No production data are written."""
import os,sys
sys.dont_write_bytecode=True
os.environ.update(OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='1',OIDN_NUM_THREADS='2')
from pathlib import Path
B=Path(__file__).resolve().parents[1];Q=B/'QA/Carrier'
sys.path.insert(0,str(B/'Art'))
import hardkit
hardkit.G=Q
import polar_carrier as c
from hardkit import *
args=sys.argv[sys.argv.index('--')+1:]
def option(name,default):
    return args[args.index(name)+1]if name in args else default
def make():
    for typ in ['Yoke','Jet']:
        if typ=='Jet' and 'jet'not in args:continue
        if typ=='Yoke' and 'onlyjet'in args:continue
        m=Model(typ)
        steps=(['rearward','neck','breast','shoulders','webbing','console','umbilicals','brace'] if typ=='Yoke'
               else ['cassette','endcaps','deck','clamps','utilities'])
        for step in steps:
            if hasattr(c,step):
                old=len(m.tris)
                getattr(c,step)(m)
                print('part',step,len(m.tris)-old,'total',len(m.tris),flush=True)
        if m.tris:m.commit()
if 'make' in args:make()
if 'run'in args:c.run()
if not 'show'in args:sys.exit(0)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.device='CPU'
sc.render.threads_mode='FIXED';sc.render.threads=2
sc.cycles.samples=int(option('samples','5'))
sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.cycles.denoising_use_gpu=False
sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=2
sc.cycles.use_adaptive_sampling=False
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_depth='8'
sc.world=bpy.data.worlds.new('Room');sc.world.use_nodes=True
g=sc.world.node_tree
g.nodes.get('Background').inputs['Color'].default_value=(.115,.138,.17,1)
g.nodes.get('Background').inputs['Strength'].default_value=.59
sc.render.film_transparent=False
cloth={'PS_Canvas':(.648,.65,.614),'PS_Tape':(.242,.235,.189),'PS_Dark':(.044,.047,.042),'body':(.32,.334,.332),'PS_Thread':(.504,.493,.435)}
cache={}
def shade(k):
    if k in cache:return cache[k]
    m=bpy.data.materials.new(k);m.use_nodes=True;g=m.node_tree
    node=g.nodes.get('Principled BSDF');cache[k]=m
    if k in cloth:
        rgb=np.array(cloth[k])*.877
        rough=.761;metal=.02
        node.inputs['Sheen Weight'].default_value=.183
        node.inputs['Sheen Roughness'].default_value=.63
        tex=g.nodes.new('ShaderNodeTexCoord');noi=g.nodes.new('ShaderNodeTexNoise');rel=g.nodes.new('ShaderNodeBump')
        noi.inputs['Scale'].default_value=9.7;noi.inputs['Detail'].default_value=2.
        rel.inputs['Strength'].default_value=.35;rel.inputs['Distance'].default_value=.029
        g.links.new(tex.outputs['Object'],noi.inputs['Vector'])
        g.links.new(noi.outputs['Fac'],rel.inputs['Height']);g.links.new(rel.outputs['Normal'],node.inputs['Normal'])
    elif k in ('PS_Ink','PS_Patch','PS_Stencil'):
        tex=g.nodes.new('ShaderNodeTexImage')
        name={'PS_Ink':'Hardware/T_PS_Ink','PS_Stencil':'Hardware/T_PS_Marks','PS_Patch':'Outfit/T_PS_Patch'}[k]
        tex.image=bpy.data.images.load(str(B/('Art/'+name+'.png')),check_existing=True)
        g.links.new(tex.outputs['Color'],node.inputs['Base Color'])
        rgb=(.5,.5,.5);rough=.7;metal=.05
    elif k in ('PS_Gold','PS_Lens'):
        rgb=(.163,.092,.045) if k=='PS_Gold'else(.032,.076,.107);rough=.137;metal=.904
    elif k in ('PS_Cuff','PS_Nickel','PS_Signal'):
        from panels import TILES
        rgb,rough,metal,*rest=TILES[k]
    else:rgb,rough,metal,lum=PALETTE.get(k,PALETTE['steel'])
    node.inputs['Base Color'].default_value=(*rgb,1.)
    node.inputs['Roughness'].default_value=rough;node.inputs['Metallic'].default_value=metal
    return m
def mesh(k,points,tris):
    me=bpy.data.meshes.new(k);me.from_pydata(points.tolist(),[],tris.tolist());me.update()
    ob=bpy.data.objects.new(k,me);sc.collection.objects.link(ob)
    me.polygons.foreach_set('use_smooth',np.ones(len(tris),dtype=bool))
    return ob
def equip(name,path=Q,shift=None):
    p=np.load(path/('SM_PS_'+name+'.npz'))
    t=p['t'];n=p['n'];v=p['v']*100.
    if shift is not None:
        if np.shape(shift)==(4,4):
            M=np.eye(4);M[1,1]=-1.;M=M@shift
            v=v@M[:3,:3].T+M[:3,3];n=n@M[:3,:3].T
        else:v=v+shift
    ob=mesh(name,v,t);me=ob.data
    col=[k if k not in ('PS_Alloy','PS_Enamel') else None for k in MAT];palette=list(PALETTE.keys())
    tags=[col[j]or palette[i] for i,j in zip(p['m'],p['L'])]
    keys,ids=np.unique(tags,return_inverse=True)
    for k in keys:me.materials.append(shade(k))
    me.polygons.foreach_set('material_index',ids.astype('i'))
    me.normals_split_custom_set(n.reshape(-1,3).tolist())
    uv=np.zeros((len(t),3,2),'f');uv[p['decals']]=p['mapping']
    me.uv_layers.new(name='Decals',do_init=False).data.foreach_set('uv',uv.ravel())
    print('installed',name,len(t),flush=True)
    return ob
if 'onlyjet'not in args:equip('Yoke')
if 'jet'in args:equip('Jet')
if 'suit' in args:
    p=np.load(Q/'A_Spacesuit.npz')
    v=p['verts'];t=p['tris'];ids=p['mask']
    if 'frame'in args:
        d=np.load(Q/'poses.npz');v=d['frames'][list(d['times']).index(option('frame','Ready_1'))]
    if 'armless'in args:t=t[np.all(ids[t]==0,axis=1)]
    ob=mesh('original',v*(1.,-1.,1.),t)
    ob.data.materials.append(shade('body'))
headshift=(2.41385,-.33381,25.35744)
if 'cover'in args:
    d=np.load(Q/'mats.npz');t=list(d['times']).index(option('frame','Ready_1'));mat=d['mat'][t];headshift=d['head'][t]
    r=dict(np.load(B/'Art/Outfit/Drift.npz'));g=r['groups'];w=r['wt']
    points=np.c_[r['v'],np.ones(len(g),'f')]
    verts=np.zeros((len(g),3),'f')
    for bone in np.unique(g):
        row,col=np.where((g==bone)&(w>0.))
        if len(row):verts[row]+=(points[row]@mat[bone,:3,:].T)*w[row,col,None]
    verts[:,1]*=-1.
    show=(verts[:,2]>-39.)&(verts[:,0]<41.)
    keep=np.any(show[r['t']],axis=1)
    indices,tri=np.unique(r['t'][keep],return_inverse=True)
    obj=mesh('outer cloth',verts[indices],tri.reshape(-1,3));me=obj.data
    for key in r['materials']:me.materials.append(shade(key))
    me.polygons.foreach_set('material_index',r['mat'][keep].astype('i'))
    me.polygons.foreach_set('use_smooth',r['smooth'][keep].astype('?'))
    uv=r['uv'][r['t'][keep]]
    me.uv_layers.new(name='Decals',do_init=False).data.foreach_set('uv',np.ascontiguousarray(uv,'f').ravel())
    print('installed outer',int(keep.sum()),flush=True)
if 'helmet'in args:
    files=sorted((B/'QA/Helm').glob('*/SM_PS_Crown.npz'),key=lambda p:p.stat().st_mtime)
    equip('Crown',files[-1].parent,headshift)
def point(o,p,t):
    p=C(p);u=C(t);o.location=p;o.rotation_euler=(u-p).to_track_quat('-Z','Y').to_euler()
def light(p,energy,w,h,tone):
    a=bpy.data.lights.new('Bank','AREA');a.energy=energy;a.shape='RECTANGLE';a.size=w;a.size_y=h;a.color=tone
    o=bpy.data.objects.new('Bank',a);sc.collection.objects.link(o);point(o,p,(0,0,0))
light((48,-51,82),105000.,58.,77.,(1.,.921,.811))
light((38,44,7),21600.,42.,68.,(.72,.86,1.))
light((-43,41,58),97800.,21.,76.,(.74,.85,1.))
light((-87,-47,34),62800.,39.,61.,(1.,.957,.871))
light((-18,6,-52),11900.,36.,53.,(.76,.83,.92))
cam=bpy.data.cameras.new('Preview');o=bpy.data.objects.new('Preview',cam);sc.collection.objects.link(o);sc.camera=o
cam.type='PERSP';cam.lens=74.;cam.clip_start=.4;cam.clip_end=640.
views={
 'front':((153.,-12.,18.),(10.,0.,-3.),1.15),
 'sternum':((114.,-46.,32.),(12.,0.,5.),1.171),
 'leftcap':((85.,62.,45.),(10.,0.,11.),1.151),
 'topcap':((78.,34.,79.),(9.,0.,13.),1.119),
 'hero':((118.,-74.,25.),(4.,0.,.4),1.07),
 'facade':((100.,-48.,15.),(16.,-1.,.0),1.1),
 'controls':((74.,-23.,5.),(17.,-1.,-.83),1.07),
 'angle':((77.,77.,28.),(13.,-1.,1.),1.05),
 'left':((46.,-147.,13.),(-5.,0.,-2.),1.26),
 'side':((-41.,-132.,17.),(-11.,0.,-2.),1.16),
 'rear':((-155.,21.,7.),(-27.,0.,-2.),1.),
 'reverse':((-137.,-73.,27.),(-26.,0.,-3.),1.),
 'high':((-95.,60.,79.),(-23.,0.,-.2),1.1),
 'top':((21.,-40.,116.),(1.,1.,11.),1.13),
 'lower':((-121.,30.,-75.),(-26.,0.,-8.),1.),
 'detail':((-94.,-37.,17.),(-32.,-5.,7.),1.15),
 'all':((125.,-123.,39.),(-3.,0.,7.),1.04),
 'full':((195.,51.,20.),(-3.,0.,4.),1.14),
 'rearall':((-193.,-56.,30.),(-21.,0.,5.),1.09)
}
for key in option('views','front').split(','):
    p,t,fac=views[key]
    point(o,p,t)
    sc.render.resolution_x=int(option('width',780))
    sc.render.resolution_y=int(sc.render.resolution_x/fac)
    sc.render.filepath=str(Q/(option('prefix','')+key+'.png'))
    bpy.ops.render.render(write_still=True)

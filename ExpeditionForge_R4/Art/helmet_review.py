"""Local isolated CPU inspection. Run only from a clean background Blender session."""
import sys,os,math,json,time
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
args=sys.argv[sys.argv.index('--')+1:]
assert args and args[0].isalnum()
QA=D.parent/'QA'/'Helm'/args[0]
QA.mkdir(exist_ok=False,parents=True)
import hardkit as h
import bpy,numpy as np
from mathutils import Vector
assert bpy.app.background
h.G=QA
import polar_helmet as shell
def check():
    cuts={}
    for key in ('brim','lights','gasket','pivots','canvas','cabling'):
        original=getattr(shell,key)
        def span(m,f=original,k=key):
            i=len(m.tris)
            f(m)
            cuts[k]=slice(i,len(m.tris))
        span.__name__=key
        setattr(shell,key,span)
    name=shell.run()
    geo=dict(np.load(QA/(name+'.npz')))
    p=geo['v']*np.asarray([100.,-100.,100.])
    idx=geo['t'][:,::-1]
    n=geo['n'][:,::-1,:]*np.asarray([1.,-1.,1.])
    gold=geo['L']==h.slot('PS_Gold')
    vv=p[idx[gold]]
    expected=h.norm((vv-np.array([shell.CX,0.,shell.CZ]))/np.array([shell.RX,shell.RY,shell.RZ])**2)
    vertex_normal_error=float(np.max(np.linalg.norm(n[gold]-expected,axis=-1)))
    a,b,c=p[idx].transpose(1,0,2)
    cross=np.cross(b-a,c-a)
    area=np.linalg.norm(cross,axis=1)*.5
    dots=(h.norm(cross)[:,None,:]*n).sum(-1)
    caps={}
    for y in range(-9,21):
        sl=p[(p[:,2]>=y)&(p[:,2]<y+1.)]
        if len(sl):caps[y]=np.round([sl[:,0].min(),sl[:,0].max(),abs(sl[:,1]).max()],3).tolist()
    names,counts=np.unique(geo['L'],return_counts=True)
    info=dict(triangles=len(idx),points=len(p),materials={h.MAT[int(i)]:int(j)for i,j in zip(names,counts)},parts=int(geo['count']),min_area_cm2=float(area.min()),
        backfacing_normals=int((dots<=0).sum()),gold_orientation=float(dots[gold].min()),gold_corner_normal_error=vertex_normal_error,
        bounds_cm=[p.min(0).tolist(),p.max(0).tolist()],layers_xxy=caps)
    from mathutils.bvhtree import BVHTree
    def bvh(ids):
        points,t=np.unique(ids,return_inverse=True)
        return BVHTree.FromPolygons(p[points].tolist(),t.reshape(-1,3).tolist(),all_triangles=True)
    occ=bvh(idx[cuts['brim']])
    lens_ids=idx[geo['L']==h.slot('PS_Lens')]
    visor=bvh(idx[gold])
    glass=bvh(lens_ids)
    info['lens_clearance_mm']=round(min(occ.find_nearest(tuple(q))[3]for q in p[np.unique(lens_ids)])*10.,4)
    info['lens_brow_crossings']=len(glass.overlap(occ))
    info['lens_visor_crossings']=len(glass.overlap(visor))
    cross=visor.overlap(bvh(idx[cuts['lights']]))
    info['optics_crossings']=len(cross)
    if cross:
        sw=list(h.PALETTE)
        print('VISOR_X',[(j,sw[geo['m'][j+cuts['lights'].start]],p[idx[cuts['lights']][j]].mean(0).round(2).tolist())for j in sorted(set(q[1]for q in cross))],flush=True)
    info['fully_custom_uv']=bool(np.isin(np.where(gold|(geo['L']==h.slot('PS_Patch')))[0],geo['decals']).all())
    print('CHECK',json.dumps({k:v for k,v in info.items()if k!='layers_xxy'}),flush=True)
    print('BOTTOM',[(a,b)for a,b in caps.items()if a<3],flush=True)
    (QA/'report.json').write_text(json.dumps(info,indent=2),encoding='utf8')
    assert vertex_normal_error<.00001 and np.min(dots[gold])>.99 and np.min(area)>0.
    return geo

WAREHOUSE=D.parents[1]/'CharacterLab/Iteration/V2/Robots/Relay/Source/empty_warehouse_01_hdri.hdr'
def material(k):
    m=bpy.data.materials.new(k)
    if not m.node_tree:m.use_nodes=True
    tree=m.node_tree;link=tree.links.new
    node=lambda n:tree.nodes.new('ShaderNode'+n)
    p=tree.nodes.get('Principled BSDF')
    bs=p.inputs
    if k in ('PS_Canvas','PS_Tape','PS_Dark','PS_Patch','PS_Gold'):
        # Same weave and coating shaders as fabrication. Let Cycles compute occlusion by path tracing.
        from dress import shade
        shade(m,k)
        return m
    color,rough,metal,power=h.PALETTE.get(k,((.48,.456,.39),.51,.09,0.))
    bs['Base Color'].default_value=(*color,1.)
    bs['Roughness'].default_value=rough
    bs['Metallic'].default_value=metal
    if power:
        bs['Emission Color'].default_value=(*color,1.)
        bs['Emission Strength'].default_value=power
    if k=='PS_Lens':
        bs['Base Color'].default_value=(.073,.115,.137,1.)
        bs['Roughness'].default_value=.11
        bs['Metallic'].default_value=.38
        t=node('BsdfTransparent');w=node('MixShader')
        link(t.outputs[0],w.inputs[1]);link(p.outputs[0],w.inputs[2]);w.inputs[0].default_value=.275
        link(w.outputs[0],tree.nodes.get('Material Output').inputs[0])
    if k in h.PALETTE and not power:
        coord=node('TexCoord')
        def noise(size,detail):
            n=node('TexNoise')
            n.inputs['Scale'].default_value=size;n.inputs['Detail'].default_value=detail
            link(coord.outputs['Object'],n.inputs[0])
            return n.outputs[0]
        micro=noise(740.,1.30)
        bump=node('Bump')
        bump.inputs['Strength'].default_value=.186
        bump.inputs['Distance'].default_value=.0001
        link(micro,bump.inputs['Height']);link(bump.outputs[0],bs['Normal'])
        mx=node('MixRGB');mx.inputs[1].default_value=(*(np.array(color)*.73),1.)
        mx.inputs[2].default_value=(*(np.array(color)*1.12),1.)
        link(noise(169.,3.2),mx.inputs[0]);link(mx.outputs[0],bs['Base Color'])
    return m
def mesh(g):
    v=g['v'];idx=g['t'];n=g['n']
    me=bpy.data.meshes.new('Crown')
    me.from_pydata(v.tolist(),[],idx.tolist());me.update()
    index={}
    names=list(h.PALETTE)
    slots=np.empty(len(idx),'i')
    for i,(j,t)in enumerate(zip(g['L'],g['m'])):
        k=names[t]if h.MAT[j] in ('PS_Alloy','PS_Enamel') else h.MAT[j]
        if k not in index:index[k]=len(index);me.materials.append(material(k))
        slots[i]=index[k]
    me.polygons.foreach_set('material_index',slots)
    me.polygons.foreach_set('use_smooth',np.ones(len(idx),'?'))
    me.normals_split_custom_set(n.reshape(-1,3).tolist())
    uv=me.uv_layers.new(name='Details')
    coords=np.empty((len(idx),3,2),'f')
    p=v[idx];ab=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    for i in range(3):
        choose=np.argmax(abs(ab),axis=1)==i
        coords[choose]=np.delete(p[choose],i,axis=2)
    coords*=.587*6.883*1.237
    coords[g['decals']]=g['mapping']
    uv.data.foreach_set('uv',coords.ravel())
    ao=me.uv_layers.new(name='Swatch',do_init=False)
    ao.data.foreach_set('uv',np.full(coords.size,.991,'f'))
    me.uv_layers.active_index=0;me.uv_layers[0].active_render=True
    ob=bpy.data.objects.new('Crown',me)
    bpy.context.scene.collection.objects.link(ob)
def environment(sc):
    sc.world=bpy.data.worlds.new('Workbench')
    w=sc.world;w.use_nodes=True
    d=w.node_tree;bg=d.nodes.get('Background')
    if WAREHOUSE.exists():
        env=d.nodes.new('ShaderNodeTexEnvironment')
        env.image=bpy.data.images.load(str(WAREHOUSE))
        d.links.new(env.outputs[0],bg.inputs[0])
        bg.inputs[1].default_value=.345
    else:bg.inputs[0].default_value=(.07,.08,.10,1.)
    light=d.nodes.new('ShaderNodeLightPath');mix=d.nodes.new('ShaderNodeMixShader');sky=d.nodes.new('ShaderNodeBackground')
    sky.inputs[0].default_value=(.025,.033,.042,1.)
    d.links.new(light.outputs[0],mix.inputs[0]);d.links.new(bg.outputs[0],mix.inputs[1]);d.links.new(sky.outputs[0],mix.inputs[2])
    d.links.new(mix.outputs[0],d.nodes.get('World Output').inputs[0])
    def area(n,p,watts,sx,sy,col):
        d=bpy.data.lights.new(n,'AREA')
        d.shape='RECTANGLE';d.size=sx;d.size_y=sy;d.color=col;d.energy=watts
        o=bpy.data.objects.new(n,d)
        o.location=p;o.rotation_euler=(Vector((.03,0,.045))-o.location).to_track_quat('-Z','Y').to_euler()
        sc.collection.objects.link(o)
    area('Roof',(.23,.38,.59),3.9,.198,.66,(1.,.893,.78))
    area('Stripe',(.145,-.61,.212),4.99,.15,.358,(.66,.819,1.))
    area('Cut',(-.47,-.12,.44),5.62,.16,.45,(.87,.93,1.))
    area('Bounce',(.355,.62,-.112),1.38,.408,.08,(.79,.896,1.))
    area('Rim',(-.38,.51,.21),2.09,.14,.436,(1.,.791,.614))
def render(g,args):
    width,spp=map(int,args[:2]);views=args[2:]
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU'
    sc.render.resolution_x=width;sc.render.resolution_y=width;sc.render.resolution_percentage=100
    sc.render.threads_mode='FIXED';sc.render.threads=2;sc.cycles.samples=spp;sc.cycles.use_denoising=True
    sc.cycles.max_bounces=4;sc.cycles.transparent_max_bounces=4;sc.cycles.sample_clamp_indirect=4.
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.image_settings.file_format='PNG'
    environment(sc);mesh(g)
    cam=bpy.data.objects.new('Inspection',bpy.data.cameras.new('Inspection'));sc.collection.objects.link(cam);sc.camera=cam
    for code in views:
        yaw,alt,diameter,target={'front':(0,4,.415,(.015,0,.062)),'side':(-85,4,.405,(.014,0,.06)),
            'hero':(-37,11,.406,(.021,.009,.064)),'rear':(149,14,.41,(.004,0,.064)),
            'other':(52,10,.43,(.014,0,.064)),'top':(-47,57,.426,(.011,0,.066)),
            'macro':(-32,18,.20,(.098,.077,.126)),'back':(-178,1,.361,(-.054,0,.055)),
            'detail':(85,3,.36,(.018,0,.059))}[code]
        a,b=map(math.radians,[yaw,alt])
        vec=Vector((math.cos(a)*math.cos(b),-math.sin(a)*math.cos(b),math.sin(b)))
        cam.data.lens=73;cam.data.sensor_width=36.;cam.data.clip_start=.007;cam.data.clip_end=70.
        cam.location=Vector(target)+vec*diameter*73/36.
        cam.rotation_euler=(-vec).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=str(QA/(code+'.png'))
        bpy.ops.render.render(write_still=True)
        print('WROTE',sc.render.filepath,flush=True)

if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g=check()
    if len(args)>1:render(g,args[1:])


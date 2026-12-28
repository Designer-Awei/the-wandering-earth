"""Build editable sub-assemblies. Texture projection & export are independent stages."""
import sys, bpy
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT),str(ROOT.parents[3]/'Tools')]
from geometry import *
import riglib,lamp,foundation
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
# RGB is sRGB. Per-pixel edge wear, moulding and roughness pass uses these swatches.
SWATCH={
    'warmcast':('#c6c6b7',.57,.02),
    'powder':('#ddd9c7',.50,.04),
    'ochre':('#d99833',.48,.03),
    'graphite':('#484f52',.53,.05),
    'iron':('#636768',.42,.66),
    'steel':('#9b9f9d',.365,.84),
    'bright':('#b6b4aa',.32,.74),
    'washer':('#626769',.38,.75),
    'charcoal':('#343c3f',.49,.1),
    'stainless':('#aeafb2',.34,.91),
    'seal':('#252728',.57,.0),
    'soot':('#161718',.7,.0),
    'black':('#202224',.56,.1),
    'rubber':('#2a3032',.68,.0),
    'rod':('#b6bdc3',.234,.94),
    'brass':('#aa7835',.4,.74),
    'weld':('#505456',.47,.61),
    'safety':('#b24730',.47,.04),
    'copper':('#965124',.38,.69),
    'lens':('#234761',.15,.72),
    'weave':('#303436',.53,.12),
    'clay':('#655440',.58,.12),
    'cable':('#262b2d',.46,.0),
    'trace':('#ac5e2c',.55,.01),
    'olive':('#767b67',.52,.16),
}
def linear(code):
    col=[c/255. for c in bytes.fromhex(code[1:])]
    return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in col)+(1.,)
def mock(tag):
    m=bpy.data.materials.get(tag)
    if m:return m
    m=bpy.data.materials.new(tag)
    m.use_nodes=True
    color,r,g=SWATCH.get(tag,('#303537',.48,.2))
    s=m.node_tree.nodes.get('Principled BSDF')
    m.diffuse_color=linear(color)
    s.inputs['Base Color'].default_value=m.diffuse_color
    s.inputs['Roughness'].default_value=r
    s.inputs['Metallic'].default_value=g
    return m
def prep():
    load_castings()
    foundation.build()
    if (ROOT/'tool.py').exists():
        import tool
        tool.build()
    if (ROOT/'dress.py').exists():
        import dress
        dress.build()
    print('parts',len(records),'tags',set(t for rec in records if rec['sector']=='ArmData' for t in rec['layers']),flush=True)
    print('total triangles',sum(len(f)-2 for rec in records for f in rec['faces']),flush=True)
def combine():
    groups=defaultdict(list)
    for i,p in enumerate(records):groups[(p['bone'],p['group'])].append(i)
    data=[]
    for (bone,name),indices in groups.items():
        xyz=[];poly=[];tex=[];parts=[];weights=[];vc=0;lo=0
        for idx in indices:
            rec=records[idx]
            mat=BINDPOSE[bone]@rec['frame']
            vs=np.asarray(rec['verts'],np.float64)
            coords=vs@np.array(mat.to_3x3()).T+mat.translation[:]
            xyz.append(coords)
            faces=rec['faces']
            poly.extend(tuple(i+vc for i in f) for f in faces)
            tex.extend(rec['layers'])
            parts.append((idx,vc,lo))
            wc=rec['weights']
            weights.extend(wc or [{bone:1.}]*len(vs))
            vc+=len(vs)
            lo+=sum(map(len,faces))
        data.append(dict(name=name,bone=bone,xyz=np.concatenate(xyz),poly=poly,tex=tex,parts=parts,weights=weights))
    return data
def instantiate(groups,materials=None,uvs=None,rig=None):
    objects=[]
    tubes={}
    for data in groups:
        bone=data['bone'];name=data['name']
        vertices=(data['xyz']@np.array(WORLD.to_3x3()).T)*.001
        me=bpy.data.meshes.new(name)
        me.from_pydata(vertices.tolist(),[],data['poly'])
        me.update()
        me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool))
        me.set_sharp_from_angle(angle=radians(33.))
        ob=bpy.data.objects.new('R01_'+name,me)
        if bone not in tubes:
            tubes[bone]=bpy.data.collections.new(bone)
            bpy.context.scene.collection.children.link(tubes[bone])
        tubes[bone].objects.link(ob)
        ob['joint']=bone
        ob['subparts']=len(data['parts'])
        values=data['tex']
        if materials:
            values=[records[idx]['sector'] for idx,vc,lo in data['parts'] for layer in records[idx]['layers']]
        shades=list(dict.fromkeys(values))
        for c in shades:ob.data.materials.append(materials[c] if materials else mock(c))
        me.polygons.foreach_set('material_index',np.asarray([shades.index(x) for x in values],np.int32))
        if uvs is not None:
            layer=me.uv_layers.new(name='UV0',do_init=False)
            tx=np.concatenate([uvs[idx] for idx,vc,lo in data['parts']]).astype(np.float32)
            assert len(tx)==len(me.loops)
            layer.uv.foreach_set('vector',tx.ravel())
        if rig:
            ob.parent=rig
            mod=ob.modifiers.new('Joint weights','ARMATURE');mod.object=rig
            byname=defaultdict(lambda:defaultdict(list))
            for idx,weight in enumerate(data['weights']):
                for key,v in weight.items():
                    if v>.000001:byname[key][v].append(idx)
            for key,vset in byname.items():
                slot=ob.vertex_groups.new(name=key)
                for v,indices in vset.items():slot.add(indices,v,'REPLACE')
        me.update()
        objects.append(ob)
    bpy.context.view_layer.update()
    print('objects',len(objects),'verts',sum(len(o.data.vertices) for o in objects),flush=True)
    return objects
def preview(groups):
    objects=instantiate(groups)
    take=lamp.setup(samples=5,ground=('ground' in ARGS))
    shots={
        'front':((278,0,1275),2890,(.55,-1,.29),760,824),
        'back':((205,0,1270),2870,(.62,1,.25),760,824),
        'side':((264,0,1300),2970,(0,-1,0),841,805),
        'rear':((40,-65,1240),2920,(-1,.35,.25),640,825),
        'pad':((-52,0,549),1660,(.74,-1,.76),770,638),
        'joint':((-25,-92,1988),1560,(.35,-1,.28),788,628),
        'tool':((1085,-58,1332),1060,(1,-1,.14),780,720),
        'jaws':((1175,-67,1280),845,(.6,.4,-.69),720,680),
    }
    for label,shot in shots.items():
        if label in ARGS:take('proto_'+label,*shot)
if __name__=='__main__':
    sc=riglib.setup();sc.frame_end=151
    prep()
    groups=combine()
    preview(groups)


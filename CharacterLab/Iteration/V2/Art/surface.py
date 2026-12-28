"""Pressure-suit material library for Blender 5.3.

import surface
installed = surface.apply("A", [obj for obj in bpy.context.scene.objects if obj.type == 'MESH'])

On-disk maps follow the UE convention. Only the shader flips normal green.
Operates exclusively on matched in-memory materials, never saves files.
The original UV sets, mesh, weights, armature and animation remain untouched.
"""
from pathlib import Path
import bpy,json,re
ROOT=Path(__file__).resolve().parent
def _image(path,color):
    file=(ROOT/path).resolve()
    if ROOT not in file.parents or not file.is_file():
        raise FileNotFoundError(file)
    stamp=f'{file.stat().st_mtime_ns:x}-{file.stat().st_size:x}'
    for img in bpy.data.images:
        if img.get('suit_source')==path and img.get('suit_stamp')==stamp:
            if not img.packed_file:img.pack()
            return img
    img=bpy.data.images.load(str(file),check_existing=False)
    img.colorspace_settings.name='sRGB' if color else 'Non-Color'
    img.alpha_mode='CHANNEL_PACKED'
    img['suit_source']=path
    img['suit_stamp']=stamp
    if not img.packed_file:img.pack()
    return img
def _attribute(node,key,value):
    port=node.inputs.get(key)
    if port is not None:port.default_value=value
def _build(mat,slot,cfg,uv,images):
    mat.use_nodes=True
    mat.use_backface_culling=not cfg.get('two_sided',False)
    tree=mat.node_tree
    tree.nodes.clear()
    wire=tree.links.new
    def node(kind,title,x,y):
        n=tree.nodes.new('ShaderNode'+kind)
        n.label=title;n.name=title;n.location=(x,y);return n
    def maths(operation,title,x,y,a,b):
        n=node('Math',title,x,y);n.operation=operation
        for i,t in enumerate((a,b)):
            if isinstance(t,(int,float)):n.inputs[i].default_value=t
            else:wire(t,n.inputs[i])
        return n.outputs[0]
    def vectors(operation,title,x,y,*values):
        n=node('VectorMath',title,x,y);n.operation=operation
        for i,v in enumerate(values):
            if isinstance(v,tuple):n.inputs[i].default_value=v
            else:wire(v,n.inputs[i])
        return n.outputs[0]
    coords=node('UVMap','Author UV0',-1620,470);coords.uv_map=uv
    def sample(key,label,x,y,where=None):
        n=node('TexImage',label,x,y);n.image=images[key]
        n.extension='REPEAT';n.interpolation='Linear'
        wire(coords.outputs[0] if where is None else where,n.inputs['Vector'])
        return n.outputs['Color']
    bc=sample('basecolor','Base Color · sRGB',-1140,810)
    orm=sample('orm','AO · Roughness · Metal',-1140,475)
    decode=node('SeparateColor','Linear masks',-790,475)
    decode.mode='RGB';wire(orm,decode.inputs[0])
    # A subtle fraction of the cavity term approximates inaccessible fabric-to-fabric contact.
    ao=maths('MULTIPLY','Micro occlusion',-588,661,decode.outputs[0],.18)
    ao=maths('ADD','Indirect floor',-396,722,ao,.82)
    mul=node('VectorMath','Colour × cavity',-174,766);mul.operation='SCALE';wire(bc,mul.inputs[0]);wire(ao,mul.inputs['Scale'])
    normal=sample('normal','Normal · DirectX',-1140,78)
    normal=vectors('MULTIPLY_ADD','DirectX to OpenGL',-782,77,normal,(1.,-1.,1.),(0.,1.,0.))
    if 'detail_normal' in images:
        rep=cfg['detail_repeat']
        scale=vectors('MULTIPLY','Weave repeats',-1410,-296,coords.outputs[0],(rep,rep,1))
        dn=sample('detail_normal','Twill · DirectX',-1140,-308,scale)
        dm=sample('detail_mask','Textile mask · R',-1140,-640)
        md=node('SeparateColor','Woven regions',-802,-678);wire(dm,md.inputs[0])
        strength=maths('MULTIPLY','Thread strength',-578,-651,md.outputs[0],cfg['detail_strength'])
        perturb=vectors('MULTIPLY_ADD','Tangent variance',-782,-319,dn,(1.,-1.,0.),(-.5,.5,0.))
        mix=node('VectorMath','Suppress on hard surfaces',-348,-420);mix.operation='SCALE';wire(perturb,mix.inputs[0]);wire(strength,mix.inputs['Scale'])
        normal=vectors('ADD','Compose textile slope',-126,-130,normal,mix.outputs[0])
    # Normal Map decodes [0, 1] tangent vectors and normalizes after the blend.
    n=node('NormalMap','UV0 · Tangent normal',89,67)
    n.space='TANGENT';n.uv_map=uv;wire(normal,n.inputs['Color'])
    bs=node('BsdfPrincipled','Pressure garment PBR',393,622)
    colour=mul.outputs[0]
    rough=decode.outputs[1]
    if slot=='Spacesuit':
        # Rest-generated coordinates carry subtle non-mirrored wear across shared UVs.
        # The random field is independent of frame and camera, including in a posed armature.
        rest=node('TexCoord','Original bounds',-1460,1271)
        dirt=node('TexNoise','Non-mirrored pressure wear',-1173,1271)
        dirt.noise_dimensions='3D';_attribute(dirt,'Scale',48.3);_attribute(dirt,'Detail',4.4);_attribute(dirt,'Roughness',.64)
        wire(rest.outputs['Generated'],dirt.inputs['Vector'])
        var=maths('SUBTRACT','Rest variation',-862,1269,dirt.outputs[0],.5)
        stain=maths('MULTIPLY','Fabric mottle',-650,1282,var,.59)
        tint=maths('ADD','Contact wear',-440,1290,stain,.989)
        out=node('VectorMath','Break mirrored stains',-18,1193);out.operation='SCALE'
        wire(colour,out.inputs[0]);wire(tint,out.inputs['Scale']);colour=out.outputs[0]
        q=maths('MULTIPLY','Pressure burnishing',-446,1077,var,.22)
        rough=maths('SUBTRACT','Lacquer variation',-207,1025,rough,q)
    wire(colour,bs.inputs['Base Color'])
    wire(rough,bs.inputs['Roughness'])
    wire(decode.outputs[2],bs.inputs['Metallic'])
    wire(n.outputs[0],bs.inputs['Normal'])
    _attribute(bs,'IOR',1.47)
    _attribute(bs,'Specular IOR Level',.47)
    if slot=='Glass':
        _attribute(bs,'Coat Weight',.154);_attribute(bs,'Coat Roughness',.109)
        if bs.inputs.get('Coat Normal') is not None:wire(n.outputs[0],bs.inputs['Coat Normal'])
    if slot=='Helmet':
        _attribute(bs,'Coat Weight',.070);_attribute(bs,'Coat Roughness',.274)
    if 'detail_normal' in images and bs.inputs.get('Sheen Weight') is not None:
        fuzz=maths('MULTIPLY','Grazing fibres',95,-252,strength,.089)
        wire(fuzz,bs.inputs['Sheen Weight']);_attribute(bs,'Sheen Roughness',.69)
    if 'coat_tint' in cfg:
        geo=node('NewGeometry','Film direction',-1540,1505)
        dot=node('VectorMath','View cosine',-1280,1505);dot.operation='DOT_PRODUCT'
        wire(geo.outputs['Normal'],dot.inputs[0]);wire(geo.outputs['Incoming'],dot.inputs[1])
        facing=maths('ABSOLUTE','Both sides',-1090,1505,dot.outputs['Value'],0)
        rim=maths('SUBTRACT','Optical rim',-888,1505,1.,facing)
        power=maths('POWER','Film exponent',-693,1505,rim,cfg['coat_exponent'])
        fac=maths('MULTIPLY','Specular hue',-482,1505,power,cfg['coat_mix'])
        if 'coat_mask' in images:
            mask=sample('coat_mask','Visor only',-1110,1201)
            ch=node('SeparateColor','Glazing',-811,1168);wire(mask,ch.inputs[0])
            fac=maths('MULTIPLY','Film coverage',-286,1409,fac,ch.outputs[0])
        hue=node('MixRGB','Dielectric coating tint',88,1166)
        hue.blend_type='MIX';wire(fac,hue.inputs[0]);wire(colour,hue.inputs[1])
        hue.inputs[2].default_value=(*cfg['coat_tint'],1)
        wire(hue.outputs[0],bs.inputs['Base Color'])
    out=node('OutputMaterial','Surface',781,620);wire(bs.outputs[0],out.inputs['Surface'])
    mat['pressure_slot']=slot;mat['surface_uv0']=uv;mat['normal_convention']='DirectX to OpenGL in shader'
def apply(code,meshes):
    """Install and pack matching material slots. Returns {original_slot_name: bpy.types.Material}."""
    code=str(code).upper()
    if code not in ('A','B'): raise ValueError('code must be A or B')
    table=json.loads((ROOT/'manifest.json').read_text(encoding='utf-8'))[code]
    pending={};assets={}
    for obj in meshes:
        if obj.type!='MESH':continue
        for item in obj.material_slots:
            mat=item.material
            if not mat:continue
            name=mat.get('pressure_slot') or re.sub(r'\.\d+$','',mat.name)
            if name not in table:continue
            if not obj.data.uv_layers:raise ValueError('UV0 missing on '+obj.name)
            uv=obj.data.uv_layers[0].name
            if mat in pending and pending[mat]!=(name,uv):raise ValueError('Shared material with different UV0 names')
            pending[mat]=(name,uv)
            if name not in assets:
                cfg=table[name]
                assets[name]={k:_image(cfg[k],k=='basecolor') for k in ('basecolor','normal','orm','detail_mask','detail_normal','coat_mask') if k in cfg}
    if not pending:raise ValueError('No recognized '+code+' pressure suit material slots')
    result={}
    for mat,(slot,uv) in pending.items():
        _build(mat,slot,table[slot],uv,assets[slot])
        mat['pressure_variant']=code;result[slot]=mat
    return result


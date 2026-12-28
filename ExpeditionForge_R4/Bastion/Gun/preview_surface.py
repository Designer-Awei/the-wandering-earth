"""Blender analogue of the in-engine Bastion surface, including the original glove materials."""
from pathlib import Path
import sys,bpy
from palette import *
def surface(m):
    k=m.name
    if k.startswith('PS_'):
        import dress
        dress.shade(m,k)
        return
    m.use_nodes=True
    nd=m.node_tree.nodes;nd.clear();w=m.node_tree.links.new
    def node(kind,x,y):
        n=nd.new('ShaderNode'+kind);n.location=x,y
        return n
    def put(port,val):
        if isinstance(val,(int,float,tuple)):port.default_value=val
        else:w(val,port)
    def mul(a,b,x,y):
        n=node('Math',x,y);n.operation='MULTIPLY';put(n.inputs[0],a);put(n.inputs[1],b);return n.outputs[0]
    def mix(a,b,mask,x,y,op='MIX'):
        n=node('MixRGB',x,y);n.blend_type=op;put(n.inputs[0],mask);put(n.inputs[1],a);put(n.inputs[2],b);return n.outputs[0]
    def separate(a,x,y):
        n=node('SeparateColor',x,y);put(n.inputs[0],a);return n.outputs
    def uv(k,x,y):
        a=node('UVMap',x,y);a.uv_map=k;return a.outputs[0]
    def sample(img,x,y,coord=None,raw=False):
        im=bpy.data.images.load(str(OUT/('T_BG_'+img+'.png')),check_existing=True)
        if raw:im.colorspace_settings.name='Non-Color'
        t=node('TexImage',x,y);t.image=im;t.extension='EXTEND'if img.startswith('Palette')else'REPEAT'
        if coord is not None:put(t.inputs[0],coord)
        return t.outputs[0]
    bs=node('BsdfPrincipled',347,0)
    end=node('OutputMaterial',737,0)
    w(bs.outputs[0],end.inputs[0])
    if k=='BG_Charge':
        bs.inputs['Base Color'].default_value=(.007,.017,.019,1.)
        bs.inputs['Emission Color'].default_value=(.112,.781,.784,1.)
        bs.inputs['Emission Strength'].default_value=3.64
    elif k in ('BG_Optic','BG_Imprint'):
        col=sample('Marks',-719,16)
        put(bs.inputs['Base Color'],col);put(bs.inputs['Emission Color'],col)
        bs.inputs['Emission Strength'].default_value=1.875 if k=='BG_Optic' else .054
        bs.inputs['Roughness'].default_value=.443 if k=='BG_Optic' else .595
        bs.inputs['Metallic'].default_value=.181 if k=='BG_Optic' else .124
    elif k=='BG_Paint':
        board=uv('Swatch',-1930,502);wear=uv('Wear',-1724,-843);detail=uv('Details',-2007,-299)
        c=sample('Palette_BC',-1592,832,board)
        lin=sample('Palette_ORM',-1596,456,board,True)
        em=sample('Palette_E',-1585,112,board)
        fields=separate(sample('Surface',-1587,-326,detail,True),-1195,-528)
        orm=separate(lin,-1121,298)
        loss=mul(mul(fields[2],separate(wear,-1191,-899)[0],-923,-845),1.11,-688,-878)
        col=mix(c,mul(fields[0],1.239,-966,836),1.,-757,744,'MULTIPLY')
        put(bs.inputs['Base Color'],mix(col,(.283,.305,.314,1.),loss,-453,627))
        put(bs.inputs['Roughness'],mix(mix(orm[1],fields[1],.305,-826,229),(.439,.439,.439,1.),loss,-517,174))
        put(bs.inputs['Metallic'],mix(orm[2],(.845,.845,.845,1.),loss,-447,362))
        put(bs.inputs['Emission Color'],em);put(bs.inputs['Emission Strength'],6.12)
        # The FBX carries the engine's tangent-space UV. Invert the green
        # component for Blender, leaving the DirectX source file unchanged.
        raw=sample('Grain',-1189,-1299,detail,True)
        a=separate(raw,-852,-1208);t=node('CombineColor',-320,-1211)
        inv=node('Math',-586,-1419);inv.operation='SUBTRACT';put(inv.inputs[0],1.);put(inv.inputs[1],a[1])
        put(t.inputs[0],a[0]);put(t.inputs[1],inv.outputs[0]);put(t.inputs[2],a[2])
        n=node('NormalMap',-58,-1116);put(n.inputs[1],t.outputs[0]);put(bs.inputs['Normal'],n.outputs[0])
    else:raise KeyError(k)

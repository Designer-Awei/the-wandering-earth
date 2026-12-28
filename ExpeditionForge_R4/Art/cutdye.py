"""D17 uniform specification, linear sRGB reflectance and cloth microstructure."""
from pathlib import Path
DIR=Path(__file__).resolve().parents[1]
# Replacement pbr swatches are shared between the Blender turntable and the game.
HUES={
'PS_Canvas':([.089,.104,.109],.699,.008,'Twill',1.13),
'PS_Tape':([.281,.247,.179],.698,.014,'Warp',1.09),
'PS_Dark':([.021,.024,.028],.731,.007,'Warp',.93),
'PS_Thread':([.379,.364,.274],.648,.014,'Warp',.8),
'PS_Cuff':([.038,.042,.051],.439,.586,'Film',.58),
'PS_Nickel':([.265,.283,.268],.376,.845,'Film',.48),
'PS_Signal':([.446,.042,.014],.52,.082,'Film',.54),
'PS_Gold':([.113,.058,.039],.167,.918,'Film',.148),
'PS_Rust':([.363,.047,.019],.682,.009,'Twill',1.055),
'PS_Ash':([.187,.209,.205],.652,.011,'Twill',1.046),
'PS_Wax':([.044,.048,.053],.574,.074,'Twill',1.02)}
SOURCES={'Crown':'CutVisor','Yoke':'CutBib','Jet':'CutPack'}
DYE='D17'
def game_slot(s):
    return s+'_'+DYE if s in HUES or s in ('PS_Under','PS_Patch')else s
def blocks(poly,materials):
    import numpy as np
    panel=np.load(DIR/'Data/Panels.npy')
    assert len(panel)==len(poly.polygons)
    cover='PS_Canvas'
    materials0=[x.name for x in poly.materials]
    idx=np.zeros(len(panel),'i')
    poly.polygons.foreach_get('material_index',idx)
    orig=idx.copy();names=np.array(materials0)[orig]
    for k in ['PS_Rust','PS_Ash','PS_Wax']:
        poly.materials.append(materials[k])
    def color(k,chosen,mat=cover):
        select=np.isin(panel,chosen)&(names==mat)
        idx[select]=poly.materials.find(materials[k].name)
        assert select.any(),k
    # Follow actual bound panel seams. The two sleeves are intentionally different.
    color('PS_Rust',[0,1,12,15,27,29,44,431+12,431+15,431+20,431+47,431+48,431+49,565,270,920,925])
    color('PS_Ash',[3,6,19,20,21,33,431+3,431+19,431+21,431+27,431+29,255,272,582,580,258,568])
    color('PS_Wax',[341,651,301,611,261,571,741,930,431+44])
    assert idx.min()>=0
    poly.polygons.foreach_set('material_index',idx)
    poly.update()
def finish(mat,code):
    import bpy
    import assembly as A,dress
    dress.TILES.update(HUES)
    A.shade(mat,code,True)
    db=mat.node_tree
    pr=next(n for n in db.nodes if n.type=='BSDF_PRINCIPLED')
    if code=='PS_Patch':
        for n in db.nodes:
            if n.type=='TEX_IMAGE' and n.image and n.image.name.startswith('T_PS_Patch'):
                n.image=bpy.data.images.load(str(dress.D/'T_PS_Shift.png'),check_existing=True)
    if code=='PS_Under':
        c=pr.inputs['Base Color'];src=c.links[0].from_socket
        mult=db.nodes.new('ShaderNodeMixRGB');mult.location=(105,681);mult.blend_type='MULTIPLY'
        mult.inputs[0].default_value=1.;mult.inputs[2].default_value=(.143,.174,.189,1.)
        db.links.new(src,mult.inputs[1]);db.links.new(mult.outputs[0],c)
    if code=='PS_Flux':
        col=(1.,.066,.012,1.)
        pr.inputs['Base Color'].default_value=col;pr.inputs['Emission Color'].default_value=col;pr.inputs['Emission Strength'].default_value=3.89
    if code=='PS_Gold':
        pr.inputs['Coat Weight'].default_value=.77
        pr.inputs['Coat Roughness'].default_value=.104
def unit(sc,r):
    import bpy,dress
    dress.TILES.update(HUES)
    (body,suit),fp=dress.fit(sc,r)
    for o in fp:bpy.data.objects.remove(o,do_unlink=True)
    materials={k:bpy.data.materials[k]for k in HUES}
    blocks(body.data,materials)
    for k in ['PS_Under','PS_Patch',*HUES]:
        x=bpy.data.materials[k];finish(x,k)
    return body,suit

"""Fit a physical overgarment to the licensed armature, retaining the hand and sole surface."""
import bpy,bmesh,numpy as np,sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from panels import TILES
from mathutils import Vector,Matrix
B=Path(__file__).resolve().parents[1];D=B/'Art/Outfit'
WB=B.parent/'CharacterLab/Iteration/V2'
def shade(mat,k):
    mat.use_nodes=True;db=mat.node_tree;db.nodes.clear();link=db.links.new
    def node(name,x,y):
        n=db.nodes.new('ShaderNode'+name);n.location=(x,y);return n
    def coord(x,y,channel='Details'):
        n=node('UVMap',x,y);n.uv_map=channel;return n.outputs[0]
    def tex(id,x,y,raw=False,path=None,uv=None):
        path=path or D/('T_PS_'+id+'.png')
        img=bpy.data.images.load(str(path),check_existing=True)
        if raw:img.colorspace_settings.name='Non-Color'
        n=node('TexImage',x,y);n.image=img
        if uv is not None:link(uv,n.inputs[0])
        return n.outputs[0]
    def val(p,v):
        if isinstance(v,(int,float,list,tuple)):p.default_value=v
        else:link(v,p)
    def scalar(fn,a,b,x,y):
        n=node('Math',x,y);n.operation=fn;val(n.inputs[0],a);val(n.inputs[1],b)
        return n.outputs[0]
    def color(fn,a,b,x,y,alpha=1.):
        n=node('MixRGB',x,y);n.blend_type=fn;val(n.inputs[0],alpha);val(n.inputs[1],a);val(n.inputs[2],b);return n.outputs[0]
    def parts(v,x,y):
        n=node('SeparateColor',x,y);link(v,n.inputs[0]);return n.outputs
    def normal(rgb,amp,x,y):
        q=parts(rgb,x-611,y+67);s=node('CombineColor',x-201,y)
        link(q[0],s.inputs[0]);link(scalar('SUBTRACT',1.,q[1],x-402,y-98),s.inputs[1]);link(q[2],s.inputs[2])
        n=node('NormalMap',x,y);n.inputs[0].default_value=amp;link(s.outputs[0],n.inputs[1]);return n.outputs[0]
    p=node('BsdfPrincipled',431,12);out=node('OutputMaterial',791,87);link(p.outputs[0],out.inputs[0])
    if k=='PS_Under':
        src=WB/'Art/A'
        albedo=tex('Under_BC',-1200,644)
        orm=parts(tex('',-1200,230,True,src/'T_A_Spacesuit_ORM.png'),-820,304)
        val(p.inputs['Base Color'],color('MULTIPLY',albedo,orm[0],-172,607,.37))
        val(p.inputs['Roughness'],scalar('ADD',scalar('MULTIPLY',orm[1],.8,-480,183),.128,-167,203))
        val(p.inputs['Metallic'],orm[2])
        val(p.inputs['Normal'],normal(tex('',-1200,-159,True,src/'T_A_Spacesuit_N.png'),1.,48,-153))
        return
    if k=='PS_Patch':
        val(p.inputs['Base Color'],tex('Patch',-651,877));p.inputs['Roughness'].default_value=.568
        p.inputs['Metallic'].default_value=.042
        val(p.inputs['Normal'],normal(tex('Twill_N',-1200,-228,True),.31,15,-301))
        return
    tint,r,metal,flag,depth=TILES[k]
    cloth=flag!='Film'
    base='Twill'if cloth else 'Film'
    albedo=tex(base+'_BC',-1420,850)
    orm=parts(tex(base+'_ORM',-1420,455,True),-1058,368)
    col=color('MULTIPLY',albedo,(*tint,1.),-921,799)
    # A single second coordinate also carries the local occlusion from the fabrication bake.
    occ=parts(coord(-1236,1367,'Swatch'),-1012,1340)
    ao=scalar('MULTIPLY',occ[0],occ[1],-776,1357)
    col=color('MULTIPLY',col,ao,-384,930,.73)
    val(p.inputs['Base Color'],col);mat.diffuse_color=(*tint,1.)
    rough=scalar('SUBTRACT',orm[1],.698 if cloth else .47,-704,414)
    rough=scalar('MULTIPLY',rough,.62 if cloth else .56 if k!='PS_Gold'else .137,-485,371)
    val(p.inputs['Roughness'],scalar('ADD',rough,r,-241,281));p.inputs['Metallic'].default_value=metal
    val(p.inputs['Normal'],normal(tex(flag+'_N',-1433,-106,True),depth,-99,-105))
    if cloth and 'Sheen Weight'in p.inputs:
        p.inputs['Sheen Weight'].default_value=.069 if k=='PS_Canvas' else .064
        p.inputs['Sheen Roughness'].default_value=.727
        p.inputs['Specular IOR Level'].default_value=.33
    if k=='PS_Gold':
        p.inputs['Coat Weight'].default_value=.84
        p.inputs['Coat Roughness'].default_value=.081
        p.inputs['Coat IOR'].default_value=1.57
def mats():
    d={}
    for k in ['PS_Under','PS_Patch',*TILES]:
        v=bpy.data.materials.get(k)or bpy.data.materials.new(k);shade(v,k);d[k]=v
    return d
def layer(u,r,mats,fp=False):
    name='SH_Front' if fp else'SH_Cover'
    mask=u['fp'] if fp else np.ones_like(u['fp'])
    t=u['t'][mask];ix,index=np.unique(t,return_inverse=True)
    t=index.reshape(-1,3)
    me=bpy.data.meshes.new('G_'+name)
    me.from_pydata(u['v'][ix].tolist(),[],t.tolist());me.update()
    m=u['mat'][mask];ids=np.unique(m).tolist()
    for k in ids:me.materials.append(mats[u['materials'][k]])
    me.polygons.foreach_set('material_index',np.searchsorted(ids,m).astype('i'))
    me.polygons.foreach_set('use_smooth',u['smooth'][mask].astype('?'))
    layer=me.uv_layers.new(name='Details');layer.data.foreach_set('uv',np.ascontiguousarray(u['uv'][ix][t],dtype='f').ravel())
    if 'bent'in u:
        layer=me.uv_layers.new(name='Swatch',do_init=False)
        layer.data.foreach_set('uv',np.ascontiguousarray(u['bent'][ix][t],dtype='f').ravel())
    me.uv_layers.active_index=0;me.uv_layers[0].active_render=True
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
    ob.modifiers.new('SH   /   Aramid','ARMATURE').object=r
    allgroups=[ob.vertex_groups.new(name=str(k))for k in u['names']]
    w=u['wt'][ix];g=u['groups'][ix];den=2048.
    # Quantise near-identical values into batches for deformation authoring. Normalise during FBX export.
    n=np.rint(w*den).astype('i');n[:,0]+=int(den)-n.sum(1)
    if n.min()<0:
        im=np.argmax(n,axis=1);diff=np.minimum(n,0).sum(1);n=np.maximum(n,0);n[np.arange(len(n)),im]+=diff
    code=g*4096+n
    v,j=np.where(n>0)
    which=code[v,j];order=which.argsort();indices=v[order];which=which[order]
    bounds=np.r_[0,np.flatnonzero(np.diff(which)>0)+1,len(which)]
    for start,end in zip(bounds,bounds[1:]):
        k,h=divmod(int(which[start]),4096)
        allgroups[k].add(indices[start:end].tolist(),h/den,'REPLACE')
    return ob
def trim(ob,mat,change):
    n=len(ob.data.vertices)
    src=change['v0']
    assert n==len(src),(n,len(src))
    a=np.empty(n*3,'f');ob.data.vertices.foreach_get('co',a)
    assert np.abs(a.reshape(-1,3)-src).max()<.00002
    ob.data.vertices.foreach_set('co',change['v1'].astype('f').ravel())
    bm=bmesh.new();bm.from_mesh(ob.data);bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.verts[i]for i in np.where(~change['keep'])[0]],context='VERTS')
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    ob.data.uv_layers[0].name='Details';ob.data.materials[0]=mat
def fit(sc,r,mode='all'):
    book=mats();raw=dict(np.load(D/'Drift.npz'));change=dict(np.load(D/'Trim.npz'))
    suit=sc.objects['A_Spacesuit']
    ob=sc.objects.get('A_Sleeves')
    if ob:bpy.data.objects.remove(ob,do_unlink=True)
    trim(suit,book['PS_Under'],change)
    fp=suit.copy();fp.data=suit.data.copy();fp.name='A_Sleeves';sc.collection.objects.link(fp)
    bm=bmesh.new();bm.from_mesh(fp.data)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if abs(v.co.x)<.43],context='VERTS')
    bm.to_mesh(fp.data);bm.free();fp.data.update()
    body=layer(raw,r,book,False);arms=layer(raw,r,book,True)
    for obj in [body,arms,fp,suit]:
        obj.hide_set(False);obj.hide_viewport=False;obj.hide_render=False
    print('SH surface',[(x.name,len(x.data.vertices),len(x.data.polygons))for x in [suit,body,fp,arms]],flush=True)
    return [body,suit],[arms,fp]
def openfile():
    bpy.ops.wm.open_mainfile(filepath=str(WB/'Blender/Characters/SH/SH_01_Cabin.blend'),load_ui=False)
    sc=bpy.context.scene
    return sc,next(o for o in sc.objects if o.type=='ARMATURE')
def main():
    sc,r=openfile()
    if 'inspect'in sys.argv:
        print([(x.name,len(x.data.vertices),list(x.data.uv_layers.keys())) for x in sc.objects if x.type=='MESH']);return
    body,first=fit(sc,r)
    if 'fbx'in sys.argv:
        sys.path.insert(0,str(WB.parent.parent/'Tools'))
        from riglib import fbx
        bpy.ops.object.select_all(action='DESELECT')
        r.hide_set(False);r.hide_viewport=False
        for group,code in [(body,'SK_PS_Arctic'),(first,'SK_PS_Arctic_FP')]:
            fbx(r,group,D/(code+'.fbx'))
if __name__=='__main__':main()

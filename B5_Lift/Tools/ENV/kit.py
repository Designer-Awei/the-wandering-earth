"""Original modular geometry helpers. Metres, Z up, X forward, Blender +Y left."""
import bpy, bmesh, math, json, os, sys, random, contextlib, time
from math import pi, tau, radians, sin, cos, atan2, sqrt, exp, floor
from mathutils import Vector as V, Matrix, Quaternion, Euler
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
SOURCES=BASE/'Resources'/'Textures'/'ENV'
DATA=Path(__file__).resolve().parent/'Data'
DATA.mkdir(exist_ok=True)
I=Matrix.Identity(4)
ZERO=(0,0,0)
ONE=(1,1,1)
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
def tr(p): return Matrix.Translation(V(p))
def rot(a,axis='Z'): return Matrix.Rotation(a,4,axis)
def tf(p=ZERO,rx=0,ry=0,rz=0): return tr(p) @ Euler((rx,ry,rz),'XYZ').to_matrix().to_4x4()
def frame(pos,direction,up=Z):
    # Local +X looks along direction, +Z follows up.
    x=V(direction).normalized()
    y=V(up).cross(x).normalized()
    if y.length<.001: y=V(Y).cross(x).normalized()
    z=x.cross(y)
    return tr(pos) @ Matrix((x,y,z)).transposed().to_4x4()
def align_z(a,b):
    return tr((V(a)+V(b))*.5) @ V(Z).rotation_difference(V(b)-V(a)).to_matrix().to_4x4()
def both(): return (-1,1)
def angles(n,phase=0): return (tau*i/n+phase for i in range(n))
def circle(r,a,z=0): return (r*cos(a),r*sin(a),z)
def hexrgb(h):
    def linear(i):
        s=int(h[i:i+2],16)/255.
        return s/12.92 if s<=.04045 else ((s+.055)/1.055)**2.4
    return [linear(i) for i in (0,2,4)]
# Material ID -> base sRGB, metallic, roughness, emissive radiance, optional texture.
P={}
def palette(key,color,metal=.0,rough=.48,emit=0,tex=None,**kwargs):
    P[key]=dict(color=hexrgb(color),metal=metal,rough=rough,emit=emit,tex=tex,**kwargs)
palette('Jet','111922',.42,.36)
palette('Rubber','1c2229',0,.76)
palette('Steel','445361',.78,.42)
palette('Graphite','2b3540',.65,.48)
palette('Nickel','95a4ac',.8,.29)
palette('White','d4d7ce',.29,.43)
palette('Ochre','ed982c',.42,.4)
palette('Orange','db4b23',.38,.38)
palette('Float','7ad9f9',0,.28,3.2)
palette('Warm','ffbb67',0,.28,4.)
palette('Marker','ff3319',0,.3,7.)
def material(key):
    name='MAT_'+key
    if name in bpy.data.materials: return bpy.data.materials[name]
    d=P[key]
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nt=mat.node_tree
    bs=nt.nodes.get('Principled BSDF')
    rgba=tuple(d['color'])+(1,)
    mat.diffuse_color=rgba
    for k,v in (('Base Color',rgba),('Metallic',d['metal']),('Roughness',d['rough']),('Emission Color',rgba),('Emission Strength',d['emit'])):
        bs.inputs[k].default_value=v
    if d['tex']:
        tex=nt.nodes.new('ShaderNodeTexImage')
        tex.location=(-410,220)
        tex.image=bpy.data.images.load(str(SOURCES/d['tex']),check_existing=True)
        nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
        if d['emit']: nt.links.new(tex.outputs['Color'],bs.inputs['Emission Color'])
        if d.get('alpha'): nt.links.new(tex.outputs['Alpha'],bs.inputs['Alpha'])
    if d.get('opacity') is not None: bs.inputs['Alpha'].default_value=d['opacity']
    return mat

class Mesh:
    """Batched disconnected hard surfaces with per-face slots, UVs and local frames."""
    def __init__(self):
        self.v=[]; self.f=[]; self.ids=[]; self.slots=[]; self.uv={}; self.smooth=[]
        self.m=I.copy()
    @contextlib.contextmanager
    def at(self,mat):
        old=self.m
        self.m=old@mat
        try: yield self
        finally: self.m=old
    def add(self,verts,faces,c,uv=None,smooth=False):
        idx=len(self.v); first=len(self.f); mat=self.m
        self.v.extend(tuple(mat@V(p)) for p in verts)
        for j,face in enumerate(faces):
            key=c if isinstance(c,str) else c[j]
            if key not in self.slots: self.slots.append(key)
            self.ids.append(self.slots.index(key))
            self.f.append(tuple(idx+i for i in face))
            if uv is not None: self.uv[first+j]=uv[j]
            self.smooth.append(smooth if isinstance(smooth,bool) else smooth[j])
    def box(self,p,size,c,mat=None):
        x,y,z=p; a,b,h=[v*.5 for v in size]
        assert min(a,b,h)>0,(p,size)
        v=[(x+u*a,y+w*b,z+t*h) for t in (-1,1) for u,w in ((-1,-1),(1,-1),(1,1),(-1,1))]
        if mat is not None: v=[V(p)+mat.to_3x3()@(V(q)-V(p)) for q in v]
        self.add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
    def extrude(self,points,z0,z1,c):
        pts=list(points); n=len(pts)
        if sum(x*y1-y*x1 for (x,y),(x1,y1) in zip(pts,pts[1:]+pts[:1]))<0: pts.reverse()
        fs=[tuple(reversed(range(n))),tuple(range(n,n*2))]
        fs.extend((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n))
        self.add([(x,y,z) for z in (z0,z1) for x,y in pts],fs,c)
    def chamfer(self,p,size,cut,c):
        x,y,z=p; a,b,h=[d*.5 for d in size]
        q=min(cut,a*.98,b*.98)
        self.extrude([(x+dx,y+dy) for dx,dy in ((-a+q,-b),(a-q,-b),(a,-b+q),(a,b-q),(a-q,b),(-a+q,b),(-a,b-q),(-a,-b+q))],z-h,z+h,c)
    def cyl(self,p,r,h,c,n=24,axis='Z',r2=None):
        r2=r if r2 is None else r2
        v=[circle(rad,a,z) for rad,z in ((r,-h*.5),(r2,h*.5)) for a in angles(n)]
        if axis=='X': v=[(z,x,y) for x,y,z in v]
        if axis=='Y': v=[(y,z,x) for x,y,z in v]
        v=[(x+p[0],y+p[1],z+p[2]) for x,y,z in v]
        fs=[tuple(reversed(range(n))),tuple(range(n,n*2))]
        fs.extend((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n))
        self.add(v,fs,c,smooth=[False,False]+[n>=12]*n)
    def rod(self,a,b,r,c,n=12,r2=None):
        with self.at(align_z(a,b)): self.cyl(ZERO,r,(V(b)-V(a)).length,c,n,r2=r2)
    def beam(self,a,b,w,d,c,twist=0):
        with self.at(align_z(a,b)@rot(twist)): self.box(ZERO,(w,d,(V(b)-V(a)).length),c)
    def tube(self,pts,r,c,n=10):
        for a,b in zip(pts,pts[1:]): self.rod(a,b,r,c,n)
        for p in pts[1:-1]: self.ball(p,(r,r,r),c,n,6)
    def lathe(self,profile,c,n=48,a0=0,a1=tau,closed=True,smooth=True):
        # Profile follows CCW in the (radius,z) plane.
        pts=list(profile); k=len(pts); full=abs(a1-a0-tau)<1e-5
        N=n if full else n+1
        v=[circle(r,a0+(a1-a0)*j/n,z) for j in range(N) for r,z in pts]
        f=[]; ids=[]; sm=[]; uv=[]
        for j in range(n):
            for i in range(k if closed else k-1):
                a=j*k; b=((j+1)%N)*k; t=(i+1)%k
                f.append((a+i,b+i,b+t,a+t))
                ids.append(c if isinstance(c,str) else c[i])
                sm.append(smooth if isinstance(smooth,bool) else smooth[i])
                uv.append(((j/n,i/k),((j+1)/n,i/k),((j+1)/n,(i+1)/k),(j/n,(i+1)/k)))
        if closed and not full:
            f.extend([tuple(range(k)),tuple(reversed(range(n*k,(n+1)*k)))])
            ids.extend([ids[0]]*2);sm.extend([False]*2)
            uv.extend([pts,list(reversed(pts))])
        self.add(v,f,ids,uv,sm)
    def ring(self,p,ri,ro,h,c,n=64,a0=0,a1=tau):
        with self.at(tr(p)):
            self.lathe([(ri,-h/2),(ro,-h/2),(ro,h/2),(ri,h/2)],c,n,a0,a1,smooth=[False,True,False,True])
    def torus(self,p,r,t,c,n=32,m=8):
        with self.at(tr(p)): self.lathe([(r+t*cos(a),t*sin(a)) for a in angles(m)],c,n)
    def ball(self,p,size,c,n=16,m=10,inside=False):
        v=[]; f=[]; uv=[]
        for j in range(m+1):
            lat=pi*(j/m-.5)
            for i in range(n):
                a=i/n*tau
                v.append((p[0]+cos(a)*cos(lat)*size[0],p[1]+sin(a)*cos(lat)*size[1],p[2]+sin(lat)*size[2]))
        for j in range(m):
            for i in range(n):
                k=(i+1)%n
                ids=(j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i)
                uvs=((i/n,j/m),((i+1)/n,j/m),((i+1)/n,(j+1)/m),(i/n,(j+1)/m))
                sl=slice(1,None) if j==0 else slice(0,3) if j==m-1 else slice(None)
                step=-1 if inside else 1
                f.append(ids[sl][::step]);uv.append(uvs[sl][::step])
        self.add(v,f,c,uv,True)
    def quad(self,pts,c,rect=(0,0,1,1),flip=False):
        u,v,t,w=rect
        order=(3,2,1,0) if flip else (0,1,2,3)
        self.add(pts,[order],c,[[((u,v),(t,v),(t,w),(u,w))[i] for i in order]])
    def card(self,p,right,up,c,rect=(0,0,1,1),flip=False):
        a,b=V(right)/2,V(up)/2
        self.quad([V(p)-a-b,V(p)+a-b,V(p)+a+b,V(p)-a+b],c,rect,flip)
    def object(self,name,bevel=0,segments=2):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f)
        for key in self.slots: mesh.materials.append(material(key))
        mesh.polygons.foreach_set('material_index',self.ids)
        mesh.polygons.foreach_set('use_smooth',self.smooth)
        layer=mesh.uv_layers.new(name='UVMap')
        import numpy as np
        # World-unit triplanar projection for tiling. Explicit UVs win on signs and spheres.
        normals=np.empty(len(self.f)*3,dtype='f')
        mesh.polygons.foreach_get('normal',normals)
        axis=np.abs(normals.reshape(-1,3)).argmax(axis=1)
        arr=np.array(self.v,dtype='f')
        nc=np.fromiter(map(len,self.f),dtype=int)
        st=np.repeat(axis,nc)
        idx=np.empty(len(mesh.loops),dtype='i')
        mesh.loops.foreach_get('vertex_index',idx)
        tex=np.stack([arr[idx,(st+1)%3],arr[idx,(st+2)%3]],axis=-1)
        if self.uv:
            base=np.cumsum(nc)-nc
            for i,coords in self.uv.items(): tex[base[i]:base[i]+nc[i]]=coords
        layer.data.foreach_set('uv',tex.ravel())
        mesh.update()
        obj=bpy.data.objects.new(name,mesh)
        bpy.context.collection.objects.link(obj)
        if bevel:
            b=obj.modifiers.new('Edge breaks','BEVEL')
            b.width=bevel; b.segments=segments; b.harden_normals=True
            b.limit_method='ANGLE';b.angle_limit=radians(36); b.use_clamp_overlap=True
            b=obj.modifiers.new('Weighted faces','WEIGHTED_NORMAL')
            b.keep_sharp=True
        return obj
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    sc=bpy.context.scene
    sc.unit_settings.system='METRIC'; sc.unit_settings.scale_length=1.
    sc.render.engine='CYCLES'
    sc.world=bpy.data.worlds.new('Studio')
    sc.world.color=(.38,.42,.49)
    sc.view_settings.view_transform='AgX'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.shading.color_type='MATERIAL'
            area.spaces.active.shading.show_cavity=True
def form(m):
    p,q,s=m.decompose()
    return dict(p=list(p),q=list(q),s=list(s))
def export_triangles(obj,src):
    # Capture the evaluated modifier stack while the editable source retains
    # its bevels. Each export triangle gets an area-bearing tangent chart.
    dg=bpy.context.evaluated_depsgraph_get()
    evaluated=obj.evaluated_get(dg)
    mesh=bpy.data.meshes.new_from_object(evaluated,preserve_all_data_layers=True,depsgraph=dg)
    import numpy as np
    # Bevel strips sometimes inherit a single UV at both ends. Project metal
    # faces in local metres. Preserve the atlas / spherical / FX coordinates.
    loop_count=len(mesh.loops)
    axes=np.empty(len(mesh.polygons)*3,np.float32)
    mesh.polygons.foreach_get('normal',axes)
    axis=np.abs(axes.reshape(-1,3)).argmax(axis=1)
    slots=np.empty(len(mesh.polygons),np.int32)
    mesh.polygons.foreach_get('material_index',slots)
    maps=np.array([not P[key].get('tex') and not P[key].get('shader') and not P[key].get('emit') and not P[key].get('opacity') for key in src.slots])
    use=maps[slots]
    if use.any():
        count=np.empty(len(slots),np.int32)
        mesh.polygons.foreach_get('loop_total',count)
        pos=np.empty(len(mesh.vertices)*3,np.float32)
        mesh.vertices.foreach_get('co',pos)
        pos=pos.reshape(-1,3)
        index=np.empty(loop_count,np.int32)
        mesh.loops.foreach_get('vertex_index',index)
        ax=np.repeat(axis,count)
        uv=np.empty(loop_count*2,np.float32)
        layer=mesh.uv_layers.active.data
        layer.foreach_get('uv',uv)
        st=uv.reshape(-1,2)
        active=np.repeat(use,count)
        for i in range(2):st[active,i]=pos[index[active],(ax[active]+1+i)%3]
        layer.foreach_set('uv',uv)
    mesh.update()
    exported=bpy.data.objects.new(obj.name+'_Export',mesh)
    bpy.context.collection.objects.link(exported)
    tri=exported.modifiers.new('Stable tangent charts','TRIANGULATE')
    tri.keep_custom_normals=True
    tri.quad_method='BEAUTY'
    tri.ngon_method='BEAUTY'
    return exported
def source_hash(obj,slots):
    """Ignore FBX header times but notice edits to topology, corner normals and UVs."""
    import hashlib, numpy as np
    mesh=obj.data
    h=hashlib.sha256(json.dumps([bpy.app.version,slots,'TWE-metric-import-1']).encode('utf8'))
    for collection,attr,w,kind in [(mesh.vertices,'co',3,'f'),(mesh.loops,'vertex_index',1,'i'),(mesh.polygons,'loop_total',1,'i'),(mesh.polygons,'material_index',1,'i'),(mesh.polygons,'use_smooth',1,'?'),(mesh.uv_layers.active.data,'uv',2,'f'),(mesh.corner_normals,'vector',3,'f')]:
        values=np.empty(len(collection)*w,dtype=kind)
        collection.foreach_get(attr,values)
        h.update(values.tobytes())
    return h.hexdigest()

class Asset:
    def __init__(self,code,group,title):
        reset();self.code=code
        self.name=code.replace('-','_')+'_'+title
        rel=Path(group)/code.split('-')[0]
        self.folder=BASE/'Exports'/rel
        self.source=BASE/'Blender'/rel/(self.name+'.blend')
        self.folder.mkdir(exist_ok=True,parents=True);self.source.parent.mkdir(exist_ok=True,parents=True)
        self.meshes={};self.instances=[]; self.objects={}
    def part(self,key,m,bevel=0,segments=2,sockets=None,collision='none'):
        name='SM_'+self.code.replace('-','_')+'_'+key
        assert key not in self.meshes
        obj=m.object(name,bevel,segments)
        self.objects[key]=obj
        fbx=self.folder/(name+'.fbx')
        import hashlib
        stamps=BASE/'Unreal'/'Saved'/'EnvExport'
        stamps.mkdir(parents=True,exist_ok=True)
        stamp=stamps/(name+'.sha256')
        self.meshes[key]=dict(name=name,slots=m.slots,collision=collision,sockets=sockets or {},file=fbx.relative_to(BASE).as_posix())
        have=stamp.read_text() if stamp.exists() else ''
        output=hashlib.sha256(fbx.read_bytes()).hexdigest() if fbx.exists() else ''
        recipe=None
        if self.code=='LFT-02' and bevel:
            # Interpolated UVs on bevel edges can differ by a few ULPs
            # across Blender workers. Hash the exact original charts, the
            # modifier recipe, palette and installed Blender build instead.
            import inspect
            recipe_data=['LFT-editable-1',source_hash(obj,m.slots),bevel,segments,
                         [P[k] for k in m.slots],str(bpy.app.build_hash),
                         inspect.getsource(Mesh.object),inspect.getsource(export_triangles),
                         inspect.getsource(Asset.part)]
            recipe=hashlib.sha256(json.dumps(recipe_data,sort_keys=True).encode()).hexdigest()
            if output and have==recipe+output:
                return key
        for o in bpy.context.selected_objects: o.select_set(False)
        evaluated=export_triangles(obj,m)
        evaluated.select_set(True); bpy.context.view_layer.objects.active=evaluated
        digest=source_hash(evaluated,m.slots)
        if not output or have!=digest+output:
            result=bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},global_scale=1.,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',axis_forward='-Y',axis_up='Z',use_space_transform=False,use_mesh_modifiers=True,mesh_smooth_type='FACE',use_tspace=True,use_triangles=False,add_leaf_bones=False,bake_anim=False,path_mode='RELATIVE')
            if result!={'FINISHED'}: raise RuntimeError('FBX export failed: '+name)
            output=hashlib.sha256(fbx.read_bytes()).hexdigest()
        signature=(recipe or digest)+output
        if have!=signature:stamp.write_text(signature)
        mesh=evaluated.data
        bpy.data.objects.remove(evaluated,do_unlink=True)
        bpy.data.meshes.remove(mesh)
        return key
    def instance(self,key,mat=I,label=None,parent=None,movable=False,**extra):
        label=label or key
        assert key in self.meshes and not any(a['label']==label for a in self.instances),label
        self.instances.append(dict(key=key,label=label,parent=parent,movable=movable,**form(mat),**extra))
        return label
    def one(self,key,m,mat=I,bevel=0,segments=2,sockets=None,collision='none',**extra):
        self.part(key,m,bevel,segments,sockets,collision)
        return self.instance(key,mat,**extra)
    def finish(self,zoom=None):
        live={};seen=set()
        for ins in self.instances:
            key=ins['key']
            src=self.objects[key]
            if key not in seen:
                obj=src;seen.add(key)
            else:
                obj=src.copy();bpy.context.collection.objects.link(obj)
            mat=Matrix.LocRotScale(V(ins['p']),Quaternion(ins['q']),V(ins['s']))
            label=ins['label']; live[label]=obj
            obj.name=label
            obj['TWE_mesh']=key
            # Copies can inherit the parent of a different instance.
            obj.parent=live[ins['parent']] if ins['parent'] else None
            obj.matrix_basis=mat
            for name,pt in self.meshes[key]['sockets'].items():
                socket=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(socket)
                socket.parent=obj; socket.location=pt; socket.empty_display_type='ARROWS';socket.empty_display_size=.15
        assert set(self.objects)==seen
        bpy.context.view_layer.update()
        if zoom is None:
            vs=[o.matrix_world@V(p) for o in live.values() for p in o.bound_box]
            lo=V(list(map(min,zip(*vs)))); hi=V(list(map(max,zip(*vs))))
            zoom=((lo+hi)*.5,(hi-lo).length*.88)
        for area in bpy.context.screen.areas:
            if area.type=='VIEW_3D':
                view=area.spaces.active
                view.clip_end=1e5
                view.region_3d.view_location=zoom[0]
                view.region_3d.view_distance=zoom[1]
                view.region_3d.view_rotation=V((-1,1,-.55)).to_track_quat('-Z','Y')
        for img in bpy.data.images:
            if img.source=='FILE' and img.filepath:
                img.filepath='//'+os.path.relpath(img.filepath,self.source.parent).replace(os.sep,'/')
        bpy.ops.wm.save_as_mainfile(filepath=str(self.source),compress=True,relative_remap=False)
        meta=dict(code=self.code,source=self.source.relative_to(BASE).as_posix(),meshes=self.meshes,instances=self.instances)
        (DATA/(self.code+'.json')).write_text(json.dumps(meta,indent=1)+'\n',encoding='utf8')
        print('TWE_ASSET',self.code,len(self.meshes),'meshes',len(self.instances),'objects',flush=True)
def save_palette():
    path=DATA/'materials.json'
    merged=json.loads(path.read_text(encoding='utf8')) if path.exists() else {}
    merged.update(P)
    path.write_text(json.dumps(dict(sorted(merged.items())),indent=1)+'\n',encoding='utf8')

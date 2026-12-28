"""CM-based component builder. Shapes are authored in UE coordinates, normals and winding are reflected for FBX."""
from paint import *
import bpy,bmesh,json,sys,hashlib
from mathutils import Vector,Matrix,Euler
import numpy as np
from math import sin,cos,pi,tau
C=Vector
def norm(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)
def rad(d):return math.radians(d)
def rotate(v):
    if v is None:return Matrix.Identity(3)
    if isinstance(v,Matrix):return v
    return Euler([rad(x) for x in v],'XYZ').to_matrix()
def axis(x):return {'x':C((1,0,0)),'y':C((0,1,0)),'z':C((0,0,1))}[x] if isinstance(x,str)else C(x).normalized()
def frame(plane):return C((0,0,1)).rotation_difference(axis(plane)).to_matrix()
def swatch(k):return list(PALETTE).index(k) if k in PALETTE else list(PALETTE).index('coal')
def slot(k):return MAT.index(k)if k in MAT else 0
class Model:
    def __init__(self,code):
        self.name='SM_PS_'+code
        self.points=[];self.tris=[];self.nos=[];self.tones=[];self.labels=[];self.overrides=[];self.parts=0
    def append(self,origin,verts,faces,k,bevel=0.,steps=2,turn=None,rounding=False):
        self.parts+=1
        bm=bmesh.new()
        vs=[bm.verts.new(v) for v in verts]
        for poly in faces:bm.faces.new([vs[i]for i in poly])
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        if bevel>.0001:
            ed=[e for e in bm.edges if e.calc_face_angle(0.)>.43]
            if ed:bmesh.ops.bevel(bm,geom=ed,offset=bevel,segments=steps,profile=.5,affect='EDGES',clamp_overlap=True)
        bm.normal_update();bm.verts.index_update()
        r=rotate(turn);off=C(origin);n0=len(self.points)
        self.points.extend([tuple(r@v.co+off)for v in bm.verts])
        # Area-weighted hard-surface normals keep the broad flats clean and chamfers legible.
        normals=[]
        if bevel or rounding:
            for v in bm.verts:
                smooth=sum((f.normal*max(.001,f.calc_area())**.59 for f in v.link_faces),C((0,0,0)))
                normals.append((r@smooth).normalized())
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
        bm.normal_update()
        for f in bm.faces:
            if f.calc_area()<.000001:continue
            ids=tuple(v.index for v in f.verts);self.tris.append(tuple(n0+i for i in ids))
            n=(r@f.normal).normalized()
            if normals:
                self.nos.append([tuple(normals[i]if n@normals[i]>.23 else n)for i in ids])
            else:self.nos.append((tuple(n),)*3)
            self.tones.append(swatch(k));self.labels.append(slot(k))
        bm.free()
    def box(self,p,d,k,b=.0,t=None,s=2):
        x,y,z=[w*.5 for w in d]
        v=[(i*x,j*y,h*z)for h in (-1,1)for j in (-1,1)for i in (-1,1)]
        fs=[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)]
        self.append(p,v,fs,k,min(.968*min(x,y,z),b),s,t)
    def span(self,a,b,w,h,k,bevel=.0):
        x=C(a);y=C(b);d=y-x
        self.box((x+y)*.5,(d.length,w,h),k,bevel,axis('x').rotation_difference(d.normalized()).to_matrix())
    def prism(self,p,outline,width,k,b=.0,a='y',t=None):
        n=len(outline);r=rotate(t)@frame(a)
        if a=='y':r=rotate(t)@Matrix(((1,0,0),(0,0,-1),(0,1,0)))
        v=[(x,y,d*width*.5)for d in (-1,1) for x,y in outline]
        fs=[list(range(n)),list(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
        self.append(p,v,fs,k,b,2,r)
    def cyl(self,p,a,r,h,k,n=24,b=.0,r2=None):
        v=[((r if z<0 or r2==None else r2)*cos(i*tau/n),(r if z<0 or r2==None else r2)*sin(i*tau/n),z*h*.5)for z in (-1,1)for i in range(n)]
        fs=[list(range(n)),list(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
        self.append(p,v,fs,k,min(b,.44*h),2,frame(a),n>=14)
    def band(self,p,a,inner,outer,w,k,n=48,b=.0,oval=1.):
        v=[(r*cos(i*tau/n),r*sin(i*tau/n)*oval,z*w*.5)for z,r in [(-1,inner),(-1,outer),(1,outer),(1,inner)]for i in range(n)]
        fs=[]
        for j in range(4):
            for i in range(n):
                a0=j*n;a1=((j+1)%4)*n
                fs.append((a0+i,a0+(i+1)%n,a1+(i+1)%n,a1+i))
        self.append(p,v,fs,k,min(b,(outer-inner)*.415,w*.42),2,frame(a),n>=14)
    def tube(self,points,r,k,n=10,closed=False):
        p=[C(x)for x in points]
        d=(p[1]-p[0]).normalized();u=d.orthogonal().normalized();v=[];fs=[]
        for i,x in enumerate(p):
            prev=p[(i-1)%len(p)]if closed or i>0 else x
            nxt=p[(i+1)%len(p)]if closed or i<len(p)-1 else x
            new=(nxt-prev).normalized()
            u=(d.rotation_difference(new)@u).normalized();d=new
            w=d.cross(u)
            v.extend([x+r*(cos(j*tau/n)*u+sin(j*tau/n)*w)for j in range(n)])
            if i or closed:
                aa=((i-1)%len(p))*n;bb=i*n
                fs.extend([(aa+j,aa+(j+1)%n,bb+(j+1)%n,bb+j)for j in range(n)])
        if not closed:fs.extend([tuple(range(n)),tuple(range(len(v)-n,len(v)))])
        self.append((0.,0.,0.),v,fs,k,rounding=True)
    def bolt(self,p,a='x',d=.43,k='edge',n=10):
        self.cyl(p,a,d,.12*d,k,n)
        self.cyl(p,a,d*.54,.16*d,'black',6)
    def plaque(self,origin,right,up,name,mat='PS_Stencil'):
        # Right and up point across the physical panel, viewed from its outside.
        a=C(origin);r=C(right)*.5;z=C(up)*.5
        vertices=[a-r+z,a+r+z,a+r-z,a-r-z]
        idx=len(self.points);self.points.extend([tuple(x) for x in vertices])
        low=(0.,1.,1.,1.) if name is None else atlas(name)
        u,v,w,h=low
        tex=[(u,v),(u+w,v),(u+w,v-h),(u,v-h)]
        normal=tuple(z.cross(r).normalized())
        for ids in ((0,1,2),(0,2,3)):
            self.overrides.append((len(self.tris),[tex[i]for i in ids]))
            self.tris.append([idx+i for i in ids]);self.nos.append([normal]*3)
            self.tones.append(0);self.labels.append(slot(mat))
    def commit(self):
        v=np.array(self.points,'f');t=np.array(self.tris,'i');n=np.array(self.nos,'f')
        assert np.isfinite(v).all()and np.isfinite(n).all()and len(t)>0
        L=np.asarray(self.labels,'i');K=np.asarray(self.tones,'i')
        if self.name[6:].startswith(('Cut','K9','Gate','Nav','Ref','RV')) or self.name[6:]in ('Lux','Ion','Cell','Crown','Yoke','Jet'):
            L=np.where(L==slot('PS_Alloy'),slot('PS_Enamel'),L).astype('i')
        # Map to Blender centimetres by carrying the reflection into triangle winding.
        flip=np.array([1.,-1.,1.],'f')
        print(self.name,'parts',self.parts,'tri',len(t),'bound',v.min(0),v.max(0),flush=True)
        np.savez(G/(self.name+'.npz'),v=v*flip*.01,n=n[:,::-1,:]*flip,t=t[:,::-1],m=K,L=L,count=self.parts,source=self.name,
            decals=np.array([i for i,_ in self.overrides],'i'),mapping=np.array([uv[::-1]for _,uv in self.overrides],'f').reshape(-1,3,2))
        return self.name
def export(names):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
    sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=.01
    mats={k:bpy.data.materials.new(k)for k in MAT}
    for m in mats.values():m.diffuse_color=(.18,.26,.31,1.)
    names=names or [p.stem for p in sorted(G.glob('SM_PS_*.npz'))]
    meta=json.loads((G/'Models.json').read_text(encoding='utf8')) if (G/'Models.json').exists() else {}
    for ix,name in enumerate(names):
        p=np.load(G/(name+'.npz'))
        props=np.load(G/('AO_'+name+'.npz'))
        t=p['t'];n=p['n'];uv=props['uv'].copy();uv[p['decals']]=p['mapping']
        uc=props['uc'];x=p['v']*100.
        me=bpy.data.meshes.new(name);me.from_pydata(x.tolist(),[],t.tolist());me.update()
        ids=np.unique(p['L']).tolist()
        for k in ids:me.materials.append(mats[MAT[k]])
        me.polygons.foreach_set('material_index',np.searchsorted(ids,p['L']).astype('i'))
        me.polygons.foreach_set('use_smooth',np.ones(len(t),dtype=bool))
        me.normals_split_custom_set(n.reshape(-1,3).tolist())
        layers=[('Details',uv),('Swatch',uc)]
        if 'wear'in props:layers.append(('Wear',props['wear']))
        for title,values in layers:
            layer=me.uv_layers.new(name=title,do_init=False);layer.data.foreach_set('uv',np.ascontiguousarray(values,dtype='f').ravel())
        me.uv_layers.active_index=0;me.uv_layers[0].active_render=True
        ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.objects.active=ob;ob.select_set(True)
        f=F/(name+'.fbx')
        ans=bpy.ops.export_scene.fbx(filepath=str(f),use_selection=True,global_scale=1.,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',axis_forward='-Z',axis_up='Y',use_space_transform=True,bake_space_transform=False,object_types={'MESH'},use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,use_triangles=True,bake_anim=False,path_mode='STRIP')
        assert 'FINISHED'in ans
        ue=x*np.array([1.,-1.,1.])
        meta[name]=dict(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),bounds_cm=[ue.min(0).tolist(),ue.max(0).tolist()],triangles=len(t),slots=[MAT[i]for i in ids])
        ob.location.y=ix*(1200. if name.startswith('SM_PS_RV') else 190.)
    (G/'Models.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(F/((names[0][6:10]+'Parts.blend')if names[0][6:].startswith('Ref') else 'OrbitalRescue.blend' if names[0].startswith('SM_PS_RV')else 'Automata.blend' if any(n.startswith(('SM_PS_K9','SM_PS_Nav','SM_PS_Gate')) for n in names)else 'Intervention.blend' if any(n.startswith('SM_PS_Cut') for n in names)else 'Hardware.blend' if 'SM_PS_Lux'in names else 'SuitKit.blend' if 'SM_PS_Jet'in names else 'FieldKit.blend' if any(k in names for k in ['SM_PS_Wing','SM_PS_Drone','SM_PS_Portal','SM_PS_Hub','SM_PS_Clock','SM_PS_Satellite'])else 'Architecture.blend')),compress=True)

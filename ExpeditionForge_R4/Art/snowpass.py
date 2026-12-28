"""Western approach extension. Continuous merge and fork geometry in cm from the same curves as the player controller."""
from pathlib import Path
import sys,math,random
import bpy
from math import *
B=Path(__file__).resolve().parents[1];sys.path.insert(0,str(B))
import roads as rd
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
def t(x,a,b):return rd.blend(x,a,b)
def signed(k):
    return .48*sin(k*.021+.81)+.27*sin(k*.01321-.1)+.14*cos(k*.00418)+.11*sin(k*.00094)
def lerp(a,b,v):return a+(b-a)*v
import hashlib,json,numpy as np
reference=B/'Art/Geology'
metadata=json.loads((reference/'rock3.json').read_text('utf8'))
disp=metadata['Displacement']['2k']['jpg']
path=reference/disp['url'].split('/')[-1]
assert hashlib.md5(path.read_bytes()).hexdigest()==disp['md5']
src=bpy.data.images.load(str(path))
src.colorspace_settings.name='Non-Color'
arr=np.empty(len(src.pixels),dtype='f')
src.pixels.foreach_get(arr)
map0=arr[0::4].reshape(src.size[1],src.size[0])
print('height',map0.shape,np.percentile(map0,[1,5,50,95,99]))
def mip(r):
    return r.reshape(r.shape[0]//2,2,r.shape[1]//2,2).mean((1,3))
wide=mip(mip(mip(mip(mip(map0)))))
detail=mip(wide)
def texel(ar,u,v):
    n=ar.shape[0]
    a=u*n;b=v*n;i=floor(a);j=floor(b)
    return lerp(lerp(float(ar[j%n,i%n]),float(ar[j%n,(i+1)%n]),a-i),
                lerp(float(ar[(j+1)%n,i%n]),float(ar[(j+1)%n,(i+1)%n]),a-i),b-j)
def strata(x,y,z):
    # A glacial scarp, with two visually distinct sediment scales. Real photogrammetric relief.
    u=x*.000336+y*.000177
    v=y*.000358-z*.00029
    h=texel(wide,u,v)
    a=texel(detail,.000887*x-.00032*y,z*.000641+y*.000673)
    return (h-.474)*1.52+(a-.478)*.64
def side(x,y,d,z,j):
    X=x/100.;Y=y/100.
    toe=t(d,0,397)
    # Broad shelves carry ploughed snow. Above this, talus, an exposed seam, then a snow cap.
    fall=t(d,287.,2138.)
    aspect=1.217*j+.0261*X
    relief=(799.+342.*sin(aspect)+139.*cos(X*.047+1.76*j))
    ridge=117.*sin(.147*X-.164*Y+2.6*j)+92.*cos(.315*X+.387*Y-.74*j)
    height=toe*(66.+29.*sin(X*.045)+27.*cos(Y*.391-X*.32))+fall*(relief+ridge)
    height+=t(d,844.,1716.)*(196.+91.*sin(aspect*1.82))
    height+=t(d,196.,1451.)*(187.*strata(x,y,z+height)+14.*sin(.72*X-.59*Y))
    return lerp(z+height,-212.,t(d,2820.,5080.))
W=57
R=67
DR=10
STEP=40
def cross(x):
    ya,za,*_=rd.route(x,0);yb,zb,*_=rd.route(x,1)
    wa=rd.width(x,0);wb=rd.width(x,1)
    # The footpath runs along the truck's left side at the manual inspection bay.
    pullout=685.*t(x,-46700.,-43900.)*(1.-t(x,-39200.,-37340.))
    start=ya-wa;end=yb+wb
    mid=(ya+yb)*.5
    high=min(ya+wa,mid-21.)
    low=max(yb-wb-pullout,mid+21.)
    split=low-high
    pts=[]
    def put(y,z,k,sm=True):
        pts.append(((x*.01,-y*.01,(z-.4)*.01),k,sm))
    for j in reversed(range(1,W+1)):
        d=5260.*(j/W)**1.057
        y=start-d
        put(y,side(x,y,d,za,-1),'Couloir')
    for j in range(DR):put(lerp(start,high,j/DR),za,'Runway')
    for j in range(R):
        v=j/R;y=lerp(high,low,v)
        amp=t(split,94.,993.)*min(1526.,split*.508)
        f=sin(pi*v)**1.68
        summit=(.872+.19*sin(x*.000469)+.144*cos(x*.001193+y*.001601)+.084*sin(x*.00249-y*.002154))
        z=lerp(za,zb,t(v,.035,.965))+amp*f*summit
        z+=min(301.,amp*.34)*t(f,.051,.961)*strata(x,y,z)
        put(y,z,'Runway' if split<86 else 'Couloir')
    for j in range(DR):put(lerp(low,end,j/DR),zb,'Runway')
    for j in range(W+1):
        d=5260.*(j/W)**1.057;y=end+d
        put(y,side(x,y,d,zb,1),'Couloir')
    return pts
def write_mesh(name,verts,faces,slots,flat=[]):
    names=sorted(set(slots));m=bpy.data.meshes.new('SM_PS_'+name)
    m.from_pydata(verts,[],faces);m.update()
    obj=bpy.data.objects.new(m.name,m);scene.collection.objects.link(obj)
    for k in names:
        mat=bpy.data.materials.get('MAT_'+k) or bpy.data.materials.new('MAT_'+k)
        mat.diffuse_color={'Runway':(.11,.145,.21,1.),'Snow':(.74,.78,.84,1.),'HarborStone':(.24,.26,.29,1.),'IceLine':(.036,.52,.82,1.),'Honey':(1.,.23,.05,1.)}.get(k,(.23,.288,.337,1.))
        m.materials.append(mat)
    fields=[]
    for p,k in zip(m.polygons,slots):
        p.material_index=names.index(k);p.use_smooth=k not in flat
    if name=='GlacierRim':
        m.update()
        for i0,q in enumerate(m.vertices):
            x,y,z=q.co;normal=q.normal
            j=i0%n
            lower=W+DR;upper=lower+R
            key=1 if 0<=j<W else -1 if j>upper else (-1 if j<(lower+upper)/2 else 1)
            d=W-j if j<=W else (j-upper-DR if j>=upper+DR else min(j-lower,upper-j))
            exposure=t(d,.71,9.75)
            a=texel(wide,x*.03546+y*.0051,.0213*y-.0296*z)
            z0=max(.0,min(1.,normal.z+.047*normal.y))
            # Snow collects on upward faces, at the foot of the cut and over the lee lip.
            hold=.175+.815*t(z0,.354,.923)+.46*(a-.51)
            if d>0 and d<10:hold+=.19*(1.-t(d,1.,10.))
            snow=max(.03,min(1.,lerp(1.,hold,exposure)))
            plane=(.08371*x-.0118*y+.162*sin(.054*y),.06813*y+.0533*key*z-.0132*x)
            fields.append((plane,(snow,1.-exposure)))
        for idx,nm in enumerate(['Lithic','Deposit']):
            uv=m.uv_layers.new(name=nm)
            for a,l in zip(uv.data,m.loops):a.uv=fields[l.vertex_index][idx]
    else:
        uv=m.uv_layers.new(name='UVMap')
        for a,l in zip(uv.data,m.loops):
            x,y,z=m.vertices[l.vertex_index].co
            a.uv=(x*.008,y*.094)
    assert not m.validate()
    for o in scene.objects:o.select_set(False)
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
    obj.rotation_euler.z=pi
    bpy.ops.object.transform_apply(location=False,rotation=True,scale=False)
    bpy.ops.export_scene.fbx(filepath=str(B/'Art/Hardware'/(obj.name+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1.,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',axis_forward='-Y',axis_up='Z',use_space_transform=False,use_mesh_modifiers=True,mesh_smooth_type='FACE',use_tspace=False,use_triangles=True,add_leaf_bones=False,bake_anim=False,path_mode='RELATIVE')
    obj.rotation_euler.z=-pi
    bpy.ops.object.transform_apply(location=False,rotation=True,scale=False)
    print(name,len(verts),len(faces),names)
    return obj
vs=[];fs=[];ms=[]
for i,x in enumerate(range(-75600,-18999,STEP)):
    row=cross(x);n=len(row)
    for j,(p,k,sm) in enumerate(row):
        if i and j<n-1:
            a=i*n+j;f=a-n
            fs.append((f,f+1,a+1,a));ms.append(k)
        vs.append(p)
terrain=write_mesh('GlacierRim',vs,fs,ms)
assert min(p.normal.z for p in terrain.data.polygons)>0.
bpy.data.images.remove(src)

# Recessed marker rails run past the fork. The driving mesh remains free of raised kerbs.
vs=[];fs=[];ms=[]
def strip(points,slot='IceLine'):
    f=len(vs)
    vs.extend([(x*.01,-y*.01,z*.01)for x,y,z in points])
    fs.append(tuple(range(f,f+4)));ms.append(slot)
def rail(x,j,s,tread,w,l,m,h):
    pts=[]
    for off,dy in [(0.,-w),(0.,w),(l,w),(l,-w)]:
        y,z,_,_=rd.route(x+off,j)
        pts.append((x+off,y+s*tread+dy,z+h))
    strip(pts,m)
for i in range(-71100,-18999,300):
    for j in range(2):
        gap=rd.line(rd.B,i)-rd.line(rd.A,i)
        for s in [-1,1]:
            if (s==1 and j==0 or s==-1 and j==1) and gap<1422:continue
            k='Honey' if j and -61000<i<-19900 else 'IceLine'
            rail(i,j,s,540.,10.,147.,'Jet',2.9);rail(i+9.,j,s,540.,5.3,107.,k,3.4)
            if -62000<i<-21100 and gap>741. or j==0 and gap<1.:
                for h in (0,100,200):
                    rail(i+h,j,s,251.+sin(i*.00132)*9.,41.15,100.14,'DirtyPowder',1.01)
marker=write_mesh('Reflectors',vs,fs,ms,['IceLine','Honey','Jet','DirtyPowder'])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(B/'Source/IceDivide.blend'))


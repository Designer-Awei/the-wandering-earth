"""The rose in the vacant seat. Surfaces, venation and folded webbing built in cm.
UV0 is a continuous chart, UV1/2 carry linear colour + roughness, shared by UE and Blender.
"""
import bpy,random,sys,os
from math import *
from mathutils import Vector as V,Quaternion
from pathlib import Path
B=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
rng=random.Random(67017)
M={};vs=[];attr=[];faces=[];slots=[]
def surface(name):
    if name in M:return M[name]
    m=bpy.data.materials.new('MAT_'+name);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    color=m.node_tree.nodes.new('ShaderNodeVertexColor')
    color.layer_name='Tissue';color.location=(-410.,340.)
    m.node_tree.links.new(color.outputs['Color'],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value={'Corolla':.673,'Webbing':.827,'Leaf':.573}.get(name,.453)
    if name=='Corolla':
        bs.inputs['Sheen Weight'].default_value=.159
        bs.inputs['Subsurface Weight'].default_value=.047;bs.inputs['Subsurface Scale'].default_value=.00074
        bs.inputs['Sheen Tint'].default_value=(.91,.152,.178,1.)
    elif name=='Snap':bs.inputs['Metallic'].default_value=.849
    M[name]=m;return m
def color(c,q):return tuple(t*q for t in c)
def skin(name,g,u,v,rev=False,smooth=True):
    start=len(vs);surface(name)
    for j in range(v+1):
        for i in range(u+1):
            p,clr,r=g(i/u,j/v);vs.append((p[0]*.01,-p[1]*.01,p[2]*.01))
            attr.append((i/u,j/v,*clr,r))
    for j in range(v):
        for i in range(u):
            k=start+j*(u+1)+i
            row=(k,k+1,k+u+2,k+u+1)
            faces.append(row if rev else row[::-1]);slots.append((name,smooth))
def tube(name,path,r,c,m=12,n=16):
    def g(u,t):
        p=V(path(t));a=(V(path(t+.0001))-V(path(t-.0001))).normalized()
        b=a.cross(V((0.,1.,.16))).normalized();b=Quaternion(a,u*2.*pi)@b
        return p+b*r(t),color(c,.942+.041*cos(u*18.84+t)),.566
    skin(name,g,m,n)
def finish(name):
    objname='SM_PS_'+name
    me=bpy.data.meshes.new(objname);me.from_pydata(vs,[],faces)
    me.update();o=bpy.data.objects.new(objname,me);sc.collection.objects.link(o)
    names=sorted(set(x[0]for x in slots));o.select_set(True)
    for k in names:me.materials.append(M[k])
    for p,(k,sm) in zip(me.polygons,slots):
        p.material_index=names.index(k);p.use_smooth=sm
    for j in [0,2,4]:
        uv=me.uv_layers.new(name=['Chart','PetalRG','PetalBV'][j//2])
        for a,l in zip(uv.data,me.loops):
            x,y=attr[l.vertex_index][j:j+2]
            # Unreal converts the FBX V coordinate to 1-V, including non-spatial data planes.
            a.uv=(x,y if j==0 else 1.-y)
    col=me.color_attributes.new(name='Tissue',type='FLOAT_COLOR',domain='POINT')
    for a,b in zip(col.data,attr):a.color=(*b[2:5],1.)
    assert not me.validate()
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    o.rotation_euler.z=pi
    bpy.ops.export_scene.fbx(filepath=str(B/'Art/Hardware'/(objname+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1.,apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_NONE',axis_forward='-Y',axis_up='Z',use_space_transform=False,use_mesh_modifiers=True,mesh_smooth_type='FACE',use_tspace=False,use_triangles=True,add_leaf_bones=False,bake_anim=False,path_mode='RELATIVE')
    o.rotation_euler.z=0.
    print(objname,len(vs),len(faces),names)
    vs.clear();attr.clear();faces.clear();slots.clear()
    return o
def cup(i,detached=False):
    a=(i+.27)/32.
    phase=i*2.3999632297+rng.uniform(-.151,.157)
    p=rng.uniform(-.162,.178)
    amplitude=rng.uniform(.86,1.09)
    phi=phase+cos(i*.39)*.086
    def g(u,v):
        t=2.*u-1.;x=abs(t)
        # Each lamina turns back at the lip, winds obliquely at the base and
        # rests against neighbours as it spirals from the calyx.
        k=v*(1.-x**2.7*(.195+.135*a))
        lobe=.039*cos(6.1*t+phi)+.017*sin(11.3*t+phi)+.009*cos(19.2*t+phi)+.013*sin(22.*t-phi)
        w=.858+.443*(1.-a)
        ang=phase+(.535+.34*(1.-a))*(1.-k)+t*w*(.477+.43*sin(pi*(.034+.936*v))**.4+.271*v)
        curve=.23+.172*k+.15*sin(pi*k)+.116*cos(3.*k+phi)
        rad=curve+(.29+.646*a)*(.96-k)+(.163+2.436*a)*k+.616*sin(k*2.63)*a
        rad+=(.24+.941*a)*k**4.2+.22*a*t*k-.21*a*x*x*sin(k*3.1)+p*.53
        rad+=a*k*(lobe*.971+k*.041*sin(5.*phi+4.*t+v*6.7))-.16*(1.-a)*k
        height=-1.809+(4.237-.419*a+p)*k-(1.595*a**3.87+.226)*k**4.71
        height+=.24*x*x*k+.13*t*k+.243*sin(3.149*t+phi)*k**4.8+lobe*1.228*k**4.3
        # Veining is a change in tissue colour and shallow surface relief.
        rib=sin(35.*t+2.*sin(5.*t+2.*v)+4.*v+phi)
        fine=sin(67.*t+cos(13.*t+v)*1.09+2.*v-phi)
        rad+=(.0095*rib+.0048*fine)*sin(pi*k)
        mode=V((cos(ang),sin(ang),0.))
        pos0=center+e*(rad*mode.x)+f*(rad*mode.y)+normal*height
        if detached:
            pos0=V(((v-.5)*3.54-.46*t*t*(v-.1),t*(.41+1.531*sin(pi*v*.894)**.632+.243*v),
                .53*t*t+.338*sin(v*pi*1.118)+.184*t*v-.21*exp(-((v-.87)/.139)**2)+lobe*.71-.49))
        red=max(.038,(.168+.395*v+.081*a)*(.732+.26*a)*amplitude)
        band=.92+.045*sin(phi+3.*u)+.031*rib+.014*fine+.025*cos(5.*t+3.*v)
        pos=pos0
        tint=(red*band,(.0027+.0144*v**9)*band,(.0136+.0157*(1.-a)+.0215*v**5.1)*band)
        return pos,tint,.624+.105*v-.034*rib
    skin('Corolla',g,44 if detached else 31,38 if detached else 24,True)
normal=V((.295,-.689,.712)).normalized()
e=normal.cross(V((0.,0.,1.))).normalized()
f=normal.cross(e)
center=V((9.,-5.,36.))
for i in range(32):cup(i)
# Tight unfurled heart. The petals enclose one another around the pistil.
def heart(u,v):
    a=2.*pi*u+.98*(1.-v)
    w=.085+(.683-.191*v+.049*sin(5.*a))*sin(.12+v*2.825)
    return center+(e*cos(a)+f*sin(a))*w+normal*(-1.61+v*3.453),(.168+.091*v,.003,.0094),.714
skin('Corolla',heart,27,21)
foot=center-normal*1.48
def stalk(t):
    return foot*t+V((-.696*sin(t*pi),.34*sin(t*pi*2.),0.))
tube('Leaf',stalk,lambda t:.229+.027*cos(6.*t)+.43*t**27,(.032,.112,.019),16,51)
def leaflet(origin,yaw,pitch,l,w,glow):
    along=V((cos(yaw)*cos(pitch),sin(yaw)*cos(pitch),sin(pitch)))
    side=V((-sin(yaw),cos(yaw),0.))
    norm=along.cross(side)
    def mid(v):return origin+along*(v*l)+norm*(l*(.153*sin(v*3.437)-.012*v))
    def g(u,v):
        t=u*2.-1.;r=abs(t);s=.014+.971*max(0.,sin(v*pi))**.675
        blade=w*t*s*(1.-v*.233+(.057 if round(v*36)%2 else -.044)*r**5)
        p=mid(v)+side*blade+norm*(-r**1.257*.235*w*s+.033*sin(28.*v)*t)
        rib=.086*cos(51.*(v-.123*r))+.28*exp(-(t/.102)**2)+.232*max(0.,cos(43.5*(v-.104*r-.061*r*r)))**13
        return p,color((.035,.107,.023),glow*(.87+.136*v+.21*r+rib)),.665-.048*r
    skin('Leaf',g,10,36)
    tube('Leaf',mid,lambda t:.0431*(1.-.974*t),(.063,.17,.046),7,13)
for i in range(6):
    leaflet(stalk(.93),i*2.4,.507,3.12,.59,.61)
for t,h,y in ((.449,.17,2.637),(.529,.612,-1.567),(.687,.876,.43),(.79,.328,-2.775)):
    d=V((cos(y)*3.465,sin(y)*3.465,1.732));p=stalk(t)
    tube('Leaf',lambda v:p+v*d,lambda s:.1073-.031*s,(.038,.14,.017),8,5)
    leaflet(p+d,y,h,6.648,1.57,.76+t*.316)
    for i in [-1,1]:leaflet(p+d*.662,y+.861*i,h*.79,4.39,1.117,.578+t*.418)
# Seat pocket folded from a 12cm strap. The fixing studs register with the left sill plate.
def envelope(u,v,w=0.):
    x=(u-.5)*(10.85+v*1.54)
    y=3.38-(.063+.831*max(0.,sin(pi*u))**.47)*(4.23+1.131*v)+.136*sin(u*11.+v*4.9)+w
    return V((x,y,.2+10.79*v+v*.314*sin(u*7.4)))
skin('Webbing',lambda u,v:(envelope(u,v),(.041,.051,.059),.813),20,16)
for k in [0.,.91,1.]:
    tube('Webbing',lambda s:envelope(s,k,-.041),lambda s:.131,(.086,.101,.107),8,20)
for j in range(12):
    tube('Webbing',lambda s:envelope((j+.1+s*.532)/12.,.95,-.163),lambda s:.028,(.497,.436,.321),5,2)
for x in [-4.82,4.82]:
    tube('Snap',lambda s:V((x,3.33-3.51*s,5.665)),lambda s:.535 if s>.87 else .354,(.119,.143,.14),12,5)
stem=finish('RoseStem')
cup(27,True)
petal=finish('DriftPetal')

sc.render.engine='CYCLES'
sc.world=bpy.data.worlds.new('Low orbit')
sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.105,.158,.219,1.)
def aim(o,to):o.rotation_euler=(V(to)-o.location).to_track_quat('-Z','Y').to_euler()
def area(p,a,size,rgba):
    d=bpy.data.lights.new('L',type='AREA');d.shape='DISK';d.energy=a;d.size=size;d.color=rgba
    o=bpy.data.objects.new('L',d);sc.collection.objects.link(o);o.location=p;aim(o,(.09,.05,.36))
area((.16,.24,.704),2.921,.235,(.982,.847,.716))
area((-.139,-.27,.427),5.41,.318,(.517,.723,1.))
area((-.047,.33,.205),.582,.325,(.762,.821,1.))
camera=bpy.data.objects.new('Chief',bpy.data.cameras.new('Chief'));sc.collection.objects.link(camera)
sc.camera=camera;camera.data.lens=65;camera.data.clip_start=.001
camera.location=(.162,.316,.508);aim(camera,(.09,.05,.347))
sc.render.resolution_x=1088;sc.render.resolution_y=748;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.cycles.use_denoising=True;sc.cycles.samples=56
sc.render.fps=30;sc.frame_end=133
for j in range(1,134,3):
    t=(j-1.)/132.;a=sin(t*pi*.5)**1.65
    petal.location=(.115+.605*a, .0785+.9915*a,.3745+.5455*a)
    petal.rotation_euler=(t*3.365+.985,t*-1.369+.58,.371+t*5.118)
    for prop in ('location','rotation_euler'):petal.keyframe_insert(data_path=prop,frame=j)
sc.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(B/'Source/FloatingRose.blend'))
if 'still' in sys.argv:
    sc.render.filepath=str(B/'Review/Rose.png')
    sc.cycles.samples=29
    bpy.ops.render.render(write_still=True)


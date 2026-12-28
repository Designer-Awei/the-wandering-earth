"""Small parametric foundry. All builder dimensions are in mm and names describe replaceable subassemblies.
None of the primitives below are external assets. STL visual meshes are read in load_castings().
"""
import sys, math, numpy as np, bpy, bmesh
from collections import defaultdict
from mathutils import geometry as geo
from motion import *
from math import atan2, acos, ceil
TAU=2*pi
N=V((0,0,1))
# In the native CAD frame +X is reach, +Y is across the table. A flat label
# on NEAR reads left-to-right to an observer on the -Y side.
NEAR=X(90)
FAR=X(-90)@Z(180)
NOSE=Y(90)@Z(90)
TAIL=Y(-90)@Z(-90)
TOP=I
DOWN=X(180)
def along(a,b,up=(0,0,1)):
    p=V(a);v=(V(b)-p).normalized()
    u=V(up).cross(v)
    if u.length<1e-6:u=V((1,0,0)).cross(v)
    u.normalize()
    return T(a)@Matrix((u,v.cross(u),v)).transposed().to_4x4()
def rot(a,d):return Matrix.Rotation(radians(d),4,V(a))
def trig(n,deg=0):
    start=radians(deg)
    return [(cos(start+TAU*i/n),sin(start+TAU*i/n)) for i in range(n)]
def ccw(points):
    pts=[V(p) for p in points]
    s=sum(p.x*q.y-p.y*q.x for p,q in zip(pts,pts[1:]+pts[:1]))
    return pts if s>0 else pts[::-1]
def inset(points,step):
    pts=ccw(points)
    if not step:return pts
    out=[]
    for p,q,r in zip(pts[-1:]+pts[:-1],pts,pts[1:]+pts[:1]):
        a=(q-p).normalized()
        b=(r-q).normalized()
        shift=V((-a.y-b.y,a.x+b.x))*(step/max(.1,1+a.dot(b)))
        out.append(q+shift)
    return out
def roundbox(w,h,c=2,n=2):
    w,h=abs(w)*.5,abs(h)*.5
    c=max(min(w*.98,h*.98,c),0)
    if c<.02:return [(-w,-h),(w,-h),(w,h),(-w,h)]
    v=[]
    for i,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for j in range(n+1):
            a=(i+j/n)*pi*.5
            v.append((sx*(w-c)+c*cos(a),sy*(h-c)+c*sin(a)))
    return v
def ringpts(radius,z,n,phase=0):
    return [(radius*x,radius*y,z) for x,y in trig(n,phase)]
def dishprofile(r0,r1,z0,z1,b,segments=2):
    b=max(0,min(b, (z1-z0)*.499,(r1-r0)*.499))
    if b<.05:return [(r1,z0),(r1,z1)]
    res=[]
    for k in range(segments+1):
        a=(k/segments-1)*pi*.5
        res.append((r1+b*(cos(a)-1),z0+b*(sin(a)+1)))
    for k in range(segments+1):
        a=(k/segments)*pi*.5
        res.append((r1+b*(cos(a)-1),z1+b*(sin(a)-1)))
    return res
def marker(u,v,tag):return ('mark',tag,u,v)
BINDPOSE=fk()
# Source data stays split by part in Blender. FBX will join the meshes into one skin.
records=[]
relief_report=[]
def record(group,bone,m,verts,faces,layers,kind,uv=None,weights=None,sector=None,shade=True):
    if isinstance(layers,str):layers=[layers]*len(faces)
    assert len(faces)==len(layers)
    assert bone in BINDPOSE
    if not sector:sector='ArmWorks'
    # The native vertex buffer is local in millimetres. Transform at instantiation.
    records.append(dict(group=group,bone=bone,frame=m,verts=verts,faces=faces,layers=layers,kind=kind,uv=uv,weights=weights,sector=sector,shade=shade))
def unbrand(key,bm):
    """Erase the OEM relief geometry before creating any map or derivative.
    Bounds were measured in CAD millimetres from the three orthographic feature projections.
    Entire letter bases and side walls are dissolved, not merely hidden by paint.
    """
    reliefs={
        'base_link':[((-535,-82,206.89),(-455,99,207.8))],
        'link_3':[((-274.42,143,166),(-273.42,258,216))],
        'link_4':[((777,184,-32),(923,194,32)),((1097,-187.4,-22),(1187,-186.1,22))]
    }
    def selected(low,high):
        return [v for v in bm.verts if all(a<v.co[i]*1000.<high[i] for i,a in enumerate(low))]
    for low,high in reliefs.get(key,[]):
        verts=selected(low,high)
        count=len(verts)
        before=sum(1 for e in bm.edges if not e.is_manifold)
        if verts:bmesh.ops.dissolve_verts(bm,verts=verts,use_face_split=False,use_boundary_tear=False)
        after=sum(1 for e in bm.edges if not e.is_manifold)
        print('removed relief',key,count,'non-manifold before/after',before,after,'remaining',len(selected(low,high)),flush=True)
        relief_report.append(dict(part=key,cad_bounds_mm=[low,high],removed=count,remaining=len(selected(low,high)),nonmanifold_edge_delta=after-before))
        assert count>0 and not selected(low,high) and after<=before
def load_castings():
    names=['Bed casting','Rotary casting','Main spar','Elbow gearbox','Wrist body','Wrist joint','Flange disk','Spring canister','Piston']
    finish=['graphite','warmcast','warmcast','warmcast','warmcast','charcoal','stainless','ochre','rod']
    for i,k in enumerate(CAD):
        bpy.ops.wm.stl_import(filepath=str(next(RAW.rglob(k+'.stl'))))
        ob=bpy.context.active_object
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        unbrand(k,bm)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000011)
        bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000003)
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
        # The STEP-derived STLs contain zero-area slivers at the old terminal
        # block. Discard only sub-micron triangles to avoid undefined tangents.
        slivers=[f for f in bm.faces if f.calc_area()<1.5e-9]
        if slivers:bmesh.ops.delete(bm,geom=slivers,context='FACES')
        bm.verts.ensure_lookup_table();bm.verts.index_update()
        vs=np.array([v.co[:] for v in bm.verts],np.float32)*1000.
        fs=[tuple(v.index for v in f.verts) for f in bm.faces]
        bm.free()
        layers=[]
        for poly in fs:
            x,y,z=vs[list(poly)].mean(0)
            mat=finish[i]
            if k=='base_link':
                if z<13:mat='iron'
            elif k=='link_1':
                if y>140 and x>146 and z>-128:mat='charcoal'
            elif k=='link_2':
                mat='warmcast'
            elif k=='link_3':
                mat='warmcast'
            elif k=='link_4':
                if x<243:mat='iron'
                elif x<613:mat='graphite'
            elif k=='cylinder':
                ax=x*cos(.20897)+z*sin(.20897)
                if ax<-381 or ax>123:mat='iron'
            elif k=='piston' and y>395:mat='iron'
            layers.append(mat)
        mesh=ob.data
        bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(mesh)
        m=T(0,0,HEIGHT) if k=='base_link' else I
        record(names[i],origin(k),m,vs,fs,layers,'cad',sector='ArmShell')
class Unit:
    def __init__(self,bone,group,frame=I,sector='ArmWorks'):
        self.bone,self.group,self.F,self.sector=bone,group,frame,sector
    def new(self,frame=I,group=None,sector=None):return Unit(self.bone,group or self.group,self.F@frame,sector or self.sector)
    def submit(self,m,vs,fs,coating,kind,**kw):
        record(self.group,self.bone,self.F@m,vs,fs,coating,kind,**kw,sector=kw.get('sector_override',self.sector))
    def profile(self,m,rings,mat,n=32,closed=False,phase=0,side=None,inner=None,tag=None):
        # Axisymmetric revolved metal or elastomer. Optional flat annular graphic.
        rmax=max(r for r,z in rings)
        verts=[];faces=[];layer=[];uv=[]
        for r,z in rings:verts+=ringpts(r,z,n,phase)
        def label(i):return side.get(i,mat) if side else mat
        for i in range(len(rings)-(0 if closed else 1)):
            a=i*n;b=((i+1)%len(rings))*n
            for j in range(n):
                k=(j+1)%n
                ids=(a+j,a+k,b+k,b+j)
                faces.append(ids);layer.append(label(i))
                if tag:uv.append([(verts[idx][0]/(2*rmax)+.5,verts[idx][1]/(2*rmax)+.5) for idx in ids])
        if not closed:
            for offset,sign in ((0,-1),((len(rings)-1)*n,1)):
                # triangulate the cap as a fan around an exactly centred vertex
                h=len(verts);verts.append((0,0,verts[offset][2]))
                for j in range(n):
                    ids=(offset+j,offset+(j+1)%n,h)
                    if sign<0:ids=ids[::-1]
                    faces.append(ids);layer.append(mat if (sign<0 or inner is None) else inner)
        self.submit(m,verts,faces,layer,('spin',n,len(rings),closed,tag),uv=uv if tag else None)
    def drum(self,m,r,h,mat,b=1.2,n=32,bore=0,phase=0,segments=1):
        if h<=0 or r<=0:raise ValueError((r,h,mat))
        rings=dishprofile(bore,r,0,h,b,segments)
        if bore:
            k=min(b,(r-bore)*.43,h*.35)
            rings+=[(bore+k,h),(bore,h-k),(bore,k),(bore+k,0)] if k>.04 else [(bore,h),(bore,0)]
        self.profile(m,rings,mat,n,bool(bore),phase)
    def axle(self,a,b,r,mat,bevel=1.2,n=28):
        self.drum(along(a,b),r,(V(b)-V(a)).length,mat,bevel,n)
    def extrude(self,m,poly,h,mat,b=1.1,s=1,back=None,side=None,top=None):
        base=ccw(poly);n=len(base);b=min(h*.479,b)
        if b>.03:
            rings=dishprofile(0,4*b,0,h,b,s)
            rings=[(4*b-r,z) for r,z in rings]
        else:rings=[(0,0),(0,h)]
        verts=[];fs=[];layers=[]
        for inset_d,z in rings:verts.extend([(p.x,p.y,z) for p in inset(base,inset_d)])
        for i in range(len(rings)-1):
            a=i*n;c=(i+1)*n
            for j in range(n):
                k=(j+1)%n
                fs.append((a+j,a+k,c+k,c+j));layers.append(side or mat)
        # Endpoint caps. Concave contours are triangulated by Blender on conversion.
        fs+=[tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))]
        layers+=[back or mat,top or mat]
        self.submit(m,verts,fs,layers,('plate',n,len(rings)))
    def plate(self,m,w,h,d,mat,c=4.,b=1.,n=2,s=1,**kw):
        self.extrude(m,roundbox(w,h,max(c,b*1.15),n),d,mat,b,s,**kw)
    def box(self,p,size,mat,b=1.5,c=None,n=2,s=1):
        x,y,z=size
        self.plate(T(p)@T(0,0,-z*.5),x,y,z,mat,c or max(b*1.5,1.),b,n,s)
    def bolt(self,m,r=7,mat='bright',t='socket',washer=True):
        # Shared UV charts for repeated hardware; the inset hex is actual geometry.
        unit=self.new(m,sector='ArmParts')
        if washer:unit.drum(I,1.36*r,.25*r,'washer',r*.072,12)
        z=(.18 if washer else -.025)*r
        if t=='hex':
            unit.drum(T(0,0,z),r,.95*r,mat,r*.125,6,phase=30)
        elif t=='socket':
            n=12
            pts=[]
            fs=[];col=[]
            for rr,zz in ((.95,0),(1,.085),(1,.79),(.85,.91),(.57,.91),(.50,.83),(.50,.48)):
                a=ringpts(r*rr,z+r*zz,n)
                if rr<=.57:
                    for j in range(1,n,2):a[j]=tuple((V(a[(j+1)%n])+V(a[j-1]))*.5)
                pts.extend(a)
            for i in range(6):
                for j in range(n):
                    k=(j+1)%n
                    fs.append((i*n+j,i*n+k,i*n+k+n,i*n+j+n))
                    col.append(mat if i<5 else 'soot')
            fs.extend((tuple(reversed(range(n))),tuple(range(n*6,n*7))))
            col.extend((mat,'soot'))
            unit.submit(I,pts,fs,col,('bolt',n))
        elif t=='pin':
            unit.drum(T(0,0,z),r,.36*r,mat,r*.14,12)
        elif t=='slot':
            unit.drum(T(0,0,z),r,.43*r,mat,r*.12,12)
            unit.box((0,0,z+.433*r),(1.48*r,.218*r,.046*r),'soot',.01,.12,1)
    def bolts(self,m,radius,n,r=7,mat='bright',t='socket',start=0,**kw):
        for i in range(n):self.bolt(m@Z(start+i*360/n)@T(radius,0,0),r,mat,t,**kw)
    def studs(self,m,w,h,r=5,mat='bright',t='socket',**kw):
        for u in (-1,1):
            for v in (-1,1):
                self.bolt(m@T(w*u*.5,h*v*.5,0),r,mat,t,**kw)
    def label(self,m,w,h,tag):
        verts=[(-w*.5,-h*.5,0),(w*.5,-h*.5,0),(w*.5,h*.5,0),(-w*.5,h*.5,0)]
        record(self.group,self.bone,self.F@m,verts,[(0,1,2,3)],[tag],('mark',tag),[[(0.,0.),(1.,0.),(1.,1.),(0.,1.)]],sector='ArmData')
    def dial(self,m,r0,r1,tag,n=64):
        verts=ringpts(r1,0,n)+ringpts(r0,0,n)
        faces=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
        uv=[[(verts[idx][0]/(2*r1)+.5,verts[idx][1]/(2*r1)+.5) for idx in ids] for ids in faces]
        record(self.group,self.bone,self.F@m,verts,faces,[tag]*n,('mark',tag),uv,sector='ArmData')
    def light(self,m,r,tag,n=22):
        # A gently domed optical window produces actual moving highlights.
        steps=5 if tag=='glass' else 1
        verts=[];faces=[]
        bulge=.174*r if tag=='glass' else .15
        for row in range(steps):
            rho=1.-row/steps
            verts+=ringpts(r*rho,(1.-rho*rho)*bulge,n)
            if not row:continue
            a=(row-1)*n
            for j in range(n):
                k=(j+1)%n
                faces.append((a+j,a+k,a+k+n,a+j+n))
        a=(steps-1)*n
        faces.extend((a+i,a+(i+1)%n,steps*n) for i in range(n))
        verts.append((0,0,bulge))
        uv=[[(verts[idx][0]/(2*r)+.5,verts[idx][1]/(2*r)+.5) for idx in ids] for ids in faces]
        record(self.group,self.bone,self.F@m,verts,faces,[tag]*len(faces),('mark',tag),uv,sector='ArmData')
    def seam(self,m,w,h,d,mat='seal',r=8):
        self.plate(m,w,h,d,mat,r,min(.45,d*.32),3)


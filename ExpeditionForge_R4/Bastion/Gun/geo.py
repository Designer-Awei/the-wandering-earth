"""Centimetre hard-surface helpers for the original orbital defence equipment."""
from palette import *
import hardkit as h
from mathutils import Vector as V,Matrix
from math import sin,cos,tau,pi,sqrt,radians as deg
import numpy as np
h.PALETTE=P;h.MAT=SLOTS;h.atlas=chart
class Part(h.Model):
    def __init__(self,key):
        super().__init__(key);self.key=key;self.blocks=[];self.kit=[]
    def mark(self,title):
        self.blocks.append((title,len(self.tris),len(self.points)))
    def append(self,p,verts,faces,k,*arg,**kw):
        assert k in P or k in SLOTS,k
        super().append(p,verts,faces,k,*arg,**kw)
    def sticker(self,p,w,d,kind,normal='-x',tilt=0.,surface='BG_Imprint'):
        # Plaques follow an opaque face and carry a dedicated, padded UV island.
        r,u={'-x':((0,w,0),(0,0,d)),'x':((0,-w,0),(0,0,d)),'y':((w,0,0),(0,0,d)),'-y':((-w,0,0),(0,0,d)),'z':((0,w,0),(d,0,0)),'-z':((0,-w,0),(d,0,0))}[normal]
        rot=h.rotate((0,tilt,0)) if isinstance(tilt,(int,float)) else h.rotate(tilt)
        self.plaque(p,rot@V(r),rot@V(u),kind,surface)
    def screw(self,p,axis='x',rad=1.,ink='zinc',seat='iron',cost=1):
        pos=V(p);d=h.axis(axis)
        if cost:
            self.cyl(pos+d*(.042*rad),d,rad*1.23,.184*rad,seat,10 if cost==1 else 16)
        self.cyl(pos+d*(.214*rad),d,rad,.311*rad,ink,6 if cost==1 else 12)
        if cost:self.cyl(pos+d*(.383*rad),d,rad*.412,.057*rad,'shade',6)
    def circle(self,c,a,r0,n,r,phase=0.,**kw):
        q=h.frame(a);o=V(c)
        for j in range(n):
            w=(j+phase)*tau/n
            self.screw(o+q@V((r0*cos(w),r0*sin(w),0)),a,r,**kw)
    def cable(self,nodes,rad,k='rubber',n=10,c=.245,steps=3):
        p=list(map(V,nodes));q=[p[0]]
        for i,b in enumerate(p[1:-1],1):
            a,d=p[i-1],p[i+1]
            l=min((a-b).length,(d-b).length)*c
            u=b+(a-b).normalized()*l;v=b+(d-b).normalized()*l
            for j in range(steps+1):
                t=j/steps
                q.append((1.-t)**2*u+2.*(1.-t)*t*b+t*t*v)
        q.append(p[-1])
        self.tube(q,rad,k,n)
    def conduit(self,p,q,r,main='iron',clip='zinc',count=3):
        v=V(q)-V(p);o=V(p)
        self.cyl(o+v*.5,v,r,v.length,main,12)
        for i in range(count):
            self.cyl(o+v*(.052+.896*i/max(1,count-1)),v,1.348*r,1.36*r,clip,12)
    def oct(self,p,d,k,c=.18,b=1.,a='z',t=None):
        x,y,z=d
        if a=='x':w,l,u=z,y,x
        elif a=='y':w,l,u=x,z,y
        else:w,l,u=x,y,z
        self.prism(p,outline(w,l,c),u,k,b,a=a,t=t)
    def loft(self,stations,k,b=0.,c=.24,segments=1):
        # Convex section breaks and true open sections between braces keep
        # the silhouette legible from both the approach and the chair.
        vv=[];ff=[]
        for j,(x,y,z,w,d)in enumerate(stations):
            vv.extend((x,y+s,z+t)for s,t in outline(w,d,c))
            if not j:ff.append(list(range(8)))
            else:
                for i in range(8):
                    a=(j-1)*8+i;f=(j-1)*8+(i+1)%8
                    ff.append((a,f,f+8,a+8))
        ff.append(list(range(len(vv)-8,len(vv))))
        self.append((0,0,0),vv,ff,k,b,segments)
    def ringx(self,x0,x1,profiles,k,n=24,b=0.,half=0.):
        """Revolved profile expressed as (interpolation fraction,radius)."""
        v=[];f=[]
        for q,r in profiles:
            for i in range(n):
                a=tau*(i+half)/n
                v.append((x0+q*(x1-x0),r*cos(a),r*sin(a)))
        for j in range(len(profiles)):
            nxt=((j+1)%len(profiles))*n
            for i in range(n):
                a=j*n+i;l=j*n+(i+1)%n
                f.append((a,l,nxt+(i+1)%n,nxt+i))
        self.append((0.,0.,0.),v,f,k,b,1,rounding=n>22)
    def ribarc(self,x0,x1,angle,half,r0,r1,k,steps=4,b=.0):
        v=[];f=[]
        for j in range(steps+1):
            a=deg(angle-half+2*half*j/steps)
            for x,r in [(x0,r0),(x0,r1),(x1,r1),(x1,r0)]:
                v.append((x,r*cos(a),r*sin(a)))
            if j>0:
                for i in range(4):
                    off=4*(j-1);a=off+i;r=off+(i+1)%4
                    f.append((a,r,r+4,a+4))
        f.extend([(0,1,2,3),tuple(range(len(v)-4,len(v)))])
        self.append((0,0,0),v,f,k,b,1)
    def arcplate(self,r0,r1,start,end,z,height,k,n=9,b=.0):
        v=[]
        for j in range(n+1):
            a=deg(start+(end-start)*j/n)
            v.append((r1*cos(a),r1*sin(a)))
        for j in range(n,-1,-1):
            a=deg(start+(end-start)*j/n)
            v.append((r0*cos(a),r0*sin(a)))
        self.prism((0,0,z),v,height,k,b,a='z')
    def slots(self,corner,delta,size,count,k,tilt=None,b=.0):
        for i in range(count):self.box(V(corner)+V(delta)*i,size,k,b,t=tilt,s=1)
    def steps(self,origin,right,up,k='honey',n=5):
        o=V(origin);r=V(right);u=V(up)
        for j in range(n):self.span(o+r*j,o+r*(j+.46)+u,.56*r.length,.12*r.length,k)
    def finish(self):
        v=np.asarray(self.points,'f');t=np.asarray(self.tris,'i');n=np.asarray(self.nos,'f')
        L=np.asarray(self.labels,'i');K=np.asarray(self.tones,'i')
        assert len(n)==len(t)==len(L)==len(K)and len(v)and np.isfinite(n).all()
        assert set(L)<=set(range(len(SLOTS)))
        flip=np.array([1.,-1.,1.],'f')
        tri=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
        valid=np.linalg.norm(tri,axis=1)>2.e-5
        if not valid.all():
            print(self.key,'discard tiny bevel remnant',sum(~valid),'of',len(t),flush=True)
            remap=np.cumsum(valid)-1
            self.overrides=[(int(remap[k]),a)for k,a in self.overrides if valid[k]]
            t,n,L,K=[arr[valid]for arr in (t,n,L,K)]
            assert len(t)>0 and np.all(np.isfinite(n))
            assert sum(~valid)<.001*len(t)
        print(self.key,self.parts,'elements',len(t),'triangles','bounds',v.min(0),v.max(0),flush=True)
        ids=np.unique(L)
        np.savez(TMP/(self.key+'.npz'),v=v*flip*.01,t=t[:,::-1],n=n[:,::-1,:]*flip,m=K,
            L=np.searchsorted(ids,L).astype('i'),slots=np.asarray([SLOTS[i]for i in ids]),count=self.parts,source=self.name,
            decals=np.array([i for i,_ in self.overrides],'i'),mapping=np.array([uv[::-1]for _,uv in self.overrides],'f').reshape(-1,3,2))
        save(TMP/(self.key+'.json'),self.blocks)
def outline(w,h,c):
    x=.5*w;y=.5*h;r=c*min(x,y)if c<1. else min(c,x*.95,y*.95)
    return [(x,y-r),(x-r,y),(-x+r,y),(-x,y-r),(-x,-y+r),(-x+r,-y),(x-r,-y),(x,-y+r)]
def sign(i):return 'y' if i==1 else '-y'
def up(c,r,a,z=0.):return V(c)+V((r*cos(deg(a)),r*sin(deg(a)),z))
def along(o,d,k=1.):return V(o)+V(d)*k

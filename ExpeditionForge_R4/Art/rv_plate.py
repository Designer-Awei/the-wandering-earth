"""Plating for glancing light on orbital vehicles.

The height field describes overlapping field-replaceable plates, captured
fasteners, a gasket, latches, inspection plugs and retractable steps. No
source photos or added random grain. All coordinates below are texels.
This emits numeric PBR channels, with mipmapping left to Unreal.
"""
from pathlib import Path
import sys,math,random,struct,zlib
import numpy as np
BASE=Path(__file__).resolve().parent
N=2048
def png(f,data):
    def chunk(tag,block):
        return struct.pack('>I',len(block))+tag+block+struct.pack('>I',zlib.crc32(tag+block))
    assert data.dtype==np.uint8 and data.ndim==3 and data.shape[2]==3
    h,w,_=data.shape
    parts=[b'\x89PNG\r\n\x1a\n',chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))]
    payload=b''.join([b'\0'+r.tobytes()for r in data])
    parts.extend([chunk(b'IDAT',zlib.compress(payload,6)),chunk(b'IEND',b'')])
    f.write_bytes(b''.join(parts))
def sat(x):return np.clip(x,0.,1.)
class Plating:
    def __init__(self):
        self.height=np.zeros((N,N),'f')
        self.reflect=np.full((N,N),.354,'f')
        self.rough=np.full((N,N),.484,'f')
        self.zinc=np.zeros((N,N),'f')
        self.rng=random.Random(145637)
        self.parts=0
    def apply(self,ix,iy,w,h,z,a,b,c,fillet=0,slope=1.87,bevel=.024,theta=0.,disc=False):
        # Signed distances for flat-topped fasteners and thin chamfers.
        k=int(np.ceil(max(w,h)*.72))+6 if theta else 0
        left,top=int(ix-(k or w*.5+5)), int(iy-(k or h*.5+5))
        right,bottom=int(ix+(k or w*.5+5)), int(iy+(k or h*.5+5))
        sl=np.s_[max(0,top):min(N,bottom),max(0,left):min(N,right)]
        x=np.arange(max(0,left),min(N,right),dtype='f')[None,:]+.5-ix
        y=np.arange(max(0,top),min(N,bottom),dtype='f')[:,None]+.5-iy
        if theta:
            u=x*math.cos(theta)+y*math.sin(theta);v=y*math.cos(theta)-x*math.sin(theta)
            x,y=u,v
        if disc:dst=w*.5-np.sqrt(x*x+y*y)
        else:
            X=w*.5-np.abs(x);Y=h*.5-np.abs(y)
            dst=np.minimum(X,Y)
            if fillet:dst=np.minimum(dst,(X+Y-fillet)*.707)
        t=sat(dst/slope);t=t*t*(3.-2.*t)
        edge=np.maximum(0.,1.-np.abs(dst-slope)*.39)
        m=sat(dst+.1)
        for channel,out,amount in ((self.height,z,t),(self.reflect,a+bevel*edge,m),(self.rough,b-.137*edge,m),(self.zinc,c+.236*edge,m)):
            src=channel[sl];src+=(out-src)*amount
    def screw(self,x,y,angle):
        self.apply(x,y,17.,17.,1.24,.237,.37,.492,disc=True)
        self.apply(x,y,11.,11.,2.18,.713,.329,.728,slope=1.,disc=True)
        self.apply(x,y,7.,2.32,1.21,.288,.358,.234,slope=.76,theta=angle)
    def slab(self,x,y,r,t,i):
        self.parts+=1
        w=r-x;h=t-y;cx=x+w/2;cy=y+h/2
        tint=self.rng.uniform(.738,.891);rgh=self.rng.uniform(.405,.595)
        z=self.rng.uniform(1.511,2.367)
        lim=min(w,h);fillet=5 if lim<189 else self.rng.choice([4,7,9,17,20])
        self.apply(cx,cy,w-1,h-1,.453,.313,.706,.511,fillet,1.)
        self.apply(cx,cy,w-6,h-6,z,tint,rgh,.0,fillet,2.8,.196)
        for j,k in [(1,1),(-1,1),(-1,-1),(1,-1)]:
            self.screw(cx+(w*.5-20)*j,cy+(h*.5-20)*k,self.rng.random()*math.pi)
        if i%7==4 and lim>130:
            for size,depth,albedo in [(103,.342,.393),(93,3.05,.873),(77,1.185,.426),(65,2.873,.763)]:
                self.apply(cx,cy,size,size,depth,albedo,.425,.263,slope=2.47,disc=True)
            self.apply(cx,cy,50.,10.,4.65,.733,.368,.334,fillet=3)
            for j in range(4):
                ang=j*math.pi*.5+.47
                self.screw(cx+42*math.cos(ang),cy+42*math.sin(ang),ang)
        elif i%6==3 and lim>139:
            for a0 in (0.,1.):
                Y=cy-22.+44*a0
                self.apply(cx,Y,97.,38.,.635,.32,.712,.31,fillet=6)
                self.apply(cx,Y,83.,24.,2.36,.563,.331,.537,fillet=2)
                self.apply(cx,Y,74.,16.,3.491,.817,.351,.682,fillet=4)
        elif i%9==5 and w>189:
            self.apply(cx,cy,146.,71.,.715,.335,.461,.443,fillet=14)
            for j in range(13):self.apply(cx+(j-6)*10.,cy,7.,52.,2.63,.68,.415,.3,slope=1.22)
        elif (i%4==1 or w>360)and w>202:
            for a0 in (-1,1):
                xx=cx+a0*(w*.5-15)
                self.apply(xx,cy,20.,63.,2.68,.603,.411,.494,fillet=4)
                self.apply(xx,cy,17.,33.,4.57,.713,.344,.64,fillet=3)
        elif i%7==2 and lim>172:
            self.apply(cx,cy,w-76,h-98,1.64,.382,.514,.264,fillet=20)
            self.apply(cx,cy,w-84,h-106,2.15,tint*.941,rgh-.016,0.,fillet=17)
        # Masked brush lines, paired fiducials and heat checks.
        if w>225 and h>160 and i%3!=1:
            for j,w0 in enumerate((48.,61.,23.,32.)):
                self.apply(x+45.+w0/2,y+17.+j*4,w0,3.,z,.416,.605,.1,slope=.98,bevel=0.)
            if i%5==1:
                for j in range(5):
                    self.apply(r-38.-12*j,t-24.,9.,18.,z,.984,.642,.184,slope=.98,theta=-.5)
    def build(self):
        rows=[0,246,512,686,866,1192,1426,1736,1910,N]
        i=0
        for y,t in zip(rows,rows[1:]):
            x=0
            while x<N:
                r=x+self.rng.choice((168,198,244,281,321,364,417,438))
                if r>N-154:r=N
                self.slab(x,y,r,t,i)
                x=r;i+=1
        dx=np.roll(self.height,1,1)-np.roll(self.height,-1,1)
        dy=np.roll(self.height,1,0)-np.roll(self.height,-1,0)
        n=np.stack((.488*dx,.488*dy,np.ones_like(dx)),-1)
        n=n/np.maximum(1e-6,np.linalg.norm(n,axis=-1)[:,:,None])
        maps={'RVPlates_ABC':np.stack((self.reflect,self.rough,self.zinc),-1),'RVPlates_N':.5+.5*n}
        for k,x in maps.items():
            assert np.isfinite(x).all()
            f=BASE/'Hardware'/('T_PS_'+k+'.png')
            png(f,(.5+255.*sat(x)).astype(np.uint8));print(f.name,tuple(x.shape),f.stat().st_size,self.parts)
if __name__=='__main__':Plating().build()

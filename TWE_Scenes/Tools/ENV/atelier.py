"""Common fabricated details for enclosed installations."""
from surface import *
palette('Titan','777a7c',.823,.23,ice=0.,wear=.411)
palette('Satin','a5a29a',.469,.382,ice=0.,wear=.352)
palette('Etched','626361',.71,.287,ice=0.,wear=.463)
palette('Ivory','bbb9b2',.393,.47,ice=0.,wear=.27)
palette('Glaze','9aabae',.44,.34,ice=0.,wear=.317)
palette('Recess','181c1f',.226,.513,ice=0.,wear=.681)
palette('Petrol','252b2f',.661,.31,ice=0.,wear=.43)
palette('Iron','33393d',.65,.452,ice=0.,wear=.611)
palette('Soot','262524',.523,.512,ice=0.,wear=.784)
palette('Safety','cf7625',.431,.423,ice=0.,wear=.495)
palette('Carmine','973425',.45,.412,ice=0.,wear=.471)
palette('Slate','394951',.34,.455,ice=0.,wear=.392)
palette('BlackGlass','0c151c',.567,.116,ice=0.,wear=.161)
palette('Ceramic','4a4b49',.37,.498,ice=0.,wear=.47)
palette('SiC','111312',.25,.742,ice=0.,wear=.24)
palette('Tube','ffb55c',0,.33,9.81)
palette('WhiteTube','d9f1fd',0,.322,5.41)
palette('Warning','fb3812',0,.327,6.7)
palette('Clear','76e9d3',0,.31,3.1)
YZ=Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1)))
def octagon(y,z,a,b,fy,fz=None):
    fz=fy if fz is None else fz
    return [(y+j,z+k) for j,k in [(-a+fy,-b),(a-fy,-b),(a,-b+fz),(a,b-fz),(a-fy,b),(-a+fy,b),(-a,b-fz),(-a,-b+fz)]]
def cap(m,p,scale,c,cut=.05,top=None):
    x,y,z=p;dx,dy,dz=scale
    a=dy*.5;b=dz*.5
    with m.at(YZ):m.extrude(octagon(y,z,a,b,min(a*.753,cut),min(b*.753,top or cut)),x-dx*.5,x+dx*.5,c)
def frame8(m,x,y,z,w,h,depth,rim,c,cut=.46,pitch=.34):
    # Outline of an octagonal seal swept into four-sided hollow members.
    A=octagon(y,z,w*.5,h*.5,cut,pitch)
    B=octagon(y,z,w*.5+rim,h*.5+rim,cut+.545*rim,pitch+.545*rim)
    with m.at(YZ):
        for j in range(8):
            i=(j+1)%8
            m.extrude([A[j],B[j],B[i],A[i]],x-depth*.5,x+depth*.5,c)
def spline(pts,steps=12):
    """Uniform Catmull-Rom, pass through original clamp stations."""
    pts=[V(p) for p in pts]
    out=[pts[0]]
    for i in range(len(pts)-1):
        a,b,c,d=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
        for j in range(1,steps+1):
            t=j/steps
            out.append(.5*((2.*b)+(-a+c)*t+(2.*a-5.*b+4.*c-d)*t*t+(-a+3.*b-3.*c+d)*t*t*t))
    return out
def cable(m,pts,r=.026,c='Rubber',wrap='Titan',steps=7,n=8,repeat=0):
    chain=spline(pts,steps)
    for i,(p,q) in enumerate(zip(chain,chain[1:])):
        m.rod(p,q,r,c,n)
        if repeat and i%repeat==0 and i>0:
            v=(q-p).normalized()*r*.58
            m.rod(p-v,p+v,r*1.133,wrap,n)
    for i in (0,-1):
        d=1 if i==0 else -1
        v=(chain[i+d]-chain[i]).normalized()*r
        m.rod(chain[i]-v,chain[i]+v*3.67,r*1.385,wrap,n)
        m.rod(chain[i]+v*3.14,chain[i]+v*3.739,r*1.52,'Petrol',n)
def studs(m,x,y,z,w,h,nx,nz,r=.009,c='Titan',sign=-1):
    for i in range(nx):
        for j in range(nz):
            if i not in (0,nx-1) and j not in (0,nz-1):continue
            yy=y+w*(i/(nx-1)-.5);zz=z+h*(j/(nz-1)-.5)
            m.cyl((x,yy,zz),r*1.31,r*.476,'Seal',10,'X')
            m.cyl((x+sign*r*.407,yy,zz),r,r*.677,c,6,'X')
def padlock(m,p,d,h=.21,n=8):
    with m.at(tr(p)):
        m.cyl(ZERO,d,h,'Soot',n)
        m.cyl((0,0,h*.5),d*1.15,h*.13,'Titan',n)
        m.cyl((0,0,h*.658),d*.797,h*.369,'Petrol',n)
        m.cyl((0,0,h*.834),d*.657,h*.085,'Safety',n)
def rack(m,p,w,h,front=I,tag=3):
    # Knurled enclosure and visible panel fasteners, faces -X.
    with m.at(tr(p)@front):
        cap(m,ZERO,(.266,w,h),'Petrol',.073)
        cap(m,(-.139,0,0),(.058,w*.922,h*.916),'Slate',.048)
        cap(m,(-.167,0,.034),(.034,w*.781,h*.672),'Iron',.03)
        studs(m,-.172,0,0,.842*w,.843*h,3,4,.0123,'Etched')
        for z in (-.196,.246):
            for j in range(4):
                m.box((-.194,.09*w,z*h+.031*(j-1.5)),(.029,w*.522,.017),'Recess')
        for s in both():
            y=s*w*.389
            m.box((-.199,y,h*.118),(.061,.073,h*.336),'Etched')
            m.cyl((-.247,y,h*.116),.019,h*.271,'Titan',12)
            for d in both():m.cyl((-.248,y,h*.119+d*.136*h),.027,.06,'Petrol',12)
        m.box((-.208,-w*.206,-h*.15),(.066,.144,.279),'Recess')
        for i in range(3):
            m.cyl((-.251,-w*.206,-h*.15+(i-1)*.081),.031,.052,'Etched',12,'X')
            m.cyl((-.282,-w*.206,-h*.15+(i-1)*.081),.02,.019,'Soot',12,'X')
        atlas(m,tag,(-.192,.047,.021),(0,-min(.41,w*.487),0),(0,0,min(.205,h*.17)),'Stencil')

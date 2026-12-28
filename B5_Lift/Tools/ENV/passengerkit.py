"""LFT-01 rounded cushions, straps, safety print, pressure hatch details."""
from flightkit import *
from ride_spec import SEAT, PIVOT

palette('InkPlate','ffffff',.18,.451,0,'T_LFT_Boarding_Panel.png')
palette('LightBox','ffffff',.0,.35,1.23,'T_LFT_Boarding_Panel.png')
palette('RailWhite','87877f',.294,.428,wear=.577)
palette('Drywall','646964',.271,.462,wear=.516)
palette('Primer','655c53',.315,.49,wear=.561)
palette('TrimRed','882b27',.106,.4,wear=.46)
palette('LockRed','95281c',.089,.498,wear=.532)
palette('BoardLed','fdb65a',.1,.364,3.09)
palette('CabinLed','bde9fa',0.,.31,2.37)
palette('SafetyLed','6af0d1',0.,.38,2.74)
palette('PilotRed','f84325',0.,.34,2.88)
palette('HarnessBand','83512b',.031,.69,wear=.314)
palette('Upholstery','333330',.015,.479,wear=.102)
palette('UpholsterySide','1a1d20',.018,.409,wear=.209)
palette('Backpad','3a3932',.0,.641,wear=.122)
palette('Twine','8f8264',0.,.81,wear=.09)
palette('StrapDark','292b28',0.,.68,wear=.112)
palette('NickelScrew','c8c6b8',.89,.217,wear=.14)
palette('DriftBag','a19c8b',0.,.781,wear=.17)
palette('SuitShell','485456',.043,.627,wear=.213)
palette('SuitGrey','313c40',.103,.592,wear=.243)
palette('SuitTape','1e2223',.107,.571,wear=.187)
palette('SuitOrange','884921',.041,.675,wear=.21)
palette('PalmHide','352f28',.014,.706,wear=.106)

for key in ('HarnessBand','Upholstery','UpholsterySide','Backpad','Twine','StrapDark','DriftBag','SuitShell','SuitGrey','SuitTape','SuitOrange','PalmHide'):
    data=P[key]
    hide=key in ('Upholstery','UpholsterySide','PalmHide')
    tag='Hide' if hide else 'Twill'
    data.update(shader='Flexible',vector={'WeaveColor':data['color']},
        scalar={'Matte':.53 if hide else .763,'Leather':float(hide),'Repeat':3.09 if hide else 3.527},
        maps={'Loom':'T_LFT_Stitch_Mask.png','Warp':'T_LFT_Warp_Mask.png','Weft':'T_LFT_Weft_Mask.png',
              'Observed':'T_PH_'+tag+'_Color.jpg','Grooves':'T_PH_'+tag+'_Grain.jpg','AOCloth':'T_PH_'+tag+'_Mask.jpg'})

def decal(m,i,p,w,axis='X',s=1,h=None,lit=False):
    h=h or w*.25
    right,up={'X':((0.,-w*s,0.),(0.,0.,h)),'Y':((w*s,0.,0.),(0.,0.,h)),
              'Z':((0.,-w*s,0.),(h,0.,0.))}[axis]
    u=.25*(i%4);v=1.-.125*(i//4)
    m.card(p,right,up,'LightBox' if lit else 'InkPlate',(u+.0007,v-.1242,u+.2493,v-.0007))
def signed(a,q):
    return math.copysign(abs(a)**q,a)
def cushion(m,pos,radii,c,q=.46,n=40,layers=18,wrinkle=.0015,tufts=0.,seam=None):
    # Superellipsoid padded sections, slightly pinched and gathered at the seams.
    verts=[];faces=[];a,b,h=radii
    def point(ph,al):
        x=signed(cos(al),q)*signed(cos(ph),q)
        y=signed(sin(al),q)*signed(cos(ph),q)
        z=signed(sin(ph),q)
        w=sin(x*28.+z*3.74)*.48+cos(y*14.+x*19.42-z*2.76)*.37+cos(x*39.-y*29.+z*21.)*.2
        crease=tufts*sum(exp(-((z-u)/.056)**2) for u in [-.472,.03,.537])*(1.-.879*abs(x)**4)
        return (a*x+wrinkle*w*x,b*y+wrinkle*w*y*(.35+z**4)-y*crease,h*z+wrinkle*w*z)
    with m.at(tr(pos)):
        for j in range(layers+1):
            ph=pi*(j/layers-.5)
            for al in angles(n):verts.append(point(ph,al))
        for j in range(layers):
            for k in range(n):
                i=(k+1)%n
                face=(j*n+k,j*n+i,(j+1)*n+i,(j+1)*n+k)
                faces.append(face[1:] if j==0 else face[:3] if j==layers-1 else face)
        m.add(verts,faces,c,smooth=True)
        if seam:
            for phi in (-.687,.687):
                pts=[point(phi,al) for al in angles(n)]
                m.tube(pts+[pts[0]],.0021,seam,6)
def stitch(m,p,q,c='Twine',radius=.00084,n=20):
    p,q=V(p),V(q)
    for i in range(n):
        m.rod(p.lerp(q,(i+.12)/n),p.lerp(q,(i+.78)/n),radius,c,4)
def strip(m,points,axis,w,thick,mat,edge='CapSeal'):
    # Flat woven tape carried around curved anchors, bevelled along both edges.
    pts=spline(points,5)
    v=[];f=[];s=[];path=[[],[]]
    for i,p in enumerate(pts):
        dz=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]
        normal=dz.cross(V(axis)).normalized()
        cross=normal.cross(dz).normalized()
        for side in (-1.,1.):path[0 if side<0 else 1].append(p+side*cross*(w*.46))
        for u,t in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]:
            v.append(p+cross*(u*w)+normal*(t*thick))
        if i:
            for j in range(4):
                k=(j+1)%4
                f.append((4*i+j-4,4*i+k-4,4*i+k,4*i+j));s.append(mat if j%2==0 or not edge else edge)
    f.extend([(3,2,1,0),tuple(range(len(v)-4,len(v)))]);s.extend([mat,mat])
    m.add(v,f,s,smooth=True)
    if edge:
        for pts in path:m.tube(pts,thick*.62,edge,5)

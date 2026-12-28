"""Detachable D17 duty rig, in the local centimetre frames of head and spine_03.
The base garment is our common articulated pressure lining. These components are rigid.
"""
from hardkit import *
import math
def scarfed(m,a,b,c,rr,mat,n=10):
    pts=[(C(a)*(1-t)**2+C(b)*2*t*(1-t)+C(c)*t*t)for t in np.linspace(0,1,n)]
    m.tube(pts,rr,mat,10)
def face(m,p,size,nums,s='x',sign=1):
    right=C((0,-1,0)) if s=='x'else C((1,0,0))
    m.plaque(p,right*size*sign,(0,0,size*.5),PATCHES[nums],'PS_Patch')
def cup(m,p,a,r,sign=1,k='slate',bolts=6):
    e=axis(a)*sign;v=C(p)
    for off,R,len0,col,n in [(0.,1.,.35,'tire',32),(.162,.91,.22,'steel',32),(.274,.88,.21,k,24),(.389,.76,.09,'char',32),(.432,.64,.08,'edge',32),(.472,.53,.045,'coal',32)]:
        m.cyl(v+e*(off*r),e,R*r,len0*r,col,n,.041*r)
    m.band(v+e*(.49*r),e,.285*r,.389*r,.067*r,'brass',32,.015*r)
    if bolts:
        w=C((0,0,1));q=e.cross(w)
        for j in range(bolts):
            th=(j+.5)*tau/bolts
            m.bolt(v+e*(.38*r)+(w*sin(th)+q*cos(th))*(.774*r),a,.066*r)
def tubeend(m,a,b,r,steps=12):
    u=C(a);v=C(b);w=(v-u).normalized()
    m.cyl((u+v)*.5,w,r,(v-u).length,'tire',16,.018)
    for i in range(steps):m.cyl(u.lerp(v,(i+.5)/steps),w,r*1.1,(v-u).length/steps*.44,'grip',12)
    for p in [u,v]:
        m.cyl(p,w,r*1.2,.56*r,'steel',16,.048)
        m.band(p,w,r*1.17,r*1.24,.238*r,'copper',16)
def rim(m,p,d,c):
    b=m.box;x,y,z=p;dx,dy,dz=d
    b(p,d,'tire',min(.42,dx*.41),s=3)
    b((x+dx*.31,y,z),(dx*.78,dy-.54,dz-.61),c,.212)
    for sign in (-1,1):
        for k in (-1,1):m.bolt((x+dx*.705,y+sign*(dy*.5-.58),z+k*(dz*.5-.62)),'x',.151)
def crescent(m,mask,z0,z1,k,b=.06,top=None):
    # Curved wrap, built as a solid loft instead of intersecting plates at the temples.
    n=34;v=[];f=[]
    for j in range(n+1):
        y=mask*(j*2./n-1.);q=abs(y/mask)
        xx=18.16-(1.-math.sqrt(1-(y/14.15)**2))*13.7
        dz=.51*q*q
        hi=z1-dz+(top(q)if top else 0.)
        lo=z0+.19*q
        v.extend([(xx-.51,y,lo),(xx+.46,y,lo+.15),(xx+.89,y,hi-.35),(xx-.54,y,hi)])
        if j:
            for a in range(4):f.append((j*4+a,j*4+(a+1)%4,(j-1)*4+(a+1)%4,(j-1)*4+a))
    f.extend([(0,1,2,3),tuple(range(n*4,n*4+4))])
    m.append((0,0,0),v,f,k,b,2,None,True)
def cowl():
    m=Model('CutVisor');b=m.box;c=m.cyl
    # An asymmetric crown computer, rigid wrapping visor hood and graphite gasket.
    crescent(m,13.18,9.6,12.1,'tire',.089)
    crescent(m,13.12,10.03,13.91,'char',.092,lambda q:1.3*(1.-q))
    crescent(m,12.98,10.1,10.76,'ruby',.078)
    for j in [-1,1]:
        m.prism((0,14.04*j,0),[(-9.,7.8),(-11.,11.),(-9.24,13.48),(-1.8,15.86),(6.,14.64),(13.,11.43),(13.2,9.45),(8.4,8.34),(2.5,7.9),(-2.1,5.2)],2.9,'coal',.29)
        m.prism((0,15.39*j,0),[(-9.,9.12),(-7.99,12.6),(1.,14.87),(6.74,13.28),(10.6,11.1),(6.44,8.91),(-1.62,7.16)],.89,'ruby',.19)
        m.tube([(3.,15.34*j,9.),(7.,14.98*j,9.3),(10.1,13.5*j,9.8),(13.,11.1*j,10.1),(14.42,10.49*j,10.2)],.45,'steel',16)
        # Pulled-back ceramic chin bail and a ribbed thermal link to either side.
        m.tube([(0.,14.17*j,8.),(3.8,14.2*j,3.),(7.9,12.94*j,-2.19),(10.9,10.2*j,-5.04),(13.96,5.*j,-6.27),(14.1,0.,-6.41)],.743,'carbon',15)
        m.span((2.5,14.99*j,5.32),(8.7,13.79*j,-2.35),1.18,1.77,'char',.2)
        m.span((4.2,15.61*j,3.4),(6.48,15.19*j,.5),.38,1.18,'warm',.063)
        tubeend(m,(-8.86,13.22*j,1.5),(-4.44,14.26*j,4.12),.6,15)
        cup(m,(-1.11,j*15.5,7.32),'y',3.41,j,'slate')
        c((-1.11,j*17.07,7.32),'y',.72,.24,'char',20,.04)
        b((-1.11,j*17.3,7.32),(1.21,.28,.334),'PS_Flux',.07)
        b((3.87,j*15.63,11.91),(5.5,.79,2.37),'carbon',.32)
        for z in [11.4,12.15]:
            b((3.94,j*16.104,z),(4.41,.29,.36),'PS_Flux',.07)
        for a in range(5):b((-7.8+a*1.36,j*15.898,11.94+a*.23),(.74,.27,1.64),'grip',.095,(0,18,0))
        for x,z in [(-8.26,10.31),(-3.84,8.61),(7.52,11.09),(2.21,9.65)]:
            m.bolt((x,j*15.842,z),'y',.185)
    # Separate optical windows are instruments on one side of the brow.
    rim(m,(18.47,-1.4,13.12),(1.6,10.04,3.59),'slate')
    face(m,(19.651,-.96,13.18),5.36,8)
    b((19.61,-4.82,13.17),(.39,.98,2.48),'mute',.144)
    for k in range(3):b((19.87,-4.82,12.59+.58*k),(.25,.52,.321),'PS_Flux',.042)
    m.prism((0.,7.64,0.),[(8.1,10.9),(7.85,14.44),(10.64,16.45),(16.91,16.45),(18.51,15.28),(18.34,10.75)],5.91,'carbon',.386)
    b((13.85,7.8,16.21),(6.47,4.46,1.13),'ruby',.32)
    cup(m,(18.48,7.53,13.51),'x',2.31,1,'char')
    c((19.58,7.53,13.51),'x',1.16,.43,'black',32,.15,1.09)
    c((19.79,7.53,13.51),'x',.66,.11,'blue',32,.035)
    c((19.85,7.45,13.66),'x',.43,.099,'black',24,.022)
    # Split crimson straps over the back of the fabric cover.
    for j in [-1.,1.]:
        e=[(-14.58,j*5.39,4.26),(-14.07,j*5.38,8.04),(-12.92,j*5.37,11.36),(-10.81,j*5.36,14.43),(-8.06,j*5.35,17.29),(-5.34,j*5.34,18.94),(-2.69,j*5.34,19.56),(.01,j*5.34,19.91),(3.11,j*5.34,19.84),(6.03,j*5.34,19.24),(8.12,j*5.34,18.56),(10.23,j*5.34,17.56),(12.07,j*5.34,15.88)]
        # Shell-following curved channels with continuous seams. Padding sits under each web.
        pts=[C(p)for p in e];verts=[];polys=[]
        for i,p in enumerate(pts):
            t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            out=t.cross(C((0,1,0)))
            for y,z in [(-1.17,-.86),(1.17,-.86),(1.17,.28),(-1.17,.28)]:
                verts.append(tuple(p+out*(z-y*j*.33)+C((0,y,0))))
            if i:
                for u in range(4):
                    polys.append((4*i+u,4*i+(u+1)%4,4*i-4+(u+1)%4,4*i-4+u))
        polys.extend([(0,1,2,3),tuple(range(len(verts)-4,len(verts)))])
        m.append((0.,0.,0.),verts,polys,'ruby',.075,2,rounding=True)
        for k in [-.97,.97]:
            m.tube([C(p)+(C(e[min(i+1,len(e)-1)])-C(e[max(i-1,0)])).normalized().cross(C((0,1,0)))*(.28-k*j*.33)+C((0,k,0))for i,p in enumerate(e)],.054,'grip',8)
        for x,z in [(-6.1,18.89),(6.32,19.34)]:
            b((x,5.33*j,z),(1.38,2.99,.811),'char',.113,(j*-18.,-23. if x<0 else 17.,0.))
    m.prism((0.,0.,0.),[(10.,-7.66),(12.3,-4.54),(17.38,-3.17),(18.64,-5.93),(16.43,-8.45),(11.98,-8.27)],10.64,'char',.43)
    for y in range(-4,5):
        b((18.56,y,-5.43),(.51,.51,2.2),'mute',.124,(0,-17,0))
    b((17.39,0.,-7.42),(.54,8.11,.84),'ruby',.104,(0,33,0))
    rim(m,(-15.4,0.,9.04),(2.19,10.88,6.4),'char')
    face(m,(-16.55,0,9.04),9.43,0,'x',-1)
    return m

def join(m,base):
    out=m.commit()
    path=G/(out+'.npz');src=G/('SM_PS_'+base+'.npz')
    a=dict(np.load(src));b=dict(np.load(path))
    hues=a['m'].copy()
    swap={'chalk':'slate','cream':'smoke','shell':'char','warning':'brass','warm':'char','orange':'ruby','light':'coal','warmled':'coal'}
    for x,y in swap.items():hues[a['m']==swatch(x)]=swatch(y)
    # Retained quilted liner, service gasket, shield and original attachment system.
    a['m']=hues
    b['t']+=len(a['v']);b['decals']+=len(a['t'])
    raw={k:np.concatenate((a[k],b[k]),axis=0)for k in ('v','t','m','n','L','decals','mapping')}
    raw.update(count=int(a['count'])+int(b['count']),source=out)
    assert len(raw['n'])==len(raw['t'])==len(raw['L'])and raw['t'].max()<len(raw['v'])
    va,vb,vc=raw['v'][raw['t']].transpose(1,0,2)
    keep=np.linalg.norm(np.cross(vb-va,vc-va),axis=-1)>1.15e-9
    if not keep.all():
        print('Trimmed bevel slivers',int((~keep).sum()))
        assert keep[raw['decals']].all()and (~keep).sum()<35
        raw['decals']=(np.cumsum(keep)-1)[raw['decals']].astype('i')
        for k in ('t','n','L','m'):raw[k]=raw[k][keep]
    np.savez(path,**raw)
    print('JOINED',out,raw['count'],'parts',len(raw['t']),'triangles')
def run():
    args=sys.argv[sys.argv.index('--')+1:]
    if 'intercept_vis'in args:join(cowl(),'Crown');return
    if 'intercept_load'not in args:join(cowl(),'Crown')
    join(framekit(),'Yoke');join(coupler(),'Jet')

def framekit():
    m=Model('CutBib');b=m.box;c=m.cyl
    # The shield controller sits proud of the padded sternum. Keep the arm channels clear.
    m.prism((0,0.,0.),[(18.42,-8.54),(21.68,-8.24),(22.51,-5.31),(22.82,4.26),(20.87,8.19),(18.19,8.07)],15.82,'carbon',.41)
    rim(m,(22.58,0.,.01),(1.11,15.67,9.38),'char')
    b((23.45,0.,-.12),(.65,14.56,7.82),'grip',.22)
    b((23.851,1.32,.63),(.277,10.82,6.15),'steel',.098)
    face(m,(24.024,1.31,.627),10.35,9)
    for j in range(4):b((23.92,-5.57,2.67-j*1.49),(.39,1.934,.89),'PS_Flux' if j!=3 else 'char',.117)
    for j in [-1.,1.]:
        s=j*8.32
        m.span((17.,s,12.23),(21.36,s,7.88),3.06,1.23,'char',.34)
        m.span((17.,s,12.73),(21.36,s,8.38),2.43,1.03,'ruby',.19)
        m.tube([(22.,s,4.63),(21.91,s,2.7),(21.68,s,-7.63),(19.26,s,-10.56),(18.42,s,-13.)],.42,'steel',10)
        m.prism((0.,j*8.47,0.),[(19.4,-2.17),(19.4,4.68),(21.4,7.32),(22.03,6.71),(22.23,-2.17)],2.33,'coal',.19)
        for h in range(6):b((22.25,s,4.84-h*1.17),(.52,1.85,.47),'slate'if h in (1,2)else 'steel',.069)
        # Short soft tabs above the waist.
        b((17.81,j*4.74,-17.12),(1.98,8.95,8.7),'mute',.81,s=3)
        b((18.67,j*4.74,-16.71),(1.11,8.12,6.81),'char',.46)
        for t in range(4):b((19.34,j*4.74,-15.13-t*1.283),(.47,7.5,.809),'grip',.18)
        b((19.66,j*4.74,-15.59),(.617,2.25,7.42),'ruby',.16)
        b((20.03,j*4.74,-17.22),(.845,3.94,2.91),'char',.182)
        b((20.48,j*4.74,-17.22),(.36,2.89,1.29),'grip',.143)
        for y in [-1.,1.]:m.bolt((20.51,j*4.74+y*1.52,-17.22),'x',.145)
        # Shoulder yoke and curved rear clamp geometry.
        y=16.47*j
        m.prism((0,y,0),[(-21.,6.6),(-20.,20.31),(-15.07,24.72),(-10.3,24.44),(-8.53,21.6),(-11.23,17.47),(-14.,16.3),(-14.31,5.68)],4.54,'char',.53)
        b((-16.,19.*j,14.22),(6.53,1.3,8.87),'smoke',.431)
        for h in range(4):b((-16.1,19.72*j,16.9-h*1.64),(4.73,.45,.85),'carbon',.14,(0,-13,0))
        cup(m,(-14.2,18.82*j,21.24),'y',2.63,j,'char')
        m.tube([(-21.,19.37*j,-7.),(-22.,20.*j,-2.96),(-21.9,20.*j,19.26),(-20.21,20.*j,21.8),(-16.54,19.42*j,22.28)],.59,'edge',14)
        for z in (-2,4,9):b((-21.6,19.69*j,z),(2.84,2.16,1.02),'coal',.215)
    # Warning fin, visible over the crew member's left shoulder and from the side.
    b((-15.73,-18.66,24.43),(10.97,7.36,5.56),'coal',.891,s=4)
    b((-15.63,-19.34,27.62),(10.53,6.44,4.77),'ruby',.62,s=3)
    b((-15.45,-19.87,29.83),(10.28,6.06,3.05),'tire',.79)
    b((-15.55,-19.64,32.05),(9.99,6.14,2.85),'char',.58)
    for i in range(3):
        b((-10.39,-19.78,27.+2.11*i),(1.11,4.53,.803),'PS_Flux',.223)
        b((-15.2,-22.88,27.+2.11*i),(7.68,.57,.815),'PS_Flux',.16)
        b((-20.69,-19.89,27.+2.11*i),(.729,4.17,.798),'PS_Flux',.18)
    m.tube([(-11.,-22.96,25.),(-11.,-23.21,31.76),(-11.78,-23.16,33.3),(-19.64,-23.16,33.3),(-20.69,-22.72,32.),(-20.69,-22.36,26.21)],.44,'steel',12)
    # Antenna pair and snag protection, staggered lengths.
    for i,y in enumerate([14.4,18.22]):
        z=35.54+i*6.84
        c((-16.66,y,24.1),'z',1.69,5.73,'carbon',24,.16)
        tubeend(m,(-16.66,y,26.79),(-16.66,y,31.08),.83,8)
        c((-16.66,y,(z+31.)*.5),'z',.433,z-31.,'grip',12,.035,.36)
        c((-16.66,y,z),'z',.52,1.37,'ruby',16,.13)
    return m
def coupler():
    m=Model('CutPack');b=m.box;c=m.cyl
    for j in (-1,1):
        y=j*17.61
        m.tube([(-19.,y,17.22),(-21.,y,22.12),(-24.48,y,23.84),(-33.,y,23.87),(-38.83,y,22.48),(-41.42,y,18.2),(-41.42,y,-16.11),(-38.42,y,-21.43),(-35.22,y,-23.2),(-26.,y,-23.2),(-21.,y,-19.07),(-20.,y,-12.3)],1.02,'char',16)
        m.prism((0,j*19.21,0.),[(-33.,-16.),(-35.92,-10.5),(-35.92,12.31),(-30.62,20.01),(-24.84,19.1),(-22.5,14.18),(-23.2,-10.16),(-25.69,-14.94)],2.46,'char',.564)
        m.prism((0,j*20.51,0.),[(-34.62,3.18),(-34.62,12.31),(-30.62,18.74),(-25.38,17.58),(-24.,13.87),(-24.,3.49)],1.58,'ruby',.37)
        face(m,(-29.4,j*21.382,10.74),9.7,18 if j==1 else 19,'y',j)
        for h in range(6):b((-29.19,j*20.67,.9-h*1.74),(9.47,1.63,1.18),'coal',.246,(0,-7,0))
        m.tube([(-38.87,y*1.116,17.),(-37.4,y*1.19,12.5),(-37.77,y*1.24,-9.7),(-34.56,y*1.13,-16.4),(-29.,y*1.03,-20.)],.763,'copper',14)
        for z in [-10.,10.]:
            b((-40.87,y,z),(4.24,5.62,5.74),'grip',.524)
            b((-42.09,y,z),(3.44,4.81,3.61),'steel',.476)
            b((-43.16,y,z),(1.95,3.85,2.13),'char',.351)
            for s in [-1.,1.]:m.bolt((-44.17,y+s*1.06,z),'x',.34)
        for z in [-14.,13.21]:
            b((-40.04,0.,z),(2.85,33.6,1.94),'tire',.358)
            b((-41.45,j*10.27,z),(.92,9.32,1.31),'ruby',.242)
    b((-39.62,0.,-.13),(2.35,24.35,22.05),'char',.92,s=3)
    b((-41.13,0.,-.16),(2.19,21.44,20.87),'smoke',.874)
    b((-42.21,0.,3.06),(.73,20.43,10.61),'coal',.26)
    face(m,(-42.65,0.,3.06),19.91,15,'x',-1)
    for i in range(11):b((-42.23,(i-5)*1.73,-6.2),(.86,1.1,4.41),'PS_Flux'if i<3 else 'coal',.14)
    for i in [-1,1]:
        m.tube([(-42.27,i*17.8,10.5),(-43.33,i*15.22,8.01),(-43.76,i*13.23,4.38),(-44.51,i*12.11,-4.72),(-43.83,i*13.2,-9.52),(-40.48,i*14.48,-12.5)],.41,'coal',12)
        b((-41.85,i*12.48,-2.35),(5.91,2.2,1.26),'steel',.236)
        m.bolt((-44.87,i*12.48,-2.33),'x',.287)
    m.tube([(-31.,-13.11,21.),(-30.,-10.3,25.),(-29.8,-6.,27.),(-30.56,6.06,27.),(-31.,10.53,24.),(-32.,11.45,21.22)],.975,'steel',14)
    tubeend(m,(-30.,-5.85,26.92),(-30.45,5.94,26.96),1.18,13)
    return m

"""Orbital rescue exterior pack. Physical centimetres, X nose, Z dorsal.
The entire hull, engine interiors, nozzles, fins and machinery are geometry.
The build and bake stages use neither reference frames nor billboards.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hardkit import *
from random import Random
def octagonal(w,h,c=.32):
    w,h=.5*w,.5*h
    return [(w,h*(1.-c)),(w*(1.-c),h),(-w*(1.-c),h),(-w,h*(1.-c)),(-w,-h*(1.-c)),(-w*(1.-c),-h),(w*(1.-c),-h),(w,-h*(1.-c))]
def loft(m,seq,k,r=0.,b=.31):
    # X stations with offset and independent Y and Z profile.
    verts=[];faces=[]
    for j,s in enumerate(seq):
        x,y,z,w,h=s
        verts.extend((x,y+u,z+v) for u,v in octagonal(w,h,b))
        if not j:faces.append(list(range(8)))
        else:
            for i in range(8):
                a,c=(j-1)*8+i,(j-1)*8+(i+1)%8
                faces.append((a,c,c+8,a+8))
    faces.append(list(range(len(verts)-8,len(verts))))
    m.append((0.,0.,0.),verts,faces,k,r,2)
def taper(m,a,b,r,k,n=10,r2=None,bevel=0.):
    p,q=C(a),C(b)
    m.cyl((p+q)*.5,q-p,r,(q-p).length,k,n,bevel,r2)
def flat(m,o,w,h,l,k,c=.12,b=.4,t=None):
    m.prism(o,octagonal(w,h,c),l,k,b,a='z',t=t)
def bars(m,x,y,z,sx,sy,sz,count,k='steel',slot0='coal',vertical=False,cant=0.):
    m.box((x,y,z),(sx,sy,sz),slot0,min(sx,sy,sz)*.093,s=1)
    for i in range(count):
        d=(i+.5)/count-.5
        if vertical:m.box((x+sx*.512,y,z+d*sz*.911),(sx*.26,sy*.88,sz/count*.41),k,t=(0.,cant,0.))
        else:m.box((x+d*sx*.911,y,z+sz*.501),(sx/count*.39,sy*.9,sz*.38),k,t=(0.,cant,0.))
def mount(m,sx,sy,sz,r,a='x',k='steel'):
    c=C((sx,sy,sz));d=axis(a)
    m.cyl(c+d*(r*.14),a,r,.57*r,k,12,.06*r)
    m.cyl(c+d*(r*.46),a,.716*r,.18*r,'mute',12)
    m.cyl(c+d*(r*.58),a,.532*r,.147*r,'edge',6)
def drive(m,p,r,led,outer='char',grade=1):
    # A concentrically stepped plasma nozzle with recessed vanes and coolant loop.
    x,y,z=p
    def h(v):return (x+v*r,y,z)
    sides=20 if grade else 10
    m.cyl(h(1.03),'x',r,1.58*r,outer,sides,.045*r,r*.734)
    m.band(h(.17),'x',.78*r,1.062*r,.397*r,'steel',sides,.038*r)
    m.band(h(.46),'x',.81*r,1.028*r,.221*r,'coal',sides)
    m.band(h(-.017),'x',.764*r,1.015*r,.151*r,'edge',sides,.019*r)
    m.cyl(h(.188),'x',r*.698,.086*r,led,18)
    m.band(h(.123),'x',.492*r,.531*r,.246*r,'slate',18)
    m.cyl(h(-.071),'x',.184*r,.581*r,'black',12,.018*r,r*.383)
    m.cyl(h(-.39),'x',r*.135,.077*r,led,12)
    m.band(h(1.01),'x',.628*r,.956*r,.084*r,'copper',sides)
    if grade:
        for j in range(12):
            a=tau*j/12
            m.box((x+.42*r,y+.994*r*cos(a),z+.994*r*sin(a)),(1.039*r,.113*r,.284*r),'tire'if j%2 else 'steel',t=(j*30.,0.,0.))
        for v in (1.17,1.34,1.51):
            m.band(h(v),'x',.715*r,(1.003-.092*v)*r,.061*r,'steel',16)
def seeker(m,x,y,z,r,light='PS_Flux'):
    for off,rim,d,k,n in [(0.,1.13,.78,'coal',12),(.309,1.08,.24,'steel',12),(.494,.92,.142,'copper',16),(.622,.791,.221,'mute',16),(.742,.693,.058,light,16)]:
        m.cyl((x+off*r,y,z),'x',r*rim,d*r,k,n,r*.053)
    m.band((x+.751*r,y,z),'x',.757*r,.911*r,r*.137,'edge',18)
    for j in (-1,1):m.box((x+.64*r,y,z+j*.89*r),(r*.712,r*1.213,r*.221),'char',.091*r)
def lance(m,p,s,tip='redled'):
    # Fictional electromagnetic projector. Insulated ties over the central guide.
    x,y,z=p
    def o(v):return (x+s*v,y,z)
    m.cyl(o(0.),'x',7.42*s,41.3*s,'char',8,.45*s)
    for i in (-1,1):
        m.box((x+31.*s,y,z+4.9*s*i),(69.*s,7.62*s,3.61*s),'steel',.58*s,s=1)
        m.box((x+44.*s,y,z+2.596*s*i),(36.*s,4.81*s,1.12*s),'ruby',.32*s)
    m.cyl(o(28.),'x',2.42*s,54.6*s,'coal',10)
    m.cyl(o(54.6),'x',1.964*s,3.23*s,tip,10)
    for n in (7.,18.,41.,55.):m.band(o(n),'x',5.4*s,8.13*s,5.6*s,'char' if n!=41. else 'brass',8)
def cold(m,p,s,cf):
    x,y,z=p
    # Thruster nose cone, sided armor, deflection plates and a marker.
    loft(m,[(x-69*s,y,z,36*s,37*s),(x-10*s,y,z,51*s,63*s),(x+65*s,y,z,45*s,46*s),(x+83*s,y,z-3*s,27*s,31*s)],cf,1.52*s)
    loft(m,[(x-45*s,y,z+14*s,35*s,19*s),(x+10*s,y,z+29*s,29*s,13*s),(x+53*s,y,z+22*s,28*s,10*s)],'slate',.8*s)
    m.cyl((x+84*s,y,z-3*s),'x',12.*s,9*s,'tire',10,s*.406)
    m.cyl((x+89*s,y,z-3*s),'x',8.*s,5*s,'steel',10)
    m.cyl((x+92*s,y,z-3*s),'x',5.*s,2*s,'black',12)
    m.box((x+73*s,y,z+14*s),(12.2*s,24.4*s,4.7*s),'PS_Flux',.34*s)
def interceptor():
    # Short prow, cranked wings, braced negative space between the nacelles.
    m=Model('RVNeedle')
    loft(m,[(-128,0,11,34,33),(-69,0,14,77,67),(6,0,9,85,70),(126,0,-7,44,34),(153,0,-8,28,23)],'char',1.21)
    loft(m,[(-68,0,34,50,18),(14,0,35,58,26),(62,0,25,43,20),(139,0,3,25,6)],'slate',1.08)
    loft(m,[(-31,0,-16,55,27),(57,0,-19,62,27),(132,0,-18,33,16)],'coal',.8)
    loft(m,[(-88,0,36,29,12),(-9,0,48,26,24),(61,0,28,22,21),(86,0,24,17,12)],'smoke',.703)
    bars(m,-41.,0.,47.,44.,20.,5.6,6,cant=-18.)
    m.box((27.,0.,49.),(44.,9.8,3.39),'ruby',.26,t=(0.,16.,0.))
    seeker(m,153.,0.,-8.,12.32)
    drive(m,(-149.,0.,8.),22.,'redled')
    for i in (-1,1):
        # Narrow facets and cut-outs remain readable as a silhouette in front of Earth.
        m.prism((0.,0.,3.),[(-125,i*94),(-89,i*85),(-37,i*25),(24,i*20),(113,i*58),(87,i*87),(-9,i*53),(-68,i*116)],14.,'steel',1.,a='z')
        m.prism((0.,0.,10.),[(-92,85*i),(-33,i*26),(-18,i*36),(-74,i*90)],7.,'slate',.76,a='z')
        taper(m,(-20.,21.*i,16.),(-56.,88.*i,17.),4.27,'brass',10)
        m.span((86.,20.*i,-5.),(87.,68.*i,1.),11.,11.,'char',.87)
        m.span((-66.,25.*i,-22.),(-101.,76.*i,-14.),14.,9.,'smoke',.81)
        cold(m,(-20.,93.*i,2.),1.062,'char')
        drive(m,(-136.,93.*i,2.),28.,'redled','smoke')
        # Deep swept dorsal wing and short return dirfoil.
        m.prism((-46.,i*102.,14.),[(-88,1),(-74,31),(-16,30),(21,6),(21,-8),(-27,-12)],8.,'slate',.73,t=(-26.*i,0.,0.))
        m.prism((0.,0.,0.),[(-84,104*i),(-127,187*i),(-82,208*i),(-12,201*i),(38,95*i)],8.5,'smoke',.86,a='z',t=(-7.4*i,0,0))
        m.prism((0.,0.,.8),[(-75,120*i),(-90,174*i),(-22,181*i),(9,128*i)],9.7,'slate',.81,a='z',t=(-7.4*i,0,0))
        m.prism((0.,0.,.7),[(-97,181*i),(-87,193*i),(-13,194*i),(-9,183*i)],9.88,'ruby',.49,a='z',t=(-7.4*i,0,0))
        m.span((22.,111.*i,-15.),(-16.,196.*i,-26.),5.2,6.4,'steel',.73)
        m.box((-16.,201.*i,-24.),(11.,6.,5.),'PS_Flux',.38)
        flat(m,(49.,98.*i,8.),39.,53.,22.,'smoke',.37,.784)
        lance(m,(72.,i*105.,7.),1.04)
        m.box((33.,119.*i,1.),(23.,5.71,19.72),'ruby',.617)
        m.box((37.7,122.2*i,1.),(2.7,.66,16.2),'chalk')
        bars(m,-65.,i*93.,29.,27.,24.,6.,7,'edge','tire')
        m.tube([(-113.,i*120.,5.),(-84.,i*126.,6.),(-34.,i*122.,7.),(5.,118.*i,9.)],1.275,'copper')
        mount(m,9.,i*97.,38.,6.3,'z')
        m.span((11.,i*34.,25.),(101.,i*24.,6.),5.43,4.27,'ruby',.17)
        m.box((84.,i*24.,7.),(17.,4.58,4.02),'PS_Flux',.18,t=(0,12.,0))
    return m

def launchboat():
    # Broad vertical radiator stacks and two four-cell racks. The hull is suspended
    # from an overhead equipment fairing on arms, leaving the central optics visible.
    m=Model('RVPiercer')
    loft(m,[(-231,0,33,81,83),(-196,0,15,114,120),(-83,0,-8,142,136),(54,0,-15,127,128),(178,0,-31,87,88),(209,0,-27,61,58)],'smoke',2.32)
    loft(m,[(-188,0,62,77,51),(-116,0,67,108,84),(38,0,51,108,67),(136,0,24,78,61),(163,0,9,61,42)],'char',1.71)
    loft(m,[(-173,0,86,62,31),(-32,0,86,59,26),(48,0,73,54,23),(113,0,53,44,23)],'slate',1.62)
    # Wedge cheek plates around sunken sensor gimbal.
    loft(m,[(88,0,-47,112,49),(178,0,-59,91,46),(225,0,-50,72,28)],'steel',1.11)
    for x,angle,z1 in [(-133.,0.,101.),(-46.,3.,99.),(24.,11.,89.),(80.,15.,76.)]:
        flat(m,(x,0.,z1),47.,46.,4.61,'steel',.3,.451,t=(0,angle,0))
    m.prism((75.,0.,0.),[(-10,58),(27,54),(137,14),(160,-5),(166,-19),(103,-7),(0,21)],74.,'slate',1.84,a='y')
    seeker(m,218.,0.,-26.,25.)
    bars(m,-108.,0.,97.,118.,46.,11.,11,'edge','coal',False,-22.)
    drive(m,(-273.,0.,39.),46.,'lemon','char')
    drive(m,(-238.,0.,-32.),29.3,'redled','char')
    for i in (-1,1):
        c=i*151.
        m.prism((0.,0.,13.),[(-182,40*i),(-82,19*i),(48,16*i),(99,98*i),(74,130*i),(6,104*i),(-110,153*i),(-177,179*i)],46.,'char',2.4,a='z')
        loft(m,[(-207,c,17.,62.,71.),(-134,c,-8.,97.,154.),(72.,c-11*i,-18.,111.,157.),(143.,c-14*i,-23.,88.,146.)],'slate',1.85)
        drive(m,(-254.,c,22.),37.,'redled')
        drive(m,(-218.,c,-47.),29.,'redled')
        # segmented heat guards
        for j,x in enumerate((-99.,-39.,21.,81.)):
            flat(m,(x,c,-8.),57.,111.,164.,'char',.129,1.02)
            flat(m,(x,c,72.),51.,97.,15.,'smoke',.21,.97)
            m.box((x,i*203.,-7.),(44.,9.,124.),'brass'if j==1 else 'slate',1.01)
            m.box((x,i*208.,-8.),(35.,3.,97.),'coal',.7)
            for v in range(9):m.box((x,i*212.,-48+10*v),(33.,5.,2.9),'steel',t=(i*14.,0.,0.))
            for y in (c+29.,c-29.):mount(m,x,y,79.,5.1,'z')
        m.span((-115.,c,87.),(97.,c,87.),18.,11.,'steel',1.)
        m.box((109.,c,87.),(19.,19.,13.),'ruby',1.11)
        m.box((120.,c,87.),(7.,14.,8.),'PS_Flux',.5)
        flat(m,(139.,138.*i,-10.),51.,124.,168.,'coal',.23,1.13)
        m.prism((164.,138.*i,-10.),octagonal(157.,113.,.21),17.,'steel',.88,a='x')
        m.prism((175.,138.*i,-10.),octagonal(149.,103.,.21),8.,'smoke',.88,a='x')
        for j in (-1,1):
            for k in (-1,1):
                cy=137*i+k*24.7;cz=-13.+j*34.
                m.band((185,cy,cz),'x',16.,21.7,29.9,'edge',12,1.)
                m.cyl((191,cy,cz),'x',16.14,7.,'mute',12)
                m.cyl((197,cy,cz),'x',11.5,23.,'char',16,.4,7.7)
                m.cyl((208,cy,cz),'x',6.92,2.9,'redled'if j==-1 else 'ruby',14)
        for j in range(5):m.box((178.,i*(95.+j*20.),59.),(11.7,10.7,14.7),'ruby',t=(21.,0.,0.))
        taper(m,(-136.,i*48.,75.),(-104.,c,88.),4.3,'edge',12)
        m.tube([(-145.,i*51.,71.),(-141.,i*72.,86.),(-94.,i*108.,96.),(-17.,c,97.),(48.,c,96.)],3.254,'copper',10)
        m.tube([(-131.,i*43.,49.),(-72.,i*80.,69.),(-17.,i*95.,81.),(63.,i*118.,84.)],3.121,'grip',10)
        m.prism((-106.,i*179.,11.),[(-112,58),(-93,87),(-44,91),(48,33),(20,-1),(-45,3)],8.,'char',.84,t=(i*-16.,0.,0.))
        m.span((-148.,i*208.,98.),(-205.,i*208.,98.),8.,6.,'ruby',.655)
        loft(m,[(-84,i*32.,-77.,31.,26.),(32.,i*46.,-88.,27.,39.),(143.,i*51.,-64.,18.,32.)],'coal',1.01)
        lance(m,(147,i*48.,-67.),1.37)
        m.box((95.,i*51.,31.),(39.,17.,31.),'ruby',.99,t=(0,14.,0))
        m.span((13.,i*52.,66.),(162.,i*40.,12.),11.,7.,'shell',.746)
        m.span((146.,i*40.,12.),(173.,i*32.,3.),8.,3.3,'PS_Flux',.432)
    return m
def escort(friend=False):
    # Forward swept foil diverges from the forked neutral axis.
    m=Model('RVPilotWing' if friend else 'RVHook')
    hull='shell'if friend else 'char';side='cream'if friend else 'slate';accent='blue'if friend else 'ruby';lit='blueled' if friend else 'redled'
    loft(m,[(-187,0.,10.,63,53),(-121,0.,9.,121,93),(0,0.,11.,95,81),(38,0.,4.,67,71),(174,0.,-9.,24,29)],hull,1.14)
    loft(m,[(-153,0.,45.,43,32),(-54,0.,44.,52,44),(67,0.,25.,47,33),(139,0.,2.,22,15)],side,.86)
    loft(m,[(-35,0.,51.,37,29),(-5,0.,53.,44,32),(43,0.,44.,32,27),(91,0.,19.,25,18)],'black',1.07)
    m.span((27.,0.,60.),(108.,0.,10.),2.16,2.95,'steel',.45)
    m.cyl((172.,0.,-10.),'x',12.,19.,'coal',16,.7,7.)
    taper(m,(182.,0.,-10.),(219.,0.,-10.),2.8,'steel',12,1.2)
    seeker(m,95.,0.,-31.,16.4)
    drive(m,(-211.,0.,14.),29.,lit)
    for i in (-1,1):
        m.prism((0.,0.,0.),[(-166.,35*i),(-132.,172*i),(61.,280*i),(97.,259*i),(2.,169*i),(52.,27*i)],17.,hull,1.1,a='z',t=(9.*i,0.,0.))
        m.prism((0.,0.,8.),[(-156.,79*i),(-129.,155*i),(19.,245*i),(35.,225*i),(-47.,142*i),(-32.,71*i)],8.,side,.751,a='z',t=(9.*i,0.,0.))
        m.prism((0.,0.,6.),[(-113.,174*i),(59.,277*i),(68.,271*i),(-53.,181*i)],13.,accent,.549,a='z',t=(9.*i,0.,0.))
        loft(m,[(-151.,115*i,26.,39.,32.),(-94.,105*i,22.,64.,67.),(33.,92*i,18.,53.,62.),(85.,112*i,27.,21.,32.)],side,1.44)
        drive(m,(-182.,115.*i,22.),26.,lit)
        for j in range(6):
            m.box((-109.+j*11.,i*(101.-j*1.1),54.),(5.,27.,7.),'smoke',.55,t=(0,-13.,i*-7.))
        m.prism((-103.,i*111.,34.),[(-83,3),(-74,62),(-45,72),(63,11),(-12,2)],9.,hull,1.03,t=(-i*21.,0.,0.))
        m.box((-151.,i*130.,94.),(24.,9.3,14.),accent,.752,t=(-i*21.,0.,0.))
        # Foil-tip bearing and copper bundles
        taper(m,(46.,i*263.,42.),(119.,i*263.,42.),7.4,'steel',10,5.1)
        taper(m,(119.,i*263.,42.),(133.,i*263.,42.),5.2,lit,10,3.8)
        m.box((86.,i*114.,28.),(18.,23.,19.),'coal',1.06)
        seeker(m,94.,i*114.,28.,8.4)
        m.span((-104.,i*136.,24.),(21.,i*231.,38.),5.,4.,'steel',.307)
        m.tube([(-104.,i*129.,41.),(-62.,i*141.,47.),(-24.,i*148.,47.),(43.,i*190.,36.)],2.64,'copper',9)
        m.span((-114.,i*33.,-20.),(95.,i*47.,-31.),26.,16.,'steel',1.42)
        lance(m,(117.,i*46.,-32.),1.282,lit)
        loft(m,[(-13.,39*i,18.,38.,43.),(78.,39*i,1.,29.,42.),(137.,36*i,-12.,23.,37.),(184.,34*i,-19.,14.,22.)],side,.83)
        m.span((47.,i*41.,29.),(132.,i*37.,6.),9.,7.,accent,.724)
        m.box((163.,i*34.,-3.7),(25.,9.,9.),'PS_Flux',.49,t=(0,8.,0))
    return m

def satellite(core=False):
    # Independent rotor. Feet on the flagship remain after the failure.
    m=Model('RVHeart' if core else 'RVCoil')
    r=486. if core else 314.
    taper(m,(-.618*r,0.,0.),(.209*r,0.,0.),.93*r,'smoke',20,.671*r,.011*r)
    for k,x,b,t,d,n in [('char',-.16,.842,.965,.319,24),('edge',.027,.835,.933,.088,24),
            ('coal',.239,.563,.806,.447,20),('PS_Flux',.496,.587,.667,.068,40),
            ('copper',.461,.695,.758,.102,40),('steel',.561,.661,.7,.094,32)]:
        m.band((r*x,0.,0.),'x',r*b,r*t,r*d,k,n,.013*r)
    count=16 if core else 12
    for j in range(count):
        a=tau*j/count;c=cos(a);s=sin(a)
        def pos(x,z):return (x*r,r*z*c,r*z*s)
        turn=(a*180./pi,18.,0.)
        m.box(pos(.196,.882),(.613*r,.184*r,.264*r),'slate',.024*r,t=turn,s=1)
        m.box(pos(.414,.921),(.384*r,.127*r,.174*r),'ruby',.017*r,t=turn,s=1)
        m.box(pos(.563,.93),(.159*r,.146*r,.078*r),'PS_Flux',.014*r,t=turn,s=1)
        m.box(pos(-.016,.991),(.184*r,.13*r,.114*r),'edge',.013*r,t=(a*180./pi,0.,0.),s=1)
        if not j%2:
            taper(m,pos(.381,.19),pos(.537,.57),.031*r,'copper',10)
            m.cyl(pos(.491,.807),'x',.047*r,.213*r,'char',12)
            m.cyl(pos(.608,.807),'x',.025*r,.038*r,'warmled',12)
    m.cyl((.191*r,0.,0.),'x',.577*r,.189*r,'PS_Flux',36,.04*r)
    if core:
        m.cyl((.389*r,0.,0.),'x',.397*r,.272*r,'black',24,.03*r)
        m.band((.521*r,0.,0.),'x',.301*r,.401*r,.123*r,'edge',28)
        m.cyl((.491*r,0.,0.),'x',.308*r,.126*r,'warmled',28)
        m.cyl((.583*r,0.,0.),'x',.191*r,.126*r,'PS_Flux',24,.034*r,.114*r)
    else:
        m.band((.413*r,0.,0.),'x',.236*r,.326*r,.218*r,'char',18)
        for i in range(5):
            m.box((r*.56,0.,(i-2)*.18*r),(.056*r,r*.925,.026*r),'steel')
    return m
def industrial(m,o,r,lit,boost=0):
    # Fixed two-colour spinner housing. A bright source on the centreline and
    # a bank of periphery lights provide scale across kilometres.
    x,y,z=o
    m.cyl((x+.052*r,y,z),'x',1.087*r,.223*r,'char',16,.024*r)
    m.band((x,y,z),'x',.88*r,1.14*r,.219*r,'slate',24,.011*r)
    m.cyl((x-.08*r,y,z),'x',.818*r,.198*r,lit,24)
    m.band((x-.147*r,y,z),'x',.488*r,.556*r,.154*r,'steel',24)
    m.cyl((x-.196*r,y,z),'x',.237*r,.139*r,'coal',16)
    if boost:
        for j in range(10):
            a=j*tau/10.
            m.box((x-.12*r,y+r*cos(a),z+r*sin(a)),(.29*r,.346*r,.268*r),'steel',t=(a*180./pi,0.,0.))
def shellbay(m,x,y,z,w,h,depth,tech=True,hot=False):
    m.prism((x,y,z),octagonal(h,w,.219),depth,'coal',min(w,h)*.036,a='x')
    m.prism((x-depth*.504,y,z),octagonal(h*.792,w*.908,.228),depth*.173,'steel',0.,a='x')
    m.prism((x-depth*.614,y,z),octagonal(h*.689,w*.839,.24),depth*.082,'mute',0.,a='x')
    for k in (-1,1):
        m.box((x-depth*.687,y,z+k*h*.278),(depth*.121,.62*w,h*.048),'redled' if hot else 'warmled')
    if not tech:return
    n=max(4,int(w/55.))
    for j in range(n):
        m.box((x-depth*.751,y+(j-(n-1)*.5)*w*.662/n,z),(depth*.158,.292*w/n,h*.591),'steel' if j%4==0 else 'smoke',t=(0.,0.,-32.))
def capital(m=None):
    if m is None:m=Model('RVFlagBridge')
    # This model alone uses -X as the threat-facing axis. Its three radiator
    # feet use the same world survey as the vulnerable sockets in rv_plan.
    loft(m,[(-2190.,0.,0.,1521.,1231.),(-1411.,0.,17.,1890.,1768.),(-422.,0.,-113.,2237.,1952.),(1287.,0.,-5.,2512.,1977.),(4098.,0.,277.,2880.,2257.),(5530.,0.,328.,2420.,1660.)],'char',24.8)
    # Upper spine and staggered bridge decks
    loft(m,[(-1837.,0.,419.,781.,622.),(-643.,0.,1025.,956.,935.),(1424.,0.,1097.,1101.,1094.),(4118.,0.,1127.,1113.,951.),(5138.,0.,769.,1420.,700.)],'slate',19.)
    loft(m,[(-1076.,0.,733.,1130.,352.),(172.,0.,1421.,1340.,237.),(4015.,0.,1376.,1680.,340.)],'coal',15.)
    loft(m,[(939.,0.,1566.,1051.,320.),(1322.,0.,1823.,1647.,384.),(1846.,0.,1935.,1974.,363.),(2399.,0.,1798.,1510.,540.),(3623.,0.,1524.,1042.,363.)],'smoke',23.1)
    for i in range(3):
        x=1070.+i*258.;w=1188.+i*254.;z=1630.+i*116.
        flat(m,(x,0.,z),790.,w,207.,'slate',.374,14.)
        shellbay(m,x-391.,0.,z-12.,w*.66,116.,130.,True,False)
    for y in (-458.,-234.,-122.,28.,176.,385.):
        t=2465.-abs(y)*.72
        m.cyl((2028.,y,t),'z',31.,912.,'steel',8)
        m.cyl((2028.,y,t+467.),'z',20.,102.,'redled' if y>0 else 'warmled',6)
        if abs(y)<156.:m.box((2028.,y,t+291.),(93.,451.,131.),'slate',7.6)
    # Layered aft reactor keel
    loft(m,[(-1920.,0.,-627.,1063.,350.),(-528.,0.,-1052.,1441.,612.),(1711.,0.,-1370.,1461.,759.),(4180.,0.,-928.,2019.,647.),(4932.,0.,-596.,1611.,479.)],'steel',18.9)
    loft(m,[(-1593.,0.,-817.,672.,368.),(1378.,0.,-1273.,849.,1380.),(3795.,0.,-1192.,881.,623.)],'smoke',15.2)
    for j in range(4):
        x=-688.+j*541.
        bars(m,x,0.,-1462.-118.*j,370.,955.,198.,9,'char','tire',cant=23.)
    # Main reactor cage and the raised third shield assembly.
    m.cyl((-2080.,0.,0.),'x',779.,1280.,'smoke',20,16.2)
    for x,r,d,c in [(-1525.,1081.,211.,'steel'),(-1796.,999.,187.,'coal'),(-2024.,923.,111.,'ruby'),(-2247.,886.,221.,'char'),(-2380.,876.,99.,'edge'),(-2579.,769.,83.,'brass'),(-2663.,632.,172.,'mute')]:
        m.band((x,0.,0.),'x',.69*r,r,d,c,28,7.2)
    for j in range(20):
        a=tau*j/20.;c=cos(a);s=sin(a)
        m.box((-2212.,810.*c,810.*s),(941.,161.,143.),'slate' if j%3 else 'steel',11.,t=(18.*j,0.,0.),s=1)
        m.box((-2588.,789.*c,789.*s),(243.,197.,172.),'char',13.7,t=(18.*j,0.,0.),s=1)
        m.box((-2712.,789.*c,789.*s),(21.,142.,38.),'redled' if j%2 else 'smoke',t=(18.*j,0.,0.))
    m.prism((0.,0.,0.),[(-2424.,212.),(-2548.,1660.),(-2378.,2241.),(-1550.,2293.),(134.,988.),(-489.,338.)],772.,'smoke',17.)
    m.prism((0.,0.,0.),[(-2414.,1623.),(-2508.,2285.),(-1494.,2216.),(-47.,1254.),(-104.,1138.),(-1380.,1608.)],526.,'steel',13.6)
    m.cyl((-2387.,0.,1815.),'x',450.,327.,'coal',16,9.9)
    m.band((-2520.,0.,1815.),'x',342.,447.,112.,'steel',16,8.)
    for s in (-1,1):
        m.box((-2511.,s*255.,1120.),(83.,104.,511.),'ruby',7.,t=(0.,-4.,0.))
        m.box((-2551.,s*252.,1109.),(38.,41.,365.),'redled',t=(0.,-4.,0.))
        m.span((-2040.,s*260.,1460.),(-1521.,s*2410.,452.),245.,152.,'char',12.)
        m.span((-1808.,s*260.,1557.),(-1290.,s*2210.,857.),126.,141.,'steel',7.)
        # Twin armored outriggers with exposed heat pipes suspended above the plates.
        loft(m,[(-2478.,2410*s,283.,890.,832.),(-1941.,2450*s,112.,1370.,1511.),(-1085.,2380*s,-181.,1584.,2077.),(1233.,2220*s,-312.,1800.,1928.),(4140.,1895*s,186.,1567.,1653.),(5221.,1720*s,280.,1240.,1519.)],'smoke',22.6)
        loft(m,[(-1959.,1768*s,319.,479.,631.),(-851.,1630*s,341.,686.,1491.),(1830.,1801*s,268.,1063.,2133.),(3855.,1553*s,342.,1138.,1956.),(4566.,1553*s,432.,1128.,1771.)],'char',21.1)
        m.cyl((-2257.,s*2410.,313.),'x',469.,365.,'char',16,9.)
        m.band((-2373.,s*2410.,313.),'x',325.,486.,148.,'steel',16,12.2)
        # Four visible bays and a suspended bridge between the central hull and flanks.
        for j in range(4):
            z=-691.+256.*j
            shellbay(m,-1830.-113.*j,s*2310.,z,840.,202.,352.,True,j%3==1)
            m.span((-1770.,s*1013.,z),(-1149.,s*2169.,z+189.),119.,183.,'steel',6.)
        # Longitudinal hull seams; remove mass from the underside in silhouette.
        for j in range(7):
            x=-1302.+827.*j; drift=2423.-j*93.;z=781.+j*64.
            flat(m,(x,s*drift,z),789.,1342.,328.,'smoke' if j%3==0 else 'slate',.32,14.)
            flat(m,(x-43.,s*drift,z+160.),565.,1054.,152.,'char',.27,12.)
            bars(m,x,s*drift,z+244.,480.,792.,62.,9,'steel','coal',cant=-35.)
            flat(m,(x-60.,s*(drift+743.),-162.),723.,334.,1393.,'slate' if j%2 else 'char',.27,13.)
            m.box((x,s*(drift+921.),-169.),(554.,62.,782.),'coal',11.,s=1)
            for h in range(7):
                m.box((x,s*(drift+951.),-472.+96.*h),(437.,52.,28.),'edge' if h%3==0 else 'smoke',t=(s*11.,0.,0.))
            for i in range(3):
                m.box((x-240.+i*209.,s*(drift+948.),472.),(128.,32.,27.),'warmled' if i!=0 else 'light')
            if j%2:
                m.tube([(x-321.,s*(drift-644.),z),(x-215.,s*(drift-533.),z+229.),(x+178.,s*(drift-492.),z+268.),(x+320.,s*(drift-625.),z)],34.3,'copper')
        # Swept side forks with exposed magnets and secondary projector arrays.
        m.prism((0.,0.,-97.),[(-2711.,2891*s),(-1991.,3364*s),(-466.,4138*s),(2276.,4008*s),(3595.,2942*s),(1781.,2369*s),(-1886.,2294*s)],406.,'char',11.8,a='z',t=(s*5.,0.,0.))
        m.prism((0.,0.,172.),[(-1712.,3108*s),(-512.,3992*s),(1548.,3904*s),(2673.,3013*s),(-869.,2700*s)],216.,'slate',14.,a='z',t=(s*5.,0.,0.))
        m.span((-2141.,3265.*s,431.),(-516.,4033*s,544.),153.,86.,'ruby',8.)
        m.span((-2136.,3317.*s,451.),(-511.,4099*s,555.),61.,23.,'redled')
        m.span((-484.,4034.*s,568.),(2243.,3911*s,548.),126.,153.,'steel',9.)
        m.span((-2483.,2650.*s,-647.),(3919.,2140*s,-979.),424.,298.,'char',18.)
        for j in range(5):
            x=-2240.+425.*j
            flat(m,(x,s*(2718.-32.*j),-662.),359.,394.,574.,'slate',.183,11.)
        for z in (-614.,-848.):
            m.cyl((-2291.,2580.*s,z),'x',137.,1620.,'steel',12,6.)
            m.cyl((-2628.,2580.*s,z),'x',85.,1377.,'coal',12,4.)
            for x in (-3060.,-2820.,-2610.,-2341.):
                m.band((x,s*2580.,z),'x',71.,148.,136.,'smoke',12,5.)
            industrial(m,(-3324.,2580.*s,z),103.,'redled')
        # Foundation struts and tension cables between the ring and the vanes.
        for i in (-1.,1.):
            for j in range(7):
                y=992.+j*98.
                a=(-1711.+j*101.,s*y,i*(580.+j*21.));b=(-640.+j*175.,s*(y+937.),i*(803.+j*23.))
                m.span(a,b,97.,116.,'slate' if j%3 else 'steel',4.)
            for j in range(3):
                h0=i*(785.+j*51.);h1=i*(613.+j*32.)
                m.tube([(-2226.,s*648.,h0),(-1886.,s*940.,h0*1.16),(-1748.,s*1373.,h0),(-1172.,s*1806.,h1),(-856.,s*2231.,h1)],18.,'copper'if j!=1 else 'coal')
        # Outboard docking booms and wedge tips.
        m.span((-1511.,s*3104.,459.),(-2126.,s*3791.,811.),77.,79.,'steel',4.)
        m.span((-811.,s*3737.,502.),(-1788.,s*4078.,919.),52.,55.,'edge',4.)
        for j in range(3):
            m.span((-986.+j*72.,s*(3711.+j*101.),596.),(-1910.+j*83.,s*(3883.+j*121.),718.),31.,32.,'steel',1.4)
        for j in range(3):
            drive(m,(-16.*j+4050.,s*1480.,-555.+535.*j),330.,'redled',grade=0)
        for j in range(3):
            for h in (-1.,1.):
                industrial(m,(5440.,s*(411.+600.*j),345.+h*357.),277.,'lemon')
    return m

def arrow():
    # Compact white rescue interceptors, four steerable engines around an
    # open central keel. The recessed canopy and split radiators have no
    # common silhouette with a hostile vehicle.
    m=Model('RVPilotWing')
    loft(m,[(-211,0.,4.,32.,42.),(-126.,0.,8.,114.,93.),(53.,0.,11.,117.,119.),(154.,0.,1.,68.,71.),(247.,0.,-26.,43.,32.)],'shell',1.36)
    loft(m,[(3.,0.,62.,61.,27.),(78.,0.,62.,82.,51.),(111.,0.,46.,74.,43.),(170.,0.,22.,36.,17.)],'black',1.41)
    loft(m,[(116.,0.,19.,70.,24.),(158.,0.,17.,62.,18.),(217.,0.,-7.,53.,26.),(254.,0.,-23.,33.,34.)],'chalk',.85)
    loft(m,[(-201.,0.,9.,51.,37.),(-88.,0.,39.,81.,68.),(-27.,0.,52.,72.,61.),(28.,0.,54.,51.,44.)],'slate',1.16)
    m.span((84.,0.,85.),(166.,0.,33.),4.8,4.9,'steel',.45)
    bars(m,-81.,0.,73.,97.,57.,9.,8,'steel','coal',cant=-15.)
    m.prism((-89.,0.,50.),[(-82.,-14.),(-73.,56.),(-36.,64.),(36.,30.),(41.,-14.)],11.,'shell',1.)
    m.prism((-90.,0.,51.),[(-68.,52.),(-42.,62.),(-24.,53.),(-71.,41.)],12.,'blue',.372)
    seeker(m,243.,0.,-23.,11.41)
    m.span((-66.,0.,-64.),(179.,0.,-49.),39.3,19.3,'smoke',2.1)
    lance(m,(187.,0.,-54.),1.31,'blueled')
    for s in (-1.,1.):
        # A load-bearing pair of elbows supports two engines in tandem.
        m.span((-126.,s*35.,7.),(-119.,s*181.,33.),41.,59.,'char',1.84)
        m.span((81.,s*36.,-9.),(-37.,s*191.,29.),38.,29.,'steel',1.28)
        m.prism((0.,0.,26.),[(-168.,s*148.),(-126.,s*51.),(-9.,s*54.),(-86.,s*165.)],13.,'chalk',1.21,a='z')
        m.prism((0.,0.,31.),[(-141.,s*94.),(-118.,s*62.),(-39.,s*64.),(-54.,s*95.)],11.,'blue',.83,a='z')
        m.span((-54.,s*57.,43.),(-87.,s*169.,33.),11.,7.,'steel',.26)
        m.tube([(-41.,s*46.,42.),(-51.,s*64.,43.),(-93.,s*144.,41.),(-145.,s*174.,42.)],2.,'copper',12)
        for z in (-49.,50.):
            y=s*(165.+z*.12)
            loft(m,[(-209.,y,z,57.,46.),(-152.,y,z,76.,77.),(-34.,y,z,86.,66.),(107.,y,z,65.,52.),(151.,y,z,33.,38.)],'shell',1.11)
            drive(m,(-238.,y,z),29.,'blueled','char')
            for j in range(3):
                m.band((-156.+17.*j,y,z),'x',33.,44.5,7.7,'steel'if j!=1 else'blue',12,.816)
            # Insulated dark joint and glowing control collar opposite the exhaust.
            m.band((65.,y,z),'x',23.,39.5,32.,'blue',10,.846,.934)
            m.band((44.,y,z),'x',27.,41.5,4.8,'steel',10,.431,.907)
            m.box((9.,y,z+31.),(54.,27.,5.),'slate',.741)
            bars(m,13.,y,z+33.,36.,19.,4.,6,'edge','char')
            m.cyl((149.,y,z),'x',18.8,13.2,'steel',12,.5)
            m.cyl((157.,y,z),'x',14.1,5.2,'mute',12,.5)
            m.band((161.,y,z),'x',8.,13.,5.,'PS_Flux',20)
            taper(m,(159.,y,z),(198.,y,z),4.55,'black',10,2.01)
        flat(m,(-55.,s*167.,0.),93.,33.,167.,'teal',.22,1.4)
        m.box((-33.,s*186.,2.),(69.,9.2,108.),'slate',1.29)
        for j in range(6):m.box((-32.,s*191.,-26.+j*11.),(46.,5.,5.),'steel')
        m.box((29.,s*47.,35.),(91.,26.,27.),'char',1.41)
        m.box((35.,s*61.,35.),(62.,3.2,7.),'PS_Flux',.39)
        m.span((94.,s*41.,34.),(186.,s*24.,7.),9.3,9.5,'blue',.631)
        m.plaque((-11.,s*60.68,5.),(-37.*s,0.,0.),(0.,0.,18.5),'FIELD')
    return m
def gunship(allied=False,m=None):
    # Small cruisers on long-range racetracks; overall length 37.6 m.
    # The flank-mounted radiators and projecting command galleries have a
    # clear profile at 100–400 m. The battle pass is flown with the bow +X.
    if m is None:m=Model('RVSpear' if allied else 'RVGalley')
    cover='shell'if allied else 'smoke';trim='teal'if allied else'ruby';flame='blueled'if allied else'redled'
    loft(m,[(-1536.,0.,65.,513.,686.),(-872.,0.,33.,712.,781.),(-303.,0.,12.,388.,657.),(337.,0.,-33.,229.,453.),(767.,0.,-49.,384.,516.),(1151.,0.,-26.,443.,393.),(1784.,0.,-106.,217.,188.)],'char',11.3)
    loft(m,[(-1361.,0.,242.,509.,388.),(-776.,0.,286.,621.,358.),(536.,0.,139.,228.,242.),(1295.,0.,68.,316.,273.),(1832.,0.,-44.,177.,86.)],cover,7.42)
    loft(m,[(-1171.,0.,-219.,431.,276.),(-319.,0.,-271.,306.,283.),(458.,0.,-203.,231.,105.),(1178.,0.,-167.,352.,216.),(1588.,0.,-151.,171.,155.)],'steel',6.71)
    loft(m,[(-922.,0.,455.,288.,311.),(-498.,0.,389.,339.,314.),(-136.,0.,348.,218.,135.)],cover,8.53)
    m.box((-652.,0.,596.),(302.,563.,110.),'char',14.)
    m.box((-671.,0.,662.),(327.,591.,65.),cover,8.)
    for j in range(14):m.box((-498.,-248.+38.*j,598.),(13.4,24.,33.),'warmled')
    for j in range(3):
        y=-186.+j*123.
        m.cyl((-758.+143.*j,y,781.),'z',8.,383.-26.*j,'steel',8)
    # Central drive
    drive(m,(-1822.,0.,-116.),212.,flame,grade=0)
    drive(m,(-1762.,0.,231.),183.,flame,grade=0)
    for s in (-1.,1.):
        p=0. if not allied else 182.*s
        m.span((-1115.,s*331.,-38.),(-916.,s*693.,p),187.,421.,'char',8.)
        loft(m,[(-1580.,s*681.,p+40.,377.,453.),(-1220.,s*678.,p+29.,436.,655.),(-326.,s*648.,p-35.,428.,366.),(44.,s*561.,p-43.,319.,284.),(201.,s*551.,p-19.,176.,196.)],cover,12.)
        drive(m,(-1775.,s*684.,p),196.,flame,'steel',grade=0)
        m.span((-1186.,s*331.,198.),(-798.,s*668.,p+141.),91.,131.,'steel',7.)
        m.span((977.,s*151.,-86.),(101.,s*491.,p+7.),123.,163.,'char',7.)
        for j in range(6):
            x=-1260.+j*226.;width=291.-j*11.
            m.box((x,s*(868.-j*10.),p),(177.,126.,451.-j*42.),'char' if j%3 else trim,12.,s=1)
            m.box((x,s*(934.-j*10.),p),(123.,22.,306.-j*36.),'steel')
            m.box((x,s*684.,p+281.-j*31.),(183.,width,128.),'slate'if j%2 else cover,9.,s=1)
            for k in range(3):m.box((x-64.+k*61.,s*(928.-j*10.),p+168.-j*19.),(42.,26.,16.),'warmled' if k!=2 else'smoke')
        m.span((-1315.,s*519.,p+286.),(2.,s*519.,p+106.),24.,21.,'copper')
        for j in range(8):
            x=-432.+j*142.
            m.span((x,s*182.,199.),(x+94.,s*171.,-173.),55.,59.,'steel')
            m.box((x,s*222.,-11.),(97.,34.,71.),'black')
            m.box((x,s*246.,-11.),(61.,17.,26.),'warmled' if j%3 else'blueled')
        m.span((-493.,s*204.,-156.),(878.,s*196.,-119.),37.,52.,'edge')
        m.span((-435.,s*226.,153.),(866.,s*214.,95.),73.,39.,trim)
        m.span((115.,s*228.,133.),(853.,s*232.,94.),11.,24.,flame)
        m.prism((0.,0.,0.),[(582.,s*184.),(782.,s*351.),(1435.,s*463.),(1801.,s*171.),(1722.,s*73.)],188.,cover,9.3,a='z',t=(s*(12. if allied else -24.),0.,0.))
        for j in range(5):
            m.box((841.+j*126.,s*241.,(73. if allied else -32.)),(104.,241.,163.),cover if j%2 else 'slate',7.,s=1)
        m.cyl((1475.,s*256.,-64.),'x',86.,778.,'steel',8)
        for j in range(4):m.band((1448.+119.*j,s*256.,-64.),'x',82.,104.,64.,trim if j==1 else 'char',12)
        m.cyl((1876.,s*256.,-64.),'x',71.,64.,'coal',10)
        m.cyl((1914.,s*256.,-64.),'x',51.,21.,flame,12)
        if allied:
            m.span((-458.,s*267.,123.),(-1447.,s*1405.,-177.),154.,118.,'steel',6.)
            m.prism((-1196.,s*1235.,-124.),[(-354.,-178.),(-259.,97.),(343.,81.),(48.,-137.)],161.,'shell',6.)
            m.box((-1443.,s*1235.,-38.),(132.,171.,184.),'blue',4.,s=1)
        else:
            m.prism((-1031.,s*647.,204.),[(-621.,191.),(-522.,419.),(-122.,519.),(319.,-62.),(-381.,-172.)],141.,'char',8.,t=(-s*24.,0.,0.))
    return m

def refit(m):
    # Down the stepped bow: asymmetric radiator gills, tri-axial mooring
    # locks, command galleries, exposed tethers and pressure piping.
    rng=Random(4830)
    for s in (-1.,1.):
        for j in range(7):
            x=-1214.+j*755.;y=s*(1107.+j*48.);z=1346.-j*31.
            m.box((x,y,z),(684.,318.,418.),'smoke',18.,s=1)
            m.box((x,y,z+186.),(527.,299.,147.),'steel',9.,s=1)
            m.box((x,y,z+266.),(387.,246.,76.),'coal',4.,s=1)
            for k in range(7):
                h=-158.+k*52.
                m.box((x+h,y,z+312.),(26.,198.,52.),'edge',t=(0.,27.,0.))
            for d in (-1,1):
                m.box((x+234.*d,y,z+270.),(57.,219.,56.),'copper' if j%3 else 'slate')
            m.span((x-192.,y,z+111.),(x+710.,y+s*51.,z+52.),84.,52.,'char')
        for j in range(7):
            y=s*(1601.+j*217.);z=-1005.+j*8.;x=-2356.+j*69.
            m.span((x,y,z),(2448.,y-136.*s,z-222.),79.,76.,'steel' if j%2 else 'char')
            m.band((x,y,z),'x',50.,83.,149.,'brass',12)
            m.cyl((x-71.,y,z),'x',49.,382.,'smoke',12)
            if j%2==1:
                m.box((x-279.,y,z),(31.,77.,74.),'redled')
        for v in (-1,1):
            y=2410.*s+310.*v
            m.span((-2357.,y,621.),(-1488.,y+v*141.,1123.),91.,53.,'edge')
            m.span((-2388.,y,572.),(-1452.,y+v*70.,1022.),32.,39.,'slate')
        # Tall truss ears framing each broadside, edged with guide lights.
        y1=s*3231.
        m.span((-1600.,y1,139.),(-1330.,s*3593.,1602.),126.,147.,'char')
        m.span((-910.,s*3403.,62.),(-1330.,s*3593.,1602.),98.,123.,'steel')
        for j in range(5):
            z=513.+j*235.
            m.box((-1413.,s*(3384.+j*46.),z),(447.-58.*j,151.,102.),'steel' if j%2 else 'slate',t=(s*12.,0.,7.*s))
            if not j%2:m.box((-1633.+j*28.,s*(3388.+j*46.),z),(51.,71.,56.),'warmled')
        m.box((-1341.,s*3604.,1619.),(235.,236.,138.),'ruby',14.)
        m.box((-1341.,s*3604.,1694.),(134.,111.,72.),'redled',12.)
        # Sensor dishes recessed within the upper eyelets.
        for j in range(3):
            cy=s*(1134.+j*316.);cz=1133.+j*71.
            m.cyl((-1510.,cy,cz),'x',123.,1064.,'smoke',12)
            m.band((-2011.,cy,cz),'x',102.,144.,217.,'steel',12)
            m.cyl((-2071.,cy,cz),'x',91.,98.,'coal',12)
            m.cyl((-2122.,cy,cz),'x',51.,24.,'redled'if j==1 else 'warmled',12)
        # Broken rows of small aperture lights and unlit cabins. The window
        # spacing is intentionally independent of the larger armor plate pitch.
        for j in range(6):
            h=-861.+j*281.
            flat(m,(-1547.+h*.11,s*2984.,h),947.,501.,162.,'char'if j%2 else 'smoke',.44,7.)
            for k in range(7):
                x=-2038.+h*.11
                y=s*(2821.+k*49.)
                m.box((x,y,h),(49.,31.,27.),rng.choice(['warmled','steel','slate','light','steel']))
                if k%3==0:m.box((x-11.,y,h-52.),(51.,16.,14.),'blueled')
        # Exterior rails and underside service ribs.
        for n in range(4):
            x=-1255.+n*791.;y=3742.*s
            m.box((x,y,291.),(752.,416.,221.),'char',11.,s=1)
            m.box((x-33.,y,379.),(535.,369.,117.),'steel',5.,s=1)
            m.box((x-9.,y,436.),(318.,252.,69.),'slate')
            m.box((x+13.,y,474.),(47.,199.,23.),'warmled'if n==1 else'coal')
            m.span((x-216.,s*2860.,-637.),(x,s*3805.,176.),56.,86.,'steel')
        for n in range(7):
            x=-803.+n*532.
            m.span((x,319.*s,-778.),(x+213.,s*481.,-1694.),186.,112.,'steel')
            m.box((x+211.,s*492.,-1633.),(256.,131.,184.),'smoke',9.,s=1)
        for y in (s*866.,s*1712.):
            for z in (-296.,621.):
                for j in range(4):
                    m.cyl((5346.+j*123.,y,z),'x',411.-33.*j,177.,['steel','smoke','coal','char'][j],16)
                m.band((5891.,y,z),'x',181.,331.,351.,'edge',20)
                m.cyl((6001.,y,z),'x',224.,211.,'redled',16)
        # Long diagonal luminous conduits make the heading clear from 150 m.
        for n,k in enumerate(('coal','brass','char','steel')):
            y=1033.+143.*n
            m.tube([(-2076.,s*641.,571.+n*37.),(-1944.,s*y,718.),(-2052.,s*(y+316.),902.),(-1534.,s*(y+688.),1100.+n*12.),(-839.,s*2050.,997.)],45.,k,9)
    for i in range(3):
        m.cyl((5531.,0.,36.+i*418.),'x',238.,441.,'steel',16)
        m.band((5763.,0.,36.+i*418.),'x',129.,204.,178.,'char',18)
        m.cyl((5771.,0.,36.+i*418.),'x',118.,115.,'lemon',16)
    for j in range(7):
        z=893.+j*184.
        m.box((-2453.,0.,z),(145.,695.,73.),'steel' if j%3 else 'smoke',t=(0.,-7.,0.))
        for s in (-1,1):m.box((-2530.,s*319.,z),(32.,47.,48.),'warmled' if j%3==1 else 'coal')
    return m
# Mesh groups are authored at a common origin. Each complete vertex island
# belongs to exactly one detachable part so the original seams remain closed.
FRACTURE=['RVFlagBridge','RVFlagPort','RVFlagStar','RVFlagCrown','RVFlagBase']
class Partition(Model):
    def __init__(self):
        self.parts0=[Model(n)for n in FRACTURE]
    def append(self,origin,verts,faces,k,bevel=0.,steps=2,turn=None,rounding=False):
        centre=sum((C(v)for v in verts),C((0.,0.,0.)))/len(verts)
        x,y,z=rotate(turn)@centre+C(origin)
        idx=(1 if y<0. else 2) if abs(y)>1542 else 3 if z>768. else 4 if z<-694. else 0
        self.parts0[idx].append(origin,verts,faces,k,bevel,steps,turn,rounding)
cache={}
def panel(key):
    if not cache:
        p=Partition();capital(p);refit(p);cache.update(zip(FRACTURE,p.parts0))
    return cache[key]
def slag():
    # radial cluster of bent debris, three independent animated scales in UE
    rng=Random(101983)
    m=Model('RVHusk')
    for j in range(58):
        a=tau*rng.random()
        p=(rng.uniform(-56.,53.),cos(a)*rng.uniform(44.,117.),sin(a)*rng.uniform(39.,127.))
        w=rng.uniform(.97,6.3);h=rng.uniform(.74,3.136)
        m.box(p,(w*h,h,.64),rng.choice(['edge','steel','char','slate','copper','steel','smoke','ruby']),t=[rng.random()*180. for _ in range(3)])
        if not j%3:m.box(p,(h,.796,2.3),'warmled')
    return m
def sparks():
    rng=Random(595)
    m=Model('RVCinders')
    for j in range(147):
        angle=tau*rng.random()
        p=C((rng.uniform(-.53,.53),sin(angle),cos(angle)))
        h=rng.uniform(26.,109.);r=rng.uniform(.126,.623)
        taper(m,h*p,(h+rng.uniform(2.,27.))*p,r,'PS_Flux' if j%3 else 'lemon',4,r*.073)
    return m


# Structural failure of a 38 m cutter. Whole components are sorted by origin.
# Neither moving an image nor stretching the wreckage produces the breakup.
CUTTER=['RVCutter','RVDrivePort','RVDriveStar','RVConning']
class Cutaway(Model):
    def __init__(self):
        self.parts=[Model(k)for k in CUTTER]
    def append(self,origin,verts,faces,k,bevel=0.,steps=2,turn=None,rounding=False):
        c=sum((C(v)for v in verts),C((0.,0.,0.)))/len(verts)
        x,y,z=rotate(turn)@c+C(origin)
        rank=(1 if y<0. else 2)if abs(y)>463 else (3 if z>322 else 0)
        self.parts[rank].append(origin,verts,faces,k,bevel,steps,turn,rounding)
loose={}
def limb(key):
    if not loose:
        a=Cutaway();gunship(False,a);loose.update(zip(CUTTER,a.parts))
    return loose[key]
def manifold():
    m=Model('RVBurntPod')
    m.cyl((0.,0.,0.),'x',19.,87.,'steel',16,1.25,14.)
    for a in (-35.,-17.,11.,28.):
        m.band((a,0.,0.),'x',13.,20.75 if a<0 else 18.07,3.6,'char',16,.61)
    m.band((-41.,0.,0.),'x',19.,22.,23.,'coal',14,.7)
    m.cyl((-44.,0.,0.),'x',14.,4.,'copper',16,.53)
    m.cyl((-46.,0.,0.),'x',12.,5.,'steel',12,.6)
    for j in range(9):
        y=sin(j*tau/9.)*17.;z=cos(j*tau/9.)*17.
        taper(m,(-39.,y,z),(43.,y*.82,z*.82),1.85,'smoke'if j%3 else 'copper',6)
    return m
def crushed():
    m=Model('RVFoil')
    m.prism((0.,0.,0.),[(-54.,-22.),(42.,-12.),(49.,11.),(37.,21.),(19.,17.),(-37.,29.),(-51.,18.)],6.,'slate',.82,a='z')
    m.span((-41.,22.,0.),(31.,14.,0.),3.6,9.,'steel',.31)
    m.span((-32.,-21.,.4),(43.,-11.4,0.),4.7,9.,'coal',.27)
    m.box((-17.,-5.6,3.52),(33.,19.,3.07),'char',.37)
    for j in range(5):m.box((-27.+j*4.8,-5.5,5.32),(2.07,15.,1.),'steel')
    m.prism((-48.,1.,-9.),[(-13.,0.),(-7.,-21.),(4.,-17.),(7.,18.),(-11.,15.)],5.1,'ruby',.67,a='z',t=(2.,-43.,6.))
    return m


"""Three separable ship modules, a pressurised mounting ring and world-space particle meshes.
Axes are UE centimetres. The front of the breacher is local X. Run via forge.py."""
import sys
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'Art'))
from rv_forge import *
import hardkit as h
h.F=root/'Foundry'; h.G=h.F/'Geometry'
h.G.mkdir(exist_ok=True,parents=True)
def shoulder(side):
    '''Twin armoured drop racks behind independent blast doors. Outer vanes can
    separate along either side of the keel independently of the drive pods.'''
    s=side
    m=Model('RVBSRack'+('P' if s<0 else 'S'))
    y=lambda v:s*v
    # Forked diagonal outrigger carrying a deep ventral boat bay and drive.
    for j,(x,z) in enumerate([(-381.,0.),(439.,21.),(1072.,-24.)]):
        m.span((x+236.,y(126.),z+115.),(x-87.,y(1132.),z-65.),203.,175.,'steel'if j<1 else 'char',9.)
        m.span((x+225.,y(188.),z-136.),(x-72.,y(944.),z+112.),71.,97.,'slate',4.)
        m.span((x+270.,y(223.),z+171.),(x-155.,y(1120.),z+13.),43.,37.,'copper',2.)
    loft(m,[(-1294.,y(1088.),-111.,286.,393.),(-678.,y(1190.),-46.,381.,844.),(215.,y(1186.),-26.,519.,927.),(822.,y(1110.),-55.,497.,729.),(1171.,y(1008.),-27.,346.,468.),(1362.,y(951.),-22.,246.,312.)],'char',11.)
    loft(m,[(-1087.,y(1099.),216.,275.,176.),(-527.,y(1210.),386.,312.,279.),(288.,y(1192.),398.,384.,303.),(837.,y(1110.),290.,403.,223.),(1386.,y(946.),118.,284.,136.)],'smoke',6.7)
    drive(m,(-1430.,y(1078.),-97.),151.,'redled','steel',1)
    for j in range(5):
        x=-663+j*291.
        z=431.-abs(j-2)*53.
        # Folded radiators, rails, blast dampers and incomplete zebra striping.
        m.box((x,y(1379.),99.),(223.,141.,492.),'steel'if j!=1 else 'ruby',9.,t=(-s*18.,0.,0.))
        m.box((x+36.,y(1461.),37.),(92.,47.,281.),'coal',8.,t=(-s*18.,0.,0.))
        m.box((x+36.,y(1483.),49.),(47.,11.,114.),'warmled',1.,t=(-s*18.,0.,0.))
        flat(m,(x,y(1117.),z+62.),267.,238.,128.,'slate'if j%3 else'steel',.214,6.2,(0.,0.,-s*6.))
        bars(m,x,y(1113.),z+125.,178.,112.,12.,5,slot0='coal',cant=13.)
        for k in (-1,1):
            taper(m,(x+99.*k,y(1072.),z+71.),(x+64.*k,y(1017.),z+196.),12.,'steel',8)
            m.cyl((x+64.*k,y(1017.),z+201.),'z',23.,16.,'ruby' if j%2 else'warm',10)
    # Keel, thermal door with three independent shuttle ports. The forward
    # bell overlaps a side escort, giving a clear point of separation on release.
    m.span((-833.,y(914.),-215.),(1033.,y(953.),-193.),116.,210.,'slate',7.)
    for j in range(3):
        x=-539.+447.*j
        z=-417.+(53. if j==0 else 0.)
        m.box((x,y(1164.),z),(398.,434.,205.),'steel',26.)
        m.box((x,y(1164.),z-101.),(341.,355.,44.),'coal',11.)
        for t in (-1,1):
            m.box((x,y(1164.+t*99.),z-116.),(319.,123.,43.),'slate',7.,s=1)
        for i in range(5):
            m.box((x-93.+46.*i,y(1385.),z+21.),(24.,25.,39.),'ruby' if i==4 else 'warmled',1.)
    m.span((628.,y(941.),397.),(187.,y(1648.),1116.),164.,152.,'slate',7.)
    m.prism((133.,y(1511.),733.),[(-913.,512.),(-716.,623.),(313.,419.),(624.,-327.),(491.,-481.),(-177.,131.)],144.,'char',11.,a='y',t=(-s*26.,0.,0.))
    for j,k in enumerate(['ruby','steel','slate']):
        m.box((-208.+j*146.,y(1739.),1141.),(121.,221.,182.),k,7.,t=(-s*26.,12.,0.))
    m.box((-716.,y(1754.),1240.),(41.,163.,46.),'redled',4.)
    # Luminous rangefinder and white side panels. The centre remains darker.
    seeker(m,1341.,y(945.),-18.,107.)
    for t in (-1.,1.):
        p=(769.,y(841.),t*165.)
        m.span(p,(1123.,y(808.),t*296.),57.,76.,'steel',2.4)
        lance(m,(927.,y(825.),t*236.),10.2)
        m.cyl((1074.,y(825.),t*236.),'x',112.,104.,'ruby',12,2.)
        m.band((1185.,y(825.),t*236.),'x',81.,103.,81.,'steel',12,3.)
    coolant(m,s)
    return m
def throat():
    m=Model('RVBSForge')
    # Magnetic diverter in an octagonal armoured collar. Visible from the front.
    for x,ir,r,w,k in [(1539,197,418,185,'steel'),(1708,163,379,177,'slate'),(1873,148,350,202,'coal'),(1963,146,297,43,'ruby'),(1988,223,266,44,'copper'),(2043,103,238,66,'steel'),(2084,92,138,49,'warm')]:
        m.band((x,0,112),'x',ir,r,w,k,16,4.3)
    m.cyl((2011,0,112),'x',135.,67.,'PS_Flux',24)
    m.band((2053,0,112),'x',73.,85.,51.,'char',18)
    m.cyl((2082.,0,112),'x',38.,44.,'warmled',12)
    for j in range(16):
        a=tau*j/16
        def v(x,r):return (x,r*cos(a),112.+r*sin(a))
        m.box(v(1718.,416.),(428.,113.,98.),'slate' if j%3 else 'ruby',8.,t=(j*22.5,0.,0.))
        m.box(v(1958.,398.),(98.,121.,77.),'steel',5.,t=(j*22.5,0.,0.))
        m.box(v(2009.,403.),(18.,42.,61.),'warmled'if j%2 else'coal',.8,t=(j*22.5,0.,0.))
        m.span(v(1694.,452.),v(2061.,236.),56.,41.,'mute',2.)
        m.box(v(2077.,239.),(72.,75.,48.),'ruby'if j%4 else 'PS_Flux',3.,t=(j*22.5,0.,0.))
        taper(m,v(958.,211.),v(1721.,361.),39.,'char',8)
    bezel(m)
    return m
def dock():
    m=Model('RVBSSaddle')
    # Lower face of docking ring rests on the crown of the laboratory.
    m.cyl((0.,0.,-32.),'z',245.,61.,'char',24,2.7)
    m.band((0.,0.,-12.),'z',171.,262.,15.,'steel',32,2.1)
    m.band((0.,0.,-48.),'z',207.,252.,16.,'edge',32,1.4)
    m.band((0.,0.,-26.),'z',211.,254.,5.,'orange',32,.4)
    for j in range(16):
        a=tau*j/16
        x,y=cos(a),sin(a)
        p=lambda r,z:(x*r,y*r,z)
        m.box(p(251.,-33.),(49.,38.,61.),'smoke',3.,t=(0.,0.,22.5*j))
        for r in (235.,267.):
            m.bolt(p(r,-2.),'z',4.7)
        if j%2:
            taper(m,p(185.,-119.),p(264.,-52.),11.,'steel',10)
            m.span(p(191.,-142.),p(274.,-70.),29.,13.,'slate',1.)
            m.cyl(p(226.,-91.),'z',24.,50.,'orange'if j in(5,9)else 'char',12,.9)
    return m
def sparkmesh(fast):
    m=Model('RVBSCloud'if fast else 'RVBSSpiral')
    rng=Random(492 if fast else 793)
    # Born in an annulus with independent lengths and inertia. No random draws at runtime.
    if fast:
        for j in range(153):
            a=rng.uniform(0.,tau);e=rng.uniform(-1.,1.);r=rng.uniform(18.,116.)*(.64 if j%5==2 else 1.)
            v=C((r*e,r*cos(a),r*sin(a)))
            width=rng.uniform(.078,.38)
            taper(m,v*rng.uniform(.73,.97),v,width,'PS_Flux',4,r2=width*.21)
    else:
        for i in range(3):
            for j in range(64):
                if j%17==14 and i==2:continue
                def helix(t):
                    r=43.1+sin(.492*t+i)*1.8
                    a=t*tau/47.+i*tau/3.
                    return (t*3.-96.,r*cos(a),r*sin(a))
                taper(m,helix(j),helix(j+.991),(.37,.815,.47)[i],'PS_Flux',5)
    return m
sys.path.insert(0,str(root))
from expander import spine,tower,batteries,bezel,coolant
key={'Stern':spine,'Citadel':tower,'Collector':batteries,'RackP':lambda:shoulder(-1.),'RackS':lambda:shoulder(1.),'Forge':throat,'Saddle':dock,'Cloud':lambda:sparkmesh(True),'Spiral':lambda:sparkmesh(False)}
arg=sys.argv[-1]
if arg=='geometry':
    for k in key:key[k]().commit()
else:
    assert arg=='fbx'
    export(['SM_PS_RVBS'+k for k in key])

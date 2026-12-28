"""Side cabinets, services and rear pressure lock on the ascent car."""
from atelier import *
def overhead(a):
    m=Mesh()
    m.chamfer((-.61,0,5.531),(7.861,12.336,.348),.483,'Iron')
    for i in range(7):
        x=-3.698+1.038*i
        m.box((x,0,5.234),(.137,11.78,.29),'Petrol')
        for s in both():
            for y in (1.582*s,3.031*s,4.527*s):
                m.rod((x-.089,y,5.129),(x-.081,y,5.478),.044,'Titan',10)
                m.box((x,y,5.143),(.243,.672,.139),'Etched')
                for j in both():m.cyl((x+.02,y+.271*j,5.041),.031,.079,'Recess',8)
            m.beam((x,4.193*s,5.16),(x,5.717*s,4.095),.219,.213,'Etched')
            m.beam((x,4.393*s,5.471),(x,5.762*s,4.377),.152,.142,'Iron')
            m.rod((x-.154,4.746*s,5.179),(x-.154,5.724*s,4.374),.037,'Titan',10)
    for i in range(6):
        x=-3.194+1.038*i
        for s in both():
            for j in range(4):
                y=s*(.681+j*1.226)
                m.chamfer((x,y,5.343),(.937,1.182,.211),.049,'Petrol')
                m.chamfer((x,y,5.214),(.849,1.079,.077),.036,'Slate' if j%3 else 'Satin')
                if j==0:
                    for k in range(14):m.box((x,y+.066*(k-6.5),5.151),(.693,.041,.076),'Recess')
                if j==2:
                    m.box((x,y,5.046),(.511,1.073,.221),'Iron')
                    m.box((x,y,4.919),(.405,.951,.046),'Seal')
                    for k in range(4):m.box((x+.086*(k-1.5),y,4.887),(.053,.862,.036),'WhiteTube' if i%3!=1 else 'Ceramic')
            if i%3!=0:
                cable(m,[(x-.312,4.421*s,5.252),(x-.312,4.84*s,4.669),(x+.2,5.37*s,4.188),(x+.291,5.92*s,3.763)],.052,'Rubber')
    for s in both():
        for k in range(5):
            y=(1.101+.13*k)*s
            m.cyl((-.59,y,5.023),.054,7.346,'Petrol' if k!=2 else 'Carmine',12,'X')
            for j in range(12):
                x=-3.831+.582*j
                m.cyl((x,y,5.023),.061,.077,'Titan',10,'X')
        for j in range(6):
            x=-3.231+1.036*j
            m.box((x,.21*s,5.103),(1.026,.223,.236),'Soot')
            m.box((x,.216*s,4.984),(.704,.044,.022),'Warm' if j%2 else 'Ivory')
            m.cyl((x,.373*s,5.021),.036,.842,'Etched',10,'X')
    a.one('Headlining',m,collision='complex')
def lateral(a):
    m=Mesh()
    cap(m,(0,0,2.473),(.451,7.764,5.412),'Petrol',.361)
    cap(m,(-.271,0,2.669),(.133,7.131,4.927),'Iron',.223)
    for side in both():
        y=3.286*side
        m.box((-.416,y,2.641),(.281,.344,4.946),'Etched')
        m.box((-.571,y,2.503),(.062,.254,4.562),'Recess')
        for z in (.344,.713,1.743,3.323,4.362):
            m.cyl((-.591,y,z),.083,.061,'Titan',8,'X')
            m.cyl((-.639,y,z),.056,.054,'Petrol',6,'X')
        for j in range(5):
            z=.53+j*.82
            m.box((-.429,side*2.941,z),(.189,.319,.737),'Slate')
            m.cyl((-.542,side*2.941,z),.123,.31,'Etched',16)
    for j in range(4):
        y=-2.172+j*1.448
        rack(m,(-.477,y,1.048),1.322,1.684,tag=[18,16,21,20][j])
        rack(m,(-.471,y,3.397),1.324,1.389,tag=[3,27,22,30][j])
        cap(m,(-.432,y,2.271),(.127,1.389,.623),'Petrol')
        cap(m,(-.524,y,2.268),(.123,1.268,.552),'Soot')
        if j==2:
            screen(m,4,(-.591,y,2.284),(0,-.946,0),(0,0,.473))
        else:
            for k in range(8):m.box((-.598,y,2.265+.051*(k-3.5)),(.061,1.096,.021),'Etched',rot(-.19,'Y'))
        for k in range(3):
            m.box((-.621,y-.464+.46*k,2.034),(.039,.134,.036),'Safety' if k==0 else 'WhiteTube' if j%2 else 'Soot')
        m.box((-.616,y,3.957),(.131,.77,.091),'Iron')
        m.box((-.691,y,3.957),(.029,.589,.045),'Warm')
        for z in (.217,2.697):m.cyl((-.571,y,z),.037,1.441,'Titan',10,'Y')
    for j in range(4):
        cable(m,[(-.163,-3.416,3.961),(-.552,-2.976,4.114),(-.589,-2.413,4.257+.103*j),(-.566,2.653,4.227+.107*j),(-.346,3.146,3.961)],.039,'Rubber' if j%2 else 'Etched',steps=11,repeat=4)
    a.part('TechBay',m,collision='complex')
    for s in both():a.instance('TechBay',tf((-.62,6.097*s,0),rz=s*pi/2),f'Equipment_{s}')
def back(a):
    overhead(a);lateral(a)
    m=Mesh()
    with m.at(tr((-4.411,0,0))@rot(pi)):
        frame8(m,0,0,1.791,2.828,3.21,.423,.332,'Petrol',.248,.26)
        frame8(m,-.268,0,1.791,2.724,3.148,.191,.176,'Satin',.241,.25)
        frame8(m,-.402,0,1.791,2.724,3.148,.077,.046,'Etched',.241,.25)
        for s in both():
            m.box((0,3.806*s,2.619),(.493,4.487,5.59),'Iron')
            for i in range(3):
                y=(2.391+i*1.237)*s
                rack(m,(-.421,y,1.445),1.138,2.371,tag=22+i)
                cap(m,(-.366,y,3.653),(.31,1.125,1.83),'Slate')
                for k in range(15):
                    m.box((-.559,y,3.566+.088*(k-7)),(.068,.893,.041),'Petrol')
                if i==1:
                    m.box((-.541,y,3.603),(.121,.992,.563),'Recess')
                    atlas(m,6,(-.606,y,3.609),(0,-.916,0),(0,0,.458),'Stencil')
            for j in range(2):
                y=(1.606+.119*j)*s
                m.cyl((-.426,y,1.887),.044,3.409,'Iron',16)
                for k in range(7):
                    m.cyl((-.42,y,.443+k*.462),.06,.082,'Etched',12)
                    if j==0:m.box((-.457,y,.643+k*.462),(.062,.044,.281),'Warm' if k%2 else 'Titan')
            m.box((-.51,1.787*s,1.403),(.188,.197,.696),'Iron')
            for z in (1.234,1.433,1.629):
                m.cyl((-.618,1.787*s,z),.066,.033,'Petrol',16,'X')
                m.cyl((-.651,1.787*s,z),.044,.045,'Carmine' if z>1.3 else 'Clear',16,'X')
        cap(m,(0,0,4.509),(.572,3.44,1.973),'Petrol')
        for i in range(16):m.box((-.383,(i-7.5)*.201,4.36),(.38,.136,1.298),'Iron')
        m.box((-.573,0,3.897),(.123,1.866,.408),'Seal')
        atlas(m,6,(-.643,0,3.892),(0,-.729,0),(0,0,.367),'Lamp')
    a.one('Aft',m,bevel=.006,segments=1,collision='complex')
    m=Mesh()
    cap(m,ZERO,(.214,1.363,3.154),'Iron')
    for s in both():
        cap(m,(s*.126,0,.031),(.046,1.272,2.969),'Satin',.104)
        cap(m,(s*.152,0,.021),(.057,1.181,2.877),'Slate',.083)
        cap(m,(s*.188,0,.478),(.046,.909,.639),'Seal',.126)
        cap(m,(s*.21,0,.479),(.019,.818,.549),'BlackGlass',.098)
        for j in range(6):
            m.box((s*.178,-.382+j*.151,-.591),(.081,.131,.818),'Iron')
        m.box((s*.201,0,-1.157),(.062,1.103,.082),'Safety')
        for j in range(4):m.cyl((s*.19,-.541,-1.131+j*.731),.041,.074,'Titan',8,'X')
        m.box((s*.149,.649,0),(.091,.061,3.116),'Seal')
    a.part('Leaf',m,.004,2,collision='box')
    from ride_spec import GATE_OPEN
    for d in both():a.instance('Leaf',tf((-4.482,d*GATE_OPEN,1.729),rz=0 if d<0 else pi),f'Entry_{d}',movable=True)

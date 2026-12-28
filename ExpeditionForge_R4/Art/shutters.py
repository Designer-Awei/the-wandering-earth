"""G-42 / Folding transit shutter. Braced sidecars and two sliding cassettes each side."""
from automata import *
def crawler():
    m=Model('GateTread');b=m.box;c=m.cyl
    # Capsule pitch curve with independent cast-steel tread plates, sprockets and sprung bogies.
    for x in S:
        c((40*x,0,23.7),'y',19.53,37.71,'tire',48,.916)
        c((40*x,0,23.7),'y',17.44,39.14,'steel',42,.617)
    b((0,0,23.7),(81.15,37.51,39.46),'grip',1.08)
    w=40.;r=21.65
    blocks=[]
    for i in range(10):
        a=pi*i/10.;blocks.extend([(w+r*sin(a),23.7+r*cos(a),a),(-w-r*sin(a),23.7-r*cos(a),a+pi)])
    for i in range(12):blocks.extend([(w-80.*(i+1)/12.,45.35,0.),(-w+80.*(i+1)/12.,2.05,pi)])
    # Straight spans meet the round sectors on different ends.
    blocks=[(x,z,a)for x,z,a in blocks if not(abs(x)==40. and abs(sin(a))<1.e-6)]
    for x in S:blocks.extend([(x*40,45.35,0.),(x*40.,2.05,pi)])
    for j,(x,z,a) in enumerate(blocks):
        d=math.degrees(a)
        dr=lambda off:(x+off*sin(a),0.,z+off*cos(a))
        b(dr(0.),(6.28,43.3,2.87),'carbon',.536,(0,d,0))
        px,_,pz=dr(1.21)
        for s in S:
            b((px,s*10.28,pz),(4.12,19.01,1.68),'tire',.396,rotate((0,d,0))@rotate((0,0,4.5*s)))
            c((x,22.28*s,z),'y',1.57,2.87,'steel',10,.162)
            rivet(m,(x,23.79*s,z),'y',.868,'char')
    for s in S:
        for x in S:roller(m,(40*x,s*18.8,23.7),'y',s,14.11,'blue',32,8)
        for x in (-15.,15.):
            roller(m,(x,s*18.03,19.56),'y',s,11.36,'smoke',24,5,False)
            rod(m,(x*.45,22.13*s,33.51),(x,22.13*s,20.24),2.73,'steel',.465)
        cutplate(m,(0.,22.35*s,35.4),50.42,10.35,3.71,'char',3.2,.672)
        cutplate(m,(0.,24.1*s,35.87),34.18,7.74,1.62,'steel',2.37,.528)
        for i in range(7):b(((i-3)*3.73,25*s,35.86),(2.48,.68,5.45),'coal',.215,(0,15,0))
        for x in S:
            b((x*42.61,s*18.86,48.34),(21.94,7.1,7.11),'blue',1.41,(0,0,0),3)
            b((x*44.76,s*19.21,51.79),(8.54,6.21,1.39),'orange',.367)
            braid(m,[(x*43.31,s*15.6,52.64),(x*42.03,s*19.9,57.34),(x*35.78,s*22.02,59.27),(x*25.49,s*23.08,59.5),(x*19.22,s*20.48,57.2),(x*18.21,s*16.1,51.37)],1.42,'steel')
    b((0,0,48.75),(88.11,38.8,8.1),'carbon',1.49,s=3)
    for x in S:
        plate(m,(44.37*x,0,49.34),36.75,11.74,8.1,'blue',3.07,1.34)
        plate(m,(48.38*x,0,49.33),26.3,8.27,2.47,'coal',2.06,.646)
        for j in range(5):b((x*49.66,(j-2)*4.21,49.1),(1.32,3.8,3.35),'PS_Flux' if j!=2 else 'slate',.523)
    for z,r,h,k in [(53.61,18.74,5.76,'tire'),(57.42,17.28,5.13,'steel'),(60.19,15.56,4.18,'blue')]:c((0,0,z),'z',r,h,k,48,.78)
    return m
def column(s):
    m=Model('GatePost'+('L'if s<0 else'R'));b=m.box;c=m.cyl
    # Twin rails carry the crown. Inner face stays outside the swept 140 cm envelope.
    cutplate(m,(0,0,145.),29.7,169.67,31.87,'char',6.33,1.53)
    for dx in (-1,1):
        x=14.35*dx
        b((x,0,140.3),(9.7,34.27,151.81),'steel',1.88,s=3)
        b((x*1.24,0,144.48),(5.91,28.83,138.),'carbon',1.29)
        for j in S:
            rod(m,(x*1.33,j*11.58,78.4),(x*1.33,j*11.58,205.32),2.26,'edge',.41,20)
            for z in [83.,129.,168.,199.]:
                c((x*1.33,j*11.58,z),'z',3.19,8.95,'grip',20,.428)
                c((x*1.33,j*11.58,z-2.6),'z',3.31,2.14,'brass',20,.386)
        plate(m,(dx*19.53,0.,145.56),21.86,152.11,9.43,'blue',5.26,1.6)
        plate(m,(dx*24.56,0.,144.17),15.83,126.2,3.82,'coal',4.7,.892)
        for k in range(16):
            z=91.+k*6.84
            b((dx*26.51,0.,z),(2.11,7.94,3.61),'PS_Flux'if k in (3,4,11,12) else 'smoke',.684,(0.,dx*4.2,0.))
        for z in (72.,211.29):
            plate(m,(dx*22.21,0.,z),29.45,24.73,12.36,'warm',4.23,1.3)
            plate(m,(dx*28.04,0.,z),27.06,18.25,3.62,'steel',3.03,.776)
            dye(m,(dx*29.914,0,z),21.52,8 if z>100 else 10,'x',dx)
            for a in S:
                for y in S:rivet(m,(dx*29.867,11.51*y,z+6.24*a),'x',.866)
        m.span((dx*41.2,0,53.98),(dx*12.13,0,90.46),25.9,12.19,'char',1.79)
        m.span((dx*38.15,s*13.1,57.06),(dx*10.71,s*13.1,94.26),3.11,9.6,'steel',.71)
        rod(m,(dx*35.11,s*14.67,58.29),(dx*12.27,s*14.67,89.91),2.18,'edge',.38)
        roller(m,(dx*35.68,s*14.71,58.87),'y',s,7.42,'smoke',20,6)
    cutplate(m,(0.,s*16.43,143.7),31.88,116.23,7.71,'blue',7.28,1.49)
    cutplate(m,(0.,s*20.27,144.13),26.08,97.5,4.68,'char',6.21,.886)
    cutplate(m,(0.,s*22.05,159.89),24.42,56.86,2.94,'shell',4.05,.68)
    for i in range(11):
        b((0.,s*23.47,167.32+i*1.46),(17.6,1.33,1.17),'coal',.239,(0.,0.,5.03))
    dye(m,(0,s*23.58,151.92),20.25,13 if s<0 else 14,'y',s)
    latch(m,1.86,s*23.69,138.,s,1.91)
    for x in S:
        braid(m,[(x*12.48,s*18.8,198.66),(x*17.92,s*23.35,180.),(x*18.72,s*24.13,155.01),(x*17.08,s*24.37,121.51),(x*13.68,s*18.84,100.01)],1.51,'orange'if x<0 else'coal')
    roller(m,(0,s*17.51,211.47),'y',s,15.73,'warm',36,12)
    roller(m,(0,s*16.53,78.91),'y',s,14.96,'char',36,10)
    for i in range(8):b((0.,s*22.97,102.43+i*3.21),(19.86,3.72,2.34),'steel',.416,(0.,0.,8.96))
    # A recessed catch behind the stowed cassette bridges its side to the welded upright.
    plate(m,(-27.,-s*23.41,105.36),50.71,190.54,7.23,'carbon',7.64,1.18)
    for i in range(14):
        z=20.4+i*12.97
        plate(m,(-22.98,-s*32.32,z),27.69,11.96,2.05,'grip',1.86,.421)
        b((-21.64,-s*32.22,z),(.846,21.52,2.73),'char',.29)
    for z in (67.8,144.61,199.02):
        b((-14.93,-s*11.42,z),(19.88,13.51,9.58),'char',.986)
    return m
def crown():
    m=Model('GateCrown');b=m.box;c=m.cyl
    # Plate trusses arch up into a yoke, leaving a clear sightline through the two rail beds.
    for x in S:
        for z in (223.75,257.57):
            plate(m,(x*14.55,0.,z),344.4,10.7,7.19,'steel' if z>240 else 'char',4.28,.981)
            plate(m,(x*17.82,0.,z),332.53,6.39,2.92,'blue',2.65,.67)
        for s in S:
            for i in range(5):
                y=s*(36.14+i*23.33)
                z=229.55 if i%2 else 252.44
                m.span((x*14.23,y,z),(x*14.23,y+s*23.,482.-z),5.02,4.5,'steel',.739)
                mount(m,(x*16.61,y,z),'x',x,2.58)
            plate(m,(x*13.03,s*98.,241.03),112.07,30.02,4.97,'carbon',4.28,.89)
            plate(m,(x*17.2,s*84.21,241.75),77.91,24.8,4.51,'steel',4.11,.736)
            plate(m,(x*19.39,s*84.21,241.75),71.54,20.63,2.76,'coal',3.76,.551)
            dye(m,(x*20.81,s*84.21,241.75),35.94,8 if x==1 else 15,'x',x)
            for a in S:
                for j in range(4):b((x*20.81,s*84.21+a*(20.93+j*3.46),241.76),(1.76,2.43,11.76),'PS_Flux',.528,(a*13.,0.,0.))
            for j in range(6):b((x*17.97,s*(128.+j*3.31),241.03),(6.21,1.89,22.72),'smoke',.42,(s*11.,0,0))
            for j in range(7):
                y0=(47.2+j*17.)*s
                mount(m,(x*19.38,y0,223.93),'x',x,1.12)
                mount(m,(x*19.38,y0,257.68),'x',x,1.12)
            plate(m,(x*10.8,s*163.,224.19),44.58,48.66,17.7,'blue',9.39,1.63)
            plate(m,(x*19.61,s*161.93,225.91),39.66,40.73,6.55,'smoke',8.44,1.28)
            plate(m,(x*23.27,s*161.94,233.7),24.29,18.56,3.81,'shell',3.82,.731)
            dye(m,(x*25.24,s*161.94,233.7),20.56,7,'x',x)
            braid(m,[(x*8.,s*170.,247.),(x*8.41,s*163.8,259.55),(x*8.64,s*156.26,266.3),(x*8.59,s*111.96,266.35),(x*8.13,s*98.,263.55),(x*8.06,s*89.21,251.87)],1.71,'orange'if x>0 else'grip')
    b((0.,0.,241.9),(23.,318.,27.86),'coal',2.37)
    for i in range(11):
        b((0.,(i-5)*23.64,256.82),(25.36,18.54,6.1),'smoke',1.18)
    for x in (-10.,15.):
        b((x,0.,216.4),(11.32,277.37,6.83),'steel',1.17)
        b((x,0.,213.95),(8.92,272.74,5.21),'grip',.64)
        rod(m,(x*1.1,-138.82,210.29),(x*1.1,138.82,210.29),2.7,'edge',.42,24)
    plate(m,(0,0.,245.87),95.26,49.67,38.45,'blue',15.46,1.89)
    plate(m,(-19.,0.,245.36),81.38,38.93,8.5,'shell',10.98,1.41)
    plate(m,(-23.61,0.,244.86),62.59,26.87,2.11,'grip',6.39,.658)
    dye(m,(-24.75,0.,244.31),45.82,15,'x',-1)
    plate(m,(27.1,0.,261.76),37.45,12.89,38.04,'blue',4.37,1.47)
    for side in S:
        braid(m,[(16.38,side*36.84,248.84),(18.83,side*32.7,261.81),(23.33,side*29.18,269.4),(32.73,side*25.37,269.86),(38.02,side*17.8,264.37)],1.21,'copper')
    c((42.8,0.,263.07),'z',18.91,16.84,'char',32,.89)
    m.band((42.8,0.,263.48),'z',17.84,19.6,2.87,'brass',44,.291)
    return m
def head():
    m=Model('GateReader');c=m.cyl;b=m.box
    for z,r,h,k in [(15.,15.08,5.45,'grip'),(11.46,12.34,5.62,'steel'),(9.33,9.59,6.31,'blue')]:
        c((0.,0.,z),'z',r,h,k,36,.729)
    plate(m,(4.,0.,0.),62.38,25.61,23.42,'smoke',6.71,1.34)
    plate(m,(13.96,0.,0.),56.02,22.32,6.81,'steel',5.96,1.02)
    plate(m,(17.,0.,0.),53.03,20.14,4.65,'carbon',5.41,.94)
    plate(m,(19.,0.,0.),48.86,18.58,3.21,'tire',4.83,.717)
    optic(m,(20.29,-10.18,.14),7.09,'blue',True,48,False)
    for j in range(5):b((20.52,3.04+j*3.59,.05),(2.1,2.46,11.73),'PS_Flux',.561,(7.,0,0))
    for j in S:
        roller(m,(3.4,30.58*j,.26),'y',j,9.41,'steel',28,6)
        rod(m,(19.01,25.82*j,-5.88),(19.01,25.82*j,-14.55),1.55,'steel',.246)
        b((13.46,19.3*j,-12.02),(11.46,11.23,4.21),'coal',.936)
        b((18.66,19.3*j,-12.01),(3.78,9.43,2.82),'PS_Flux',.718)
    for y in S:
        plate(m,(17.75,26*y,2.),5.44,11.28,2.97,'grip',1.86,.523)
        for z in (-1.17,4.87):rivet(m,(19.37,26*y,z),'x',.72)
        braid(m,[(-3.,y*20.48,10.14),(-1.82,y*17.26,13.12),(.41,y*15.74,14.56),(4.53,y*13.68,13.47)],.916,'tire')
    return m
def leaf(side,front):
    # Pivot at middle of panel. Separate front and rear guide rails, clearances measured by shuttercheck.
    tag=('I'if front else'O')+('L'if side<0 else'R')
    m=Model('GateLeaf'+tag);b=m.box;c=m.cyl;s=side
    plate(m,(0.,0.,0.),62.33,195.21,9.5,'char',8.53,1.11)
    for dx in S:
        x=dx
        plate(m,(x*4.67,0.,1.21),58.66,178.58,3.91,'blue'if front else'smoke',7.48,1.22)
        plate(m,(x*6.41,s*2.75,-14.31),45.33,140.21,1.46,'coal',5.81,.469)
        for i in range(5):
            z0=-66.24+i*26.57
            plate(m,(x*7.94,s*3.51,z0),43.74,25.31,3.18,('smoke' if i%2 else 'blue')if front else 'slate',3.43,.774)
            for a in S:
                for j in S:rivet(m,(x*9.56,s*3.51+18.76*a,z0+8.75*j),'x',.716)
            if i in (1,2):
                plate(m,(x*9.41,s*3.57,z0),36.82,19.29,1.05,'char',2.74,.379)
                if i==2:dye(m,(x*9.99,s*3.57,z0),34.39,9 if front else (13 if s<0 else 14),'x',x)
                else:
                    for j in range(8):b((x*9.94,3.57*s+(j-3.5)*3.67,z0),(.74,2.69,13.48),'grip',.253,(15.*s,0,0))
            else:
                for j in S:b((x*9.41,s*4.31,z0+4.26*j),(1.13,29.61,2.47),'char',.431,(s*9.6,0,0))
        plate(m,(x*7.04,0.,70.08),51.1,28.02,4.81,'warm'if front else'blue',5.83,.731)
        plate(m,(x*9.47,0.,70.08),45.64,22.11,1.51,'carbon',4.42,.522)
        if front:
            for j in (-1,0,1):chevron(m,x*10.32,j*10.71,70.23,7.9,s)
        else:dye(m,(x*10.294,0.,70.18),37.38,12,'x',x)
        for y in (-21.21,21.21):
            for z in (-1,1):rivet(m,(x*9.52,y,70.23+z*10.631),'x',.583)
        for z in (39.02,-66.13):
            for j in S:
                b((x*9.73,s*4.21+j*10.52,z-j*2.11),(.73,9.43,3.84),'char',.151,(s*9.6,0,0))
                for u in S:mount(m,(x*10.03,s*4.21+j*10.52+u*3.79,z-j*2.11+.65*u*s),'x',x,.536)
        for z in (-47.24,24.38):
            b((x*8.72,s*19.64,z),(2.06,5.17,7.25),'coal',.371)
            b((x*9.93,s*19.64,z),(1.59,3.46,5.92),'steel',.327)
            for w in (-1.88,1.88):rivet(m,(x*10.783,s*19.64,z+w),'x',.567)
        for j in S:
            y=27.34*s*j
            b((x*6.02,y,-1.91),(3.52,5.96,160.94),'grip',.976)
            if j<0:
                for i in range(12):
                    z=-73.56+i*13.04
                    b((x*7.88,y,z),(1.76,2.91,10.95),'steel',.376)
                    b((x*8.73,y,z),(.706,1.47,9.91),'PS_Flux'if front or i in (2,9)else 'coal',.193)
            else:
                rod(m,(x*7.63,y,-76.),(x*7.63,y,74.8),1.62,'steel',.318,16)
                for z in (-69.,-34.,1.,36.,70.):c((x*7.63,y,z),'z',2.37,6.24,'char',16,.327)
        for z in (-89.82,89.82):
            plate(m,(x*4.73,0.,z),51.63,12.56,6.72,'blue',3.62,.983)
            for j in range(10):
                b((x*8.32,(j-4.5)*4.35,z),(.92,3.41,7.11),'brass' if j%2 else 'coal',.344,(s*19.,0,0))
        if not front and dx<0:
            plate(m,(-8.5,1.57*s,4.16),41.81,43.79,3.54,'char',5.85,.712)
            dye(m,(-10.35,1.57*s,6.71),35.66,10,'x',-1)
    for j in S:
        y=j*31.19
        b((0.,y,.02),(10.8,1.6,170.76),'tire',.631)
        b((0.,y*1.001,-.43),(6.21,1.82,154.32),'grip',.41)
    for j in S:
        b((0.,j*17.46,98.52),(14.22,17.11,10.46),'char',.794)
        c((0.,j*17.46,103.37),'y',5.5,14.62,'steel',20,.548)
        c((0.,j*17.46,103.37),'y',5.77,6.39,'tire',20,.448)
        b((0.,j*15.68,-98.11),(9.1,15.51,4.38),'tire',.745)
    return m
def run():
    for unit in [crown,head]:finish(unit())
    for s in S:
        for front in (True,False):finish(leaf(s,front))
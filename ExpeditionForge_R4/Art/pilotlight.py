"""N-09 / suspended three-axis optical bench in service blue, dull bronze and ceramic."""
from automata import *
def anchor():
    m=Model('NavMount');c=m.cyl;b=m.box
    b((0.,0.,-1.78),(37.3,56.6,4.55),'char',1.04)
    b((0.,0.,-4.53),(30.24,51.86,3.07),'steel',.87)
    for i in S:
        b((i*14.27,0,-5.89),(5.11,57.42,6.35),'carbon',.867)
        for j in S:
            b((i*14.18,j*21.88,-8.61),(6.3,9.96,3.65),'shell',.54)
            mount(m,(i*14.15,j*21.84,-10.53),'z',-1,1.74)
        plate(m,(i*17.22,.13,-4.07),32.16,6.18,2.33,'steel',1.76,.334)
        for z in range(9):b((i*18.5,(z-4)*2.16,-4.),(.717,1.19,3.87),'carbon',.183,(10.,0.,0.))
    for z,r,h,k in [(-6.32,15.46,4.77,'tire'),(-9.28,14.56,4.78,'warm'),(-11.75,13.97,3.21,'steel'),(-14.03,12.47,3.31,'grip')]:
        c((0.,0,z),'z',r,h,k,48,.436)
    for n in range(20):
        a=n*tau/20
        rivet(m,(13.1*cos(a),13.1*sin(a),-13.401),'z',.456)
    for j in S:
        b((0.,j*20.76,-8.82),(19.42,8.26,7.39),'blue',1.1)
        cutplate(m,(0.,j*25.01,-8.19),16.16,7.66,.82,'coal',1.11,.274)
        dye(m,(0.,j*25.49,-8.26),13.84,19,'y',j)
        for x in (-7.24,7.24):mount(m,(x,j*20.46,-12.25),'z',-1,.96)
    return m
def turret():
    # The curved bridge is offset fore and aft so the binocular head can aim down.
    m=Model('NavCradle');b=m.box;c=m.cyl
    c((0.,0,0.),'z',12.47,3.61,'steel',48,.66)
    c((0.,0,-2.17),'z',13.11,4.53,'char',48,.62)
    m.band((0.,0,-2.91),'z',12.348,13.32,1.45,'brass',48,.222)
    plate(m,(0.,0.,-5.61),47.44,8.26,20.41,'blue',3.74,.836)
    plate(m,(9.88,0.,-5.38),33.02,8.14,4.41,'steel',2.413,.646)
    for s in S:
        R=rotate((0,0,90))
        outline=[(13.61,-1.88),(26.07,-2.32),(36.52,-14.65),(37.39,-40.46),(32.61,-44.02),(28.32,-42.9),(27.3,-20.7),(23.47,-13.49),(17.31,-10.38)]
        m.prism((0.,0.,0.),[(s*y,z)for y,z in outline],12.48,'steel',1.04,t=R)
        outer=[(16.72,-2.9),(25.24,-3.46),(35.58,-15.61),(35.94,-34.01),(30.72,-33.31),(28.99,-18.09),(23.67,-11.21),(18.99,-9.74)]
        for x in S:
            m.prism((x*6.18,0.,0.),[(s*y,z)for y,z in outer],2.6,'blue',.614,t=R)
            m.span((x*7.39,s*19.43,-6.46),(x*7.39,s*26.83,-11.06),3.41,1.81,'warm',.361)
            for z in (-19.,-28.):
                mount(m,(7.49*x,32.25*s,z),'x',x,.913)
            b((7.33*x,32.37*s,-23.21),(1.14,2.92,6.77),'coal',.383)
            b((7.97*x,32.37*s,-23.24),(.72,1.21,4.85),'PS_Flux',.242)
        # Brake line and slip-ring connector.
        braid(m,[(-3.85,s*16.64,-2.29),(-4.36,s*23.52,-1.43),(-4.64,s*27.98,-2.91),(-4.98,s*35.43,-11.84),(-5.01,s*37.44,-17.93),(-5.05,s*37.66,-29.72),(-3.86,s*35.97,-34.3)],.97,'copper')
        tubeend(m,(2.86,s*36.54,-14.62),(2.86,s*37.07,-31.92),1.61,18)
        c((0.,s*31.58,-39.),'y',8.37,12.81,'carbon',40,.715)
        roller(m,(0.,s*36.52,-39.),'y',s,8.26,'shell',36,8)
        for j in range(8):
            z=-21.57+1.4*j
            b((.47,36.75*s,z),(9.12,1.4,.86),'grip',.196)
    dye(m,(12.131,0.,-5.39),14.04,16)
    for j in S:
        for n in range(3):b((12.13,j*(9.07+n*1.74),-5.48),(1.,1.1,3.73),'grip',.227)
    return m
def arc(m,x,a0,a1,inside,outside,w,k,b=.133):
    v=[];f=[];n=max(8,round((a1-a0)*.36))
    for i in range(n+1):
        t=rad(a0+(a1-a0)*i/n)
        v.extend([(x+dx*w*.5,cos(t)*r,sin(t)*r)for dx,r in ((-1,inside),(-1,outside),(1,outside),(1,inside))])
        if i:
            k0=i*4
            for j in range(4):f.append((k0-4+j,k0-4+(j+1)%4,k0+(j+1)%4,k0+j))
    f.extend([(0,1,2,3),tuple(range(len(v)-4,len(v)))])
    m.append((0.,0.,0.),v,f,k,b,2,rounding=True)
def shell():
    m=Model('NavTorus');b=m.box;c=m.cyl
    for x,i,o,w,k in [(-1.71,19.41,23.62,11.67,'char'),(1.98,21.13,24.81,5.96,'steel'),(4.77,19.64,22.82,2.47,'carbon'),(5.51,20.31,21.04,1.36,'brass'),(-7.23,19.46,24.02,2.01,'steel')]:
        m.band((x,0.,0.),'x',i,o,w,k,84,.294)
    for s in S:
        c((0.,s*24.76,0.),'y',6.74,5.42,'steel',32,.626)
        c((0.,s*25.64,0.),'y',6.88,1.41,'brass',32,.285)
        b((-2.,s*22.48,0.),(14.37,4.81,8.25),'char',1.11)
    for i in range(8):
        h=i*45.
        color='shell' if i in (0,1,6)else 'blue' if i in (4,5)else 'char'
        arc(m,1.12,h+1.68,h+43.32,23.02,25.58,9.97,color,.42)
        arc(m,6.09,h+2.18,h+42.82,21.55,25.32,2.94,color,.29)
        arc(m,7.54,h+4.68,h+40.32,22.63,24.27,1.91,'grip',.218)
        for j in range(5):
            h0=h+5.36+j*6.84
            arc(m,8.33,h0,h0+5.93,22.92,23.78,.72,'PS_Flux'if i in (0,1,3,6)else'carbon',.076)
        for a in (h+3.06,h+42.):rivet(m,(7.57,23.41*cos(rad(a)),23.41*sin(rad(a))),'x',.532)
        for j in range(5):
            a=rad(h+4.37+j*8.52)
            b((-5.68,23.36*cos(a),23.36*sin(a)),(4.25,2.56,1.47),'char',.318,(math.degrees(a),0,0))
        arc(m,-8.31,h+2.,h+42.,20.47,23.16,2.25,'steel'if i%2 else 'smoke',.246)
    # Clipped lower fin, engraved serial and repairable screen.
    m.prism((0.,0.,0.),[(-7.76,-22.56),(4.77,-23.78),(11.2,-26.57),(11.62,-30.71),(1.43,-28.88),(-7.34,-25.72)],15.24,'carbon',.56)
    b((6.31,0.,-26.41),(9.3,11.63,3.72),'steel',.51,(0,12.,0))
    b((11.16,0.,-27.7),(2.41,10.32,3.33),'grip',.636)
    b((12.36,0.,-27.56),(.86,8.49,1.2),'PS_Flux',.216)
    return m
def bench():
    # Off-centre spectrometer carried inside a stabilised annular bearing.
    m=Model('NavInstrument');b=m.box;c=m.cyl
    c((-1.64,0,0),'x',19.51,12.38,'carbon',72,.781)
    c((4.38,0,0),'x',18.85,3.68,'steel',64,.62)
    c((6.25,0,0),'x',17.94,1.86,'tire',64,.37)
    m.band((7.02,0.,0.),'x',15.64,17.43,2.18,'smoke',64,.254)
    arc(m,8.24,-61.,42.,15.46,17.31,1.88,'copper',.17)
    for i in range(15):
        a=tau*i/15
        rivet(m,((9.23 if i<2 or i>12 else 8.173),16.45*cos(a),16.45*sin(a)),'x',.389)
    # Two vertical prisms, different baffle diameters. No face-shaped screen.
    plate(m,(8.9,-4.67,.93),18.17,21.03,7.42,'blue',6.16,.775)
    plate(m,(12.46,-4.61,1.32),16.36,18.77,2.14,'steel',5.86,.396)
    plate(m,(13.84,-4.65,1.71),14.58,16.02,3.01,'char',5.34,.47)
    optic(m,(15.19,-5.04,1.87),6.49,'brass',False,56,False)
    m.band((17.52,-5.04,1.87),'x',6.19,7.09,4.82,'grip',52,.279)
    m.band((19.74,-5.04,1.87),'x',6.52,7.2,.83,'steel',52,.118)
    for i in range(24):
        a=15*i
        arc0=rad(a)
        b((18.01,-5.04+7.06*cos(arc0),1.87+7.06*sin(arc0)),(2.31,.431,.674),'char',.129,(a,0.,0.))
    plate(m,(9.14,7.46,0.14),9.74,22.96,6.64,'carbon',3.39,.784)
    plate(m,(12.46,7.38,.11),8.63,21.62,1.37,'copper',2.58,.36)
    plate(m,(13.,7.37,.24),7.41,19.82,1.89,'grip',2.04,.41)
    optic(m,(13.91,7.34,5.88),2.89,'steel',True,32,False)
    for i in range(6):b((14.09,7.29,1.51-i*1.64),(.533,4.89,.83),'PS_Flux'if i<4 else 'smoke',.187)
    plate(m,(9.71,-1.53,-11.93),11.95,6.28,4.86,'steel',1.89,.48)
    dye(m,(12.19,-1.53,-11.84),9.23,20)
    braid(m,[(4.12,-6.98,10.3),(7.23,-5.42,12.28),(9.87,-2.21,12.67),(12.36,1.32,11.31),(12.18,2.43,8.42),(9.73,2.76,5.46)],.591,'copper')
    c((-8.23,0,0),'x',18.71,3.31,'smoke',58,.473)
    c((-10.44,0,0),'x',16.38,2.58,'steel',56,.386)
    for i in range(7):
        c((-11.63-i*.97,0.,0.),'x',14.97-i*.53,1.42,'coal',40,.244)
        m.band((-12.23-i*.97,0.,0.),'x',14.-i*.53,16.06-i*.48,.46,'copper'if i in (1,4)else 'steel',48,.093)
    c((-18.25,0.,0.),'x',10.52,2.66,'char',44,.292)
    plate(m,(-19.33,0.,0.),17.64,12.51,1.73,'blue',3.51,.39)
    dye(m,(-20.237,0.01,0.),15.44,16,'x',-1)
    for j in S:
        for i in range(5):b((-19.61,2.76*(i-2),7.26*j),(.79,1.28,1.31),'PS_Flux'if i in (1,2)else 'slate',.131)
        rod(m,(-10.36,14*j,0.),(-17.86,11.6*j,.01),1.46,'steel',.28)
        mount(m,(-18.,11.61*j,.0),'x',-1,.863)
    return m
def run():
    for part in (anchor,turret,shell,bench):finish(part())
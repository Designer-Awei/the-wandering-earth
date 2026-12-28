"""ICE-03. Approach towers, manual access and heat tracing at human scale."""
from surface import *
def equipment(a):
    # Upstream gate elevation including two winches and a top service deck.
    m=Mesh()
    for d in both():
        with m.at(rot(pi if d<0 else 0)):
            m.box((2.987,0,12.033),(.628,26.786,.146),'Steel')
            m.box((3.342,0,12.111),(.094,26.831,.101),'RimeMetal')
            for j in range(22):
                y=-13.221+j*1.258
                m.beam((2.441,y,11.449),(3.227,y,11.976),.091,.088,'Graphite')
                m.cyl((3.257,y,12.617),.029,1.191,'Mill',8)
                m.box((3.313,y,12.146),(.097,.132,.296),'Lead')
                if j%4==1:
                    m.box((3.34,y,12.269),(.143,.428,.216),'Jet')
                    m.box((3.414,y,12.281),(.028,.344,.093),'Warm')
            for z in (12.561,13.156):
                m.cyl((3.256,0,z),.033,26.612,'Ash',8,'Y')
            for i in range(4):
                x=2.631+i*.133
                m.cyl((x,0,11.837),.039,26.971,'Rubber' if i%2 else 'Mill',10,'Y')
                for j in range(12):m.cyl((x,-12.65+j*2.303,11.837),.052,.093,'Nickel',8,'Y')
            for k in range(5):
                start=-13.183+k*5.251
                for i in range(3):
                    points=[(2.552+i*.052,start+5.21*t/12,11.591-(.292+.127*i)*sin(pi*t/12)) for t in range(13)]
                    for b,c in zip(points,points[1:]):m.rod(b,c,.022,'Rubber',7)
            for y in (-11.813,0,11.813):
                m.chamfer((2.814,y,10.68),(.542,1.017,1.66),.125,'LedCase')
                for z in (10.231,11.102):
                    m.cyl((3.126,y,z),.332,.311,'Graphite',28,'X')
                    m.cyl((3.313,y,z),.261,.185,'Steel',28,'X')
                    m.cyl((3.407,y,z),.219,.026,'Alloy',28,'X')
                    m.cyl((3.431,y,z),.125,.097,'Mill',12,'X')
                    for angle in angles(8):m.cyl((3.439,y+.184*cos(angle),z+.184*sin(angle)),.017,.045,'Tin',6,'X')
                for side in both():
                    hardline(m,[(3.139,y+.327*side,10.487),(3.331,y+.663*side,10.487),(3.331,y+.738*side,10.667),(3.331,y+.738*side,11.619),(3.217,y+.738*side,11.781),(2.969,y+.738*side,11.781)],.043,'Oxide','Nickel')
                    # Trace piping on the approach pier.
                    x=2.369
                    hardline(m,[(1.949,y+1.06*side,1.45),(x,y+1.06*side,1.861),(x,y+1.06*side,8.811),(2.217,y+1.071*side,9.037),(1.895,y+1.093*side,9.103)],.048,'Lead')
                    m.box((2.513,y+side*.588,9.233),(.393,.398,.145),'Lead')
                    m.box((2.701,y+side*.588,9.224),(.029,.297,.089),'Warm')
            for y in (-5.93,5.93):
                for sign in both():
                    m.cyl((2.73,y+1.889*sign,11.277),.093,1.284,'Mill',12)
                    m.box((2.671,y+sign*1.92,11.637),(.681,.149,.106),'Steel')
                    for j in range(4):
                        m.cyl((2.939,y+sign*1.911,10.917+j*.291),.038,.401,'Nickel',8,'X')
    a.one('Override',m,tr((62,-.7,0)))
    # Access tower to the left of lane 18. Four folded stair flights.
    m=Mesh()
    for side in both():
        for sy in both():
            m.chamfer((2.81*side,1.293*sy,.61),(.722,.763,2.427),.097,'Concrete')
            m.box((2.81*side,1.293*sy,6.),(.201,.207,12.174),'Steel')
            for j in range(4):
                m.beam((2.81*side,sy*1.293,j*3.),(2.81*side,-sy*1.293,j*3.+3.),.098,.087,'Lead')
    for k in range(4):
        z=k*3.012
        with m.at(rot(pi if k%2 else 0)):
            for j in range(17):
                x=-2.192+.274*j;zz=z+3.012*(j+1)/17
                m.box((x,.601,zz),(.289,1.076,.061),'Mill')
                m.box((x-.121,.601,zz+.024),(.041,1.08,.048),'Ash')
                if j%4==0:
                    for y in (.029,1.119):m.cyl((x,y,zz+.469),.023,1.061,'Steel',8)
            for y in (.029,1.119):
                m.beam((-2.33,y,z-.09),(2.33,y,z+2.912),.092,.17,'Lead')
                for h in (.587,1.179):
                    m.rod((-2.29,y,z+h),(2.284,y,z+3.01+h),.028,'Ochre' if h>1 else 'Alloy',8)
            m.box((2.762,0,z+3.01),(.976,2.694,.136),'Mill')
            m.box((2.762,0,z+2.887),(1.,2.69,.119),'RimeMetal')
            m.box((3.213,0,z+2.804),(.109,.761,.114),'Warm')
            for h in (.507,1.):
                m.cyl((3.136,0,z+3+h),.027,2.632,'Alloy',8,'Y')
            for y in (-1.202,0.,1.202):m.cyl((3.136,y,z+3.478),.027,1.075,'Lead',8)
    m.box((0,0,12.066),(6.961,3.143,.188),'Mill')
    for s in both():
        m.box((s*2.59,0,12.227),(.109,2.83,.114),'Oxide')
        for j in range(3):m.cyl((s*2.59,1.19*(j-1),12.711),.037,1.205,'Mill',8)
        for z in (12.711,13.286):m.cyl((s*2.591,0,z),.027,2.651,'Alloy',8,'Y')
    m.cyl((1.9,1.14,14.916),.092,5.963,'Graphite')
    m.cyl((1.9,1.14,17.959),.139,.201,'Marker')
    a.one('Access',m,tr((62,13.828,0)),collision='complex')
    m=Mesh()
    # Return channel and sluice pipes disappearing under the accumulated ice.
    for j in range(3):
        z=2.981+j*.712
        pts=[(0,0,z),(0,4.36,z),(-.24,4.94,z),(-7.83,11.59,z),(-9.412,11.744,z),(-10.16,11.856,z-.59),(-10.16,11.856,-1.051)]
        hardline(m,pts,.284 if j!=1 else .226,'Mill' if j!=2 else 'Oxide','Alloy',16)
        for y in (.755,3.111):
            m.cyl((0,y,z),.341,.179,'Steel',16,'Y')
            m.cyl((0,y+.102,z),.334,.064,'RimeMetal',16,'Y')
    for p in ((0,3.713,1.374),(-4.621,8.77,1.374),(-9.063,11.442,1.374)):
        m.chamfer(p,(.78,.844,2.737),.107,'Concrete')
    a.part('Feed',m)
    a.instance('Feed',tr((61.073,12.047,0)),'Feed_L')
    a.instance('Feed',tf((63.054,-13.519,0),rz=pi),'Feed_R')
palette('LedCase','535352',.52,.58,ice=.37)

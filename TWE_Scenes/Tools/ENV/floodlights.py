"""Portable iceport service equipment in the divider, downstream of the gate."""
from snowkit import *
PADS=((87.87,1.189,0.),(116.381,-.136,0.))
def mobile(a):
    m=Mesh()
    rng=random.Random(3011)
    m.chamfer((0.,0.,.202),(2.119,1.216,.412),.136,'Graphite')
    m.chamfer((0.,0.,.403),(2.164,1.331,.162),.127,'RimeMetal')
    m.chamfer((0.,0.,.961),(1.839,1.147,1.029),.107,'Steel')
    m.chamfer((.172,0.,1.534),(1.584,1.26,.145),.163,'IcePaint')
    m.chamfer((.263,0.,1.691),(1.009,.911,.287),.134,'Lead')
    m.chamfer((.263,0.,1.838),(1.091,.992,.103),.114,'IcePaint')
    m.box((-.89,0.,.951),(.209,.971,.928),'Jet')
    for s in both():
        m.box((-.974,0.,1.107+s*.254),(.126,.847,.104),'Mill')
        for d in both():
            m.box((s*.935,d*.518,.403),(.196,.109,.507),'Oxide')
            m.cyl((s*.831,d*.547,.119),.134,.22,'Rubber')
            m.box((s*1.082,d*.472,.437),(.029,.182,.062),'Warm')
        vent(m,(.921*s,0.,.968),.791,.688,9,'Steel','Jet',rot(0. if s>0 else pi))
        m.box((.156,s*.576,.976),(1.245,.08,.769),'Lead')
        m.box((.371,s*.627,.956),(.661,.026,.682),'RimeMetal')
        atlas(m,22,(.379,s*.646,1.007),(-.546*s,0.,0.),(0.,0.,.266))
        m.box((-.171,s*.629,.93),(.225,.046,.652),'Steel')
        for j in range(3):
            m.cyl((-.171,s*.661,.744+.189*j),.071,.091,'Seal',16,'Y')
            m.cyl((-.171,s*.716,.744+.189*j),.034,.039,'Warm' if j==2 else 'Nickel',12,'Y')
        hoist(m,(.123,s*.643,1.369),.483,.023,'Nickel',rot(s*pi/2))
        m.cyl((.411,s*.249,1.845),.069,.214,'Jet')
        m.cyl((.411,s*.249,1.987),.064,.076,'Honey')
        lip(m,(.198,s*.508,1.596),(1.267,.132,.065),rng)
    # Telescopic mast, coiled feeder, tensioners and folding lamp arms.
    x=-.689
    for i in range(4):
        h=1.462+i*2.133
        m.cyl((x,0,h+1.025),.157-i*.026,2.184,'RimeMetal' if i%2 else 'Steel',24)
        m.cyl((x,0,h+2.041),.171-i*.026,.221,'Seal',24)
        m.cyl((x,0,h+2.116),.181-i*.026,.045,'Nickel',24)
        m.box((x+.117,0.,h+1.962),(.237,.133,.167),'Oxide')
        m.cyl((x+.209,0.,h+1.873),.033,.197,'Steel',8,'Y')
    for side in both():
        points=[(x+side*.168,.0,1.477)]
        for j in range(28):
            u=j/27.
            points.append((x+side*(.163+.384*sin(pi*u)),sin(u*23.1)*.038,1.671+u*8.179))
        for a0,b in zip(points,points[1:]):m.rod(a0,b,.018,'Rubber',8)
    for j in range(4):
        with m.at(tf((x,0.,9.972),rz=j*pi/2+.179)):
            m.box((.326,0.,-.018),(.694,.136,.154),'Steel')
            m.box((.591,0.,.171),(.131,.163,.314),'Mill')
            with m.at(tf((.649,0.,.307),ry=.717)):
                m.chamfer(ZERO,(.314,.863,.588),.081,'Lead')
                m.box((.139,0.,0.),(.098,.897,.622),'RimeMetal')
                m.box((.184,0.,0.),(.062,.811,.523),'Jet')
                for k in range(7):
                    m.box((-.172,(k-3)*.099,.0),(.098,.063,.466),'Steel')
                    for n in range(4):m.box((.22,(k-3)*.113,(n-1.5)*.122),(.037,.099,.107),'Halogen')
    m.cyl((x,0.,10.443),.079,.862,'Mill')
    m.cyl((x,0.,10.934),.097,.156,'Marker')
    m.cyl((x,0.,11.034),.104,.058,'Lead')
    a.part('Flood',m,.006,1,collision='complex')
    a.instance('Flood',tr(PADS[0]),'UtilityVan_01')
    a.instance('Flood',tf(PADS[1],rz=pi),'UtilityVan_02')
    m=Mesh()
    m.chamfer((.0,.0,.178),(2.017,.822,.411),.099,'Concrete')
    m.chamfer((.0,.0,.517),(1.921,.47,.616),.062,'Concrete')
    m.box((0.,0.,.847),(1.971,.513,.082),'Snow')
    for s in both():
        m.box((0.,.244*s,.613),(1.873,.036,.245),'Lead')
        for i in range(7):m.box((.276*(i-3),.265*s,.614),(.126,.012,.263),'Ash' if i%2 else 'Ochre',rot(-.341,'Y'))
        m.box((0.,.237*s,.79),(1.856,.069,.067),'Oxide')
        for d in both():m.box((d*.931,.24*s,.738),(.063,.085,.073),'Warm')
    lip(m,(0.,.118,.878),(1.826,.161,.089),rng)
    a.part('ApronBlock',m,.017,1,collision='box')
    for i,(x,y) in enumerate(((84.646,1.163),(90.999,1.167),(113.931,-.163),(118.947,-.146),(144.716,1.24))):
        a.instance('ApronBlock',tf((x,y,0),rz=.043*sin(i*1.32)),f'Block{i:02d}')

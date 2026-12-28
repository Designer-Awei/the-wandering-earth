from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from surface import *
a=Asset('SH-04','ModularKit','Structure')
m=Mesh(); m.box((0,0,.5),ONE,'White')
a.one('Scale100',m,tr((0,2,0)),collision='box')
m=Mesh()
m.chamfer((0,0,1.175),(.26,.45,.55),.075,'Steel')
m.cyl((0,0,1.53),.085,.16,'Ochre')
m.ball((0,0,1.66),(.117,.113,.14),'White',24,14)
m.chamfer((.104,0,1.68),(.047,.145,.052),.018,'Float')
for s in both():
    m.rod((0,s*.12,.94),(0,s*.13,.13),.084,'Graphite')
    m.box((.05,s*.13,.08),(.28,.16,.16),'Steel')
    m.rod((0,s*.26,1.38),(.06,s*.29,.8),.064,'Nickel')
a.one('Scale180',m,tr((0,1,0)),.006)
m=Mesh();m.extrude([(0,.12),(.7,.12),(.7,0),(1,.2),(.7,.4),(.7,.28),(0,.28)],0,.04,'Ochre')
a.one('AxisX',m,sockets={'Tip':[1,.2,.02]})
m=Mesh()
m.box((2,0,-.089),(4.,3.2,.174),'Graphite')
for y in both():
    m.box((2,y*1.469,-.287),(4,.133,.362),'Steel')
    m.box((2,y*1.469,-.46),(4,.283,.073),'Alloy')
    m.box((2,y*1.558,.067),(4,.079,.127),'Ochre')
    m.box((2,y*1.227,.006),(4,.081,.007),'White')
    for j in range(4):
        for q in (-.36,.36):
            m.cyl((.5+j+q,y*1.378,.012),.027,.017,'Nickel',8)
        m.box((j+.5,y*1.603,-.163),(.432,.031,.09),'Warm')
        m.box((j+.5,y*1.608,-.173),(.035,.036,.12),'Steel')
    for i in range(4):
        m.beam((i,y*1.489,-.103),(i+.51,y*1.489,-.396),.079,.087,'Storm')
        m.beam((i+.51,y*1.489,-.396),(i+1,y*1.489,-.103),.079,.087,'Storm')
for x in (.068,1,2,3,3.932): m.box((x,0,-.296),(.107,2.931,.267),'Steel')
for i in range(8):
    m.box((.25+.5*i,0,.003),(.486,2.321,.01),'Lead' if i%2 else 'Graphite')
    for j in range(10):
        m.box((.25+.5*i,-1.011+j*.223,.012),(.276,.03,.007),'Steel',rot(.204*(-1)**i))
a.one('Deck4m',m,tr((0,-2.44,0)),.003,1,collision='complex',sockets={'Start_A':[0,0,0],'End_B':[4,0,0]})
m=Mesh()
for x in (.069,1.335,2.665,3.931):
    m.box((x,0,.161),(.123,.133,.322),'Graphite')
    m.box((x,0,.618),(.067,.063,.896),'Steel')
    m.box((x,0,1.033),(.085,.083,.112),'Ochre')
    for z in (.121,.212):m.cyl((x,0,z),.022,.159,'Alloy',6,'Y')
m.cyl((2,0,.574),.026,4,'Nickel',12,'X')
m.cyl((2,0,1.113),.041,4,'Ochre',16,'X')
for j in range(3):
    m.cyl((.7+j*1.27,0,1.113),.043,.699,'Graphite',12,'X')
    for s in both(): m.cyl((.7+j*1.27+s*.358,0,1.113),.046,.043,'Alloy',12,'X')
a.one('Rail4m',m,tr((0,-3.916,0)),.004,1,collision='complex',sockets={'Post_A':[0,0,0],'Post_B':[4,0,0]})
a.instance('Rail4m',tr((0,-.964,0)),'Opposite')
m=Mesh()
m.cyl((2,0,0),.146,3.973,'Burnish',24,'X')
for x in (.049,3.951):
    with m.at(tr((x,0,0))@rot(pi/2,'Y')):
        m.ring(ZERO,.143,.224,.098,'Steel',24)
        bolts(m,ZERO,.191,10,.018,.133)
for x in (.38,3.62):
    m.cyl((x,0,0),.157,.224,'Ochre',24,'X')
    m.cyl((x,0,0),.161,.058,'Jet',24,'X')
a.one('Pipe4m',m,tr((0,-4.342,-.178)),.002,1,sockets={'Inlet':[0,0,0],'Outlet':[4,0,0]})
m=Mesh()
for s in both():
    m.box((2,0,s*.228),(4,.331,.044),'Steel')
    m.box((.031 if s<0 else 3.969,0,0),(.062,.41,.501),'Graphite')
    for y in both():
        for z in both():
            m.cyl((.033 if s<0 else 3.967,.121*y,.162*z),.024,.109,'Nickel',6,'X')
m.box((2,0,0),(3.94,.061,.421),'Alloy')
for x in (.12,1,2,3,3.88):m.box((x,0,0),(.043,.29,.414),'Steel')
a.one('Girder4m',m,tr((0,-2.448,-.628)),.004,1,collision='box',sockets={'A':[0,0,0],'B':[4,0,0]})
a.finish()
save_palette()

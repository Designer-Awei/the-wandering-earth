"""ORB-08. Safety reel, articulated coupling and independent test instrument."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from orbwork import *
def lead(m,points,r,c,ferrule):
    # Clamped cubic Bezier links. The braid has two helical filaments around a soft core.
    chain=[]
    for k in range(0,len(points)-3,3):
        a,b,c0,d=map(V,points[k:k+4])
        for i in range(33):
            t=i/33.
            chain.append(a*(1-t)**3+3.*b*t*(1-t)**2+3.*c0*t*t*(1-t)+d*t**3)
    chain.append(d)
    for j,(p,q) in enumerate(zip(chain,chain[1:])):
        m.rod(p,q,r,c,10)
        if j%2==0:
            v=(q-p)*.121;m.rod(p-v,p+v,1.021*r,ferrule,10)
    for s in both():
        strand=[]
        for j,q in enumerate(chain):
            z=(chain[min(len(chain)-1,j+1)]-chain[max(j-1,0)]).normalized()
            x=V((0.,0.,1.)).cross(z).normalized()
            y=z.cross(x).normalized()
            ang=j*.61+pi*s*.5
            strand.append(q+.973*r*(x*cos(ang)+y*sin(ang)))
        for p,q in zip(strand,strand[1:]):m.rod(p,q,r*.157,ferrule,5)
def clasp(m):
    m.ring((0,0,.061),.049,.065,.031,'Heatpipe',72,.383,pi*1.608)
    m.rod((-.002,-.056,.061),(.211,-.045,.061),.016,'Heatpipe')
    m.rod((.04,.041,.061),(.199,.04,.061),.011,'Binder')
    m.rod((.057,.041,.061),(.123,.04,.061),.018,'Baffle')
    m.rod((.211,-.045,.061),(.266,.031,.061),.017,'FrostWhite')
    m.rod((.198,.04,.061),(.267,.03,.061),.016,'Heatpipe')
    for i in range(8):
        m.rod((.059+i*.008,.041,.061),(.061+i*.008,.041,.061),.0188,'Invar',21)
    for x,y in ((.04,.041),(.21,-.045)):
        m.cyl((x,y,.061),.021,.043,'Tungsten',12)
        m.cyl((x,y,.083),.012,.007,'Heatpipe',6)
def gear():
    a=Asset('ORB-08','Machinery','Tether')
    m=Mesh()
    with m.at(tf((1.188,1.68,1.7))):
        clasp(m)
    m.rod((1.444,1.708,1.761),(1.541,1.712,1.768),.031,'Tungsten',28)
    m.cyl((1.546,1.712,1.769),.041,.063,'Binder',28,'X')
    lead(m,[(1.542,1.713,1.769),(2.177,1.71,1.774),(2.11,1.652,1.091),(2.379,1.592,.889),(3.123,1.423,.353),(4.439,1.878,.617),(5.062,2.42,.369),(5.271,2.613,.286),(5.247,2.734,.52),(5.381,2.738,.539)],.016,'FrostWhite','Copper')
    # Reel fixed to the underside of the service upright, with wound tape visible in the slot.
    with m.at(tf((5.312,2.878,.518),ry=-.18,rz=.11)):
        m.cyl(ZERO,.191,.261,'Tungsten',32,'Y')
        for j in range(19):m.cyl((0,-.127+j*.014,0),.173+.016*sin(.131*j),.012,'Flax',28,'Y')
        for s in both():
            m.cyl((0,.142*s,0),.217,.023,'Binder',32,'Y')
            m.cyl((0,.169*s,0),.133,.056,'FrostWhite',24,'Y')
            for t in angles(6):
                m.cyl((.106*cos(t),.192*s,.106*sin(t)),.016,.021,'Tungsten',8,'Y')
    a.one('Reel',m,sockets={'Clip':[1.188,1.826,1.761],'PayOut':[5.312,2.878,.518]})
    m=Mesh()
    lead(m,[(1.452,-1.68,1.731),(1.699,-1.85,1.762),(1.677,-1.717,1.361),(1.962,-1.647,1.321),(2.08,-1.616,1.302),(2.264,-1.557,1.339),(2.286,-1.431,1.277)],.008,'Binder','Baffle')
    with m.at(tf((1.188,-1.68,1.822),rx=pi)):
        clasp(m)
    m.rod((1.444,-1.708,1.761),(1.505,-1.71,1.74),.018,'Tungsten',12)
    a.one('Lanyard',m,sockets={'Latch':[1.188,-1.826,1.761],'LooseEnd':[2.286,-1.431,1.277]})
    m=Mesh()
    m.chamfer((.046,0,-.083),(.142,.073,.219),.016,'Tungsten')
    m.chamfer((.046,0,-.207),(.149,.086,.051),.019,'Binder')
    m.box((.044,.038,-.087),(.117,.019,.137),'Invar')
    m.box((.045,.051,-.056),(.103,.011,.061),'Baffle')
    screen(m,5,(.044,.058,-.056),(-.099,0,0),(0,0,.049))
    for x in (-.01,.052,.091):
        m.cyl((x,.056,-.122),.011,.023,'Heatpipe',12,'Y')
        m.cyl((x,.069,-.122),.006,.011,'Binder',12,'Y')
    m.box((.083,.054,-.147),(.024,.013,.005),'Green')
    m.cyl((.067,0,.073),.023,.112,'Invar',24)
    m.cyl((.067,0,.159),.014,.103,'Baffle',16)
    m.cyl((.067,0,.218),.011,.032,'Heatpipe',16)
    m.torus((.004,0,0),.029,.005,'FrostWhite',16,6)
    a.one('Meter',m,tf((2.286,-1.431,1.277),.511,-.612,.973),.001,1,sockets={'SafetyEye':[0,0,0]},movable=True)
    a.finish(((2.96,.66,1.21),4.43))
if __name__=='__main__':
    gear();save_palette()

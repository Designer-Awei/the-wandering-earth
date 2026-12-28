"""LFT-04 | N6 inspection unit. Body origin is a mechanical docking datum."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flightkit import *
POS=(1.451,-1.183,2.39)
DOCK=(1.451,-1.417,.831)
def frame(a):
    m=Mesh()
    cap(m,ZERO,(.714,1.282,.758),'Petrol',.169)
    cap(m,(-.288,0,0),(.241,1.278,.689),'Etched',.147)
    cap(m,(-.413,0,0),(.109,1.166,.632),'Recess',.143)
    cap(m,(-.462,0,-.024),(.063,1.13,.524),'Iron',.119)
    for s in both():
        turbine(m,s)
        fascia(m,s)
        for i in both():strut(m,s,i)
        for x in (-.264,.264):
            m.cyl((x,.491*s,-.411),.061,.148,'Petrol',16)
            m.cyl((x,.491*s,-.479),.069,.041,'Satin',16)
            m.cyl((x,.491*s,-.542),.048,.107,'Titan',16)
            m.cyl((x,.491*s,-.599),.039,.022,'Safety',16)
        m.cyl((-.061,s*.311,.371),.097,.126,'Recess',24)
        m.cyl((-.061,s*.311,.439),.084,.063,'FlightMetal',24)
        m.cyl((-.061,s*.311,.48),.066,.037,'Iron',28)
        m.cyl((-.061,s*.311,.502),.055,.012,'Inconel',24)
        sockethead(m,(-.061,s*.311,.513),.026,'Iron','Z')
        # Electronics service loops under the mounting rail.
        cable(m,[(.32,.442*s,-.141),(.517,.481*s,-.189),(.56,.361*s,.103),(.486,.23*s,.168),(.296,.21*s,.166)],.024,'Rubber')
        cap(m,(.348,.236*s,.017),(.172,.381,.531),'Slate',.084)
        for j in range(7):m.box((.446,.236*s,.019+(j-3)*.056),(.053,.328,.023),'Petrol')
        cable(m,[(.175,.61*s,.311),(.212,.662*s,.541),(-.051,.582*s,.588),(-.209,.533*s,.461)],.021,'Carmine' if s==1 else 'Soot')
    for i in range(13):m.box((-.099,.043*(i-6),.392),(.354,.022,.051),'Titan' if i%2 else 'Iron')
    forward(m)
    # Origin -> cradle floor contact is -61 cm.
    sockets={'GrabBar':[-.628,0,.292],'Grip_L':[-.628,.247,.292],'Grip_R':[-.628,-.247,.292],
             'Foot':[0,0,-.61],'Umbilical':[.362,.46,-.162]}
    a.one('N6',m,tr(POS),.00156,2,sockets=sockets,collision='box',movable=True)
    m=Mesh()
    objective(m)
    a.one('Sensor',m,tr((-.511,.083,-.018)),.001,1,parent='N6',movable=True)
    m=Mesh()
    # A torn pigtail. The plug hangs free and follows the unit as it is retrieved.
    pts=[(.362,.46,-.162),(.541,.517,-.161),(.628,.632,-.367),(.602,.81,-.639),(.586,1.24,-.814),(.519,1.525,-.773),(.451,1.653,-.901)]
    cable(m,pts,.022,'Rubber',steps=13,repeat=9)
    cable(m,[(x-.02,y+.036,z-.017) for x,y,z in pts],.011,'Carmine',steps=13)
    with m.at(tf(pts[-1],.617,-.234)):
        m.cyl((0,0,-.048),.048,.136,'Etched',16)
        m.cyl((0,0,-.083),.053,.063,'Safety',16)
        m.cyl((0,0,-.154),.044,.051,'Petrol',16)
        for t in angles(5):m.cyl(circle(.019,t,-.191),.004,.033,'Brass',8)
    m.v=[tuple(V(p)-V(pts[0])) for p in m.v]
    a.one('Plug',m,tr(pts[0]),parent='N6',movable=True)
def cradle(a):
    m=Mesh()
    m.chamfer((0,0,.091),(1.711,2.687,.172),.213,'Recess')
    m.chamfer((0,0,.173),(1.584,2.574,.064),.19,'Etched')
    m.chamfer((0,0,.207),(1.291,1.688,.017),.114,'Petrol')
    berth(m)
    a.one('Cradle',m,tr((DOCK[0],DOCK[1],0)),.004,1,sockets={'Slot_01':[0,0,DOCK[2]],'Connector':[.242,1.696,.463]},collision='complex')
    m=Mesh()
    cleat(m)
    a.part('Latch',m,.005,1)
    for s in both():a.instance('Latch',tf((DOCK[0],DOCK[1]+s*1.325,.398),rz=0 if s>0 else pi),f'Shoe_{s}',movable=True)
def robot():
    a=Asset('LFT-04','Machinery','Inspection')
    palette('Diagnostic','ff230b',0,.2,7,shader='Diagnostic',scalar={'Secured':1.})
    palette('OpticalGlass','334955',.146,.148,.0,opacity=.27)
    frame(a);cradle(a);a.finish(((1.3,-.55,1.137),4.229))
if __name__=='__main__':
    robot();save_palette()

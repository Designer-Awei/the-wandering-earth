"""Machined dashboard, auxiliary compass, loom clamps and demister hardware. ICE-02."""
from surface import *
def binnacle(a):
    m=Mesh()
    for s in both():
        y=s*1.04
        with m.at(tr((.106,0.,0.))):
            # Ventilation slots and wire conduit on the glare shield.
            m.chamfer((9.794,y,4.414),(.134,1.137,.027),.024,'Rubber')
            for i in range(34):
                m.box((9.793,y+(i-16.5)*.032,4.434),(.103,.017,.016),'Mill',rot(.149))
            for d in both():
                m.cyl((9.639,y+.549*d,4.435),.014,.011,'Jet',12)
                m.box((9.639,y+.549*d,4.441),(.019,.003,.003),'Nickel')
                m.chamfer((9.578,y+.616*d,4.332),(.23,.054,.178),.018,'Steel')
                m.box((9.447,y+.607*d,4.361),(.041,.109,.049),'Seal')
                m.cyl((9.427,y+.629*d,4.357),.011,.012,'Tin',12,'X')
            m.box((9.536,y,4.369),(.049,1.141,.021),'Mill')
            # Recessed rubber seals around tilted displays, screws, labels and dimmer.
            for j in both():
                with m.at(tf((9.493,y+j*.29,4.197),ry=-.151)):
                    for d in both():
                        m.box((0,.266*d,0),(.021,.014,.284),'Lead')
                        m.box((.006,0,.137*d),(.016,.54,.012),'Lead')
                        for r in both():m.cyl((-.011,.255*d,.13*r),.0068,.006,'Nickel',8,'X')
                    m.cyl((-.006,.265*j,-.111),.009,.006,'Honey',10,'X')
                    for k in range(8):
                        m.cyl((-.012,-.22+.061*k,-.142),.008,.011,'Mill' if k!=3 else 'Brass',12,'X')
            for j in range(11):
                p=(9.488,y+.051*(j-5),4.065)
                m.cyl(p,.017,.019,'Lead',16,'X')
                m.cyl((9.473,p[1],p[2]),.011,.019,'Jet' if j not in (2,7) else 'Ochre',12,'X')
        # Recessed demister between dash and windshield, angled spun-metal hood.
        m.chamfer((10.088,y,4.118),(.496,1.961,.129),.032,'Sill')
        for j in range(3):
            m.chamfer((10.033,y+(j-1)*.617,4.184),(.159,.551,.047),.031,'Graphite')
            for ix in range(8):
                m.box((10.04,y+(j-1)*.617+.061*(ix-3.5),4.208),(.15,.019,.025),'Steel',rot(.22))
        for j in range(3):
            x=9.934+j*.026
            hardline(m,[(x,.217*s,4.143),(x,.323*s,4.277),(x,.386*s,4.29),(x,.659*s,4.264),(x,.801*s,4.188)],.011,'Rubber' if j!=1 else 'Burnish','Mill',8)
        # Pillar bolts, seals and screen-heating rails.
        for y0 in (.077,2.312):
            for i in range(12):
                ratio=i/11.
                x=10.462-.424*ratio
                y1=s*(y0-(.087*ratio if y0>1. else 0))
                z=4.152+1.37*ratio
                m.cyl((x,y1,z),.014,.063,'Nickel',8,'X')
                m.cyl((x-.035,y1,z),.009,.018,'Lead',6,'X')
            m.rod((10.479,s*y0,4.135),(10.027,s*(y0-(.097 if y0>1. else 0.)),5.593),.023,'Rubber')
        # Switch panel mounted in the gap beside the centre console.
        with m.at(tf((9.843,s*.245,4.387),ry=-.223,rz=-s*.394)):
            m.chamfer(ZERO,(.249,.403,.298),.049,'Seal')
            m.box((-.127,0,0),(.023,.387,.283),'Mill')
            for i in range(4):
                for j in range(2):
                    yc=.083*(i-1.5); zc=.075*j-.089
                    m.cyl((-.143,yc,zc),.026,.012,'Nickel',10,'X')
                    m.cyl((-.151,yc,zc),.019,.022,'Jet',12,'X')
                    m.rod((-.156,yc,zc),(-.182,yc,zc+(.022 if (j+i)%3 else -.022)),.007,'Alloy',8)
                    m.cyl((-.146,yc,zc+.034),.005,.009,'Warm' if i==2 else 'Jet',8,'X')
            atlas(m,26,(-.143,0,.084),(0,-.133,0),(0,0,.067),'Stencil')
            for k in both():
                m.box((-.145,k*.136,.086),(.026,.073,.031),'Lead')
                m.box((-.162,k*.136,.086),(.014,.044,.009),'Marker' if k==1 else 'Warm')
    # Magnetic compass and dash body. The left half of the gate remains visible.
    with m.at(tf((9.792,1.527,4.509),ry=-.21,rz=-.2)):
        m.cyl((.019,0,-.102),.067,.068,'Jet',32)
        m.cyl((0,0,-.081),.043,.102,'Steel',24)
        m.cyl(ZERO,.108,.152,'Jet',48,'X')
        m.cyl((-.074,0,0),.096,.041,'Rubber',48,'X')
        m.cyl((-.096,0,0),.087,.014,'Sill',48,'X')
        m.cyl((-.106,0,0),.079,.01,'Tar',48,'X')
        m.cyl((-.119,0,0),.012,.02,'Steel',16,'X')
        m.box((-.118,.011,.014),(.004,.006,.106),'Ochre',rot(-.62,'X'))
        for i,t in enumerate(angles(48)):
            with m.at(rot(t,'X')):
                m.box((-.113,.068,0),(.002,.018 if i%4==0 else .007,.0027),'Warm' if i%12==0 else 'White')
    # Radio cord at the outside edge of the front window.
    p0=(9.971,2.164,5.46)
    for i in range(84):
        angle=i*7*tau/84
        p=(9.986+.028*cos(angle),2.163+.024*sin(angle),5.46-i*.0046)
        m.rod(p0,p,.0057,'Rubber',6)
        p0=p
    m.rod(p0,(9.98,2.17,5.014),.011,'Jet')
    with m.at(tf((9.977,2.161,4.951),rx=.113,rz=.39)):
        m.chamfer(ZERO,(.073,.082,.146),.017,'Jet')
        for k in range(9):m.box((-.038,0,-.014+.008*k),(.006,.059,.004),'Steel')
        m.box((-.042,0,-.049),(.012,.041,.01),'Oxide')
        m.box((-.008,-.042,0),(.034,.017,.071),'Rubber')
    # Anti-glare thermal strips fixed to the bottom edge.
    for d in both():
        for i in range(3):
            z=4.264+i*.026
            m.rod((10.501-.008*i,.107*d,z),(10.501-.008*i,2.316*d,z),.0017,'Lead',6)
    a.one('Auxiliaries',m,bevel=.0015,segments=2,parent='CabFrame',movable=True)
def wheel(m):
    with m.at(rot(pi/2,'Y')):
        for a in angles(6,pi/6):
            m.cyl(circle(.059,a,-.043),.0057,.008,'Nickel',8)
            m.cyl(circle(.059,a,-.047),.0028,.005,'Jet',6)
        m.ring((0,0,-.044),.072,.079,.005,'Lead')
        m.cyl((0,0,-.047),.043,.011,'Rubber',36)
        for a in (pi/2,-pi/2,0.):
            with m.at(rot(a)):
                m.box((.115,0,-.026),(.063,.044,.014),'Lead')
                for k in range(2):
                    m.cyl((.104+.027*k,0,-.036),.011,.007,'Seal',16)
                    m.box((.104+.027*k,0,-.041),(.011,.002,.002),'White')
        # Stitched leather seam at the inner rim.
        for a in angles(122):
            with m.at(rot(a)):m.box((.218,0,-.014),(.007,.0028,.0022),'Sill',rot(.46))
    atlas(m,1,(-.054,0,0),(0,-.071,0),(0,0,.0355),'Stencil')
def monitor(a):
    palette('RearSight','7c91ac',.0,.19,shader='Blindspot',scalar={'Gain':1.28})
    m=Mesh()
    with m.at(tf((9.991,.311,4.682),rz=-.592,ry=.064)):
        m.chamfer((.015,0.,.0),(.096,.409,.263),.021,'Jet')
        m.box((-.032,0.,.002),(.022,.378,.218),'Lead')
        m.box((-.042,0.,.003),(.006,.347,.198),'Tar')
        m.card((-.0457,0.,.003),(0.,-.327,0.),(0.,0.,.184),'RearSight')
        # Hinged edge guards and the rubber lip of the glare hood.
        m.box((-.061,0.,.117),(.112,.398,.014),'Graphite',rot(-.037,'Y'))
        m.box((-.119,0.,.115),(.009,.399,.018),'Rubber')
        for d in both():
            m.box((-.048,.194*d,.027),(.061,.012,.181),'Seal')
            m.box((.031,d*.174,-.062),(.047,.041,.112),'Steel')
            m.cyl((.032,d*.206,-.088),.027,.042,'Nickel',24,'Y')
            for z in (-.105,.11):
                m.cyl((-.046,d*.182,z),.006,.014,'Nickel',12,'X')
                m.cyl((-.054,d*.182,z),.003,.003,'Jet',6,'X')
        for k in range(5):
            y=.044-.036*k
            m.box((-.041,y,-.118),(.014,.028,.014),'Steel')
            m.box((-.048,y,-.117),(.003,.012,.002),'White')
        m.cyl((-.041,.142,-.117),.005,.018,'Green',16,'X')
        m.cyl((-.046,-.152,-.117),.019,.024,'Graphite',24,'X')
        m.cyl((-.058,-.152,-.117),.016,.007,'Seal',24,'X')
        m.box((-.062,-.146,-.109),(.003,.003,.007),'White',rot(-.61,'X'))
        m.box((.052,0.,-.157),(.069,.074,.207),'Steel')
        m.box((.04,0.,-.236),(.14,.211,.022),'Lead')
        m.cyl((.051,0.,-.15),.039,.106,'Seal',28,'Y')
        for s in both():m.cyl((.051,.056*s,-.15),.017,.009,'Nickel',6,'Y')
        hardline(m,[(.047,.121,-.08),(.056,.121,-.167),(.04,.079,-.211),(.022,.07,-.266)],.009,'Rubber','Jet',8)
    # Right sill optical shoe. Positive X is inside the housing.
    with m.at(frame((-6.416,-3.322,2.887),(-2.217,-.486,-1.493))):
        m.cyl((-.089,0.,0.),.079,.133,'Steel',24,'X')
        m.cyl((-.037,0.,0.),.068,.05,'Seal',28,'X')
        m.cyl((-.016,0.,0.),.048,.019,'Smoke',28,'X')
        m.box((-.118,-.049,.039),(.143,.169,.081),'Jet')
    m.beam((-6.271,-3.284,2.957),(-6.271,-3.076,3.059),.106,.091,'Lead')
    a.one('RearDisplay',m,bevel=.0017,parent='CabFrame',movable=True,sockets={'SideCam':(-6.416,-3.322,2.887)})

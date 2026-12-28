"""Layered glazing rebates, window instruments and overhead supply lockers."""
from passengerkit import *

def window_ring(m,x,y,z,w,h,r,path,n=7):
    # Continuous rolled sheet metal profile around each radiused pressure frame.
    # Insets reference the clear opening so the lips never meet the centre pane.
    verts=[];faces=[];colors=[];smooth=[]
    count=(n+1)*4
    for plane,inset,c in path:
        for j in range(4):
            u=(w*.5-r)*(1 if j in (0,3) else -1)
            v=(h*.5-r)*(1 if j<2 else -1)
            for k in range(n+1):
                a=pi/2*(j+k/n)
                verts.append((x+plane,y+u+(r+inset)*cos(a),z+v+(r+inset)*sin(a)))
    for j,(_,_,c) in enumerate(path):
        a=j*count;b=(j+1)%len(path)*count
        for k in range(count):
            t=(k+1)%count
            faces.append((a+k,a+t,b+t,b+k))
            colors.append(c)
            smooth.append(k%(n+1)!=n)
    m.add(verts,faces,colors,smooth=smooth)

def porthole(m,y,z,w,h,hero=False):
    x=2.548
    r=.237 if hero else .197
    # Counterbore, dark gasket, bevel, replaceable trim, bolster and outer cover.
    path=[(.243,.025,'Baffle'),(.149,.018,'UpholsterySide'),(.121,-.016,'CapSeal'),(.098,-.017,'Baffle'),
          (.092,-.006,'Etched'),(.069,.0,'Satin'),(.057,.003,'Inconel'),(.029,.003,'UpholsterySide'),
          (.021,-.008,'CapSeal'),(.003,-.012,'Satin'),(-.021,-.009,'Etched'),(-.036,.004,'Baffle'),
          (-.039,.022,'NickelScrew'),(-.051,.026,'FlightMetal'),(-.062,.038,'Satin'),(-.065,.078,'Baffle'),
          (-.06,.084,'Petrol'),(-.043,.091,'CapSeal'),(-.049,.1,'RailWhite'),(-.086,.137,'Drywall'),
          (-.089,.168,'Petrol'),(-.063,.191,'Iron'),(.238,.191,'Iron')]
    window_ring(m,x,y,z,w,h,r,path)
    for sign in both():
        for axis in (0,1):
            length=(h if axis else w)*.5
            edge=(w if axis else h)*.5
            k=int((length-r+.044)/(.117 if hero else .145))
            for i in range(-k,k+1):
                a=(length-r)*i/k
                b=sign*(edge+.055)
                v=y+(b if axis else a);t=z+(a if axis else b)
                sockethead(m,(x-.07,v,t),.0091 if hero else .0079,'NickelScrew')
                if i in (-k,0,k) and hero:
                    m.box((x-.069,v+.086*sign*axis,t+.086*sign*(1-axis)),(.021,.019+axis*.013,.034-axis*.016),'GripPaint')
        for side in both():
            yc=y+(w*.5-r)*sign
            zc=z+(h*.5-r)*side
            for j in range(3):
                a=(j+1)*pi/8
                sockethead(m,(x-.071,yc+sign*(r+.054)*cos(a),zc+side*(r+.054)*sin(a)),.0097,'Inconel')
            # No straight rectangular cuts at the corners.
            m.box((x+.037,y+sign*(w*.5+.048),z+side*(h*.5+.06)),(.351,.201,.199),'Petrol')
        v=y+sign*(w*.5+.176)
        m.box((2.51,v,z),(.232,.118,h+.197),'Iron')
        m.box((2.374,v,z),(.039,.09,h-.203),'Etched')
        for dz in (-.459,.016,.497):
            cap(m,(2.339,v,z+dz),(.112,.11,.132),'Baffle',.016)
            m.cyl((2.285,v,z+dz),.029,.027,'NickelScrew',16,'X')
            sockethead(m,(2.264,v,z+dz),.013,'Satin')
        if hero:
            for j in (0,1,2):
                q=.0171*j*sign
                pts=[(2.438,v+q,z-.493),(2.344,v+q,z-.349),(2.303,v+q+.059*sign,z-.193),
                     (2.308,v+q+.068*sign,z+.119),(2.317,v+q+.059*sign,z+.261),(2.438,v+q,z+.326)]
                cable(m,pts,.0073,'TrimRed' if j==1 else 'CapSeal','Inconel',5,9,12)
    bottom=z-h*.5;top=z+h*.5
    cap(m,(2.473,y,top+.229),(.309,w+.183,.174),'Satin',.026)
    cap(m,(2.313,y,top+.231),(.109,w+.137,.101),'Petrol',.014)
    m.box((2.212,y,top+.128),(.152,w-.146,.049),'Baffle')
    # Metal sun filter rolled into its drum.
    m.cyl((2.24,y,top+.169),.056,w-.247,'Baffle',20,'Y')
    m.cyl((2.21,y,top+.19),.047,w-.263,'Drywall',24,'Y')
    m.box((2.432,y,bottom-.123),(.398,w+.241,.133),'Iron')
    m.box((2.231,y,bottom-.094),(.132,w-.201,.088),'FlightMetal')
    for s in both():
        y1=y+s*(w*.5-.209)
        cap(m,(2.29,y1,bottom-.083),(.18,.23,.163),'Petrol',.021)
        m.box((2.191,y1,bottom-.061),(.043,.193,.069),'Etched')
        for d in both():sockethead(m,(2.169,y1+d*.076,bottom-.061),.0091)
        m.box((2.165,y1,bottom-.06),(.016,.117,.029),'CapSeal')
        for j in (-1,0,1):m.box((2.154,y1+.026*j,bottom-.057),(.011,.006,.018),'BoardLed' if j<0 else 'Inconel')
    if hero:
        # Pressure tubing and corner clamp tabs at eye distance.
        y1=y+.745
        m.box((2.353,y1,bottom-.039),(.156,.147,.246),'Iron')
        cap(m,(2.221,y1,bottom-.016),(.143,.102,.126),'GripPaint',.017)
        m.cyl((2.144,y1,bottom-.011),.032,.024,'FlightMetal',16,'X')
        sockethead(m,(2.126,y1,bottom-.011),.014)
        m.box((2.185,y+.41,bottom-.109),(.111,.364,.113),'Baffle')
        decal(m,26,(2.128,y+.41,bottom-.108),.34)
        for j in range(21):
            q=y+.417+.012*(j-10)
            m.box((2.413,q,bottom-.023),(.021,.006,.027 if j%5 else .048),'Inconel')
        for v,c in ((.901,'Satin'),(-.781,'TrimRed')):
            m.box((2.188,y+v,top+.066),(.086,.092,.221),'Petrol')
            m.box((2.13,y+v,top+.053),(.043,.074,.149),c)
            m.cyl((2.104,y+v,top-.016),.018,.016,'NickelScrew',12,'X')

def lockers(a):
    # Curved lower valance of the second pressure deck. Only the frame is
    # load-bearing. The removable service panels are individually fastened.
    m=Mesh()
    for y in (-4.481,-3.304,-2.127,-.95,.227,1.404,2.581,3.758,4.935):
        cap(m,(2.524,y,3.62),(.447,1.182,2.449),'Primer',.043)
        cap(m,(2.303,y,3.647),(.26,1.166,2.337),'Iron',.051)
        cap(m,(2.148,y,3.124),(.216,1.127,.996),'Drywall',.048)
        for k in range(9):
            m.box((2.031,y,2.749+.088*k),(.064,.914,.041),'Petrol')
            m.box((1.99,y,2.783+.088*k),(.052,.967,.021),'Etched',rot(.461,'Y'))
        cap(m,(2.044,y,4.079),(.239,1.094,.739),'Baffle',.08)
        m.box((1.911,y,4.201),(.053,.814,.167),'RailWhite')
        for j in range(8):m.box((1.874,y+.09*(j-3.5),4.2),(.037,.007,.143),'Slate')
        # Sloping lower bin outside the passenger head clearance.
        m.beam((2.114,y,2.567),(1.35,y,2.963),1.128,.225,'Satin',pi/2)
        m.chamfer((1.482,y,3.216),(.974,1.155,.734),.063,'Iron')
        cap(m,(.957,y,3.239),(.141,1.082,.567),'RailWhite',.043)
        cap(m,(.874,y,3.228),(.068,.967,.459),'Drywall',.021)
        m.box((.822,y,3.109),(.058,.378,.094),'Petrol')
        m.cyl((.79,y,3.138),.021,.326,'Etched',12,'Y')
        for d in both():
            for h in (-.148,.148):
                sockethead(m,(.832,y+.447*d,3.229+h),.013,'Inconel')
        m.box((1.258,y,2.826),(.526,1.053,.081),'Petrol')
        m.box((1.219,y,2.766),(.373,.987,.067),'Baffle')
        m.box((1.163,y,2.723),(.151,.814,.033),'CabinLed')
        for k in range(6):m.box((1.166,y+.131*(k-2.5),2.689),(.179,.009,.043),'Satin')
        decal(m,14,(.831,y-.131,3.306),.406)
    for z,r,mat in ((3.681,.054,'Inconel'),(3.819,.073,'Baffle'),(3.948,.041,'GripPaint')):
        m.cyl((1.074,.04,z),r,10.532,mat,18,'Y')
        for j in range(21):m.cyl((1.074,.04+(j-10)*.482,z),r+.011,.038,'Satin',16,'Y')
    a.one('SupplyBins',m,bevel=.004,segments=1)

def wall(a):
    m=Mesh()
    lights=[(-4.17,1.19),(-2.371,1.504),(.123,2.278),(2.538,1.513),(4.349,1.129)]
    for i,(y,w) in enumerate(lights):
        porthole(m,y,1.572,w,1.546 if i==2 else 1.372,i==2)
        if i>0:
            start=lights[i-1][0]+lights[i-1][1]*.5+.117
            end=y-w*.5-.117
            mid=(start+end)*.5
            m.box((2.54,mid,1.554),(.367,end-start,2.137),'Petrol')
            cap(m,(2.343,mid,1.623),(.083,max(.076,end-start-.103),1.911),'Drywall',.031)
            for d in both():m.box((2.284,mid,1.638+d*.619),(.116,.042,.283),'Baffle')
        m.box((2.604,y,.697),(.321,w+.19,.179),'Iron')
        m.box((2.626,y,2.437),(.25,w+.209,.234),'Satin')
    a.one('WindowGasket',m,bevel=.0019,segments=1,collision='complex')
    lockers(a)

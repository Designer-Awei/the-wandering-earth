"""A first-person pressure garment. Cuffs pivot from the elbows onto the two pulls.
All soft pieces use curved seam profiles. Coordinates relative to seat trunnion.
"""
from passengerkit import *

def tailoring(m,pts,material,seed=1.,n=28,samples=5,grain=.002,seams=()):
    """Curve fitted elliptical section with wrapped bellows and longitudinal seams."""
    path=spline([p[:3] for p in pts],samples)
    width=spline([(p[3],p[4],0.) for p in pts],samples)
    v=[];f=[];st=[[] for _ in seams];a=None
    for i,(p,dim) in enumerate(zip(path,width)):
        t=i/(len(path)-1)
        ax=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        if a is None:a=V(X) if abs(ax.x)<.77 else V(Y)
        b=ax.cross(a).normalized();a=b.cross(ax).normalized()
        def wrap(ang,off=0.):
            twist=t*36.19+seed*3.1*sin(ang)+seed*1.873*cos(ang*2.)+t
            loose=(.37*sin(ang*7.-t*3.701)+.46*sin(ang*4.+t*1.653)+.41*cos(ang*5.+i*.172))
            fold=sin(twist)*.67-.73*max(0.,cos(twist*1.394+1.694))**5
            pull=exp(-((t-.71)/.293)**2)+.51*exp(-((t-.23)/.166)**2)
            fold+=pull*(.47*sin(t*65.67+sin(ang*2.31)*3.6)-.64*max(0.,cos(t*52.+7.1*cos(ang)))**6)
            u=off+grain*(fold+.666*loose)
            return p+(dim.x+u)*a*signed(cos(ang),.887)+(dim.y+u)*b*signed(sin(ang),.887)
        for j,al in enumerate(seams):st[j].append(wrap(al,.00061))
        for al in angles(n):v.append(wrap(al))
        if i:
            for j in range(n):
                k=(j+1)%n
                f.append(((i-1)*n+j,(i-1)*n+k,i*n+k,i*n+j))
    f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
    m.add(v,f,material,smooth=True)
    for j,line in enumerate(st):
        m.tube(line,.00138,'SuitTape' if j%2==0 else 'SuitGrey',6)
        for p,q in zip(line[:-1],line[1:]):
            if (p-q).length>.0001:
                m.rod(p.lerp(q,.04),p.lerp(q,.78),.00151,'Backpad' if j%2 else 'SuitGrey',5)

def garments():
    m=Mesh()
    cushion(m,(0.,-.064,.076),(.211,.122,.116),'SuitGrey',.65,45,18,.003)
    # A gusset receding towards the chair. The zipper follows the surface, and the
    # fabric ends under the narrower twin shoulder tapes, clear of the thigh seam.
    with m.at(tf((0.,-.123,.209),rx=-.051)):
        cushion(m,(0.,.065,-.037),(.149,.183,.066),'SuitGrey',.57,48,27,.0036)
        cushion(m,(0.,.036,.025),(.037,.162,.041),'StrapDark',.58,40,18,.0018)
        for s in both():
            cushion(m,(s*.083,.044,.003),(.058,.153,.065),'SuitShell',.59,46,22,.0042)
            strip(m,[(s*.128,.165,.023),(s*.113,.098,.072),(s*.094,.015,.079),(s*.065,-.097,.064),
                      (s*.032,-.19,.032)],X,.048,.006,'StrapDark','Backpad')
            with m.at(tf((s*.098,.031,.083),rx=.047,rz=-s*.192)):
                m.box((0.,0.,0.),(.064,.051,.012),'Baffle')
                for d in both():
                    m.box((0.,d*.021,.007),(.061,.007,.009),'Inconel')
                    m.box((d*.028,0.,.011),(.005,.041,.012),'FlightMetal')
                    stitch(m,(d*.019,-.017,.014),(d*.019,.017,.014),'Twine',.00073,7)
                m.box((0.,0.,.009),(.045,.036,.008),'HarnessBand')
                m.box((.0,.0,.014),(.032,.027,.003),'StrapDark')
                m.box((0.,-.012,.018),(.032,.004,.002),'Twine')
            strip(m,[(s*.019,.161,.059),(s*.019,.098,.073),(s*.017,.01,.074),(s*.016,-.071,.062),(s*.014,-.109,.048)],X,.0042,.0026,'Backpad',None)
        for j in range(41):
            y=.0056*(j-17)
            z=.068-.022*abs((y-.018)/.142)**3
            m.box((.0027*(-1)**j,y,z),(.012,.004,.006),'Inconel')
        m.chamfer((0.,-.075,.066),(.021,.034,.013),.004,'Satin')
        m.ring((0.,-.054,.078),.008,.012,.006,'NickelScrew',21)
        m.box((0.,-.037,.075),(.014,.024,.006),'GripPaint')
    # Shaped legs. The fabric gathers at the shin guards, the soles stay on the fixed footboard.
    for s in both():
        x=.123*s
        tailoring(m,[(x*.81,.013,.132,.087,.072),(x*.89,-.091,.142,.113,.099),
                     (x*.94,-.208,.122,.106,.092),(x,-.272,.118,.111,.107),
                     (x,-.306,.118,.092,.092),(x*1.021,-.346,.122,.097,.095),
                     (x*1.094,-.417,.128,.096,.093),(x*1.147,-.46,.123,.089,.087),
                     (x*1.196,-.508,.114,.091,.085),(x*1.23,-.55,.101,.071,.064)],
                     'SuitShell',1.14+.386*s,52,7,.0069,(-.016,1.282,2.14,3.13))
        # Woven compression bands with ladder-locks and edge piping.
        for j,y in enumerate((-.214,-.338)):
            with m.at(tf((x*(.97 if j==0 else 1.074),y,.117),ry=.037*s,rz=-.048*s)):
                rr=.115 if not j else .109
                for dy,r,h,c in ((0.,rr,.045,'SuitTape'),(0.,rr+.0011,.036,'StrapDark'),(.018,rr+.002,.004,'Backpad'),(-.018,rr+.002,.004,'Backpad')):
                    m.cyl((0.,dy,0.),r,h,c,36,'Y')
                with m.at(tf((.038*s,0.,rr*.976),ry=.357*s)):
                    m.box((0.,0.,0.),(.065,.049,.01),'CapSeal')
                    m.box((0.,0.,.006),(.054,.039,.008),'FlightMetal')
                    m.box((0.,0.,.011),(.04,.031,.006),'SuitTape')
                    m.cyl((0.,0.,.015),.0034,.042,'NickelScrew',9,'Y')
        with m.at(tf((x*1.17,-.491,.122),rx=.157,ry=.054*s)):
            cushion(m,(0.,0.,.06),(.101,.106,.051),'SuitGrey',.52,32,12,.0024)
            cushion(m,(0.,-.006,.093),(.087,.101,.028),'SuitTape',.5,34,14,.0027)
            cushion(m,(0.,-.006,.114),(.076,.079,.022),'Backpad',.61,36,12,.001)
            for j in (-1,0,1):
                m.chamfer((0.,-.031*j,.14-abs(j)*.002),(.091,.011,.007),.004,'SuitTape')
                m.chamfer((0.,-.031*j,.144-abs(j)*.002),(.076,.005,.002),.002,'StrapDark')
            for t in (-1.,1.):
                for i in range(7):
                    m.chamfer((.051*t,-.033+.011*i,.134),(.014,.006,.004),.001,'SuitTape')
                m.box((.052*t,-.011,.135),(.004,.033,.006),'SuitTape')
            for k in both():
                stitch(m,(.055*k,-.049,.133),(.055*k,.043,.133),'Twine',.00071,18)
            for d in both():
                for k in both():sockethead(m,(d*.064,k*.067,.119),.0052,'Inconel','Z')
            m.box((.072*s,-.021,.088),(.034,.123,.026),'SuitOrange',rot(.393*s,'Y'))
        # A zipped instrument pocket on one thigh, a woven ID tag on the other.
        with m.at(tf((s*.19,-.286,.163),rx=.13,ry=s*.665,rz=-s*.086)):
            cushion(m,(0.,0.,.04),(.064,.098,.022),'SuitGrey',.441,30,16,.0021)
            cushion(m,(0.,.007,.057),(.068,.083,.014),'SuitShell' if s<0 else 'SuitOrange',.45,32,14,.0013)
            if s<0:
                m.box((0.,-.019,.07),(.11,.067,.009),'SuitTape')
                with m.at(tf((0.,-.02,.076),rz=-pi*.5)):decal(m,30,ZERO,.099,'Z',1,.049)
            else:
                m.box((0.,.041,.072),(.119,.017,.008),'SuitTape')
                for i in range(21):m.box((.0048*(i-10),.041,.078),(.0023,.009,.004),'Inconel')
                m.box((-.043,.041,.083),(.017,.026,.011),'Baffle')
                m.ring((-.043,.024,.084),.0064,.0098,.0038,'Inconel',18)
            for d in both():
                stitch(m,(-.058,.077*d,.07),(.058,.077*d,.07),'Twine',.00083,21)
        x=.148*s
        tailoring(m,[(x,-.501,.119,.077,.083),(x,-.534,.099,.089,.087),(x,-.551,.037,.083,.076),
                    (x,-.555,-.084,.071,.064),(x,-.576,-.128,.068,.063),
                    (x,-.586,-.173,.077,.065),(x,-.593,-.225,.058,.053)],'SuitGrey',1.071+.32*s,28,5,.005,(.046,2.978))
        for j in range(5):
            z=-.079-.016*j
            m.cyl((x,-.575-.005*j,z),.077-.0018*j,.011,'UpholsterySide',26)
        with m.at(tf((x,-.662,-.27),rx=-.197)):
            cushion(m,(0.,0.,-.046),(.094,.168,.024),'CapSeal',.46,26,14,.0014)
            cushion(m,(0.,-.021,.001),(.084,.145,.057),'SuitTape',.48,28,12,.002)
            cushion(m,(0.,.063,.041),(.079,.073,.1),'StrapDark',.55,26,14,.002)
            cushion(m,(0.,-.127,.017),(.082,.059,.051),'CapSeal',.5,24,12,.001)
            for j in range(4):
                m.box((0.,-.096+.031*j,.063+.0081*j),(.146,.016,.01),'UpholsterySide',rot(.238,'X'))
            m.box((0.,-.071,.075),(.178,.041,.026),'GripPaint')
            m.box((0.,-.071,.093),(.116,.037,.014),'Baffle')
            for d in both():
                m.beam((d*.103,-.096,-.087),(d*.087,-.071,.084),.021,.036,'Inconel')
    return m

def webbing():
    m=Mesh()
    # Local +X runs from the outboard inertia reel to the grip. Only this
    # run changes exposed length, a fixed metal tongue never stretches.
    m.box((.125,0.,0.),(.25,.069,.006),'StrapDark')
    m.box((.125,0.,.0032),(.25,.053,.0046),'HarnessBand')
    for d in both():
        m.box((.125,d*.0259,.0059),(.25,.003,.0016),'Twine')
        stitch(m,(.006,d*.029,.004),(.244,d*.029,.004),'Backpad',.00081,57)
    for i in range(29):m.box((.014+.0078*i,0.,.0056),(.0015,.041,.0014),'GripPaint')
    return m

def tongue(s):
    m=Mesh()
    # Both tabs come together, opposed. Inboard male tongue goes inside
    # the slotted receiver, the red rotary disk remains on top.
    for d in both():
        m.box((s*.032,d*.042,.002),(.102,.011,.016),'Inconel')
        sockethead(m,(s*.035,d*.043,.011),.0043,'NickelScrew','Z')
    m.cyl((s*.074,0.,0.),.009,.103,'NickelScrew',18,'Y')
    m.cyl((s*.045,0.,0.),.006,.087,'FlightMetal',14,'Y')
    m.box((s*.069,.0,.007),(.043,.066,.012),'HarnessBand')
    for d in both():m.box((s*.069,.029*d,.014),(.04,.004,.004),'StrapDark')
    if s==1:
        m.chamfer((.01,0.,0.),(.059,.091,.033),.009,'CapSeal')
        m.chamfer((.011,0.,.012),(.047,.077,.021),.006,'Satin')
        m.box((-.043,0.,.0),(.074,.056,.009),'NickelScrew')
        m.box((-.058,0.,.005),(.019,.023,.002),'CapSeal')
        for j in range(6):m.box((.012,(j-2.5)*.011,.023),(.031,.004,.004),'FlightMetal')
    else:
        m.chamfer(ZERO,(.113,.107,.049),.018,'Baffle')
        m.chamfer((0.,0.,.019),(.107,.1,.03),.016,'Inconel')
        m.ring((.004,0.,.036),.032,.045,.016,'NickelScrew',42)
        m.cyl((.004,0.,.041),.036,.022,'CapSeal',40)
        m.cyl((.004,0.,.051),.031,.016,'LockRed',42)
        for i in both():m.box((.004,.012*i,.06),(.043,.006,.003),'TrimRed')
        with m.at(tf((.004,0.,.0601),rz=-pi*.5)):decal(m,20,ZERO,.049,'Z')
        for k in both():
            for j in both():sockethead(m,(.043*j,.039*k,.038),.005,'Petrol','Z')
        m.box((.058,0.,-.001),(.007,.069,.018),'CapSeal')
    return m

def occupant(a):
    def add(name,m,p=(0.,0.,0.),pose=None,parent='Seat_07A'):
        a.one(name,m,pose if pose is not None else tr(p),.00091,1,movable=True,parent=parent,zone='Rider',collide=False)
    add('FlightSuit',garments(),SEAT,parent=None)
    m=Mesh()
    for s in both():
        x=.276*s
        m.chamfer((x,-.265,.201),(.047,.112,.119),.013,'Baffle')
        m.cyl((x,-.27,.248),.018,.107,'Inconel',14,'Y')
        for y in (-.317,-.223):m.cyl((x,y,.248),.024,.013,'CapSeal',12,'Y')
        strip(m,[(x,-.275,.249),(x,-.231,.177),(x,-.101,.152),(x,.052,.12)],X,.057,.005,'StrapDark','UpholsterySide')
    add('InertiaReel',m)
    a.part('LapTape',webbing(),.00042,1)
    for s,sig in ((1,'L'),(-1,'R')):
        add('Latch'+sig,tongue(s),(s*.191,-.344,.258))
        add('Glove'+sig,glove(s),(s*.319,-.226,.318))
        add('Arm'+sig,elbow(s),pose=tf((s*.313,.015,.346),rz=-pi*.5))
        a.instance('LapTape',tf((s*.276,-.27,.249),rz=pi if s>0 else 0.),label='Tape'+sig,parent='Seat_07A',movable=True,zone='Rider',collide=False)
    m=Mesh()
    m.chamfer(ZERO,(.046,.018,.006),.004,'Baffle')
    for i in range(4):m.box(((i-1.5)*.009,0.,.004),(.006,.011,.003),'SafetyLed')
    add('Confirmed',m,(-.035,-.269,.274))

def elbow(s):
    m=Mesh()
    # Local +X is the shoulder-to-wrist axis of the sleeve.
    tailoring(m,[(-.041,.0,0.,.066,.063),(0.,0.,0.,.081,.078),(.034,0.,.006,.092,.081),
                 (.081,.0,.004,.079,.076),(.13,0.,0.,.082,.071),(.151,0.,0.,.068,.067),
                 (.165,0.,0.,.074,.071),(.185,0.,0.,.062,.062),(.233,0.,0.,.057,.056),(.267,0.,0.,.048,.049)],
                 'SuitShell',1.02+s*.27,48,7,.0057,(-.757,.781,1.928))
    for x,r,h,c in ((.04,.1,.035,'SuitGrey'),(.061,.091,.013,'SuitOrange'),(.167,.077,.022,'SuitTape'),
                     (.191,.074,.022,'StrapDark'),(.216,.068,.032,'Iron'),(.215,.069,.017,'RailWhite'),
                     (.233,.066,.014,'NickelScrew'),(.249,.061,.017,'CapSeal'),(.258,.058,.007,'GripPaint')):
        m.cyl((x,0.,0.),r,h,c,38,'X')
    # Separate reinforced folds and the channel where the lock ring seats.
    for x,r,h,c in ((.018,.099,.004,'SuitTape'),(.032,.101,.003,'Backpad'),(.053,.101,.004,'SuitTape'),
                  (.065,.094,.004,'Twine'),(.156,.079,.004,'StrapDark'),(.171,.079,.003,'Twine'),
                  (.182,.076,.003,'SuitOrange'),(.199,.074,.003,'Backpad'),(.228,.071,.0021,'CapSeal'),
                  (.24,.067,.003,'NickelScrew'),(.252,.062,.003,'Iron')):
        m.cyl((x,0.,0.),r,h,c,58,'X')
    for i in range(41):
        with m.at(rot(tau*i/41.,'X')):
            m.box((.225,0.,.071),(.026,.0054,.0026),'Iron' if i%5 else 'Inconel')
            for x,r in ((.024,.101),(.049,.101),(.192,.074)):
                m.rod((x,-.0041,r),(x,.0038,r),.000914,'Twine',5)
    for i in range(11):
        al=tau*i/11
        with m.at(rot(al,'X')):
            m.box((.207,0.,.068),(.041,.011,.006),'Baffle')
            sockethead(m,(.211,0.,.072),.0036,'Inconel','Z')
    if s<0:
        with m.at(tf((.109,.013,.077),ry=.04,rx=-.183)):
            cushion(m,(0.,0.,-.005),(.047,.039,.011),'SuitTape',.46,24,12,.00091)
            cushion(m,(-.001,0.,.002),(.042,.034,.008),'StrapDark',.427,22,12,.00083)
            for j in both():
                stitch(m,(-.033,.028*j,.009),(.032,.028*j,.009),'Twine',.00072,14)
            decal(m,21,(.0,.0,.011),.066,'Z',1,.026)
            m.box((-.028,.0,.011),(.004,.036,.002),'TrimRed')
    if s>0:
        with m.at(tf((.128,0.,.07),rx=.215)):
            m.chamfer(ZERO,(.114,.107,.025),.014,'Baffle')
            m.chamfer((0.,0.,.014),(.092,.094,.016),.009,'Inconel')
            m.chamfer((0.,0.,.021),(.086,.088,.011),.009,'CapSeal')
            decal(m,29,(.003,0.,.028),.081,'Z',1,.041,True)
            for i in range(3):m.box((-.031,.02*(i-1),.027),(.007,.012,.004),'BoardLed' if i else 'Etched')
    return m

def glove(s):
    """Thumb crosses the inner edge. Four fingers curl under the tab."""
    m=Mesh()
    with m.at(tf((0.,0.,0.),rz=-s*.576)):
        # At the wrist the flexible expansion pleats overlap the cuff.
        for k in range(7):m.cyl((0.,-.007*k,.0),.053-k*.0012,.0052,'UpholsterySide',20,'Y')
        cushion(m,(0.,-.052,-.016),(.057,.064,.036),'PalmHide',.61,32,16,.0019)
        cushion(m,(0.,-.061,.002),(.052,.057,.027),'SuitGrey',.54,36,16,.0012)
        with m.at(tf((0.,-.069,.024),rx=.126)):
            cushion(m,ZERO,(.046,.036,.008),'SuitTape',.43,28,12,.0006)
            for sign in both():
                m.tube([(-.029,.032*sign,.007),(-.042,.017*sign,.006),(-.043,-.013*sign,.004),
                        (-.037,-.028*sign,.003)],.0014,'HarnessBand',7)
                m.rod((.029,.032*sign,.007),(.041,.016*sign,.006),.00147,'SuitGrey',8)
                m.cyl((.035*sign,.021,.008),.0026,.0028,'Iron',10)
            for j in range(4):
                y=.012*(j-1.49)
                m.chamfer((0.,y,.009),(.069-abs(j-1)*.004,.009,.005),.003,'UpholsterySide')
                m.chamfer((0.,y,.012),(.054,.005,.002),.002,'Backpad')
                for i in range(11):
                    m.box((.0046*(i-5),y,.013),(.00089,.0046,.0014),'SuitTape')
            for k in both():stitch(m,(.039*k,-.022,.008),(.039*k,.021,.008),'Twine',.00071,12)
            stitch(m,(-.031,.027,.008),(.031,.027,.008),'Twine',.00067,14)
        lengths=(.086,.098,.091,.073)
        for i,L in enumerate(lengths):
            x=s*(i-1.5)*.025
            y=-.084+abs(i-1)*.005
            r=.0138 if i!=3 else .0126
            pts=[(x,y,-.011,r*1.13,r*1.16),(x,y-.022,-.012,r*1.12,r),
                 (x-s*.002,y-.44*L,-.021,r,r*.95),
                 (x-s*.004,y-.591*L,-.04,r*.92,r*.91),
                 (x-s*.006,y-.64*L,-.061,r*.91,r*.91),
                 (x-s*.006,y-.52*L,-.076,r*.88,r*.87),
                 (x-s*.006,y-.39*L,-.079,r*.72,r*.69)]
            tailoring(m,pts,'UpholsterySide',1.+i*.29,16,4,.00087)
            p,q,r0=[V(k[:3]) for k in pts[1:4]]
            m.rod(p,q,.0139,'SuitTape',14)
            m.rod(q.lerp(r0,.19),q.lerp(r0,.73),.013,'PalmHide',16)
            cushion(m,(x,y-.012,.004),(.0126,.014,.008),'SuitGrey',.57,16,8,.0005)
            cushion(m,pts[-1][:3],(.009,.012,.009),'UpholsterySide',.7,14,8,.0005)
            m.cyl((x,y-.027,-.01),.014,.0034,'Backpad',14,'Y')
        pts=[(-s*.032,-.025,-.027,.024,.023),(-s*.052,-.046,-.032,.021,.021),
             (-s*.066,-.071,-.04,.017,.018),(-s*.063,-.094,-.053,.016,.015),
             (-s*.051,-.104,-.064,.015,.014),(-s*.04,-.113,-.07,.012,.012)]
        tailoring(m,pts,'PalmHide',.87,20,4,.0007)
        m.ball(pts[-1][:3],(.013,.015,.013),'UpholsterySide',16,9)
        m.rod(pts[2][:3],pts[3][:3],.0174,'SuitTape',18)
    return m

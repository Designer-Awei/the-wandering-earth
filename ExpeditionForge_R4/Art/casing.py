"""Visual-only kit for the suit. All objects are closed graphic volumes or decals in the game scene."""
from hardkit import *
def seal(m,p,k='PSA',w=3.32,h=1.65,d=1):
    m.plaque(p,(w*d,0.,0.),(0.,0.,h),k,'PS_Ink')
def head(m,p,a,r=.264,outer='coal',ink='black'):
    m.cyl(p,a,r*1.33,.033,outer,18)
    m.cyl(p,a,r,.071,'steel',16)
    m.cyl(p,a,r*.55,.093,ink,6)
def sink(m,x,y,z,r,d=1):head(m,(x,y,z),'y',r)
def panel(m,x,y,z,l,h,d,k,bevel=.141):
    m.box((x,y,z),(l,d,h),k,bevel,s=3)
def bezier(m,data,r,k,n=10,bins=12):
    a,b,c,d=[C(v)for v in data]
    path=[a*(1.-t)**3+b*(3*t*(1.-t)**2)+c*(3.*(1.-t)*t*t)+d*(t*t*t)for t in (i/bins for i in range(bins+1))]
    m.tube(path,r,k,n)
def arcbox(m,c,x,y,z,span,h,bend,r,k='steel',a='y'):
    pts=[]
    for cx,cz,theta in [(span*.5-bend,h*.5-bend,0.),(-span*.5+bend,h*.5-bend,90.),(-span*.5+bend,-h*.5+bend,180.),(span*.5-bend,-h*.5+bend,270.)]:
        for t in range(7):
            u=cx+bend*cos(rad(theta+15.*t));v=cz+bend*sin(rad(theta+15.*t))
            pts.append((x+u,y,z+v)if a=='y'else(x,y+u,z+v))
    m.tube(pts,r,k,12,True)
def pillow(m):
    # Folded cover with a longitudinal seam and irregular, biased compression creases. UVs follow the fabric.
    start=3.31;end=42.16;scale=3.04;cols=309;ring=82
    x,a=np.mgrid[0:cols+1,0:ring];t=x/cols;A=a*tau/ring
    rng=np.random.default_rng(7017)
    r=scale+.079*np.sin(4.9*t+2*A)+.055*np.sin(11.5*t+4*A)+.051*np.cos(18.3*t-3*A)
    r+=.038*np.cos(54.*t+8*A)+.025*np.sin(7*A-8.1*t)
    def gauss(t,u,b):return np.exp(-((t-u)/b)**2)
    for i in range(43):
        start0=rng.uniform(.042,.966)
        mid=rng.uniform(0,tau)
        op=rng.uniform(-.041,.042)
        g=t-start0+np.sin(A-mid)*op+.005*np.sin(A*4.+i*2.7+t*15.8)
        mask=(.15+.85*np.maximum(0.,np.cos(A-mid))**.7)*(.917+.136*np.sin(start0*14.+.4))
        stretch=rng.uniform(.005,.016)
        r+=mask*(-rng.uniform(.27,.58)*gauss(g,.0,stretch)+.218*gauss(g,stretch*1.79,stretch*1.32)+.087*gauss(g,-stretch*1.91,stretch*1.41))
    for j in range(21):
        centre=rng.uniform(.05,.96);omega=rng.uniform(.0,tau)
        curve=centre+rng.uniform(.029,.068)*np.sin(A-omega)+.006*np.cos(4*A+t*11.+centre*25.)
        w=rng.uniform(.0038,.0081);q=(t-curve)/w
        vol=np.maximum(.0,np.cos(A-omega))**2
        r+=vol*(-.318*gauss(q,.0,1.)+.186*gauss(q,-1.886,1.146))
    r=np.clip(r,2.671,3.516)
    for frac in [.019,.032,.948,.967,.987]:
        r+=.089*gauss(t,frac,.0051)
    r+=.093*np.exp(-((np.cos(A)*9.1)**2))*(np.sin(A)<0.)
    r-=.22*(gauss(t,0,.015)+gauss(t,1.,.012))
    xx=start+(end-start)*t+.106*np.sin(3*A+10*t)*np.sin(pi*t)**2
    yy=np.cos(A)*r*(1.+.013*np.sin(7*t))
    zz=15.5+np.sin(A)*r*.934+.067*np.sin(12.*t+.7)
    # Let the lining compress into the metal frame without clipping its lower chamfer.
    bridge=np.clip((27.81-xx)/3.55,0.,1.)*np.clip((xx-7.)/4.6,0.,1.)
    zz+=bridge*np.maximum(0.,12.879+.055*np.sin(43.*t+2*A)-zz)
    v=np.stack((xx,yy,zz),-1)
    du=np.gradient(v,axis=0);dv=np.roll(v,-1,axis=1)-np.roll(v,1,axis=1)
    ns=norm(np.cross(dv,du))
    origin=len(m.points);m.points.extend(v.reshape(-1,3).tolist())
    m.parts+=1
    for u in range(cols):
        for j in range(ring):
            for ids in [[(u,j),(u,j+1),(u+1,j+1)],[(u,j),(u+1,j+1),(u+1,j)]]:
                uv=[(1.-i/cols,1.-k/ring)for i,k in ids]
                m.overrides.append((len(m.tris),uv))
                m.tris.append([origin+i*ring+(k%ring)for i,k in ids])
                m.nos.append([ns[i,k%ring]for i,k in ids]);m.tones.append(swatch('chalk'));m.labels.append(slot('PS_Scrim'))
def grip_skin(m):
    # Moulded two-tone outer sleeve with a rolled lower welt, scalloped heel and a separate palm pad.
    # Geometry is designed around the existing costumed hand, including the original glove flexion.
    angles=72;zs=np.linspace(-8.86,9.32,39)
    verts=[];polys=[]
    for z in zs:
        lumbar=.047+.854*np.exp(-((z+.8)/5.61)**2)+.277*np.exp(-((z+7.31)/1.12)**2)
        scale=1.+.064*max(0.,(abs(z)-7.57)/1.52)
        for a in range(angles):
            ang=a*tau/angles;cs=cos(ang);sn=sin(ang)
            back=max(.0,-cs)**8.5
            wedge=.225*max(cs,0.)**7*max(0.,min(1.,1.-abs((z+.33)/5.)))
            x=cs*(2.005+wedge+back*lumbar)*scale
            y=sn*(2.004+.038*max(sn,0.)*max(.0,-z/9.))*scale
            verts.append((x,y,z))
    base=len(m.points)
    for j in range(len(zs)-1):
        for a in range(angles):
            k=j*angles+a;k1=j*angles+(a+1)%angles
            polys.append((k,k1,k1+angles,k+angles))
    polys.extend([list(reversed(range(angles))),list(range(len(verts)-angles,len(verts)))])
    m.append((.0,.0,.0),verts,polys,'chalk',.079,2,None,True)
    # Textured charcoal underlay on the heel.
    m.prism((0.,0.,0.),[(-2.029,8.42),(-2.44,7.813),(-2.899,2.67),(-3.028,-1.13),(-2.853,-5.47),(-2.779,-8.066),(-2.173,-8.632),(-1.96,-7.7),(-1.94,7.653)],1.92,'grip',.184)
    for j in range(21):
        z=-7.158+.671*j
        x=-2.827-.218*math.exp(-((z+1.)/3.4)**2)+.055*max(.0,z-1.)
        m.box((x,0.,z),(.129,1.337,.258),'char',.052,(0.,0.,0.))
    for d in (-1,1):
        head(m,(-.017,d*2.021,-6.919),'y',.183,'char')
        for z in (-6.155,5.94):
            m.box((-.12,d*2.014,z),(.651,.079,.123),'char',.029)
        for j in range(23):
            for q in range(-3,4):
                x=q*.201+(.069 if j%2 else .0)
                y=(2.008**2-x*x)**.5
                m.cyl((x,d*y,-5.42+j*.478),(x,d*y,0.),.086,.043,'shell',6)
def compact_bow(m):
    b=m.box;pr=m.prism
    # Insulated outside bow with a graphite inlay inset into the ivory shell.
    pr((0,0,0),[(10.97,11.43),(12.04,7.31),(12.862,6.28),(15.264,6.28),(16.78,8.29),(16.78,13.4),(11.,13.4)],4.481,'chalk',.347)
    for d in (-1,1):
        panel(m,14.341,d*2.24,8.639,3.475,2.362,.211,'char',.193)
        for j in range(3):
            panel(m,14.341,d*2.368,7.957+.605*j,2.89,.16,.19,'steel',.057)
        head(m,(15.584,d*2.264,10.913),'y',.215,'coal')
    shape=[(-2.793,-10.48),(-2.51,-9.615),(7.876,-9.615),(9.346,-8.872),(13.31,8.462),(15.75,8.462),(10.571,-9.537),(9.85,-10.271),(8.63,-10.718),(-1.13,-10.792)]
    pr((0,0,0),shape,3.301,'chalk',.224)
    pr((0,0,0),[(1.219,-9.655),(1.88,-9.138),(6.733,-9.225),(8.773,-8.441),(12.47,6.647),(13.607,8.918),(9.47,-9.114),(8.719,-9.76)],2.839,'char',.152)
    b((-1.542,.0,-10.276),(4.637,4.351,1.16),'coal',.329)
    for j in range(5):b((-.341+.632*j,.0,-10.829),(.28,3.011,.219),'grip',.088)
    for d in (-1,1):
        head(m,(8.715,d*1.642,-9.818),'y',.219)
        b((11.142,d*1.647,-3.821),(.162,.124,1.2),'shell',.048,(0,14.6,0))
def cuff(m,side=False):
    b=m.box;c=m.cyl
    # The second object sits along the underside. Its local axis is carried by the palm transform.
    if side:
        c((0,0,0),'z',2.014,17.78,'carbon',44,.19)
        for j in range(19):
            z=-7.761+j*.812
            c((0.,0.,z),'z',2.036,.171,'grip',32,.053)
        for d in (-1,1):
            c((0,0,d*8.557),'z',2.119,.609,'steel',36,.118)
            c((0,0,d*8.99),'z',2.196,.414,'tire',40,.119)
            c((0,0,d*9.396),'z',2.162,.657,'char',36,.15)
            c((0,0,d*9.729),'z',2.103,.177,'steel',36,.043)
            c((0,0,d*9.839),'z',1.854,.19,'coal',28,.031)
            m.band((0.,0.,9.951*d),'z',1.063,1.241,.147,'steel',36)
            c((0,0,d*9.996),'z',.901,.19,'char',24,.039)
            c((0.,0.,d*10.092),'z',.473,.167,'coal',6,.062)
            for a in [22.,112.,202.,292.]:
                x=1.53*cos(rad(a));y=1.53*sin(rad(a))
                c((x,y,d*9.994),'z',.176,.132,'tire',16,.027)
                c((x,y,d*10.077),'z',.091,.068,'steel',6,.013)
            for i in range(12):
                a=i*tau/12.
                b((2.13*cos(a),2.13*sin(a),d*9.391),(.134,.193,.455),'steel',.037,(0,0,30.*i))
        # Subdued end plates, leaving clearance next to the gauntlet seam.
        def settle(z):
            return z if abs(z)<7.58 else math.copysign(7.58+(abs(z)-7.58)*.634,z)
        m.points=[(x,y,settle(z)) for x,y,z in m.points]
        return
    grip_skin(m)
    for z in (-8.133,8.383):c((0,0,z),'z',2.061,.346,'steel',32,.084)
    c((0.,0.,-8.764),'z',2.115,.836,'char',32,.166)
    b((0.,0.,-9.589),(4.67,4.473,1.698),'chalk',.501,s=3)
    b((0.,0.,-10.438),(4.14,4.358,.598),'char',.196,s=3)
    for j in (-1,1):
        head(m,(.22,j*2.27,-9.65),'y',.321,'shell')
        b((-1.29,j*2.225,-9.88),(.241,.20,.617),'grip',.061)
    c((0.,0.,9.616),'z',2.256,2.244,'steel',40,.19)
    b((.02,0.,10.15),(5.64,5.114,2.065),'chalk',.52,s=3)
    if m.name.endswith('Lux'):
        c((0.,0.,-10.834),'z',1.472,.553,'mute',24,.063)
        arcbox(m,None,0.,.0,-11.493,3.523,1.354,.571,.246,'steel','x')
    turn=rotate((0,8.5,0))
    m.points=[tuple(turn@C(p))for p in m.points]
    m.nos=[[tuple(turn@C(n))for n in row]for row in m.nos]
def lug(m,short=False):
    # Short cradle seated on the inside edge of the lower shell.
    b=m.box;c=m.cyl
    m.prism((.0,.99,0.),[(6.85,6.382),(7.72,4.917),(9.08,4.917),(9.483,7.31),(9.63,10.331),(10.982,12.51),(5.116,12.519),(5.023,10.099),(6.71,9.819)],4.608,'chalk',.419)
    c((8.684,.721,6.168),(.966,-.226,-.11),2.247,1.552,'steel',32,.177)
    c((9.055,.631,6.119),(.966,-.226,-.11),2.368,.467,'char',32,.086)
    for d in (-1,1):
        head(m,(8.505,.99+2.321*d,8.123),'y',.253,'char')
        b((8.109,1.015+2.335*d,9.267),(1.55,.192,.487),'char',.088)
        b((8.238,1.039+2.454*d,9.262),(.819,.113,.233),'PS_Flux',.044)
def core(m):
    # Dark inspection pod. The outside changes highlight width at the interrupted edge steps.
    c=m.cyl;t=m.band;b=m.box
    x=-14.57;y=-3.96;z=3.57
    def ring(d,r,w,k,n=48,edge=.095):c((x,y+d,z),'y',r,w,k,n,edge)
    ring(.0,5.69,4.03,'grip',56,.30)
    for d in (-1,1):
        ring(d*1.79,5.96,.69,'coal',52,.135)
        ring(d*2.045,5.61,.386,'char',54,.053)
        ring(d*2.217,5.154,.191,'mute')
        ring(d*2.305,4.411,.166,'tire')
        ring(d*2.39,1.829,.126,'char')
        ring(d*2.51,.641,.16,'coal',12)
        t((x,y+d*2.444,z),'y',3.87,3.994,.142,'coal',52,.035)
        for j in range(7):
            a=j*tau/7+.44
            head(m,(x+4.72*cos(a),y+2.343*d,z+4.72*sin(a)),'y',.152,'char')
    for j in range(28):
        ang=tau*j/28
        b((x+5.745*cos(ang),y-.954,z+5.745*sin(ang)),(.59,1.481,.823),'char'if j%7 else'grip',.118,(0,-math.degrees(ang),0.))
    t((x,y+.761,z),'y',5.53,5.83,.377,'coal',56,.075)
    b((-14.36,-2.274,9.441),(6.24,4.77,2.24),'tire',.42)
    b((-14.49,-2.683,9.26),(4.01,4.44,.95),'steel',.21)
    b((-13.23,-5.075,8.99),(2.11,.60,.74),'warning',.105)

def white_body(m):
    b=m.box;c=m.cyl;t=m.band;pr=m.prism
    # Asymmetric ceramic cheeks with a recessed service window, heavy dark end pad and a blue trim tab.
    pr((0,0,0),[(-26.1,10.15),(-21.48,10.15),(-19.05,9.61),(5.12,9.61),(5.93,11.89),(3.73,16.91),(-23.76,18.75),(-26.1,17.7)],5.62,'char',.44)
    pr((0,0,0),[(-23.26,10.67),(-18.06,10.29),(-15.9,9.51),(-4.65,9.51),(-2.91,10.28),(2.7,10.28),(4.27,12.38),(4.23,16.676),(3.3,18.22),(1.98,18.87),(-22.26,18.87),(-23.26,18.04)],6.47,'chalk',.643)
    # Broad secondary channel, recessed lower edge and separately rolled black pad.
    pr((0,0,0),[(-22.76,9.4),(-18.8,8.61),(-17.1,9.71),(-8.76,9.71),(-7.28,8.83),(3.81,9.10),(5.15,12.06),(4.18,12.92),(-23.,12.92)],5.89,'shell',.34)
    pr((0,0,0),[(-27.55,10.25),(-26.55,9.22),(-23.12,9.22),(-22.61,10.49),(-22.61,18.93),(-26.56,18.93),(-27.55,17.76)],6.93,'coal',.573)
    b((-26.92,0.,14.065),(1.69,6.72,8.572),'tire',.613,s=4)
    for z in [10.87,11.71,12.55,13.39,14.23,15.07,15.91,16.75,17.59]:
        b((-27.761,0.,z),(.39,5.17,.55),'grip',.166,s=3)
    for d in (-1,1):
        def ps(x,z,l,h,dep,k,w0,edge=.084):panel(m,x,d*w0,z,l,h,dep,k,edge)
        ps(-24.968,13.36,3.51,3.26,.37,'black',3.39,.178)
        arcbox(m,None,-24.971,d*3.644,13.26,2.911,2.057,.571,.167,'steel')
        ps(-24.94,11.56,3.5,.72,.59,'char',3.5,.238)
        head(m,(-25.71,3.494*d,17.02),'y',.316)
        ps(-9.44,12.32,25.79,.17,.28,'char',3.212,.062)
        ps(-9.44,11.46,25.85,1.54,.31,'chalk',3.217,.118)
        ps(-10.11,15.37,14.65,3.699,.92,'chalk',3.154,.451)
        ps(-10.18,15.392,12.263,2.36,.38,'shell',3.506,.181)
        ps(-10.183,15.403,11.793,1.863,.31,'coal',3.585,.149)
        ps(-10.247,15.46,9.978,.834,.127,'mute',3.705,.058)
        for x in (-15.335,-4.975):
            c((x,d*3.765,15.431),'y',.826,.188,'coal',36,.085)
            head(m,(x,d*3.896,15.43),'y',.339)
        ps(-6.89,15.202,2.5,1.611,.537,'blue',3.85,.169)
        ps(-7.617,15.296,.551,1.304,.54,'tealtrim',3.89,.13)
        ps(-6.497,15.292,.812,.638,.51,'coal',3.932,.096)
        seal(m,(-10.851,3.257*d,17.888),'PSA',3.124,1.309,d)
        seal(m,(-4.87,d*3.394,11.397),'Alert',2.578,1.16,d)
        seal(m,(-15.227,d*3.394,11.424),'serial',3.02,1.246,d)
        for i in range(5):
            b((-19.598+i*.353,d*3.245,14.939),(.19,.196,1.07),'tire',.063,(0.,-16.,0.))
        for x,z,size in [(-21.68,17.56,.227),(-21.633,11.523,.303),(-17.87,13.3,.271),(-8.251,11.493,.207),(-2.63,11.42,.247),(-1.436,17.454,.254),(.618,13.047,.228)]:
            head(m,(x,d*(3.383 if z<12. else 3.252),z),'y',size,'grip')
        for x in (-18.018,-4.9):
            b((x,d*2.787,18.463),(.73,.61,.514),'shell',.13,(26.*d,21.,0.))
        b((-21.456,d*2.47,18.240),(.34,.691,1.11),'shell',.083,(24.*d,0.,0.))
    b((-9.051,0.,18.928),(6.797,1.237,.337),'tire',.15)
    b((-7.92,0.,19.059),(5.56,.941,.34),'char',.166)
    b((-8.01,0.,19.656),(5.18,.899,.636),'blue',.21,(0.,8.6,0.))
    b((-10.38,0.,19.991),(.927,1.013,.51),'teal',.17,(0.,13.,0.))
    b((-15.304,.0,18.858),(3.69,4.653,.092),'shell',.044)
    m.plaque((-15.304,.0,18.913),(0,3.98,0.),(1.96,0,0),'origin','PS_Ink')
    for x in (-21.97,-18.19,-3.22):
        for d in (-1,1):head(m,(x,d*1.73,18.903),'z',.225,'shell')
def gantry(m):
    # A recessed, open view aperture and a narrow auxiliary meter on the bezel.
    # Segmented neoprene guard, oxide lip, unpainted edges and recessed service caps.
    b,c,t,s=m.box,m.cyl,m.band,m.span
    for x in (-.44,17.69):
        b((x,0.,18.86),(3.1,4.54,1.63),'steel',.296,s=4)
        b((x,0.,19.55),(2.88,4.91,.72),'tire',.217)
        for d in (-1,1):
            s((x,d*1.77,19.3),(x+.41,d*1.96,21.37),1.18,1.44,'char',.17)
            head(m,(x+.22,2.382*d,20.366),'y',.337)
    b((8.63,0.,21.031),(21.435,4.73,1.481),'coal',.261,s=4)
    b((8.71,0.,21.674),(21.92,4.956,.71),'char',.215)
    for i in range(16):
        b((-.97+1.29*i,0.,22.058),(.768,4.551,.394),'steel',.103,s=3)
    for d in (-1,1):
        b((9.1,2.36*d,21.136),(15.05,.332,.65),'steel',.119)
        b((9.11,2.523*d,21.105),(13.113,.101,.291),'black',.047)
        for x in (3.31,9.11,15.31):head(m,(x,2.657*d,21.106),'y',.19)
    centre=27.63; qx=1.507
    b((1.273,0.,22.623),(7.186,7.03,1.285),'steel',.327,s=4)
    b((1.361,0.,23.446),(6.71,6.593,1.372),'coal',.36,s=4)
    b((1.641,0.,23.931),(5.869,5.197,.849),'tire',.226,s=3)
    for x,ir,outer,w,k,n,e in [(1.507,3.212,3.911,5.631,'coal',88,.132),(-1.333,3.165,3.912,.451,'steel',88,.072),
      (-1.631,3.253,3.784,.316,'tire',88,.061),(-1.821,3.339,3.748,.107,'char',88,.029),(-1.874,3.371,3.435,.067,'steel',96,.021),
      (-1.898,3.523,3.597,.063,'carbon',96,.018),(-.932,3.094,3.261,.568,'black',84,.041),(-.601,3.094,3.236,.082,'edge',84,.019),
      (.575,3.148,3.25,.131,'char',88,.037),(3.385,3.193,3.343,1.377,'black',88,.061),
      (4.326,3.211,3.968,.472,'steel',88,.079),(4.641,3.315,3.922,.322,'tire',88,.043)]:
        t((x,0.,centre),'x',ir,outer,w,k,n,e)
    for j in range(36):
        a=(j+1.5)*tau/36.;y=sin(a);z=cos(a)
        if z<-.719:continue
        b((2.916,3.881*y,centre+3.881*z),(.917,.393,.167),'char',.059,(-a*180./pi,0,0))
    for j in range(4):
        a=pi*(.216+j*.5);y=sin(a);z=cos(a)
        head(m,(-1.909,3.635*y,centre+3.635*z),'x',.087)
    for d in (-1,1):
        b((1.291,3.259*d,23.512),(5.855,.874,2.001),'char',.284,s=4)
        s((1.583,d*3.307,23.73),(1.719,d*3.655,26.39),1.12,2.21,'steel',.228)
        b((2.11,d*3.743,26.326),(3.516,1.164,2.151),'coal',.33,s=4)
        for y,rad0,depth,k,n in [(3.823,1.354,.99,'steel',44),(4.351,1.287,.395,'tire',32),(4.583,1.048,.296,'char',34),(4.753,.841,.219,'edge',44),(4.892,.813,.221,'black',36)]:
            c((1.934,d*y,26.513),'y',rad0,depth,k,n,.063)
        head(m,(1.934,5.038*d,26.513),'y',.415)
        head(m,(-1.566,d*3.251,23.416),'x',.244)
        b((-1.826,d*2.847,25.127),(.111,.241,.284),'steel',.034,(23.*d,0.,0.))
        # Short fiducials lie on the inside edge, leaving the central image entirely open.
        b((.51,3.12*d,centre),(.771,.191,.213),'teal',.046)
        b((-.058,3.101*d,centre),(.177,.216,.083),'aqua',.024)
        c((-.19,d*2.324,22.212),'x',.214,1.04,'grip',22,.036)
    b((-2.509,.0,22.63),(1.181,6.561,1.961),'char',.297,s=3)
    b((-3.161,0.,22.617),(.288,6.039,1.517),'tire',.122,s=3)
    b((-3.298,0.,22.597),(.163,5.743,1.164),'black',.075,s=3)
    m.plaque((-3.396,-.432,22.569),(0.,4.093,0.),(0.,0.,.421),None,'PS_Meter')
    for j in range(8):b((-3.418,-2.139+j*.439,23.004),(.046,.06,.117),'edge',.017)
    c((-3.389,2.16,22.58),'x',.408,.113,'coal',28,.041)
    c((-3.459,2.16,22.58),'x',.21,.093,'PS_Flux',28,.021)
    # A protected electronics pod and a braided red jumper sit low on the side.
    for d in (-1,1):
        b((1.06,3.274*d,21.27),(5.865,1.4,2.03),'char',.36,s=3)
        b((.911,d*3.96,21.281),(4.594,.372,1.674),'steel',.117)
        b((.862,d*4.146,21.283),(3.571,.143,1.131),'coal',.067)
        for x in (-1.148,2.878):head(m,(x,d*4.213,21.265),'y',.13)
        seal(m,(.866,d*4.242,21.269),'PSA',2.766,1.051,d)
        bezier(m,[(3.13,d*3.593,21.347),(6.27,d*5.156,20.914),(3.472,d*4.039,18.173),(6.642,d*2.946,16.129)],.149,'ruby' if d==-1 else 'coal',14,28)
        c((3.363,d*3.562,21.305),'x',.355,.874,'black',20,.09)
def fore(m):
    c=m.cyl;b=m.box;pr=m.prism;t=m.band
    c((23.212,0.,15.5),'x',2.19,40.654,'smoke',40,.136)
    pillow(m)
    c((2.483,0.,15.5),'x',3.328,2.77,'steel',48,.194)
    c((3.714,0.,15.5),'x',3.34,.755,'char',48,.098)
    c((3.939,0.,15.5),'x',3.39,.307,'coal',52,.06)
    # Smooth graphite floating cap and a fine luminous rim.
    c((44.788,0.,15.5),'x',2.636,5.923,'steel',56,.16)
    c((42.498,0.,15.5),'x',2.68,1.026,'char',44,.143)
    c((43.121,0.,15.5),'x',2.657,.20,'copper',40,.041)
    c((47.572,0.,15.5),'x',2.64,.483,'smoke',48,.041)
    c((47.822,0.,15.5),'x',2.119,.137,'black',48,.034)
    t((47.884,0.,15.5),'x',1.571,1.694,.143,'smoke',44)
    c((47.889,0.,15.5),'x',1.539,.092,'carbon',44,.028)
    for d in [-1,1]:
        bezier(m,[(2.351,d*3.333,15.332),(14.314,d*5.32,15.749),(29.2,d*4.478,19.147),(36.407,d*2.119,17.178)],.393,'steel',16,35)
        for x,y,z in [(2.43,3.315,15.33),(36.35,2.37,17.184)]:
            c((x,d*y,z),'y',.902,1.614,'coal',32,.138)
            c((x,d*(y+.805),z),'y',.774,.444,'char',28,.08)
            c((x,d*(y+1.001),z),'y',.549,.287,'brass'if x>12 else'steel',12,.063)
            head(m,(x,d*(y+1.218),z),'y',.175)
    b((10.45,.0,18.204),(13.77,1.57,.852),'coal',.172)
    b((10.481,.0,18.573),(8.61,1.477,.399),'steel',.146)
    for i in range(7):b((8.873+i*.428,0.,18.78),(.189,1.466,.167),'char',.065)
    # Lower pressed trim. Keep the space below it open for the articulated gloves.
    pr((0.,0.,0.),[(-1.572,9.91),(10.571,10.08),(14.31,12.671),(24.51,12.671),(26.77,12.264),(26.77,13.54),(3.25,13.54),(-1.39,12.14)],4.661,'char',.272)
    pr((0.,0.,0.),[(-.782,9.54),(10.146,9.613),(11.552,10.682),(13.13,11.588),(11.796,12.318),(1.45,12.318)],5.156,'chalk',.268)
    lug(m)
    pr((0.,0.,0.),[(12.123,12.53),(12.819,11.78),(13.343,11.652),(15.886,12.58),(20.475,12.58),(22.244,12.43),(23.811,12.18),(24.209,13.143),(12.143,13.07)],5.74,'steel',.19)
    for d in [-1,1]:
        panel(m,7.36,d*2.581,10.968,4.917,.921,.235,'shell',.112)
        panel(m,7.36,d*2.681,10.968,3.863,.474,.18,'coal',.058)
        head(m,(4.775,d*2.655,10.744),'y',.253)
        head(m,(10.483,d*2.644,10.849),'y',.227)
        head(m,(13.351,d*2.871,12.292),'y',.313)
        seal(m,(2.161,2.625*d,11.028),'paper',2.706,1.119,d)
    c((33.16,0.,10.733),'x',1.947,8.94,'char',44,.165)
    for x,r,w,k in [(27.873,1.962,1.97,'steel'),(28.85,1.958,.22,'copper'),(29.08,2.086,.453,'grip'),(29.821,2.05,.317,'char')]:c((x,0.,10.733),'x',r,w,k,36,.061)
    for i,r in enumerate((1.945,1.887,1.738,1.491,1.074,.516)):
        c((37.53+.196*i,0.,10.733),'x',r,.269,'steel',36,.055,max(.29,r-(.127+i*.09)))
    b((26.611,0.,11.279),(4.461,4.512,3.489),'steel',.763,s=3)
    for d in (-1,1):
        head(m,(26.32,2.301*d,11.086),'y',.48,'brass')
        seal(m,(33.61,d*1.958,10.76),'scan',3.599,1.371,d)
    # Thin joining arc on the far side, with dark separation from the powder finish.
    bezier(m,[(3.868,2.33,12.41),(6.165,3.033,14.95),(13.439,3.061,10.961),(22.58,1.75,11.85)],.168,'coal',9,20)
def cladding(m,small=False):
    # Cosmetic overlays on the sealed game prop. Separate lip highlights, embossed status keys,
    # ceramic number plates, indexing lines and braided colour runs.
    b=m.box;c=m.cyl
    if small:
        for d in [-1,1]:
            y=d*2.71
            panel(m,.74,y,14.867,7.418,1.778,.497,'chalk',.222)
            panel(m,.735,d*2.987,14.805,5.117,.923,.131,'char',.063)
            for j in range(7):
                x=-1.231+j*.654
                b((x,d*3.083,14.83),(.335,.216,.638),'steel',.081,(0.,-22.,0.))
            b((10.522,2.635*d,13.354),(1.756,.414,3.647),'chalk',.153)
            b((10.541,2.884*d,13.974),(.686,.188,1.828),'mute',.065)
            b((10.541,2.994*d,13.882),(.377,.111,.811),'ruby',.037)
            for x0,z0 in [(-3.575,11.636),(-3.04,15.057),(11.02,12.109)]:
                head(m,(x0,2.951*d,z0),'y',.174)
            panel(m,17.191,d*2.567,16.776,6.622,.491,.612,'edge',.137)
            for z in (11.012,14.147):
                panel(m,7.18,d*2.791,z,5.691,.184,.188,'char',.069)
            b((6.418,d*2.299,16.07),(7.038,.873,1.531),'carbon',.154,(0.,2.,0.))
            b((6.66,d*2.763,16.62),(6.194,.096,.13),'steel',.022)
            for x in [4.132,8.68]:
                head(m,(x,d*2.784,16.019),'y',.171)
        return
    for d in (-1,1):
        # Faceted protective sidewalls; plane cuts are narrow enough to cast their own small shadow.
        def detail(x,y,z,l,h,u,k,r=.067):panel(m,x,d*y,z,l,h,u,k,r)
        outline=[(-22.63,17.567),(-22.63,14.07),(-20.788,12.558),(-17.543,12.558),(-16.367,13.506),(-17.286,14.34),(-18.177,16.881),(-18.948,17.581)]
        m.prism((0.,d*3.223,0.),outline,.414,'chalk',.139)
        detail(-20.121,3.458,15.171,3.01,1.769,.142,'shell')
        for j in range(4):
            b((-21.07+j*.61,d*3.522,15.13),(.31,.161,1.196),'coal',.062,(0.,-21.,0.))
        detail(-16.68,3.329,12.785,5.429,.16,.171,'steel',.039)
        for j in range(6):
            detail(-14.17+.79*j,3.377,10.583,.477,.303,.191,'char',.05)
        for x,z in [(-20.278,13.235),(-19.433,17.043),(-16.046,13.412),(-1.38,13.137),(1.831,16.372)]:
            head(m,(x,d*(3.452 if x<-17 else 3.29),z),'y',.184)
        p=[(-3.8,17.65),(-2.421,17.212),(-2.251,14.28),(-1.458,13.19),(1.857,13.19),(3.419,14.435),(3.37,16.046),(2.294,17.849),(-2.633,18.35)]
        m.prism((0.,d*3.16,0.),p,.455,'chalk',.147)
        detail(.158,3.378,15.887,2.68,1.835,.166,'char',.081)
        detail(.16,3.481,15.913,2.329,1.57,.116,'mute',.046)
        for j in range(6):
            b((-.607+j*.296,d*3.567,15.917),(.119,.144,1.102),'grip',.042,(0.,-23.,0.))
        for x,z in [(-2.863,16.029),(-.11,13.81),(-4.069,13.273),(-16.49,15.371)]:
            head(m,(x,d*3.49,z),'y',.246)
        detail(-7.492,3.759,15.643,.833,.656,.44,'blue',.131)
        for j in range(3):detail(-6.81+j*.319,4.185,15.631,.117,.416,.089,'edge',.031)
        detail(22.916,2.689,12.61,5.022,.578,.176,'char')
        for j in range(4):detail(21.542+j*.716,2.812,12.618,.421,.312,.138,'steel',.042)
        for j in range(7):
            detail(5.246+j*.658,1.76,24.256,.317,.302,.077,'steel',.029)
        for j in range(4 if d<0 else 0):
            m.band((42.736+j*.195,0.,15.5),'x',2.62,2.709,.109,'carbon',48,.028)
        # Glossy orange pigtails and a positive stand-off at each termination.
        if d<0:
            bezier(m,[(-4.236,-2.72,19.22),(-4.33,-4.188,20.911),(-2.124,-4.343,19.861),(-1.863,-3.383,18.069)],.137,'ruby',12,22)
            m.cyl((-1.861,-3.362,18.058),'z',.224,.711,'char',16,.066)
    for x0 in [-21.669,-19.688,-17.841,-3.58]:
        for y0 in [-1.,1.]:
            b((x0,y0*2.247,18.719),(.683,.636,.546),'shell',.091,(0.,-14.,0.))
            head(m,(x0,y0*2.247,18.991),'z',.196)
    for k in range(5):
        x=-27.576+1.101*k
        b((x,.0,18.416),(.347,3.819,.489),'grip',.119)
    # Embossed end of the auxiliary service bay.
    for j in range(8):
        a=j*pi*.25+.1
        c((47.901,2.36*cos(a),15.5+2.36*sin(a)),'x',.132,.075,'char',10,.016)
def lux():
    m=Model('Lux');cuff(m);white_body(m);fore(m);gantry(m);cladding(m)
    # Reduce the rear silhouette around the padded shoulder in the third-person animation.
    pts=np.array(m.points)
    tris=np.asarray(m.tris)
    scale=np.where(pts[:,0]<-4.2,.462,1.)
    pts[:,0]=(pts[:,0]+4.2)*scale-4.2
    ns=np.array(m.nos);ns[:,:,0]/=scale[tris]
    m.points=pts.tolist();m.nos=norm(ns).tolist()
    n=len(m.points);core(m)
    for i in range(n,len(m.points)):
        x,y,z=m.points[i]
        m.points[i]=((x+14.57)*.817-10.42,y*.94-.06,(z-9.75)*.817+9.68)
    m.commit()
def aux():
    m=Model('Cell');cuff(m,True);m.commit()
def ion():
    m=Model('Ion');cuff(m)
    b=m.box;c=m.cyl;t=m.band;pr=m.prism
    # Compact silhouette and actuator display, on the right hand only.
    pr((0,0,0),[(-4.27,10.38),(-2.81,9.411),(.091,9.183),(2.931,9.41),(4.115,10.227),(11.741,10.227),(14.345,12.49),(20.912,12.49),(21.338,15.56),(-3.813,15.56)],5.462,'chalk',.511)
    b((8.081,0.,15.054),(24.231,4.892,2.84),'char',.71,s=4)
    c((7.256,0.,15.408),'x',1.672,23.341,'steel',42,.22)
    for j in range(5):b((2.078+j*1.251,.0,17.026),(.405,1.267,.156),'char',.074)
    c((-4.421,0.,15.27),'x',1.67,1.083,'char',36,.148)
    c((-4.926,0.,15.27),'x',1.547,.281,'coal',36,.084)
    c((-5.061,0.,15.27),'x',1.311,.246,'mute',36,.067)
    c((-5.192,0.,15.27),'x',.841,.071,'steel',28,.03)
    t((-5.281,0.,15.27),'x',.639,.737,.132,'edge',28)
    b((-3.807,.0,12.369),(1.744,5.388,2.671),'shell',.479,s=4)
    b((-4.631,.0,12.466),(.373,4.818,2.149),'coal',.18,s=3)
    m.plaque((-4.83,.0,12.73),(0.,3.501,0.),(0.,0.,.863),'dial','PS_Ink')
    m.plaque((-4.83,.0,11.933),(0.,3.472,0.),(0.,0.,.333),None,'PS_Meter')
    compact_bow(m)
    for d in (-1,1):
        b((5.951,2.686*d,12.853),(8.881,.573,2.401),'shell',.281)
        panel(m,5.295,2.893*d,12.956,6.711,.877,.274,'coal',.128)
        panel(m,4.069,3.126*d,13.053,4.176,.491,.388,'steel',.124)
        c((7.234,d*3.152,13.011),'y',1.145,.772,'char',32,.16)
        c((7.234,d*3.651,13.011),'y',.857,.391,'carbon',32,.103)
        c((7.234,d*3.943,13.011),'y',.625,.269,'brass',24,.094)
        head(m,(7.234,d*4.103,13.011),'y',.212)
        head(m,(-2.759,d*2.778,13.206),'y',.269)
        head(m,(.056,d*2.758,10.613),'y',.212)
        seal(m,(-.366,2.768*d,12.621),'PSB',2.93,1.481,d)
        panel(m,11.468,d*2.834,12.644,2.841,2.027,.544,'char',.249)
        panel(m,11.468,d*3.153,12.644,1.878,1.193,.341,'brass',.16)
        panel(m,11.468,d*3.352,12.644,.79,.671,.244,'lemon',.118)
        head(m,(13.347,d*2.786,12.851),'y',.198)
        b((-.787,d*1.81,16.999),(1.67,.683,2.279),'char',.173,(-9.*d,0.,0.))
        b((-1.578,d*1.957,17.716),(.237,.393,.623),'aqua',.085)
        b((18.59,d*1.414,17.304),(.947,.508,1.521),'carbon',.101)
        b((18.173,d*1.414,17.721),(.156,.354,.457),'aqua',.06)
        b((7.672,1.987*d,15.421),(16.353,.946,.431),'steel',.191)
        panel(m,3.051,2.781*d,11.37,.981,.924,.286,'blue',.121)
        for j in range(4):
            b((14.134+2.34*j,2.523*d,14.23),(1.192,1.091,3.993),'coal',.271,(0.,-13.,0.))
            b((14.122+2.34*j,2.771*d,14.65),(.628,.851,2.838),'steel',.173,(0.,-13.,0.))
            head(m,(14.118+2.34*j,3.254*d,14.6),'y',.182,'steel')
        b((16.63,1.991*d,16.314),(7.849,.109,.172),'aqua',.051)
    b((18.75,0.,14.359),(9.18,4.839,3.866),'smoke',.74,s=3)
    c((22.881,0.,13.878),'x',2.081,1.432,'char',12,.18)
    t((23.448,0.,13.5),'x',1.623,2.211,.615,'coal',24,.086)
    c((23.609,0.,13.5),'x',1.443,.391,'carbon',32,.058)
    t((23.816,0.,13.5),'x',.88,1.151,.154,'coal',24,.037)
    b((17.508,.0,16.253),(9.012,4.959,.432),'black',.209)
    for j in range(7):b((13.401+1.499*j,0.,16.61),(.796,4.369,.677),'grip',.143)
    b((16.93,.0,16.882),(7.02,.549,.378),'steel',.084)
    cladding(m,True);m.commit()
def run():lux();ion();aux()
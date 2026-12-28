"""Open instrument sight, three hardwired witness bars and the EVA access saddle."""
from geo import *
TILT=19.5
R=h.rotate((0.,TILT,0.))
ORIGIN=V(ref.READY[1])
OUTWARD=R@V((-1.,0.,0.))
def fwd(x,y,z):return ORIGIN+R@V((x,y,z))
def shaft(m,i):
    # The SH fingers clear the grip in every annular slice. Top and bottom
    # controls stay outside its compressed-thumb envelope.
    c=V(ref.GRIPS[int(i>0)])
    def at(x,y,z):return c+V((x,i*y,z))
    m.mark('Grip and thumb guard '+sign(i))
    m.cyl(c,'z',ref.GRIP_RADIUS,23.4,'rubber',24,.19)
    for j in range(20):
        m.cyl(at(0,0,-7.48+j*.923),'z',2.084,.51,'rubber' if j%3 else 'coal',20,.063)
    for z,v in ((-8.38,-1.),(11.73,1.)):
        m.cyl(at(0,0,z),'z',2.35,.62,'zinc',20,.082)
        m.cyl(at(0,0,z+v*.73),'z',2.98,1.,'carbon',20,.11)
        m.cyl(at(0,0,z+v*1.62),'z',3.27,.9,'iron',20,.16)
    m.oct(at(.21,0,-11.46),(9.94,9.1,3.22),'navy',2.13,.51)
    m.cyl(at(.19,0,-13.56),'z',5.9,2.66,'iron',20,.2)
    # Positive grip stops, one captive carriage under each hand. The rubber
    # and the upper controls preserve every vertex of the V2 contact profile.
    m.band(at(.19,0,-14.31),'z',5.74,6.03,.49,'orange',16)
    m.oct(at(.17,0.,-15.59),(12.14,11.41,1.83),'navy',1.72,.29)
    for j in (-1.,1.):
        m.box(at(.19,3.82*j,-16.72),(10.73,2.16,.91),'titan',.16,s=1)
        m.box(at(-5.84,3.27*j,-15.52),(.47,1.25,.83),'iron',.132,s=1)
    m.oct(at(.213,0.,14.79),(8.4,8.,3.54),'coal',1.71,.79)
    m.oct(at(.042,0.,16.41),(6.85,6.51,.94),'slate',1.45,.27)
    m.cyl(at(-.13,0.,16.91),'z',2.02,.59,'carbon',16,.13)
    m.cyl(at(-.13,0.,17.34),'z',1.51,.69,'red' if i>0 else 'honey',18,.188)
    m.cyl(at(-3.68,0.,14.85),'x',1.64,1.69,'iron',16,.16)
    m.cyl(at(-4.61,0.,14.85),'x',1.18,.83,'orange' if i>0 else 'teal',16,.21)
    m.cyl(at(-5.08,0.,14.85),'x',.42,.17,'marker'if i>0 else 'led',12)
    for j in (-1,1):
        m.screw(at(-3.91,2.61*j,14.96),(-1.,0.,0.),.342,cost=2)
        m.box(at(-1.6,j*3.73,16.28),(4.91,.78,2.2),'iron',.28)
    m.prism(at(0,0,0),[(2.,14.),(8.,14.),(12.,8.),(12.,-6.),(8.,-13.),(5.,-13.),(8.,-6.),(8.,7.),(6.,11.),(2.,12.)],4.4,'iron',.48)
    # Both shafts are telescopic: the black seals stay on the stationary
    # barrels. Witness collars recede with the rods, changing exposed length.
    for z,x0,x1,r,k in [(9.84,9.44,19.53,.85,'bright'),(-14.26,2.89,15.32,1.14,'steel')]:
        m.cyl(at((x0+x1)*.5,0,z),'x',r,x1-x0,k,18)
    m.cyl(at(11.42,0.,9.84),'x',1.96,2.25,'coal',16)
    m.cyl(at(12.36,0.,9.84),'x',1.31,.88,'titan',14)
    m.cyl(at(13.02,0.,9.84),'x',1.02,.55,'orange',16)
    m.cyl(at(5.97,0.,-14.26),'x',1.79,1.22,'zinc',14)
    m.cyl(at(6.68,0.,-14.26),'x',1.54,.34,'orange',16)
    m.cable([at(4.,0.,15.),at(8.,0.,15.),at(10.8,0.,14.2),at(11.45,0.,12.5),at(11.45,0.,11.16)],.77,'rubber',10,.41)
    m.cyl(at(11.41,0.,11.83),'z',.98,.63,'zinc',14)
def socket(m,i):
    c=V(ref.GRIPS[int(i>0)])
    def at(x,y,z):return c+V((x,i*y,z))
    m.mark('Floating rail guide '+sign(i))
    # Fixed structure: a U-shaped slide shoe with a stop and two guide ways.
    m.prism(c,[(-9.11,-17.68),(15.8,-17.68),(18.6,-10.9),(21.7,-8.1),(25.1,-9.6),(24.4,-19.2),(6.,-22.8),(-8.15,-21.42)],11.82,'navy',.39)
    m.oct(at(3.2,0.,-17.97),(24.41,11.27,.85),'iron',1.32,.171)
    for j in (-1.,1.):
        m.box(at(1.4,3.82*j,-17.53),(18.74,2.48,.48),'bright',.074,s=1)
        m.box(at(1.4,5.41*j,-17.44),(18.74,.69,1.53),'coal',.155,s=1)
        m.screw(at(-9.06,3.94*j,-19.48),(-1.,0.,0.),.46,cost=1)
    m.box(at(-8.52,0.,-16.87),(.85,11.77,1.74),'cast',.183,s=1)
    # A deeply bored receiver behind the lower piston. The lower stop is
    # over 2 mm behind the maximum requested stroke.
    m.oct(at(18.93,0.,-14.26),(6.3,8.31,7.33),'navy',1.4,.44,a='x')
    m.band(at(12.63,0.,-14.26),'x',1.38,2.56,6.77,'titan',18)
    m.band(at(9.28,0.,-14.26),'x',1.29,2.14,1.26,'iron',18)
    m.band(at(8.72,0.,-14.26),'x',1.245,1.73,.51,'rubber',18)
    m.box(at(13.84,0.,-17.07),(6.44,6.55,2.),'cast',.4,s=1)
    # Separate cable gland and telescoping sleeve above the trigger guard.
    m.oct(at(23.29,0.,9.84),(6.73,6.96,6.75),'navy',1.42,.48,a='x')
    m.band(at(18.33,0.,9.84),'x',1.15,2.14,5.84,'iron',18)
    m.band(at(15.87,0.,9.84),'x',1.17,2.21,.94,'zinc',18)
    m.band(at(15.14,0.,9.84),'x',1.025,1.87,.85,'carbon',18)
    m.band(at(14.56,0.,9.84),'x',.951,1.41,.46,'rubber',18)
    for j in (-1.,1.):
        m.screw(at(19.95,j*2.27,11.88),(-1.,0.,0.),.336,cost=1)
def gauge(m,i):
    """Ball-in-ring analogue instrument, including the bezel and recessed face."""
    y=58.4*i;z=11.8
    c=fwd(2.32,y,z)
    m.oct(c,(14.,25.,27.),'coal',4.3,1.62,a='x',t=R)
    m.oct(fwd(-4.29,y,z),(3.4,24.,25.),'lunar',3.81,.54,a='x',t=R)
    m.oct(fwd(-6.,y,z),(1.62,20.8,21.9),'navy',2.28,.41,a='x',t=R)
    for x,r,l,t in [(-6.8,9.8,1.5,'iron'),(-7.89,9.1,1.33,'carbon'),(-8.43,8.2,.74,'glass')]:
        m.cyl(fwd(x,y,z),OUTWARD,r,l,t,36,.21)
    m.band(fwd(-8.95,y,z),OUTWARD,8.,8.69,1.9,'steel',36,.16)
    m.band(fwd(-9.2,y,z),OUTWARD,7.66,8.11,1.4,'coal',36,.13)
    for j in range(27):
        a=deg(-130+j*10)
        cy=y+6.67*sin(a);cz=z+6.67*cos(a)
        m.box(fwd(-8.903,cy,cz),(.157,.196,1.21 if j%2==0 else .66),'ice' if j<20 else'orange',t=R@h.rotate((-j*10+130,0,0)))
    # A shared spindle and fixed face, leaving space for a separate moving
    # pointer on each dial. Pressure and residual temperature evolve separately.
    m.sticker(fwd(-8.914,y,z-3.267),7.5,3.75,'induct' if i<0 else 'controller','-x',R,'BG_Optic')
    assert (V(ref.NEEDLES[int(i>0)])-fwd(-9.33,y,z)).length<.00003
    m.cyl(fwd(-9.627,y,z),OUTWARD,1.21,1.54,'iron',20,.14)
    m.cyl(fwd(-10.42,y,z),OUTWARD,.81,.31,'zinc',16,.08)
    for j in (-1,1):
        for h0 in (-1,1):m.screw(fwd(-6.2,y+j*9.75,z+h0*9.5),OUTWARD,.74,cost=2)
    m.oct(fwd(3.22,y,-9.8),(14.,24.,16.),'navy',2.62,.89,a='x',t=R)
    m.oct(fwd(-4.,y,-9.8),(2.3,22.,13.9),'carbon',1.92,.54,a='x',t=R)
    m.sticker(fwd(-5.35,y,-9.8),18.6,9.3,'safety' if i<0 else 'lock','-x',R)
    for j in (-1,1):
        m.box(fwd(-5.38,y+9.14*j,-4.32),(.65,2.4,1.3),'marker' if i>0 else 'led',.21,t=R)
def optical(m):
    m.mark('Canted pressure dials and reticle bridge')
    def pane(d,k,x=1.,y=0.,z=0.,c=2.3,b=.65):m.oct(fwd(x,y,z),d,k,c,b,a='x',t=R)
    pane((22.,136.,26.),'iron',15.,0.,-6.5,7.,2.46)
    pane((21.,74.,27.),'navy',10.6,0.,-5.7,5.,1.97)
    pane((13.,57.,22.),'cast',6.33,0.,-3.4,4.,1.33)
    pane((5.3,53.,19.74),'coal',2.41,0.,-3.36,3.,.94)
    pane((1.4,41.,7.2),'iron',.28,0.,0.,1.31,.32)
    pane((2.37,37.,2.99),'navy',-1.12,0.,4.93,1.,.31)
    # A mechanical lip and inner black socket under each external witness bar.
    for j,y in enumerate((-11.,0.,11.)):
        pane((1.54,10.73,6.37),'carbon',-.06,y,0.,.96,.24)
        pane((.33,9.61,5.08),'glass',-.924,y,0.,.65,.11)
        for i in (-1,1):
            m.box(fwd(-1.22,y+4.34*i,0.),(.2,.33,3.38),'slate',.062,t=R)
        for k in range(j+1):m.box(fwd(-2.39,y-j*.731+k*1.46,4.94),(.53,.89,1.55),'ice',.106,t=R)
    m.oct(fwd(-2.77,0.,-7.3),(2.12,40.,7.6),'carbon',1.5,.45,a='x',t=R)
    for i in (-1,1):
        m.sticker(fwd(-3.98,i*9.41,-7.29),15.2,6.02,'pilot' if i<0 else'channel','-x',R,'BG_Optic')
        m.box(fwd(-1.8,i*19.5,.41),(1.52,3.21,7.83),'iron',.38,t=R)
        for j in range(4):
            m.box(fwd(-2.65,19.5*i,-2.1+j*1.68),(.63,2.4,.77),'marker'if j==3 else 'titan',.155,t=R)
        for z in (-9.8,2.81):m.screw(fwd(-2.54,i*23.2,z),OUTWARD,.825,cost=2)
    m.mark('Open centre sight and elastomer sun hoods')
    for i in (-1,1):
        gauge(m,i)
        m.oct(fwd(5.,27.*i,6.7),(18.5,9.65,34.),'cast',3.45,1.01,a='x',t=R)
        m.oct(fwd(-4.7,27.*i,10.41),(3.1,9.4,27.),'coal',2.26,.71,a='x',t=R)
        m.oct(fwd(-6.04,27.*i,11.75),(2.3,7.61,16.8),'iron',1.43,.57,a='x',t=R)
        m.box(fwd(-7.09,27.*i,11.24),(1.67,5.26,14.),'carbon',.51,t=R)
        for j in range(6):
            m.box(fwd(-8.13,27.*i,6.7+j*1.763),(.72,3.24,.81),'lunar'if j not in(0,5)else 'honey',.137,t=R)
        m.cyl(fwd(-5.66,27.*i,21.53),OUTWARD,1.66,4.,'carbon',18,.21)
        m.cyl(fwd(-7.78,27.*i,21.53),OUTWARD,1.02,.6,'steel',16,.13)
        # Left and right stanchions terminate well away from the actual aim line.
        m.prism(fwd(5.,i*21.97,0.),[(-7.,3.4),(-5.,15.),(-.61,23.),(11.,22.),(14.,18.),(14.,1.)],2.93,'navy',.72,t=R)
        m.box(fwd(3.,21.83*i,21.68),(12.,3.53,3.77),'rubber',.69,t=R)
        m.box(fwd(-2.97,i*21.73,20.17),(.9,2.69,1.58),'honey',.21,t=R)
        for j in (-1,1):
            m.box(fwd(1.,58.4*i+j*11.8,15.92),(17.,1.98,17.82),'carbon',.57,t=R)
        pane((14.,29.,3.),'rubber',-2.,58.4*i,24.94,1.51,.61)
        m.box(fwd(-9.22,58.4*i,24.76),(1.16,14.,1.43),'iron',.38,t=R)
        for j in range(4):m.box(fwd(-9.86,i*58.4-4.87+3.22*j,24.73),(.4,1.56,.69),'honey',.12,t=R)
        # Floating dial remotes are anchored into the chassis with a separate
        # isolator and a recessed fibre bundle, clear of the hand silhouette.
        pane((16.,18.,32.),'navy',5.,39.*i,5.2,3.,1.21)
        pane((7.,13.8,28.),'iron',-2.21,39.*i,5.36,2.4,.95)
        pane((2.,10.,22.),'carbon',-5.8,39.*i,4.36,1.69,.59)
        for j in range(5):
            m.box(fwd(-7.,39.*i,11.76-3.31*j),(1.1,7.2,1.54),'zinc',.32,t=R)
        for z in (18.3,-7.66):m.screw(fwd(-5.76,i*39.,z),OUTWARD,1.1,cost=2)
        m.screw(fwd(-9.54,58.4*i+7.1,24.98),OUTWARD,.47,cost=1)
        m.screw(fwd(-9.54,58.4*i-7.1,24.98),OUTWARD,.47,cost=1)
        for r0 in (20.9,24.5):
            m.cable([fwd(6.,27.*i,19.),fwd(6.,33.*i,r0),fwd(6.,44.*i,r0),fwd(5.,51.*i,18.4)],1.16,'iron'if r0<24. else 'bronze',10,.34)
        pane((2.28,13.8,2.77),'rubber',-6.76,27.*i,-3.16,.91,.35)
        for q in (-1,0,1):m.box(fwd(-8.04,27.*i+q*3.18,-3.16),(.48,2.75,1.09),'BG_Charge',.165,t=R)
        m.cable([(-119.,36.*i,179.),(-109.,54.*i,174.),(-95.,58.*i,176.),(-82.,58.*i,189.),(-81.,43.*i,204.)],1.74,'rubber',12)
        m.cable([(-119.,32.*i,177.),(-105.,45.*i,173.),(-89.,51.*i,171.),(-76.,46.*i,184.),(-76.,37.*i,212.)],1.38,'oxide',10)
        m.span((-104.,42.*i,173.),(-78.,54.*i,109.),12.,14.,'iron',1.35)
        m.span((-99.,50.*i,168.),(-119.,61.*i,111.),5.7,6.8,'steel',.82)
        m.cyl((-105.,58.*i,171.),'y',9.72,13.,'cast',20,.72)
        m.cyl((-105.,65.*i,171.),'y',6.56,4.,'carbon',18,.56)
        m.screw((-105.,68.*i,171.),(0.,i,0.),2.04,cost=2)
        m.box((-94.,i*52.,108.),(60.,33.,16.),'navy',2.01)
        m.box((-78.,i*52.,100.6),(36.,43.,13.),'cast',2.04)
        for j in (47.,59.):m.screw((-79.,i*j,116.3),'z',1.88,cost=1)
        m.cable([(-77.,68.*i,209.),(-74.,71.*i,179.),(-83.,68.*i,142.),(-98.,61.*i,107.)],2.33,'rubber',12)
        for j in range(7):
            m.box(fwd(-9.72,58.4*i-6.37+j*2.12,24.01),(.37,.72,.51),'titan',.09,t=R)
        # Hairline registration marks and alignment screws on the open sight.
        for z in (-.66,3.3,13.1):
            m.screw(fwd(-6.32,30.49*i,z),OUTWARD,.39,cost=2)
def seat(m):
    m.mark('Bolted seat pan and pressure pads')
    m.oct((-193.,0.,110.),(81.,91.,24.),'navy',12.,2.22)
    m.oct((-193.,0.,122.),(67.,79.,12.),'titan',8.,1.48)
    m.oct((-194.,0.,129.),(59.,72.,12.),'coal',12.,1.83)
    m.oct((-194.,0.,134.),(55.,65.,10.),'pad',10.,3.96)
    for i in (-1.,1.):
        m.oct((-193.,32.*i,144.),(53.,12.,29.),'rubber',4.,2.56)
        m.oct((-194.,37.*i,138.),(61.,6.,34.),'iron',6.,1.13,a='y')
        m.cyl((-208.,i*41.,146.),'y',11.,7.,'cast',18,1.)
        m.circle((-208.,i*44.5,146.),(0.,i,0.),7.43,7,1.01)
        m.span((-208.,i*43.,146.),(-238.,i*44.,217.),8.8,14.6,'iron',1.)
        m.span((-207.,i*51.,151.),(-222.,i*54.,202.),5.97,5.7,'steel',.91)
        m.cable([(-211.,i*53.,140.),(-219.,i*54.,177.),(-242.,i*53.,215.),(-237.,i*37.,223.)],1.96,'rubber',12)
        m.oct((-138.,i*19.,93.),(52.,31.,4.),'slate',6.,.87)
        m.slots((-158.,i*19.,94.73),(5.,0.,0.),(2.,26.,1.21),9,'rubber',b=.29)
        for j in (-1.,1.):m.box((-131.,i*19.+j*14.,98.),(37.,2.,9.),'iron',.47)
        m.cable([(-126.,15.*i,98.),(-126.,15.*i,111.),(-126.,31.*i,111.),(-126.,31.*i,97.)],2.31,'bronze',12)
    # Reclining back with hard shoulder-clamps and padded sides. The operator
    # enters from port with a clear path above the cushion.
    r=(0.,-9.,0.)
    m.oct((-232.,0.,192.),(21.,86.,129.),'navy',15.,2.7,a='x',t=r)
    m.oct((-220.,0.,194.),(15.,74.,112.),'rubber',12.,2.81,a='x',t=r)
    for j in range(5):
        z=158.+19.*j
        m.oct((-211.-(z-191.)*.157,0.,z),(11.,54.,18.),'pad',4.,2.23,a='x',t=r)
    m.oct((-237.,0.,233.),(28.,69.,37.),'iron',8.,2.16,a='x')
    m.oct((-219.,0.,231.),(17.,48.,31.),'cloth',7.,3.81,a='x')
    m.oct((-244.,0.,207.),(21.,85.,103.),'blue',13.,2.78,a='x')
    m.oct((-255.,0.,216.),(9.7,72.,65.),'lunar',9.,2.15,a='x')
    m.sticker((-260.04,0.,225.),57.,28.5,'aft')
    m.slots((-260.18,0.,192.),(0.,0.,4.8),(2.2,57.,2.36),4,'carbon',b=.36)
    for i in (-1.,1.):
        m.box((-239.,39.5*i,228.),(25.,8.,47.),'slate',2.3)
        m.oct((-213.,35.*i,214.),(43.,9.,30.),'coal',6.,1.9,a='y')
        m.sticker((-213.,39.57*i,214.),32.,16.,'port',sign(i))
        m.cyl((-245.,41.*i,251.),'z',6.61,8.,'iron',20,.62)
        m.cyl((-245.,41.*i,256.),'z',4.06,4.,'marker',16,.78)
        m.cable([(-250.,i*29.,184.),(-267.,i*30.,176.),(-266.,i*49.,131.),(-234.,i*62.,114.)],3.21,'carbon',12)
def cockpit():
    m=Part('BGCockpit')
    seat(m);optical(m)
    for i in (-1,1):socket(m,i)
    return m
def handles():
    m=Part('BGHandles')
    for i in (-1,1):shaft(m,i)
    return m
def needle():
    # Author at twelve o'clock, pointing along +Z. Both dials use this asset.
    m=Part('BGNeedle');m.mark('Radium-free pointer and moving annulus')
    m.band((0.,0.,0.),'x',1.292,1.542,.26,'zinc',24,.031)
    m.box((0.,0.,-1.696),(.186,1.094,.471),'iron',.055,s=1)
    def edge(width0,width1,height0,height1,x,d,k,b):
        m.prism((x,0.,0.),[(-height0,width0),(-height1,width1),(-height1,-width1),(-height0,-width0)],d,k,b,a='x')
    edge(.367,.117,1.38,6.901,0.,.234,'iron',.034)
    edge(.286,.084,1.483,6.879,-.149,.092,'BG_Charge',.019)
    return m
def ready():
    m=Part('BGReady')
    m.oct(R@V((-1.44,-2.414,0.)),(.51,2.35,3.54),'BG_Charge',.43,.12,a='x',t=R)
    m.oct(R@V((-1.44,1.372,0.)),(.51,4.45,3.54),'BG_Charge',.57,.12,a='x',t=R)
    return m

"""Three coaxial relay plants for the playable hoist, authored in metres."""
from flightkit import *
from sev_car import stencil,portglass
from sev_route import *
from pilgrim import emit
from sev_relay_details import reinforce_exchange, accumulator

def frame_hoop(m,r,z,h,d,count):
    for k in both():
        for q in both():
            m.ring((0.,0.,z+k*h*.5),r+q*d*.5-.175,r+q*d*.5+.175,.302,
                   'Film02' if k>0 else 'Gimbal02',count*2)
    for i,phi in enumerate(angles(count)):
        a=phi;b=a+tau/count
        for side in both():
            rad=r+d*.5*side
            m.rod(circle(rad,a,z-h*.5),circle(rad,a,z+h*.5),.136,'Oil02',7)
            m.rod(circle(rad,a,z-h*.5),circle(rad,b,z+h*.5),.123,'Film02',7)
            if side<0:m.rod(circle(rad,a,z+h*.5),circle(rad,b,z-h*.5),.074,'Gimbal02',6)
            m.rod(circle(r-d*.5,a,z+side*h*.5),circle(r+d*.5,a,z+side*h*.5),.102,'Oil02',6)
def cage(a):
    m=Mesh()
    # Twin triangulated drums held in tension at four risers. Both the
    # bottom chords and upper cable bridge are readable in silhouette.
    frame_hoop(m,38.9,-11.84,3.497,4.063,64)
    frame_hoop(m,38.91,12.91,2.921,4.063,64)
    frame_hoop(m,33.33,1.97,3.023,1.373,64)
    for r,z,w,h,c in ((41.27,-13.73,1.09,.65,'Oil02'),(41.36,-14.16,.69,.207,'Gilt02'),
            (37.4,-10.08,1.24,.617,'Film02'),(36.21,-9.54,1.091,.601,'Oil02'),
            (42.38,12.95,2.641,2.911,'Film02'),(43.31,11.352,.675,.481,'Heat02'),
            (41.74,14.728,3.99,.789,'Wash02'),(37.6,14.734,.96,.82,'Oil02'),
            (32.461,.13,1.072,.721,'Film02'),(32.563,3.81,1.427,.634,'Oil02'),
            (46.88,-2.31,.753,.593,'Oil02'),(46.83,-1.671,.627,.416,'Gimbal02')):
        m.ring((0.,0.,z),r-w*.5,r+w*.5,h,c,128)
    for j,phi in enumerate(angles(32,pi/32)):
        with m.at(rot(phi)):
            for d in both():
                m.beam((33.34,0.,1.47),(39.14,2.393*d,d*11.99),.479,.722,'Film02')
                m.rod((40.31,.0,d*11.53),(46.84,2.616*d,-1.97),.231,'Gimbal02',8)
                m.rod((40.31,.0,d*11.53),(46.84,-2.616*d,-1.97),.16,'Oil02',8)
                m.rod((37.16,0.,d*11.54),(37.14,d*6.017,-9.79*d),.091,'Cord02',7)
                m.rod((37.16,d*1.408,d*12.11),(37.14,d*6.117,-10.09*d),.076,'Cord02',7)
            m.chamfer((36.843,0.,-11.616),(3.136,4.678,4.594),.38,'Oil02')
            m.box((35.086,0.,-12.36),(.534,4.192,1.629),'Wash02')
            m.box((34.762,0.,-12.36),(.279,3.91,.412),'Heat02')
            for k in range(3):
                m.box((34.61,(k-1)*1.187,-12.36),(.107,.846,.158),'Seam02' if j%2 else 'WhiteTube')
                m.box((37.43,(k-1)*1.31,-14.03),(.313,.973,.243),'Seam02')
            m.chamfer((40.181,0.,13.707),(8.919,5.736,2.539),.411,'Ash02' if j%4==0 else 'Film02')
            for k in range(3):
                m.box((37.281+k*1.347,0.,12.06),(.766,4.639,.849),'Oil02')
                m.box((37.281+k*1.347,0.,11.589),(.374,4.411,.154),'Gimbal02')
            m.box((32.194,0.,2.067),(1.277,4.572,2.138),'Oil02')
            m.box((31.55,0.,2.067),(.23,4.368,.973),'Film02')
            m.box((31.387,0.,2.067),(.15,3.486,.247),'Magnet02')
            if j%4==1:
                for d in both():
                    m.box((40.813,d*2.671,.147),(4.97,2.031,24.58),'Oil02')
                    m.cyl((44.39,d*1.77,.731),1.257,23.92,'Film02',14)
                    for k in range(7):
                        m.cyl((44.39,d*1.77,-9.612+k*3.21),1.418,.38,'Gimbal02' if k!=3 else 'Gilt02',14)
                    m.box((37.987,d*2.313,-2.123),(.697,2.344,8.683),'Ash02')
                    m.box((37.619,d*2.313,-2.123),(.143,1.497,6.993),'Oil02')
                    for k in range(4):m.box((37.51,d*2.313,-4.31+1.452*k),(.124,.897,.146),'WhiteTube')
                m.chamfer((47.13,0.,1.313),(6.75,6.208,13.761),.791,'Oil02')
                for z in (-3.,5.):
                    m.cyl((47.013,0.,z),3.863,.701,'Film02',12)
                    m.cyl((47.013,0.,z-.372),3.913,.169,'Gilt02',12)
                m.cyl((47.16,0.,-7.751),2.79,5.218,'Gimbal02',18,r2=2.081)
                m.cyl((47.16,0.,-10.432),2.431,.343,'Heat02',18)
                accumulator(m)
    # Each longitudinal race sits just beyond the engine pod. The nearest
    # upright stays 2.4m clear of the outrigger and runs through the upper deck.
    for i in both():
        for d in both():
            phi=atan2(d*JET,i*RX)
            with m.at(rot(phi)):
                for s in both():
                    y=s*1.937
                    for z in (-12.797,13.166):
                        m.beam((19.1,y,z),(38.731,y,z),.587,.686,'Oil02')
                        m.beam((19.1,y,z+2.89),(38.731,y,z+2.89),.329,.27,'Gimbal02')
                        for k in range(7):
                            x=19.163+k*2.594
                            m.rod((x,y,z),(x+1.282,y,z+2.881),.147,'Film02',7)
                            m.rod((x+1.282,y,z+2.881),(x+2.587,y,z),.147,'Gimbal02',7)
                            m.beam((x,1.94,z),(x,-1.94,z),.291,.389,'Oil02')
                    m.cyl((19.43,y,.31),.276,34.883,'Gimbal02',18)
                    m.cyl((20.433,y,.31),.367,33.914,'Oil02',18)
                    for k in range(12):
                        z=k*2.586-13.69
                        m.box((20.291,y,z),(1.483,.932,.632),'Film02')
                        m.box((19.883,y+.31*s,z),(.789,.372,.161),'Seam02')
                    m.rod((19.63,y,12.881),(37.218,y,3.032),.286,'Oil02',10)
                    m.rod((19.63,y,-12.04),(37.218,y,1.214),.27,'Oil02',10)
                    m.rod((19.63,y,14.273),(37.218,5.383*s,13.938),.171,'Gimbal02',9)
                for z in (-15.93,16.66):
                    m.chamfer((19.643,0,z),(4.839,6.021,3.726),.637,'Oil02')
                    m.box((17.091,0,z),(.369,5.71,2.899),'Wash02')
                    m.box((16.83,0,z),(.271,4.763,.941),'Heat02')
                    for k in (-1,0,1):
                        m.box((16.659,1.447*k,z),(.082,1.129,.391),'Magnet02')
                    m.cyl((19.439,0,z),2.013,4.845,'Film02',16)
                    m.ring((19.439,0,z-2.488),1.56,2.16,.476,'Gilt02',16)
                    m.cyl((19.439,0,z-2.664),1.382,.413,'Heat02',18)
                for k in both():
                    # Each outboard bridle returns to a real flange, tensioned
                    # in three directions, with a small marker at the apex.
                    tip=(44.33,-4.382,k*29.1)
                    m.rod((35.911,-2.322,k*12.96),tip,.164,'Cord02',7)
                    m.rod((35.911,2.322,k*12.96),tip,.164,'Cord02',7)
                    m.rod((40.36,-.18,k*12.53),tip,.247,'Gimbal02',8,r2=.157)
                    m.rod((40.26,-6.312,k*12.53),tip,.098,'Cord02',7)
                    m.cyl(tip,.443,1.383,'Oil02',8)
                    m.cyl((tip[0],tip[1],k*29.82),.31,.121,'WhiteTube',8)
    reinforce_exchange(m)
    a.part('Exchange',m)
def armature(a):
    # Travelling differential on four rails. The shoe closes toward the
    # moving climber, transfers thrust over its working stroke and retracts.
    m=Mesh()
    m.chamfer((0.,0.,.0),(3.389,5.87,4.348),.423,'Oil02')
    for d in both():
        y=1.922*d
        m.cyl((.0,y,.0),.794,6.716,'Gimbal02',18)
        for z in (-2.854,-2.281,.0,2.281,2.854):
            m.cyl((.0,y,z),.86,.347,'Film02',18)
            m.cyl((.0,y,z-.219),.871,.134,'Gilt02' if z else 'Heat02',18)
        m.box((-1.49,y,.0),(.956,1.837,4.368),'Wash02')
        for i in range(7):
            m.box((-1.997,y,(i-3)*.524),(.117,1.493,.346),'Oil02')
            m.box((-2.089,y,(i-3)*.524),(.087,1.331,.112),'Magnet02')
        for k in both():
            m.cyl((-.93,.794*d,1.463*k),.26,3.915,'Film02',16,'X')
            m.cyl((-2.149,.794*d,1.463*k),.327,.689,'Gilt02',14,'X')
    m.box((-1.733,0.,.311),(.36,1.991,1.443),'Heat02')
    m.box((-1.945,0.,.317),(.112,1.836,1.127),'Gilt02')
    a.part('Carriage',m,.029,1)
    m=Mesh()
    cap(m,(.711,0.,0.),(1.199,3.013,3.922),'Film02',.487)
    cap(m,(.163,0.,0.),(.56,3.231,3.771),'Oil02',.443)
    for sign in both():
        for k in both():
            m.cyl((2.011,k*.794,sign*1.463),.172,3.51,'Gimbal02',18,'X')
        m.chamfer((.21,0.,sign*1.826),(1.131,3.156,.853),.18,'Wash02')
        m.box((-.387,.0,sign*1.881),(.176,2.891,.29),'Magnet02')
    for j in range(9):
        m.box((-.169,0.,(j-4)*.312),(.166,2.962,.224),'Gimbal02')
        m.box((-.28,0.,(j-4)*.312),(.079,2.881,.116),'Magnet02')
    a.part('Coupler',m,.021,1)
def upper_stage(a):
    m=Mesh()
    frame_hoop(m,38.86,0.,2.866,2.951,48)
    for j,p in enumerate(angles(16,pi/32)):
        with m.at(rot(p)):
            for k in both():
                m.beam((40.,k*1.33,-11.591),(38.,k*1.33,0.),.327,.341,'Film02')
                m.rod((38.,k*1.33,-11.591),(39.,-k*1.33,0.),.243,'Ash02',8)
            m.chamfer((38.371,0,-.61),(4.689,6.071,2.614),.317,'Oil02')
            m.box((35.927,0.,-.411),(.283,5.13,1.641),'Wash02')
            m.box((35.731,0.,-.412),(.243,4.653,.438),'Magnet02')
            if j%4==0:
                m.cyl((38.4,0.,2.41),.983,3.168,'Film02',16)
                m.cyl((38.4,0.,5.34),.211,4.691,'Gimbal02',12)
                m.cyl((38.4,0.,7.786),.233,.347,'Warning',12)
    a.part('InductionTier',m)
def relays(a):
    cage(a);armature(a);upper_stage(a)
    for n in range(len(STATIONS)):
        label='Exchange_'+str(n)
        emit(a,'Exchange',tr((CX,0.,station_z(n))),label,'HighClamps','Transit')
        # Progressively longer receiving decks on the upper stations.
        for j in range(n):
            emit(a,'InductionTier',tr((0,0,25.89+j*11.03)),f'Tier_{n}_{j}',label,'Transit')
        for k,(i,d) in enumerate(((-1,-1),(-1,1),(1,-1),(1,1))):
            phi=atan2(d*JET,i*RX)
            name=f'Ram_{n}_{k}'
            emit(a,'Carriage',tf(circle(19.43,phi,magnet(0,n)),rz=phi),name,label,'Transit')
            emit(a,'Coupler',tr((-2.61,0,0)),f'Claw_{n}_{k}',name,'Transit')
def service_mesh():
    """Lower-poly return car. Both visible lanes have four cable pickups."""
    m=Mesh()
    m.chamfer((0,0,2.27),(9.151,14.887,6.343),.987,'Ash02')
    m.chamfer((0,0,5.376),(8.073,14.12,1.29),.967,'Porcelain02')
    m.chamfer((0,0,-.713),(9.711,14.33,2.311),.916,'Oil02')
    m.chamfer((0,0,-2.156),(8.746,12.631,1.273),.743,'Heat02')
    # Roof of the slower interline car. The passenger looks down on this
    # face during overtaking. Reuse the shared print atlas and pod steels.
    m.chamfer((0.,0.,6.067),(4.03,5.342,.22),.35,'Gimbal02')
    m.chamfer((0.,0.,6.217),(3.57,4.96,.188),.29,'Wash02')
    stencil(m,1,(0.,0.,6.331),3.3,1.022,'Z')
    for side in both():
        m.box((side*2.38,0,6.044),(.39,12.61,.251),'Gimbal02')
        m.box((side*2.38,0,6.204),(.22,12.37,.121),'Film02')
        m.chamfer((0,side*4.86,6.04),(4.209,3.784,.283),.21,'Oil02')
        for k in range(10):
            m.box((0,side*(3.292+k*.341),6.21),(3.847,.146,.21),'Film02' if k%4==0 else 'Gimbal02')
        m.box((0,side*4.86,6.338),(.174,3.42,.116),'Wash02')
        for j in both():
            m.box((side*3.26,j*2.77,6.09),(.93,4.815,.19),'Ash02')
            m.box((side*3.24,j*2.04,6.222),(.77,2.134,.141),'Oil02')
            m.box((side*3.24,j*2.04,6.313),(.13,1.881,.095),'WhiteTube')
            m.box((side*3.247,j*4.217,6.231),(.29,1.224,.141),'Signal02')
            for y in (1.63,4.91):
                m.box((side*2.38,j*y,6.26),(.67,.33,.207),'Oil02')
    for s in both():
        with m.at(rot(0 if s>0 else pi)):
            m.box((4.636,0.,3.813),(.37,12.27,1.657),'Wash02')
            m.box((4.741,0.,4.839),(.237,12.923,.623),'Porcelain02')
            stencil(m,1,(4.879,3.86,4.823),1.943,.422)
            m.box((4.686,0.,1.242),(.397,12.348,3.516),'Oil02')
            m.box((4.906,0.,1.361),(.117,4.697,2.813),'Porcelain02')
            stencil(m,3,(4.976,0.,1.393),2.989,1.417)
            for d in both():
                for j in range(6):portglass(m,4.829,d*(.561+.86*j),3.921,.412,.424)
                cap(m,(4.836,d*4.678,1.31),(.363,2.683,2.783),'Wash02',.209)
                m.box((5.031,d*4.698,.457),(.134,1.819,.084),'WhiteTube')
                m.box((4.011,d*6.413,5.578),(1.211,2.068,1.761),'Ash02')
                for j in both():
                    m.box((RX+j*1.133,d*9.599,5.417),(.819,6.71,.827),'Porcelain02')
                    m.box((RX+j*1.133,d*9.599,.34),(.819,6.71,.827),'Wash02')
                cap(m,(RX,d*JET,2.941),(3.252,2.849,5.642),'Porcelain02',.244)
                m.box((RX+1.637,d*JET,2.183),(.166,.751,2.318),'Film02')
                m.box((RX+1.641,d*JET,5.217),(.104,.613,.171),'WhiteTube')
                m.cyl((RX,d*RY,5.847),.824,2.912,'Film02',16)
                m.cyl((RX,d*RY,7.111),.908,.184,'Gimbal02',16)
                m.cyl((RX,d*RY,.679),.828,2.284,'Oil02',16)
                for j in both():
                    m.cyl((RX,d*JET+j*.611,-.106),.563,.696,'Oil02',14)
                    m.cyl((RX,d*JET+j*.611,-.471),.423,.114,'Seam02',14)
    return m

"""B4 only. Two-stage pressure receiver in the co-moving upper transfer frame."""
from flightkit import *
from pilgrim import emit
from lift_path import optical,DURATION
from passengerkit import decal
HEIGHT=optical(DURATION)
palette('DockReady','c0efff',.0,.26,2.,shader='DockReady')
palette('FrostSteel','77828a',.631,.342,ice=0.,wear=.26)
palette('KeelSteel','242a30',.57,.45,ice=0.,wear=.38)
palette('ShieldPlate','adaca1',.334,.456,ice=0.,wear=.27)
palette('SocketGold','a56f32',.571,.346,ice=0.,wear=.37)

def over(a,key,p=ZERO,name=None,turn=0.,shade=True):
    emit(a,key,tf((p[0],p[1],HEIGHT+p[2]),rz=turn),name,'HighClamps','Track',shade)

def arcades(a):
    # Lower triangles pass below the sill before the final bearings engage.
    m=Mesh()
    for d in both():
        for r in both():
            x=8.317+r*.732;y=5.52*d
            m.cyl((x,y,-6.21),.232,32.61,'FrostSteel',12)
            m.cyl((x-.312,y,-6.21),.119,32.62,'KeelSteel',9)
            for i in range(9):
                z=i*3.71-22.23
                m.cyl((x,y,z),.314,.687,'KeelSteel',12)
                m.cyl((x,y,z+.317),.319,.119,'ShieldPlate',12)
                m.rod((x,y,z),(x,7.417*d,z+3.7),.116,'FrostSteel',8)
                m.box((x,7.44*d,z+1.859),(.397,.69,3.716),'KeelSteel')
                m.beam((x,7.44*d,z),(x,y,z+3.7),.281,.247,'Satin')
        for i in range(8):
            z=-20.64+3.71*i
            m.beam((7.73,5.426*d,z),(8.806,5.426*d,z+3.71),.176,.176,'Titan')
            m.rod((7.817,5.349*d,z+3.71),(8.951,5.349*d,z),.081,'Titan',9)
            m.box((8.412,5.396*d,z),(.721,.471,2.037),'Iron')
            m.box((8.26,5.111*d,z+.271),(.426,.161,.761),'Satin')
            m.box((8.243,5.017*d,z+.271),(.174,.049,.692),'Warm' if i%3==0 else 'WhiteTube')
        for i in range(4):
            y=d*(10.58+i*1.271)
            m.box((7.88,y,-2.513),(.61,.761,12.87),'KeelSteel')
            m.rod((7.88,y,-8.22),(7.88,y+d*1.27,3.893),.215,'Slate',7)
        for z in (-15.,-2.873,6.13):
            m.beam((8.09,d*5.753,z),(8.09,d*19.,z),.79,.97,'Iron')
            m.beam((7.913,12.81*d,z),(-1.8,17.514*d,z),.522,.516,'ShieldPlate')
            for j in range(7):
                y=6.59+j*1.789
                m.box((7.66,y*d,z+.271),(.51,1.691,.901),'FrostSteel')
                m.box((7.426,y*d,z+.384),(.076,1.387,.093),'Recess')
        for z in (-2.41,5.03):
            m.beam((7.86,5.413*d,z),(7.878,3.927*d,z+1.347*(1 if z<0 else -1)),.426,.324,'ShieldPlate')
    for tier,(z,width,h) in enumerate(((-19.87,9.03,1.643),(-9.843,8.781,.473),(-2.276,8.672,.943),(6.377,8.71,1.421))):
        m.chamfer((8.359,0,z),(2.431,2.*width,h),.38,'KeelSteel')
        for q in both():
            m.box((7.163,0.,z+.474*q*h),(.211,width*1.97,.184),'FrostSteel')
            for i in range(-6,7):
                y=1.227*i
                m.rod((7.09,y-.592,z+q*h*.401),(7.09,y+.591,z-q*h*.401),.069,'Slate',7)
                if q==1:
                    m.box((7.026,y,z),(.079,.641,.286),'Iron')
                    m.box((6.957,y,z),(.073,.416,.087),'Warm' if (i+tier)%3==0 else 'Ceramic')
                    if i%2==0:m.box((7.319,y,z+h*.53),(.483,.26,.102),'GripPaint')
        for i in range(3):
            m.cyl((7.59+i*.33,0.,z-h*.67),.124,16.08,'Titan' if i else 'Safety',10,'Y')
        if tier in (0,3):
            m.chamfer((6.84,0.,z),(.711,5.13,1.442),.182,'Recess')
            decal(m,28,(6.475,0.,z),4.839,lit=True)
    for i in range(5):
        z=-15.1-3.91*i
        for d in both():
            m.rod((8.2,7.96*d,z),(8.2,7.96*d,z+4.11),.326,'Iron',9)
            m.rod((8.2,7.96*d,z),(8.2,13.718*d,z+3.891),.172,'Slate',8)
    a.part('TerminalFrame',m,.021,1)
    over(a,'TerminalFrame')
    # Cable spacers provide a scale cue as the main frame approaches.
    m=Mesh()
    for d in both():
        for j in range(3):
            y=(7.171+.567*j)*d
            m.box((9.896,y,1.288),(1.46,.534,4.684),'KeelSteel')
            m.cyl((9.108,y,1.076),.217,4.299,'Satin',10)
            m.cyl((9.108,y,2.547),.271,.443,'SocketGold',12)
        for z in (1.097,-.27):
            m.box((9.626,d*8.033,z),(.893,3.216,.181),'ShieldPlate')
        for j in range(6):m.box((8.861,d*6.722,.239+.326*j),(.192,.247,.197),'Warm' if j<2 else 'Tube')
    for d in both():
        m.cyl((10.427+.68*d,0,-.225),.133,15.,'Titan',12,'Y')
        for j in range(17):
            y=-6.712+j*.84
            m.rod((10.427+.68*d,y,-.225),(10.427-.68*d,y+.84,-.225),.072,'KeelSteel',8)
            m.box((10.427+.68*d,y,-.198),(.389,.196,.457),'ShieldPlate')
    a.part('AlignmentComb',m)
    for j,z in enumerate((-144.,-108.,-78.,-56.,-35.)):
        over(a,'AlignmentComb',(0.,0.,z),f'Synchronizer_{j}',.067*(j-2))

def receiver(a,d):
    # Individual shoes translate in Y, then a rod extends in -X to the hull.
    # Each bank faces inward with a paired optical receiver at its leading edge.
    side='L' if d>0 else 'R'
    m=Mesh()
    m.chamfer((.282,0.,0.),(2.12,1.47,1.87),.263,'KeelSteel')
    m.chamfer((.341,0.,0.),(1.947,1.682,1.281),.317,'FrostSteel')
    for sign in both():
        m.chamfer((.161,0.,sign*.876),(2.273,1.441,.194),.193,'ShieldPlate')
        m.chamfer((.119,0.,sign*.752),(2.331,1.464,.061),.229,'SocketGold')
        m.box((.931,2.021*d,sign*.61),(.691,4.247,.283),'KeelSteel')
        m.cyl((.514,2.326*d,sign*.583),.133,4.52,'Titan',14,'Y')
        for j in range(6):
            m.box((-.471+.296*j,-.841*d,sign*.46),(.191,.124,.511),'Iron')
        m.cyl((-1.317,.277*d,sign*.516),.199,1.46,'FrostSteel',18,'X')
        m.cyl((-2.03,.277*d,sign*.516),.218,.163,'Titan',18,'X')
    m.chamfer((-.882,-.17*d,.029),(.367,1.362,1.338),.121,'Iron')
    m.chamfer((-1.036,-.197*d,.029),(.167,1.251,1.211),.07,'ShieldPlate')
    m.box((-1.133,-.423*d,.038),(.069,.614,.874),'KeelSteel')
    for j in range(6):
        m.box((-1.181,-.444*d,-.234+.113*j),(.059,.419,.082),'DockReady' if j<4 else 'Titan')
    for s in both():
        for q in both():
            m.cyl((-1.171,-.191*d+.526*s,.541*q),.057,.113,'Slate',6,'X')
            m.cyl((-1.23,-.191*d+.526*s,.541*q),.033,.017,'Titan',10,'X')
    for s in both():
        for j in range(4):
            m.box((-.477+.364*j,-.591*d,s*.996),(.264,.18,.036),'GripPaint' if j%2 else 'Iron')
    m.box((-.174,-.927*d,-.004),(1.329,.12,.356),'Slate')
    m.box((-.184,-1.002*d,-.004),(1.276,.06,.117),'DockReady')
    for z in (-.341,.366):
        m.rod((-.94,-.62*d,z),(-.53,-.992*d,z),.041,'Titan',8)
        m.rod((-.53,-.992*d,z),(.62,-.992*d,z),.041,'Titan',8)
    a.part('Capture_'+side,m,.023,2)
    over(a,'Capture_'+side,(7.842,6.72*d,.451))
    # The small sleeve stays nested, including at either travel limit.
    m=Mesh()
    m.cyl((-1.447,0.,0.),.286,3.41,'Titan',28,'X')
    for i in range(5):
        m.cyl((-2.781+.117*i,0,0),.356,.059,'KeelSteel',25,'X')
    m.chamfer((-3.197,0.,-.198),(.614,1.018,1.718),.108,'FrostSteel')
    m.cyl((-3.487,0.,-.542),.438,.269,'Iron',24,'X')
    m.cyl((-3.681,0.,-.542),.377,.132,'SocketGold',24,'X')
    m.cyl((-3.757,0.,-.542),.304,.063,'Recess',24,'X')
    for sign in both():
        m.cyl((-2.312,0.,sign*.514),.106,1.361,'Titan',16,'X')
        m.cyl((-2.843,0.,sign*.514),.161,.231,'KeelSteel',16,'X')
    for i in range(5):
        m.box((-3.181,-.521*d,-.706+.232*i),(.441,.045,.142),'GripPaint' if i%2==0 else 'Recess')
    a.part('CapturePin_'+side,m,.011,1)
    emit(a,'CapturePin_'+side,tr((1.473,.277*d,0.)),'Pin_'+side,'Capture_'+side,'Track')
    # Hardpoint at X=3.915, aligned to the boss of the belly tie band.
    m=Mesh()
    m.chamfer((3.223,d*3.681,-.478),(1.067,1.016,1.091),.11,'Iron')
    m.cyl((3.673,d*3.681,-.091),.436,.296,'Titan',24,'X')
    m.cyl((3.848,d*3.681,-.091),.317,.139,'Recess',24,'X')
    a.one('SeatBoss_'+side,m,bevel=.023,segments=1)

def terminal(a):
    arcades(a)
    for side in both():receiver(a,side)

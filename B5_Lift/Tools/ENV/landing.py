"""The upper end of the B4 elevator. The playable threshold ends at the blind door."""
from passengerkit import *
from reception import HEIGHT
from pilgrim import emit

def arrive(a):
    m=Mesh()
    # A closed annulus, separate from the moving entry leaves. Collision uses
    # the actual side panels and deck. A handrail stays within reach on both sides.
    m.box((-8.992,0.,.061),(7.328,3.771,.319),'Iron')
    m.box((-8.96,0.,3.734),(7.591,3.76,.216),'FrostSteel')
    for d in both():
        m.box((-9.041,1.838*d,1.832),(7.67,.253,3.731),'KeelSteel')
        m.box((-9.044,1.497*d,3.447),(7.362,.648,.431),'Ceramic',rot(.612*d,'X'))
    for i in range(9):
        x=-5.614-i*.81
        m.chamfer((x,0.,.203),(.789,3.282,.097),.083,'Slate' if i%2 else 'Etched')
        for d in both():
            m.chamfer((x,.679*d,.237),(.749,1.296,.081),.083,'FlightMetal')
            m.chamfer((x,.719*d,.262),(.719,1.167,.049),.049,'KeelSteel')
            for j in range(12):
                y=d*(.251+j*.085)
                m.box((x,y,.29),(.586,.032,.024),'Petrol')
                m.box((x+.317,y,.294),(.046,.026,.021),'Satin')
            m.box((x,1.331*d,.29),(.791,.054,.021),'GripPaint')
            m.box((x,1.193*d,.299),(.544,.023,.026),'SafetyLed' if i%4 else 'WhiteTube')
            m.box((x,1.628*d,1.129),(.768,.166,1.671),'Drywall' if i%3 else 'Iron')
            m.box((x,1.578*d,2.67),(.741,.276,1.023),'Primer')
            m.box((x,1.443*d,2.649),(.661,.076,.913),'RailWhite' if i%4 else 'FrostSteel')
            m.box((x,1.397*d,2.37),(.346,.026,.057),'Recess')
            m.box((x,1.381*d,2.373),(.293,.023,.019),'SafetyLed')
            m.box((x,1.519*d,1.74),(.636,.147,.553),'KeelSteel')
            for j in range(6):
                m.box((x,1.424*d,1.589+j*.063),(.543,.086,.031),'FrostSteel')
            for z in (.61,1.287,2.108):
                m.rod((x,1.61*d,z),(x,1.24*d,z),.041,'Inconel',10)
                m.rod((x,1.231*d,z),(x-.844,1.231*d,z),.043,'GripPaint' if z==1.287 else 'Iron',14)
            m.box((x,d*.711,3.427),(.792,1.024,.161),'KeelSteel')
            m.box((x,d*.737,3.331),(.576,.391,.034),'Satin')
            m.box((x,d*.741,3.31),(.551,.196,.034),'WhiteTube' if i%3 else 'Slate')
        for j in range(3):
            m.cyl((x,.119*(j-1),3.34),.046,.796,'Iron' if j==1 else 'Satin',9,'X')
        if not i%2:
            for d in both():m.box((x,d*.131,.295),(.049,.283,.021),'Ceramic',rot(.651*d))
    cap(m,(-12.731,0.,1.987),(.346,3.845,4.274),'KeelSteel')
    frame8(m,-12.53,0.,1.876,2.30,2.883,.216,.347,'Iron')
    for s in both():
        cap(m,(-12.431,s*.572,1.886),(.172,1.123,2.873),'Ceramic',.091)
        cap(m,(-12.331,s*.562,1.897),(.074,1.061,2.602),'FrostSteel',.084)
        for k in range(17):
            m.box((-12.241,s*.131,.897+k*.114),(.074,.171,.046),'GripPaint' if k%2 else 'Iron',rot(.613*s,'X'))
        for k in range(4):m.box((-12.253,s*.674,.82+k*.126),(.091,.582,.046),'Slate')
        cap(m,(-12.279,s*.641,2.346),(.114,.731,.716),'Iron',.142)
        cap(m,(-12.189,s*.641,2.346),(.081,.643,.628),'BlackGlass',.127)
    a.part('Airlock',m,.004,1,collision='complex')
    emit(a,'Airlock',tr((0.,0.,HEIGHT)),zone='Landing',parent='HighClamps')
    m=Mesh()
    for i,x in enumerate((-5.443,-7.19,-9.644,-11.731)):
        frame8(m,x,0.,1.824,2.754,3.079,.182,.316,'Drywall',.397,.419)
        frame8(m,x+.101,0.,1.824,2.783,3.091,.067,.167,'Iron',.397,.419)
        frame8(m,x+.144,0.,1.824,2.831,3.139,.064,.057,'Satin',.387,.413)
        for d in both():
            m.chamfer((x+.121,1.511*d,1.942),(.264,.314,1.617),.047,'Slate')
            m.box((x+.279,1.511*d,1.927),(.067,.186,1.367),'Recess')
            for k in range(3):m.box((x+.322,1.511*d,1.927+.434*(k-1)),(.057,.049,.383),'CabinLed' if i%2 else 'SafetyLed')
            for j in range(9):
                sockethead(m,(x+.196,1.416*d,.69+.297*j),.025,'NickelScrew','X')
    for j in range(8):
        frame8(m,-4.978-j*.071,0.,1.852,2.839,3.152,.059,.141,'UpholsterySide' if j%2 else 'Satin',.314,.366)
    for i,(x,z,w) in enumerate(((-5.209,3.152,1.823),(-11.514,2.998,1.913),(-12.198,1.614,1.634))):
        m.chamfer((x,0.,z),(.216,w+.074,w*.25+.076),.043,'KeelSteel')
        decal(m,27 if i!=2 else 28,(x+.111,0.,z),w,'X',-1,lit=True)
    # Bracketed utility cases. One folded hatch cover, a small coiled lead and
    # four restrained soft packs distinguish the destination from the departure pier.
    for sign in both():
        for j in range(2):
            x=-7.926-j*.773
            with m.at(tf((x,1.214*sign,1.67+.061*j),rx=sign*.078,rz=.053*sign)):
                cushion(m,ZERO,(.32,.257,.43),'DriftBag',.38,36,18,.0084,.018,'Twine')
                for d in both():
                    strip(m,[(d*.193,-.217*sign,-.379),(d*.189,-.267*sign,-.274),(d*.17,-.284*sign,.106),
                         (d*.193,-.25*sign,.352),(d*.193,-.176*sign,.414)],X,.056,.007,'StrapDark')
                    m.box((.194*d,-.273*sign,.127),(.08,.021,.097),'Petrol')
                    m.box((.194*d,-.282*sign,.127),(.052,.014,.071),'Satin')
                    m.box((.187*d,-.291*sign,.117),(.037,.013,.047),'GripPaint')
                decal(m,25,(0.,-.265*sign,-.113),.278,'Y',sign)
    a.part('TransferEnd',m,.002,1)
    emit(a,'TransferEnd',I,'TransferEnd','Airlock','Landing')
